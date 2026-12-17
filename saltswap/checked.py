"""Code checks around the model: its own system, always reported beside the model alone.

1. A prescription answer names a candidate, so the composition is read from that candidate's own line.
2. A clean label whose ingredients are all on the public lists is read by the rules, not the model.

Version 3 (`checked3`) adds two. Version 2 was the same idea with a narrower reader; commit 8cb7e91 holds it.
3. A label answer is held against the label's own text: listed ingredient names, printed strengths, volume, form, release.
4. The line's brand is looked up among the candidates, and rule R6 of the design decides in code: one product
   left means resolved, several mean ask. It reads lines written in other styles than the generator's ("Pyne 25mg Tab, 1 HS").

Version 4 reads a line a second time when the rules and the model disagree, using only the words next to the model's product
("Easkof-LA Syrp OD"). That product stands only when no other candidate fits the line in the same way. A line with no Latin letters
never resolves.

Version 9 reads a composition with one ingredient a line, not only one split at commas, so that names and strengths are held against such labels too.
A label that states every ingredient with its strength is answered even when the model refuses it, and one that prints an ingredient without a strength is refused.
"""
import re

from .baselines import _PREFIX, _PREFIX_FORM, _STOP, _find_freq, isolate_composition, parse_sig, rule_predict
from .kb import brand_family
from .normalize import _FORMS, canon_number, canon_unit, detect_form, detect_per, detect_release, fold_digits, parse_salt_list
from .prompts import parse_candidates, rx_line, strip_text, task_of
from .schema import extract_json, make_output, validate
from .retrieve import letters
from .seeds import _NOT_A_NAME, HINT_FORMS, SMUDGE, VARIANTS, is_subsequence, name_numbers, name_variants, pin

LIQUID = {"syrup", "suspension", "drops"}
OPENING = set("""film coated uncoated enteric gastro resistant sustained extended prolonged controlled modified delayed release
dispersible chewable hard soft gelatin tablet capsule vial ampoule sachet ml g of suspension syrup""".split())
_STRENGTH = re.compile(r"\d+(?:[./]\d+)*|(?<![a-z])(?:mg|mcg|gm|g|ml|iu)(?![a-z])|%", re.I)
_FORM_WORDS = re.compile(r"\b(?:tablets?|capsules?|syrups?|suspensions?|injections?|drops?|creams?|ointments?|gels?|lotions?|"
                         r"inhalers?|powders?|oral|dry|dt|md|soft|gelatin|eye|ear)\b", re.I)


def known_names(kb):
    return {s["name"] for group in (kb.brands, kb.generics) for p in group for s in p["salts"] if not _NOT_A_NAME.search(s["name"])}


def known_brands(kb):
    return {letters(b["family"]) for b in kb.brands}


def parsed(text):
    """The model's answer as a dict, or None when it is not valid. A form word outside the list ("liquid") becomes
    "other", because the label or the candidate line says the form anyway."""
    out = extract_json(text)
    if out is not None and validate(out):
        out = {**out, "form": "other"} if isinstance(out, dict) else None
    return out if out is not None and not validate(out) else None


def certain(rule, names, text):
    """The rules read every field of a clean label: each ingredient is a listed one, no other listed ingredient
    stands in the composition, and the volume comes from the line that opens it ("Each 5 ml contains")."""
    text = fold_digits(text or "")
    comp = (isolate_composition(text) or "").lower()
    if rule["decision"] != "resolved" or rule["form"] == "other" or not all(s["name"] in names for s in rule["salts"]):
        return False
    read = {s["name"] for s in rule["salts"]}
    if any(n in comp and not any(n in r for r in read) for n in names if len(n) > 5):
        return False
    opening = re.search(r"each([^:\n]{0,60})contains", text, re.I)
    words = set(re.findall(r"[^\W\d][\w]*", opening.group(1).lower())) if opening else {"missing"}
    if not words <= OPENING:  # a damaged "sustaincd release" would be read as a plain tablet
        return False
    volume = bool(words & {"ml", "g"})
    return "(as" not in comp and volume == (rule["per"] is not None) and (volume or rule["form"] not in LIQUID)


def from_candidate(prompt, out):
    """The same answer with the composition taken from the chosen candidate's own line."""
    c = parse_candidates(prompt).get(out["candidate_id"])
    salts = parse_salt_list(c["composition_text"]) if c else []
    if not salts:
        return make_output("refuse", "no_candidate_match", sig=out["sig"])
    form = detect_form(c["name"])
    form = out["form"] if form == "other" else form
    per = detect_per(c["composition_text"]) or {"syrup": "5 ml", "suspension": "5 ml", "drops": "1 ml"}.get(form)
    release = detect_release(c["name"])
    return make_output("resolved", candidate_id=out["candidate_id"], salts=salts, form=form,
                       release=out["release"] if release == "plain" else release, per=per, sig=out["sig"])


def _name_words(text):
    """(letters of the brand itself, its variant words such as SR or Plus), strengths and form words left out."""
    words = re.findall(r"[a-z]+", _STRENGTH.sub(" ", _FORM_WORDS.sub(" ", text)).lower())
    return "".join(w for w in words if w not in VARIANTS), {w for w in words if w in VARIANTS}


# what may stand before the name: "Rx:", "1)", "Take one", or the dose itself ("TDS x 15 d - Zemiglo 50mg Tab")
_LEAD = re.compile(r"^\s*(?:(?:rx(?![a-z])|r/|℞|rp(?=\.)|(?:pt|med|medicine|medication|drug)(?=\s*:)|(?-i:[a-z][a-z ]{1,40})(?=:\s*[*A-Za-z]{3})|(?:raat|subah|shaam|sham|dopahar)\s+ko\b|\d\s*[.)]|take\s+(?:one|1|a)\b|(?:dr\.?|doctor)\s+(?:has\s+)?(?:given|said|wrote|advised|prescribed)\b|(?:sir|madam|bhaiy?a|bhaiye|bhai|bhaiji|bhabhi|didi|uncle|aunty)\b(?:\s+ji\b)?|(?:give|take|start|advised|prescribed)\s(?=\s*[A-Za-z])|(?:od|bd|tds|hs|sos)\b(?!-[A-Za-z])(?=[^a-z]*[x×–—:-])|[01]\s?-\s?[01]\s?-\s?[01]\b|"
                   r"[x×]?\s*\d+\s*(?:days?|din|d)\b(?=\s*[–—:-]))\s*[:.·–—-]*\s*)+", re.I)
