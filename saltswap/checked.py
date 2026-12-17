"""Code checks around the model: its own system, always reported beside the model alone.

1. A prescription answer names a candidate, so the composition is read from that candidate's own line.
2. A clean label whose ingredients are all on the public lists is read by the rules, not the model.

Version 2 (`checked2`) adds two:
3. A misread ingredient name ("etizolarn") becomes the one listed name that looks the same to a scanner.
4. The line's brand is looked up among the candidates, and rule R6 of the design decides in code: one product
   left means resolved, several mean ask.
"""
import re

from .baselines import _PREFIX, _PREFIX_FORM, _STOP, _find_freq, isolate_composition, parse_sig, rule_predict
from .kb import brand_family
from .normalize import canon_number, canon_unit, detect_form, detect_per, detect_release, fold_digits, parse_salt_list
from .prompts import parse_candidates, rx_line, strip_text, task_of
from .schema import extract_json, make_output, validate
from .retrieve import letters
from .seeds import _NOT_A_NAME, VARIANTS, is_subsequence, name_numbers, name_variants, pin

LIQUID = {"syrup", "suspension", "drops"}
OPENING = set("""film coated uncoated enteric gastro resistant sustained extended prolonged controlled modified delayed release
dispersible chewable hard soft gelatin tablet capsule vial ampoule sachet ml g of suspension syrup""".split())
_STRENGTH = re.compile(r"\d+(?:[./]\d+)*|(?<![a-z])(?:mg|mcg|gm|g|ml|iu)(?![a-z])|%", re.I)
_FORM_WORDS = re.compile(r"\b(?:tablets?|capsules?|syrups?|suspensions?|injections?|drops?|creams?|ointments?|gels?|lotions?|"
                         r"inhalers?|powders?|oral|dry|dt|md|soft|gelatin|eye|ear)\b", re.I)


def known_names(kb):
    return {s["name"] for group in (kb.brands, kb.generics) for p in group for s in p["salts"] if not _NOT_A_NAME.search(s["name"])}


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


def brand_fits(line, candidate_name):
    """The written brand is this candidate's: the same letters, a shortened form of them, or two neighbours
    swapped. Any other letter points at a different medicine, however close it looks."""
    line = fold_digits(line or "")
    _, dose = _find_freq(line)
    token = line[:dose.start()] if dose and dose.start() > 2 else line
    parts = lambda t: set(re.findall(r"\b(?:eye|ear)\b", t.lower()))
    if not parts(token) <= parts(candidate_name):  # "Trac Eye" is not an injection called Trancodol
        return False
    p, (name, variants) = _PREFIX.match(token), _name_words(candidate_name)
    for text in (token[p.end():], token) if p else (token,):  # "T Rosu" may be a tablet of Rosu or the brand T-Rosu
        word, said = _name_words(text)
        if not name or not said <= variants:
            continue
        forms = {word} | {word[:-len(v)] for v in name_variants(candidate_name) if word.endswith(v)}  # "TricareSR" is Tricare SR
        swapped = {w[:i] + w[i + 1] + w[i] + w[i + 2:] for w in forms for i in range(len(w) - 1)}
        if any(w and w[0] == name[0] and is_subsequence(w, name) for w in forms) or name in swapped:
            return True
    return False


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


def composition(text):
    """The label's composition cut at its commas: (ingredients, preservatives)."""
    text = fold_digits(text or "")
    head = re.search(r"c[o0]nta[il1]ns[^:\n]{0,40}:", text, re.I)
    stop = head and _STOP.search(text, head.end())
    parts = re.split(r"[,;]", text[head.end():stop.start() if stop else None]) if head else []
    kept = [c for c in parts if "(aspr" not in looks(c)]  # "(as preservative)"
    return kept, [c for c in parts if c not in kept]


def printed_names(chunks, table):
    """The listed ingredients that stand in these parts, read as a scanner sees them."""
    seen = [looks(c) for c in chunks]
    hits = {k for k in table if len(k) > 5 and any(k in c for c in seen)}
    return {table[k] for k in hits if not any(k != o and k in o for o in hits)}


def printed_strength(chunk):
    """The one strength printed in this part, or None when there is none or more than one."""
    found = {(m.group(1).translate(_DIGIT_LOOKS), m.group(2).lower().rstrip(".")) for m in _PRINTED.finditer(chunk)}
    if len(found) != 1:
        return None
    value, unit = found.pop()
    unit = "iu" if unit[0] in "il" else _UNIT_LOOKS.get(unit, unit)
    return (canon_number(value), canon_unit(unit)) if re.fullmatch(r"\d+(\.\d+)?", value) else None