_FORM_SPELLINGS = ("tablet", "tablets", "capsule", "capsules", "injection", "suspension", "ointment", "powder", "cream", "syrup", "drops", "lotion", "inhaler")
_LINE_FORM = re.compile(r"\b(tab(?:let|l|e)?s?|tb|cap(?:sule)?s?|syp|syr(?:up)?|susp(?:ension)?|inj(?:ection|c)?|crm|cream|oint(?:ment|t)?|gel|pow(?:der)?|"
                        r"lot(?:ion)?|(?:eye)?drps?|(?:eye)?drops?|inh(?:aler)?)\b(?!-[A-Za-z])\.?", re.I)
_FORM_OF = {"tab": "tablet", "cap": "capsule", "syp": "syrup", "syr": "syrup", "sus": "suspension", "inj": "injection", "crm": "cream",
            "cre": "cream", "oin": "ointment", "gel": "gel", "drp": "drops", "dro": "drops", "eye": "drops", "tb": "tablet", "lot": "lotion", "pow": "powder", "inh": "inhaler"}
# where the name of the medicine ends and the instructions begin, when no dose word has come first
_ORDER = re.compile(r"\s[-–—]+(?=\s|$)|\s[-–—](?=\d)|[-–—]+\s|[:(,;—–×।·]|\bsig\b|\bby mouth\b|//|(?<![\d.])\d\s+times?\b|\b[01]\s*/\s*[01]\s*/\s*[01]\b|\bx\s*\d|\b[01]\s*x\s*[01]\s*x\s*[01]\b|(?<!powder)\s(?:for|take|apply|instil|give)\b|"
                    r"\s(?:har|raat|subah|shaam|sham|dopahar|lagana|lagayen|lena|khana|khane)\b|→|(?<![\d.])\b(?:1|one|ek|half|½)\s+(?:tab|cap|drop|goli|spoon|puff|morning|night|subah|shaam|sham|raat)|\d+\s*(?:/7\b|days?\b|din\b(?!\s+me)|दिन(?!\s*में))", re.I)


_FORM_SLANG = {"pdr": "powder", "jel": "gel", "lotn": "lotion", "ltn": "lotion", "ont": "ointment", "otmt": "ointment", "cre": "cream", "injec": "injection", "tbl": "tablet", "tbls": "tablet", "tblt": "tablet", "krem": "cream", "kreem": "cream", "crem": "cream", "crema": "cream"}


def form_word(word):
    """A dosage form written with a slip ("tablt", "Injecton", "Tbl") as the form; any other word unchanged."""
    w = word.lower()
    if w in _FORM_SLANG:
        return _FORM_SLANG[w]
    if re.match(r"injec.*(?:n|on)$", w):  # "Injecshun", "Injeczion"
        return "injection"
    return next((f for f in _FORM_SPELLINGS if f[0] == w[0] and len(w) > 4 and 0 < _edits(w, f, 2) <= (2 if len(f) > 6 else 1)), word)


def written(line, names=(), chosen=None):
    """The medicine as the line writes it, up to the dose or the instructions. `names`: the products it may be.
    `chosen`: the model's product; words before its name are then skipped ("Doc's slip says: Kelfer 500 Cap")."""
    text = re.sub(r"(?<=[A-Za-z]{2})[10](?=[A-Za-z])", lambda m: "lo"[m.group() == "0"], _LEAD.sub("", fold_digits(line or "")))  # "Histag1obulin"
    text = re.sub(r"(?<=\d)[–—](?=\d)", "-", re.sub(r"(?<=\s)e/d\b", "drops", text, flags=re.I))
    text = re.sub(r"(?<=\s)(?:ed\s+)?gtts?\b", "drops", re.sub(r"(?<=\s)soft\s*gel(?:atin)?\s+(?=cap)", "", text, flags=re.I), flags=re.I)  # "Soft Gel Cap" is a capsule
    first = re.match(r"[a-z]{4,}", (chosen or "").lower())
    at = first and next((m for m in re.finditer(r"[A-Za-z]{4,}", text) if _edits(m.group().lower(), first.group(), 1) <= (len(first.group()) > 5)), None)
    if at and len(text[:at.start()].split()) > 1:
        text = text[at.start():]
    if any("cream" in n.lower() for n in names) and not any(re.search(r"\bcr\b", n, re.I) for n in names):
        text = re.sub(r"(?<=\s)cr\b\.?", "cream", text, flags=re.I)  # "Silcoll Cr": no controlled release product is listed
    named = lambda m: re.search(r"[A-Za-z]{3}", _PREFIX.sub("", text[:m.start()]))  # the brand comes first: "Tab. Lotin" is not a lotion
    text = re.sub(r"(?<=\s)[A-Za-z]{3,}", lambda m: form_word(m.group()) if named(m) else m.group(), text)
    od = re.compile(r"(?<=[\s-])od\b", re.I)
    dose = od.sub("__", text, count=1) if any(od.search(n) for n in names) else text  # "Sulpidon OD 400mg" is a name
    ends = [m.start() for m in (_find_freq(dose)[1], _ORDER.search(text, 2)) if m and m.start() > 2]
    text = text[:min(ends)] if ends else text
    f = _LINE_FORM.search(text, 3)
    if f:  # after the form only a number, a variant or a word of the product still belongs to the name ("Tab SR", "Tab raat ko")
        known = VARIANTS | {w for n in names for w in re.findall(r"[a-z]+", n.lower())} | {"mg", "mcg", "gm", "g", "ml", "iu"}
        other = next((m for m in re.finditer(r"[^\W\d_]+", text[f.end():]) if m.group().lower() not in known), None)
        text = text[:f.end() + other.start()] if other and f.start() > 3 else text
    return text


def _edits(a, b, most):
    """Letters to add, drop or change to turn a into b; most + 1 when it takes more."""
    if abs(len(a) - len(b)) > most:
        return most + 1
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        last, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            last, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, last + (x != y))
    return min(row[-1], most + 1)


def brand_fits(line, candidate_name, brands=None, chosen=False):
    """How the written brand is this candidate's: "same" letters; "short" for a shortened form or two neighbours swapped;
    "slip" for a letter or two off, and only when `brands` (every listed brand) holds no medicine of the written name. Else None:
    another letter points at a different medicine, however close it looks."""
    token = written(line, [candidate_name], candidate_name if chosen else None)
    other = re.search(r"soft\s*gel", line or "", re.I) and not re.search(r"soft\s*gel", candidate_name, re.I)
    if not re.search(r"soft\s*gel", token, re.I):
        candidate_name = re.sub(r"(?<=\s)soft\s*gel(?:atin)?\s+(?=cap)", "", candidate_name, flags=re.I)  # `written` took the words out of the line
    parts = lambda t: set(re.findall(r"\b(?:eye|ear)\b", t.lower()))
    if not parts(token) <= parts(candidate_name):  # "Trac Eye" is not an injection called Trancodol
        return None
    p, (name, variants), best = _PREFIX.match(token), _name_words(candidate_name), None
    bare = lambda t: letters(re.sub(r"\d\s*(?:mg|mcg|gm|g|ml|iu)(?![a-z])", " ", _FORM_WORDS.sub(" ", t), flags=re.I))  # variant words stay
    turned = lambda w: {w[:i] + w[i + 1] + w[i] + w[i + 2:] for i in range(len(w) - 1)}
    sound = lambda w: w.replace("ph", "f")  # "Pheliz" is Feliz
    whole = bare(candidate_name)
    for text in (token[p.end():], token) if p else (token,):  # "T Rosu" may be a tablet of Rosu or the brand T-Rosu
        text = _LINE_FORM.sub(" ", text)
        word, said = _name_words(text)
        full = bare(text)
        if not name or not word:
            continue
        if full == whole:
            return "same"
        if said <= variants:
            forms = {word} | {word[:-len(v)] for v in name_variants(candidate_name) if word.endswith(v)}  # "TricareSR" is Tricare SR
            if name in forms:
                return "same"
            if not other and any(w and w[0] == name[0] and is_subsequence(w, name) or name in turned(w) for w in forms):  # "Syra Softgel" is not short for Syrapol
                best = "short"
        if not best and brands is not None and word not in brands and full not in brands:
            most = 2 if len(whole) >= 9 else 1
            if len(whole) >= 5 and full and (_edits(sound(full), sound(whole), most) <= most or whole in turned(full)):
                best = "slip"
    return best


def checked(prompt, out, names):
    """The model's answer after the checks; `out` is its parsed answer, or None when it was not valid."""
    if task_of(prompt) == "strip":
        rule = rule_predict(prompt)
        return rule if certain(rule, names, strip_text(prompt)) else out
    if out is None or out["decision"] != "resolved":
        return out
    chosen = parse_candidates(prompt).get(out["candidate_id"])
    if not chosen or not brand_fits(rx_line(prompt), chosen["name"]):
        return make_output("refuse", "no_candidate_match", sig=out["sig"])
    return from_candidate(prompt, out)


_LOOKS = str.maketrans({"1": "l", "i": "l", "|": "l", "0": "o", "5": "s", "8": "b", "6": "b", "9": "g", "2": "z", "e": "c"})
_MARKS = {"lp", "bp", "usp"}  # IP, BP, USP as a scanner sees them


def looks(name):
    """What stays of a name when the letters a scanner mixes up (e/c, m/rn, l/1/i, o/0, s/5, b/8) are the same."""
    words = [w.translate(_LOOKS).replace("rn", "m") for w in name.lower().split()]
    while len(words) > 1 and (words[-1] in _MARKS or len(words[-1]) == 1):
        words.pop()
    return "".join(words)


_LABEL_WORDS = {looks(w): w for w in """tablet tablets capsule capsules syrup suspension injection drops cream ointment gel lotion
inhaler powder dry sustained extended prolonged controlled modified release delayed enteric gastro resistant coated""".split()}


def lookup_names(names):
    """Look-alike form -> the listed name; a form shared by two names is left out."""
    table = {}
    for n in names:
        table.setdefault(looks(n), set()).add(n)
    return {k: v.pop() for k, v in table.items() if len(v) == 1}


_DIGIT_LOOKS = str.maketrans("OolI|SsBZz", "0011155822")
_PRINTED = re.compile(r"(?<![a-z\d.])([\dOolI|SsBZz][\dOolI|SsBZz.]*)\s*(mcg|rncg|[µμ]g|micrograms?|mg|rng|mq|m9|gms?|g|[il]\.?u\.?|%)(?![a-z])", re.I)
_UNIT_LOOKS = {"rng": "mg", "mq": "mg", "m9": "mg", "rncg": "mcg"}


def nearest_name(name, table):
    """The one listed ingredient a letter or two away ("cefalxin"), or the name as read when there is none or more than one."""
    key = looks(name)
    near = {table[k] for k in table if len(key) >= 8 and 0 < _edits(key, k, 2) <= (2 if len(key) >= 12 else 1)}
    return near.pop() if len(near) == 1 else name


_LINE_END = re.compile(r"((?:[\dOolIS|BZ]\s?(?:mcg|rncg|[µμ]g|micrograms?|mg|rng|mq|m9|gms?|g|[il]\.?u\.?)|%(?:\s?w/?[wv])?)\.?)[ \t]*\n(?!\s*(?:w/|\())", re.I)  # one ingredient a line; "0.1%" and "w/w (as preservative)" stay together


_IN_WORD = [(re.compile(r"(?<=[A-Za-z])1(?=[a-z])"), "l"), (re.compile(r"(?<=[A-Za-z])0(?=[a-z])|(?<![\w.])0(?!rng|rncg|mcg|gms)(?=[a-z]{3})"), "o"),
            (re.compile(r"(?<![\w.])8(?!rng|rncg|mcg|gms)(?=[a-z]{3})"), "B"), (re.compile(r"(?<![\w.])5(?!rng|rncg|mcg|gms)(?=[a-z]{3})"), "S")]  # "equiva1ent", "0meprazole", "8isacodyl", "5ulfate"