def repair_label(out, names, table, text):
    """The model's label answer held against the label's own text: names from the ingredient list, no preservative counted
    in, no printed ingredient left out, and the strength, volume, form and release that the label prints."""
    if out is None or out["decision"] != "resolved":
        return out
    kept, preservatives = composition(text)
    stands = lambda name, chunks: [c for c in chunks if looks(name) in looks(c)]
    salts = [s if s["name"] in names else {**s, "name": table.get(looks(s["name"]), s["name"])} for s in out["salts"]]
    salts = [s for s in salts if stands(s["name"], kept) or not stands(s["name"], preservatives)] or salts
    active = printed_names(kept, table)
    odd, left = [s for s in salts if s["name"] not in active], active - {s["name"] for s in salts}
    if len(odd) == len(left) == 1 and not (next(iter(left)) in odd[0]["name"] and stands(odd[0]["name"], kept)):
        # one name that is not printed, one printed name that is missing
        salts = [{**s, "name": next(iter(left))} if s is odd[0] else s for s in salts]
    for i, s in enumerate(salts):
        printed = printed_strength(at[0]) if len(at := stands(s["name"], kept)) == 1 else None
        if printed:
            salts[i] = {**s, "strength": printed[0]}
    for c in kept:
        if not any(stands(s["name"], [c]) for s in salts) and len(new := printed_names([c], table)) == 1 and printed_strength(c):
            salts = salts + [dict(zip(("name", "strength", "unit"), (new.pop(), *printed_strength(c))))]
    if len({s["name"] for s in salts}) < len(salts):
        return out
    words = re.sub(r"[^\W_]+", lambda m: _LABEL_WORDS.get(looks(m.group()), m.group()), text)
    form, release = detect_form(words), detect_release(words)
    form = out["form"] if form == "other" else form
    opening = re.findall(r"each((?:(?!each)[^:]){0,60}?)c[o0]nta[il1]ns", fold_digits(text), re.I)
    per = out["per"]
    if opening:  # "Each 5 ml contains" has a volume, "Each ampoule contains" has none
        size = re.search(r"(\d+(?:\.\d+)?)?\s*(ml|m1|rnl|g)\b", opening[-1], re.I)
        per = f"{canon_number(size.group(1) or 1)} {'g' if size.group(2) in 'gG' else 'ml'}" if size else None
    return {**out, "salts": sorted(salts, key=lambda s: s["name"]), "form": form, "per": per,
            "release": out["release"] if release == "plain" else release}


def read_line(prompt, out):
    """Rule R6 in code. The brand must fit (`brand_fits`); within the fitting brand `pin` decides."""
    line, cands = fold_digits(rx_line(prompt) or ""), parse_candidates(prompt)
    if out is not None and out["reason"] == "not_a_medicine":
        return out
    if out is not None and not re.search(r"[A-Za-z]{3}", _PREFIX.sub("", line)):  # brand in another script: only the model can read it
        return from_candidate(prompt, out) if out["decision"] == "resolved" else out
    sig = out["sig"] if out is not None else parse_sig(line)
    fits = [{"cid": cid, "name": c["name"], "form": detect_form(c["name"]), "family": letters(brand_family(c["name"]))}
            for cid, c in cands.items() if brand_fits(line, c["name"])]
    if not fits:
        return make_output("refuse", "no_candidate_match", sig=sig)
    families = {f["family"] for f in fits}
    if len(families) > 1:  # two different brands could be meant: the model's reading chooses between them
        fits = [f for f in fits if out is not None and f["family"] in {g["family"] for g in fits if g["cid"] == out["candidate_id"]}]
        if not fits:
            return out
    p = _PREFIX.match(line)
    hint = _PREFIX_FORM[p.group(1).lower()] if p else None
    token = line[p.end():] if p else line
    brand = next((len(f["name"].split()[0]) + 3 for f in fits if " od " in f["name"].lower() and " od " in token.lower()), 0)
    _, m = _find_freq(token[brand:])  # "Sulpidon OD 400mg": that OD is the brand's, not a dose
    token = token[:brand + m.start()] if m else re.split(r"[^\W_a-zA-Z0-9]", token)[0]  # a dose in an unknown script is not a strength
    left = pin(fits, name_numbers(token), hint, name_variants(token))
    if not left:  # the named strength is not on the list
        return make_output("refuse", "no_candidate_match", sig=sig)
    if len(left) != 1:
        return make_output("needs_clarification", "ambiguous_product", sig=sig)
    release = detect_release(left[0]["name"])
    return from_candidate(prompt, make_output("resolved", candidate_id=left[0]["cid"], form=left[0]["form"], release=release,
                                              salts=[{"name": "x", "strength": 1, "unit": "mg"}], sig=sig))


def checked2(prompt, out, names, table):
    """`checked` plus the two later checks. Both versions are reported; see NOTES.md."""
    if task_of(prompt) == "rx":
        return read_line(prompt, out)
    text, rule = strip_text(prompt), rule_predict(prompt)
    if certain(rule, names, text) and printed_names(composition(text)[0], table) <= {s["name"] for s in rule["salts"]}:
        out = rule
    return repair_label(out, names, table, text)