def composition(text):
    """The label's composition cut at its commas: (ingredients, preservatives)."""
    text = fold_digits(text or "")
    for rx, letter in _IN_WORD:
        text = rx.sub(letter, text)
    head = re.search(r"c[o0]nta[il1]ns[^:\n]{0,40}:", text, re.I)
    stop = head and _STOP.search(text, head.end())
    parts = re.split(r"[,;]", _LINE_END.sub(r"\1,", text[head.end():stop.start() if stop else None])) if head else []
    kept = [c for c in parts if "(aspr" not in looks(c)]  # "(as preservative)"
    marks = lambda c: re.sub(r"\b(?:[8B]P|U[S5]P|[I1l]P)\b", " # ", c)

    def of(c):  # "Amlodipine Besilate 8P eq. to Amlodipine" names amlodipine; not when a line above names another ingredient
        salt, *base = re.split(r"\b(?:[ec]q\.?|equiv\.?|equivalent)\s*to\b", c, flags=re.I)
        return marks(base[0] if len(base) == 1 and "\n" not in salt.strip() else c)
    return [of(c) for c in kept], [c for c in parts if c not in kept]


def printed_names(chunks, table):
    """The listed ingredients that stand in these parts, read as a scanner sees them."""
    seen = [looks(c) for c in chunks]
    hits = {k for k in table if len(k) > 5 and any(k in c for c in seen)}
    return {table[k] for k in hits if not any(k != o and k in o for o in hits)}


def printed_strength(chunk):
    """The one strength printed in this part, or None when there is none or more than one."""
    found = {(m.group(1).translate(_DIGIT_LOOKS), m.group(2).lower().rstrip(".")) for m in _PRINTED.finditer(chunk)}
    numbers = {n.translate(_DIGIT_LOOKS) for n in re.findall(r"(?<![A-Za-z\d.-])\d[\d.OolIS]*(?=\s*[A-Za-z%\u00b5\u03bc])", chunk)}
    if len(found) != 1 or len(numbers) > 1:  # "60mg Metformin 1 grn": the second unit is damaged, so this may be another ingredient's
        return None
    value, unit = found.pop()
    unit = "iu" if unit[0] in "il" else _UNIT_LOOKS.get(unit, unit)
    return (canon_number(value), canon_unit(unit)) if re.fullmatch(r"\d+(\.\d+)?", value) else None


_PACK_LINE = re.compile(r"\bm\.?\s?r\.?\s?p\b|\brs\b|₹|bat[ce]h|\bb\.?\s?no?\b|\bq\.?\s?s\b|\bmfg|\bmfd|\bexp|manufactur|market|\bplot\b|\broad\b|\bcircle\b|\bfloor\b|\bphase\b|\bindustrial\b|"
                        r"\bpvt\b|\bltd\b|\bla\s?bs\b|\bstore\b|\bstorage\b|\blic\b", re.I)


def printed_forms(text):
    """Every dosage form the text names; "dry syrup" is a suspension and not also a syrup."""
    found = set()
    for form, rx in _FORMS:
        text, n = rx.subn(" ", text)
        found |= {form} if n else set()
    return found


_NEAR_CODE = re.compile(r"\d\s*(?:mg|mcg|g|ml|%)|tab|cap|inj|syr", re.I)
_EACH = re.compile("प्रत्येक|प्रति|हर |প্রতি|প্রত্যেক|ప్రతి|ప్రతీ|દરેક|પ્રતિ|ഓരോ|ஒவ்வொரு|ಪ್ರತಿ")  # "each", "per": a volume may follow in that script
_ADVICE = re.compile(r"\b(?:warning|caution|keep|do not|dose|dosage|schedule|alcohol|allerg|preservative|colou?r)", re.I)


def stands_roughly(name, text):
    """True when the label prints the name, or something at most a third of its letters away from it, or holds text in an Indian
    script or in Urdu, in which the name may stand."""
    k, body = (looks(re.sub(r"[^A-Za-z0-9|]+", " ", fold_digits(x))) for x in (name, text))
    if re.search(r"[\u0600-\u0dff]", text):
        return True
    most = len(k) // 3
    return k in body or any(_edits(k, body[i:i + n], most) <= most for n in (len(k) - 1, len(k), len(k) + 1) for i in range(max(1, len(body) - n + 1)))


def settle_names(salts, names, table, text):
    """A name that the label does not print, beside one listed ingredient that it does print or nearly prints ("Candelartan", "ra beprazo le"),
    becomes that ingredient. One that is on no list and is printed only as the product's title, beside a listed ingredient, goes out."""
    lines = [x[:m.start()] if (m := _PACK_LINE.search(x)) else x for x in re.split(r"[\n|]", re.sub(r"-[ \t]*\n\s*", "", fold_digits(text))) if not _ADVICE.search(x[:60])]
    odd = [s for s in salts if s["name"] not in names] or [s for s in salts if not stands_roughly(s["name"], text)]
    if len(odd) != 1:
        return salts
    whole = re.compile(r"(?<![a-z])" + r"[\W_]*".join(letters(odd[0]["name"])) + r"(?![a-z])", re.I)
    exact, near, titles, as_read = set(), set(), 0, any(whole.search(x) for x in lines)
    for x in lines:
        words = re.findall(r"[A-Za-z01|5]*[A-Za-z][A-Za-z01|5]*", x)
        runs = [" ".join(words[i:j]) for i in range(len(words)) for j in range(i + 1, min(i + 4, len(words)) + 1)]
        for run in runs:
            key = looks("".join(run.split()))
            exact |= {table[key]} if len(key) > 5 and key in table else set()
            near |= {n} if len(key) >= 8 and (n := nearest_name("".join(run.split()), table)) in names else set()
        titles += letters(x).startswith(letters(odd[0]["name"])) and bool(_FORM_WORDS.search(x))
    if odd[0]["name"] in exact | near:
        return salts
    if not exact | near and sum(len(w) == 1 for w in re.findall(r"[A-Za-z]+", " ".join(lines))) > 20:
        near = printed_names([" ".join(lines)], table)  # "p y r a n t e l": every letter stands alone
    new = lambda found: {n for n in found if not any(n in s["name"] for s in salts)}
    near = new(exact) or new(near)  # "liquid paraffin" stands inside "light liquid paraffin"
    if len(near) == 1 and not as_read:  # a name that stands in the label word for word is not touched
        return [{**s, "name": next(iter(near))} if s is odd[0] else s for s in salts]
    printed = sum(letters(odd[0]["name"]) in letters(x) for x in lines)
    part = any(n in odd[0]["name"] for n in exact)  # "aluminium hydroxide gel dried" is an ingredient, not a title
    return [s for s in salts if s is not odd[0]] if not near and not part and len(salts) > 1 and printed == titles == 1 else salts


def reads_elsewhere(salts, active, text):
    """True when the label prints every ingredient of the answer word for word and the part read as the composition names only others:
    an "also contains" list, or a second label in the same text."""
    return bool(active) and not any(a == s["name"] or f" {s['name']} " in f" {a} " for a in active for s in salts) and all(
        re.search(rf"(?<![a-z]){re.escape(s['name'])}(?![a-z])", text, re.I) for s in salts)


def repair_label(out, names, table, text):
    """The model's label answer held against the label's own text: names from the ingredient list, no preservative counted
    in, no printed ingredient left out, and the strength, volume, form and release that the label prints."""
    if out is None or out["decision"] != "resolved":
        return out
    kept, preservatives = composition(text)
    stands = lambda name, chunks: [c for c in chunks if looks(name) in looks(c)]
    salts = [s if s["name"] in names else {**s, "name": table.get(looks(s["name"])) or nearest_name(s["name"], table)} for s in out["salts"]]
    salts = [s for s in salts if stands(s["name"], kept) or not stands(s["name"], preservatives)] or salts
    active = printed_names(kept, table)
    if reads_elsewhere(salts, active, text):
        kept, active = [], set()
    odd, left = [s for s in salts if s["name"] not in active], active - {s["name"] for s in salts}
    if len(odd) == len(left) == 1 and not (next(iter(left)) in odd[0]["name"] and (odd[0]["name"] in names or stands(odd[0]["name"], kept))):
        # one name that is not printed, one printed name that is missing
        salts = [{**s, "name": next(iter(left))} if s is odd[0] else s for s in salts]
    lines = fold_digits(text).split("\n")
    for i, s in enumerate(salts):
        own = [c for c in lines if looks(s["name"]) in looks(c) and not any(looks(o["name"]) in looks(c) for o in salts if o is not s)]  # lines about this ingredient only
        alone = len(at := stands(s["name"], kept)) == 1 and not any(stands(o["name"], at) for o in salts if o is not s)
        if alone and not re.search(r"\d|[OolISBZ|]\s?(?:mg|mcg|g|ml|iu|%)", at[0]) and not any(re.search(r"\d", c) for c in own):
            return make_output("refuse", "composition_incomplete")  # an ingredient without a printed strength: the answer's number is made up
        printed = printed_strength(at[0]) if alone else None  # a part that holds two ingredients has two strengths
        if printed and printed != (s["strength"], s["unit"]) and not any(
                printed_strength(c) == (s["strength"], s["unit"]) for c in own):  # "2.5% w/w" above, "2.5 g in 100 ml" below: both are printed
            salts[i] = {**s, "strength": printed[0], "unit": printed[1]}
    for c in kept:
        if re.search(r"#\s*$", c) and not re.search(r"\d", c) and len(new := printed_names([c], table)) == 1 and looks(re.sub(r"[^A-Za-z| -]+", " ", c).strip()) == looks(min(new)) \
                and not any(min(new) in s["name"] or s["name"] in min(new) for s in salts) \
                and not any(looks(min(new)) in looks(x) and re.search(r"\bq\.?\s?s\b", x, re.I) for x in lines):
            return make_output("refuse", "composition_incomplete")  # "Turpentine Oil IP": an ingredient without a strength, which the answer left out
        if not any(stands(s["name"], [c]) for s in salts) and len(new := printed_names([c], table)) == 1 and printed_strength(c) \
                and not any(min(new) in s["name"] for s in salts):  # "lvocetirizine" does not print cetirizine
            salts = salts + [dict(zip(("name", "strength", "unit"), (new.pop(), *printed_strength(c))))]
    if len({s["name"] for s in salts}) < len(salts):
        return out
    salts = settle_names(salts, names, table, text)
    words = re.sub(r"[^\W_]+", lambda m: _LABEL_WORDS.get(looks(m.group()), m.group()), re.sub(r"\s+", " ", text))
    words = re.sub(r"\bnot for (?:injection|oral)\b|\bpowder (?=for)|\bDr\b\.?(?=\s+[A-Z])", " ", words)  # "Dr. Lal" is not delayed release
    product = "\n".join(x for x in re.split(r"[\n|]", re.sub(r"\bm\.?\s*r\.?\s*p\b", "MRP", text, flags=re.I)) if not _PACK_LINE.search(x) and not _ADVICE.search(x))  # "MR P: Rs 145" and "Pr- abhat Road" are no release
    product = re.sub(r"\b(?:[SEXCMPL][Rr]|X[Ll]|L[Aa]|[sexcmp]r|xl|la)\b(?![^\n]*\bea[a-z]{2}\b)", lambda m: m.group() if m.group().isupper() or _NEAR_CODE.search(
        product[product.rfind("\n", 0, m.start()) + 1:(product + "\n").find("\n", m.end())]) else " ", product)  # "as pr escribed", "penicillin cr"
    product = re.sub(r"[^\W_]+", lambda m: _LABEL_WORDS.get(looks(m.group()), m.group()), re.sub(r"\s+", " ", product))
    if len(salts) > 1 and "drops" in printed_forms(words):  # an eye drop's preservative; no listed drop has it as an active ingredient
        salts = [s for s in salts if not (s["name"] == "benzalkonium chloride" and s["unit"] == "%" and s["strength"] <= .02)]
    form, forms, release = detect_form(words), printed_forms(words), detect_release(re.sub(r"\bDr\b\.?(?=\s+[A-Z])", " ", product))
    form = out["form"] if form == "other" or out["form"] in forms else form  # several printed: the model chooses among them
    opening = re.findall(r"\bea[a-z]{2}((?:(?!each)[^:]){0,60}?)c\s?[o0]nta[il1]ns", fold_digits(text), re.I)
    per = out["per"]
    if opening:  # "Each 5 ml contains" has a volume, "Each ampoule contains" has none
        size = re.search(r"(?:(?<![a-z\d])((?:[Oo](?=\.\d)|[\dl|])[\dOolIS]*(?:\.\d+)?)\s*|(?<![a-z]))(m[l1i|]|rnl|g)(?![a-z])", opening[-1], re.I)
        per = f"{canon_number((size.group(1) or '1').translate(_DIGIT_LOOKS))} {'g' if size.group(2) in 'gG' else 'ml'}" if size else None
        if form not in ("syrup", "suspension", "drops") and all(s["unit"] == "%" for s in salts):
            per = None  # 1% of a gram is 1%
    elif form not in (*LIQUID, "other") and not re.search(r"(?:\beach|\bp[ec]r|\bin|/)\s*(?:[\dl|]+(?:\.\d+)?\s*)?(?:m[l1i|]|rnl" + ("" if form == "injection" else "|g") + r")(?![a-z])", fold_digits(text), re.I) and not _EACH.search(text):
        per = None  # "Vial, 1 ml" is the pack, not the volume that holds the strength
    if form == "other" and re.search(r"\bamp(?:h?oule)?s?\b", words, re.I):
        form = "injection"
    per = per or {"syrup": "5 ml", "suspension": "5 ml", "drops": "1 ml"}.get(form)  # the reading rule when the label names no volume
    return {**out, "salts": sorted(salts, key=lambda s: s["name"]), "form": form, "per": per,
            "release": out["release"] if release == "plain" else release}


def like_form(word, name):
    """Does this word stand for the form of this product ("Syrp", "Suspend", "Tap" for a tablet)?"""
    w, form = word.lower(), detect_form(name)
    for f in {form, *(k for k, v in _FORM_OF.items() if v == form)}:
        if w == f or len(w) > 2 and w[:1] == f[:1] and (_edits(w, f, 2) <= (2 if len(f) > 6 else 1) or len(f) > 5 and len(w) > 4 and w[:5] == f[:5]):
            return True
    return False


def plain_line(line, name, brands):
    """The line cut down to what it says about one product: form before, brand as written, strength, variants, form after. None when the
    brand does not stand in the line, or when a word next to it makes it another listed brand ("Neo" before "Telma")."""
    line = re.sub(r"\b[lIO\d]+(?=\s?(?:mg|mcg|ml|iu)\b)", lambda m: m.group().translate(_DIGIT_LOOKS), fold_digits(line))
    line = re.sub(r"(?<=[A-Za-z]{2})[10](?=[A-Za-z])", lambda m: "lo"[m.group() == "0"], line)
    line = re.sub(r"\bsoft\s*g[a-z]*\b\.?|\bsg\b", " ", line, flags=re.I) if "gelatin" in name.lower() or "softgel" in name.lower() else line
    words = list(re.finditer(r"[A-Za-z]+|\d+(?:\.\d+)?|[^\sA-Za-z\d]", line))
    stem = letters(re.split(r"\d", _FORM_WORDS.sub("1", re.sub(r"\bsoft\b|\bgelatin\b", "", name, flags=re.I)))[0])
    best = None
    for i in range(len(words)):
        run = ""
        if not words[i].group()[0].isalpha():
            continue
        for j in range(i, min(i + 6, len(words))):
            if words[j].group().isdigit() or re.match(r"[A-Za-z]", words[j].group()) is None and words[j].group() not in "-.'/&+":
                break
            run += letters(words[j].group())
            off = _edits(run.replace("ph", "f"), stem.replace("ph", "f"), 2)
            if off == 2 and sorted(run) == sorted(stem) and sum(a != b for a, b in zip(run, stem)) == 2:
                off = 1  # two neighbours swapped: "haolderm" for Haloderm
            near = off == 0 or run not in brands and (off <= (2 if len(stem) >= 9 else 1) and len(stem) >= 5 or
                                                      len(run) >= 3 and 2 * len(run) >= len(stem) and run[0] == stem[:1] and is_subsequence(run, stem))
            if near and re.match(r"[A-Za-z]", words[j].group()) and (best is None or (off, i) < best[0]):
                best = ((off, i), i, j)
    if best is None:
        return None
    _, i, j = best
    brand = letters(line[words[i].start():words[j].end()])
    before = [w.group() for w in words[:i] if re.match(r"[A-Za-z]", w.group())]
    if before and letters(before[-1]) + brand in brands and not _LINE_FORM.fullmatch(before[-1]):
        return None
    said = [before[-1]] if before and _LINE_FORM.fullmatch(before[-1]) else re.findall(r"\b[TCS]\.\s*$", line[:words[i].start()])
    said.append(line[words[i].start():words[j].end()])
    formed, k, numbers = False, j + 1, name_numbers(name)
    while k < len(words):
        w = words[k].group()
        after = line[words[k].end():]
        if re.match(r"\d", w):
            if re.match(r"\s*[-–]\s*(?:\d|½)\s*[-–]\s*\d", after):
                break  # "1 - 0 - 1"
            unit = re.match(r"\s?(?:mg|mcg|gm|g|ml|iu|%)(?![a-z])", after, re.I)
            if re.match(r"\s*[-–x×/]\s*(?:\d|½|ek)(?!\d*(?:\.\d+)?\s?(?:mg|mcg|gm|g|ml|iu|%))", after, re.I) and not unit and w not in numbers or formed and not unit and w not in numbers:
                break  # "1-0-1", "Tab 1"
            if not unit and w in "12" and w not in numbers and re.match(r"\s*[A-Za-z]", after):
                break  # "1 cap", "2 times"
            said.append(w + (unit.group().strip() if unit else ""))
            k += 1 + bool(unit and re.search(r"\w", unit.group())) + bool(unit and "%" in unit.group())
            continue
        if w in "/+":
            said.append(w)
        elif re.match(r"[A-Za-z]", w):
            if w.lower() in VARIANTS or w.lower() in {"eye", "ear", "oral", "dry", "nasal"}:
                said.append(w)
            elif not formed and (_LINE_FORM.fullmatch(w) or like_form(w, name)):
                said.append(w if _LINE_FORM.fullmatch(w) else detect_form(name))
                formed = True
            elif not formed and w.lower() in re.findall(r"[a-z]+", name.lower()):
                said.append(w)
            elif brand + letters(w) in brands:
                return None
            else:
                break
        elif w not in "-.()":
            break
        k += 1
    for n in range(1, len(said) - 1):
        if said[n] in ("1", "2") and _LINE_FORM.fullmatch(said[n + 1]):  # the strength 1 of "Defza 1 Tab", not one tablet
            said[n:n + 2] = said[n + 1], said[n]
    return re.sub(r"\s+", " ", " ".join(said)).replace(" / ", "/").rstrip(" /+")


_HOW = ["same", "short", "slip", None]  # the answers of `brand_fits`, best first


def fits(prompt, line, cid, cand, out, brands, nearer=None):
    """Does the line, read for this candidate (`plain_line`), give this candidate, with its brand written at least as well as `nearer`?"""
    plain = plain_line(line, cand["name"], brands)
    if plain and nearer and _HOW.index(brand_fits(plain, cand["name"], brands, True)) > _HOW.index(nearer):
        return False  # "dorp" may be short for Doripem, but "dorsenz-t" is Dorsenz-T letter for letter
    return bool(plain) and read_strictly(prompt, plain, {**out, "candidate_id": cid}, brands)["candidate_id"] == cid


def read_line(prompt, out, brands=None):
    """The line read by the rules, and once more when they and the model disagree: then only the words next to the model's product count
    (`plain_line`), and the model's answer stands when that reading gives it too."""
    line, cands = fold_digits(rx_line(prompt) or ""), parse_candidates(prompt)
    line = re.sub(r"(?<!\S)[\doO](?:-[\doO]){2,3}(?!\S)", lambda m: m.group().replace("O", "0").replace("o", "0"), line)  # "1-O-1"
    read = read_strictly(prompt, line, out, brands)
    agree = lambda o: out is not None and (o["decision"], o["candidate_id"], o["reason"]) == (out["decision"], out["candidate_id"], out["reason"])
    if brands is None or out is None or out["reason"] == "not_a_medicine" or out["decision"] == "refuse":
        return read
    if out["decision"] == "resolved" and not re.search(r"[A-Za-z]", line):
        return make_output("refuse", "not_a_medicine", sig=out["sig"])  # no brand in Latin letters, nothing to hold the answer against
    latin = [w for w in re.findall(r"[A-Za-z]{3,}", line) if not _LINE_FORM.fullmatch(w) and not _find_freq(w)[1]]
    unread = len(re.findall(r"[A-Za-z]", _PREFIX.sub("", written(line)))) < 3  # "ro on" is a brand of two short words
    if (agree(read) or read["decision"] == "resolved") and not (unread and latin):
        return read
    meant = [cands[out["candidate_id"]]] if out["candidate_id"] in cands else list(cands.values()) if out["reason"] == "ambiguous_product" else []
    for c in meant:
        plain = plain_line(line, c["name"], brands)
        if plain and agree(again := read_strictly(prompt, plain, out, brands)):
            if out["decision"] == "resolved" and any(fits(prompt, line, k, d, out, brands, brand_fits(plain, c["name"], brands, True)) for k, d in cands.items() if k != out["candidate_id"]):
                break  # the same reading gives another product as well: the model's word is not enough
            return again
    return make_output("refuse", "no_candidate_match", sig=out["sig"]) if unread and latin else read


def read_strictly(prompt, line, out, brands=None):
    """Rule R6 in code. The brand must fit (`brand_fits`); within the fitting brand `pin` decides. A spelling slip counts only
    when the model names the same candidate."""
    cands = parse_candidates(prompt)
    if out is not None and out["reason"] == "not_a_medicine":
        return out
    token = written(line)
    if out is not None and len(re.findall(r"[A-Za-z]", _PREFIX.sub("", token))) < 3:  # brand in another script: only the model can read it
        return from_candidate(prompt, out) if out["decision"] == "resolved" else out
    sig = out["sig"] if out is not None else parse_sig(line)
    fits = [{"cid": cid, "name": c["name"], "form": detect_form(c["name"]), "family": letters(brand_family(c["name"])), "comp": c["composition_text"],
             "how": brand_fits(line, c["name"], brands, out is not None and cid == out["candidate_id"])} for cid, c in cands.items()]
    chosen = {f["family"] for f in fits if out is not None and f["cid"] == out["candidate_id"]}
    if out is not None and out["reason"] == "ambiguous_product" and not any(f["how"] in ("same", "short") for f in fits) and \
            any(f["how"] == "slip" for f in fits):
        return out  # a brand with a slip, and the model asks which product is meant: asking is safe
    fits = [f for f in fits if f["how"] in ("same", "short") or f["how"] == "slip" and f["family"] in chosen]
    every = fits
    if any(f["how"] == "same" for f in fits):
        fits = [f for f in fits if f["how"] == "same"]
    if not fits:
        return make_output("refuse", "no_candidate_match", sig=sig)
    families = {f["family"] for f in fits}
    if len(families) > 1:  # two different brands could be meant: the model's reading chooses between them
        fits = [f for f in fits if f["family"] in chosen]
        if not fits:  # an answer that fits neither brand does not stand
            return out if out is None or out["decision"] != "resolved" else make_output("needs_clarification", "ambiguous_product", sig=sig)
    token = written(line, [f["name"] for f in fits], next((f["name"] for f in fits if out is not None and f["cid"] == out["candidate_id"]), None))
    p, f = _PREFIX.match(token), next(reversed([*_LINE_FORM.finditer(token)]), None)  # "Tab X Dusting Powder" is a powder
    hint = _FORM_OF[f.group(1)[:3].lower()] if f else _PREFIX_FORM[p.group(1).lower()] if p else None
    token = re.split(r"[^\W_a-zA-Z0-9]", token[p.end():] if p else token)[0]  # a dose in an unknown script is not a strength
    listed = set().union(*(name_numbers(f["name"]) for f in fits))
    if not listed or f and re.search(r"\d", token[:max(0, token.lower().rfind(f.group(1).lower()))]):
        token = re.sub(rf"({_LINE_FORM.pattern}\s+)[12]\s*$", r"\1", token, flags=re.I)  # "Toltam Cap 1 OD": one capsule
    volume = lambda n, t: re.search(rf"(?<![\d.]){re.escape(n)}\s*ml\b", t, re.I)
    numbers = {n for n in name_numbers(token) if not volume(n, token) or any(volume(n, x["name"]) for x in fits)}  # "5ml" of a syrup is the dose
    hinted = lambda xs: [x for x in xs if x["form"] in {"powder": {"powder", "injection", "suspension", "syrup"}, **HINT_FORMS}.get(hint, {hint})]
    if f and not hinted(fits) and out is not None and [x["cid"] for x in hinted(every)] == [out["candidate_id"]]:
        fits = hinted(every)  # "DV-Para Oral Drop (Banana)": only the longer name is a drop
    if f and not hinted(fits):  # "Syp X" when only tablets of X are listed
        if out is not None and out["reason"] == "ambiguous_product" and len(fits) > 1:
            return out  # the model asks which of several is meant: asking is safe
        return make_output("refuse", "no_candidate_match", sig=sig)
    left = pin(fits, numbers, hint, name_variants(token)) or \
        pin([f for f in fits if numbers <= name_numbers(f["name"]) | set(re.findall(r"\d+(?:\.\d+)?", f["comp"]))], set(), hint, name_variants(token))
    if not left:  # the named strength is not on the list
        return make_output("refuse", "no_candidate_match", sig=sig)
    if len(left) != 1:
        return make_output("needs_clarification", "ambiguous_product", sig=sig)
    release = detect_release(left[0]["name"])
    return from_candidate(prompt, make_output("resolved", candidate_id=left[0]["cid"], form=left[0]["form"], release=release,
                                              salts=[{"name": "x", "strength": 1, "unit": "mg"}], sig=sig))


_STATED = re.compile(r"^[ \t]*(?:composition|active ingredients?)[ \t]*:[ \t]*\n?[ \t]*([a-z][a-z \-]{3,60}?)[ \t]*(\d+(?:\.\d+)?)[ \t]*(mg|mcg|g)[ \t]*\.?[ \t]*$", re.I | re.M)


def stated(text, names):
    """The answer of a label that prints "Active ingredient: lorazepam 1 mg" and one form, tablet or capsule; None when anything else could be meant."""
    found, forms = list({tuple(x.lower() for x in m) for m in _STATED.findall(fold_digits(text))}), printed_forms(text)
    if len(found) != 1 or len(forms) != 1 or not forms <= {"tablet", "capsule"} or found[0][0] not in names:
        return None
    if len({(canon_number(n), u.lower()) for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*(mg|mcg|g)(?![a-z])", fold_digits(text), re.I)}) != 1:
        return None
    if any(x.strip().lower() in names - {found[0][0]} for x in re.findall(r"^([a-z \-]{4,60}?)[ \t]*\d", text, re.I | re.M)):
        return None  # a second ingredient on a line of its own
    return make_output("resolved", form=forms.pop(), release="plain", salts=[{"name": found[0][0], "strength": canon_number(found[0][1]), "unit": found[0][2]}])


def stated_fully(text, table):
    """The answer of a label whose composition is whole: every part is one listed ingredient and its strength and nothing else. None otherwise."""
    head = re.search(r"c[o0]nta[il1]ns[^:\n]{0,40}:", text, re.I)
    if any(c in text for c in SMUDGE) or not head or not _STOP.search(text, head.end()):  # smudged, or cut off after the composition
        return None
    salts = []
    for c in filter(str.strip, composition(text)[0]):
        name, strength = table.get(looks(re.sub(r"[^A-Za-z\d| -]+", " ", _PRINTED.sub(" ", re.sub(r"w/?[wv]\b", " ", c))).strip())), printed_strength(c)
        if not name or not strength:
            return None
        salts.append({"name": name, "strength": strength[0], "unit": strength[1]})
    if not salts or len({x["name"] for x in salts}) < len(salts) or len(printed_forms(text)) != 1:
        return None
    return make_output("resolved", form=printed_forms(text).pop(), release="plain", salts=salts)


def checked3(prompt, out, names, table, brands=None):
    """`checked` plus the two later checks; see NOTES.md."""
    if task_of(prompt) == "rx":
        read, cands = read_line(prompt, out, brands), parse_candidates(prompt)
        if read["decision"] == "resolved" and sum(letters(c["name"]) == letters(cands[read["candidate_id"]]["name"]) and name_numbers(c["name"]) == name_numbers(
                cands[read["candidate_id"]]["name"]) for c in cands.values()) > 1:
            return make_output("needs_clarification", "ambiguous_product", sig=read["sig"])  # one name listed twice
        return read
    text, rule = strip_text(prompt), rule_predict(prompt)
    amounts = lambda o: {s["name"]: (s["strength"], s["unit"]) for s in o["salts"]}
    two_ways = out and out["decision"] == "resolved" and (
        amounts(out) != amounts(rule) and set(amounts(out)) == set(amounts(rule))  # "2.5% w/w" and "2.5 g in 100 ml"
        or reads_elsewhere(out["salts"], set(amounts(rule)), text))
    if not two_ways and certain(rule, names, text) and printed_names(composition(text)[0], table) <= {s["name"] for s in rule["salts"]}:
        # a clean label: the rules read it, and the model only settles which of several printed forms is meant and the release
        # ("Batch CR-2311" is no release; a release that the product lines print is put back in `repair_label`)
        read = out if out and out["decision"] == "resolved" else rule
        out = {**rule, "release": read["release"], "form": read["form"] if read["form"] in printed_forms(text) else rule["form"]}
    out, plain = repair_label(out, names, table, text), stated(text, names)
    if out and (out["reason"] == "unreadable" or out["salts"] and not any(stands_roughly(s["name"], text) for s in out["salts"])):
        out = repair_label(plain, names, table, text) or make_output("refuse", "unreadable")  # no ingredient of the answer is printed: the model read something else
    if out and out["reason"] in ("unreadable", "composition_incomplete"):
        out = repair_label(stated_fully(fold_digits(text), table), names, table, text) or out
    return out
