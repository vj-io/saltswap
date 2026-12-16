"""Salt names, units, forms and release wording -> canonical values.

Deliberately not robust to OCR damage: that gap is the model's job.
"""
import re
import unicodedata

NORMALIZER_VERSION = "1.1.0"

_DIGITS = {ord(c): str(i) for zero in ("०", "০", "௦")
           for i, c in enumerate(chr(ord(zero) + k) for k in range(10))}

_UNITS = {
    "mcg": "mcg", "µg": "mcg", "μg": "mcg", "ug": "mcg", "microgram": "mcg", "micrograms": "mcg",
    "mg": "mg", "milligram": "mg", "milligrams": "mg",
    "g": "g", "gm": "g", "gms": "g", "gram": "g", "grams": "g",
    "iu": "iu", "i.u.": "iu", "i.u": "iu", "unit": "iu", "units": "iu",
    "ml": "ml",
    "%": "%", "%w/w": "%", "%w/v": "%", "%v/v": "%",
}

SALT_FORMS = set("""sodium potassium calcium magnesium hydrochloride hcl dihydrochloride
hydrobromide maleate besylate besilate succinate tartrate fumarate mesylate mesilate citrate
acetate phosphate sulphate sulfate nitrate bromide trihydrate sesquihydrate dihydrate
monohydrate hemihydrate anhydrous propionate furoate valerate dipropionate""".split())

INORGANIC_HEADS = set("""sodium potassium calcium magnesium zinc ferrous ferric aluminium iron
lithium""".split())

KEEP_WHOLE = {"clavulanic acid", "folic acid", "ascorbic acid", "mefenamic acid",
              "tranexamic acid", "ursodeoxycholic acid", "salicylic acid"}

SYNONYMS = {
    "acetaminophen": "paracetamol",
    "amoxycillin": "amoxicillin",
    "clavulanate": "clavulanic acid",
    "clavulanate potassium": "clavulanic acid",
    "potassium clavulanate": "clavulanic acid",
    "acetylsalicylic acid": "aspirin",
    "thyroxine": "levothyroxine",
    "l-thyroxine": "levothyroxine",
    "frusemide": "furosemide",
    "albuterol": "salbutamol",
    "vitamin d3": "cholecalciferol",
    "vit d3": "cholecalciferol",
    "vitamin c": "ascorbic acid",
    "cetrizine": "cetirizine",
    "levocetrizine": "levocetirizine",
    "glyburide": "glibenclamide",
    "adrenaline": "epinephrine",
    "lignocaine": "lidocaine",
    # v1.1.0: spellings and ester names seen when the two source lists were compared.
    "aciclovir": "acyclovir",
    "alpha lipolic acid": "alpha lipoic acid",
    "acetylsalicylic acid aspirin": "aspirin",
    "beclomethasone": "beclometasone",
    "benedipine": "benidipine",
    "carboxymethlycellulose": "carboxymethylcellulose",
    "cefpodoxime proxetil": "cefpodoxime",
    "cefuroxime axetil": "cefuroxime",
    "cephalexin": "cefalexin",
    "chlorthalidon": "chlorthalidone",
    "cholecalciferol vitamin d3": "cholecalciferol",
    "vitamin d-3": "cholecalciferol",
    "cyanocobalamine": "cyanocobalamin",
    "cyclosporin": "ciclosporin",
    "cyclosporine": "ciclosporin",
    "di-cloxacillin": "dicloxacillin",
    "duloxetin": "duloxetine",
    "escitalopram oxalate": "escitalopram",
    "escitalopram oxelate": "escitalopram",
    "etamsylate": "ethamsylate",
    "ethinylestradiol": "ethinyl estradiol",
    "etophyllin": "etofylline",
    "etophylline": "etofylline",
    "flupentixol": "flupenthixol",
    "flupentixole": "flupenthixol",
    "fluromethalone": "fluorometholone",
    "glimipride": "glimepiride",
    "guaiphenesin": "guaifenesin",
    "isosorbidemononitrate": "isosorbide mononitrate",
    "ketorolac tromethamine": "ketorolac",
    "levo-thyroxine": "levothyroxine",
    "lignocaine lidocaine": "lidocaine",
    "mecobalamin": "methylcobalamin",
    "mecobalamin vitamin b12": "methylcobalamin",
    "megaldrate": "magaldrate",
    "mesalamine": "mesalazine",
    "metformin hydrchloride": "metformin",
    "methyl ergometrine": "methylergometrine",
    "methylsalicylate": "methyl salicylate",
    "nicoumalone acenocoumarol": "acenocoumarol",
    "nimesulid": "nimesulide",
    "nortryptyline": "nortriptyline",
    "ofloxaxin": "ofloxacin",
    "olmesartan medoxomil": "olmesartan",
    "paroxetin": "paroxetine",
    "povidone-iodine": "povidone iodine",
    "s amlodipine": "s-amlodipine",
    "s- amlodipine": "s-amlodipine",
    "silver sulphadiazine": "silver sulfadiazine",
    "sodium picosulphate": "sodium picosulfate",
    "tazobactum": "tazobactam",
    "thiocholchicoside": "thiocolchicoside",
    "torsemide": "torasemide",
    "trihexiphenidyl": "trihexyphenidyl",
    "vildaglipitin": "vildagliptin",
    "vitamin b6 pyridoxine": "pyridoxine",
    "vitamin-c": "ascorbic acid",
    "zinc sulphate": "zinc sulfate",
}

FILLER = set("""each film coated uncoated hard soft gelatin contains tablet tablets capsule
capsules as and with of the in ip bp usp equivalent eq to sustained extended prolonged
controlled modified delayed release gastro resistant enteric dispersible chewable pellets form
oral paediatric pediatric suspension syrup injection drop drops cream ointment gel lotion
composition sr er xr cr mr pr ec dr orally disintegrating effervescent softgel injections""".split())

# The strength unit pattern must not include ml: "125 mg/5 ml" has strength 125 mg.
NUM_UNIT = re.compile(
    r"(\d+(?:\.\d+)?)\s*(micrograms?|mcg|[µμu]g|milligrams?|mg|grams?|gms?|g|i\.\s?u\.?|iu|units?"
    r"|%\s*(?:w/w|w/v|v/v)?)(?![a-z])", re.I)

_FORMS = [
    ("suspension", r"suspensions?|dry syrup"), ("syrup", r"syrups?"), ("drops", r"drops?"),
    ("injection", r"injections?"), ("ointment", r"ointments?"), ("cream", r"creams?"),
    ("gel", r"gels?"), ("lotion", r"lotions?"), ("inhaler", r"inhalers?"),
    ("powder", r"powders?"), ("capsule", r"capsules?"), ("tablet", r"tablets?"),
]
FORMS = [f for f, _ in _FORMS] + ["other"]
_FORMS = [(f, re.compile(rf"\b(?:{p})\b", re.I)) for f, p in _FORMS]

_MODIFIED = re.compile(
    r"\b(?:SR|ER|XR|CR|MR|PR|XL|LA)\b"
    r"|\b(?:sustained|extended|prolonged|controlled|modified)[\s-]*release\b", re.I)
# "Dr Reddy's" is a manufacturer, not delayed release.
_GASTRO = re.compile(
    r"\b(?:EC|GR)\b|\bDR\b(?!\.?\s*reddy)|\benteric[\s-]*coated\b|\bgastro[\s-]*resistant\b"
    r"|\bdelayed[\s-]*release\b", re.I)

_PER = re.compile(r"(?:\bper|/|\beach)\s*(\d+(?:\.\d+)?)?\s*(ml|gm|g)\b", re.I)


def fold_digits(text):
    return text.translate(_DIGITS)


def canon_unit(unit):
    u = re.sub(r"\s+", "", str(unit)).lower()
    if u not in _UNITS:
        raise ValueError(f"unknown unit: {unit!r}")
    return _UNITS[u]


def canon_number(x):
    x = round(float(x), 4)
    return int(x) if x == int(x) else x


def strength_in_base(value, unit):
    factor = {"mcg": 0.001, "mg": 1, "g": 1000}.get(unit)
    if factor is None:
        return value, unit
    return round(value * factor, 6), "mg"


def canon_salt(name):
    s = unicodedata.normalize("NFKC", str(name)).lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"\bph\.?\s*eur\b\.?", " ", s)
    s = re.sub(r"[^\w\s-]|_", " ", s)
    words = [w for w in s.split()
             if w not in {"ip", "bp", "usp", "nf", "jp"} and re.search(r"\w", w)]
    s = " ".join(words)
    if s in SYNONYMS:
        return SYNONYMS[s]
    if s in KEEP_WHOLE:
        return s
    if words and words[0] not in INORGANIC_HEADS:
        while len(words) > 1 and words[-1] in SALT_FORMS:
            words.pop()
    s = " ".join(words)
    return SYNONYMS.get(s, s)


def detect_form(text):
    for form, rx in _FORMS:
        if rx.search(text):
            return form
    return "other"


def detect_release(text):
    if _MODIFIED.search(text):
        return "modified"
    if _GASTRO.search(text):
        return "gastro_resistant"
    return "plain"


def detect_per(text):
    m = _PER.search(fold_digits(text))
    if not m:
        return None
    return f"{canon_number(m.group(1) or 1)} {'ml' if m.group(2).lower() == 'ml' else 'g'}"


# "Olmesartan + Amlodipine + Chlorthalidone Tablet (40/5/12.5 Mg)": one strength per name, in order.
_SLASHED = re.compile(r"\(\s*(\d[\d.]*(?:\s*[a-z%]+)?(?:\s*/\s*\d[\d.]*(?:\s*[a-z%]+)?)+)\s*\)", re.I)


def spread_slashed(text):
    """Attach slash-separated strengths to the ingredients they belong to, when the counts agree."""
    m = _SLASHED.search(text)
    if not m or NUM_UNIT.search(text[:m.start()]):
        return text
    strengths = [re.fullmatch(r"([\d.]+)\s*(\S*)", p.strip()).groups() for p in m.group(1).split("/")]
    names = [n.strip() for n in re.split(r"\+|,|&|\band\b", text[:m.start()], flags=re.I)]
    unit = strengths[-1][1]
    if len(names) != len(strengths) or not unit or not all(names):
        return text
    return " + ".join(f"{n} {v} {u or unit}" for n, (v, u) in zip(names, strengths)) + text[m.end():]


def split_chunks(text):
    """Ingredient chunks of a composition string."""
    text = spread_slashed(unicodedata.normalize("NFKC", fold_digits(text)))
    text = re.sub(r"[()\[\]]", " ", text)
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)  # 60,000 IU
    return [c for c in re.split(r"[+,;&]|\band\b|\bwith\b", text, flags=re.I) if c.strip()]


def strip_filler(text):
    out = []
    for w in text.split():
        bare = w.strip(".:-/").lower()
        if not bare or all(p in FILLER for p in bare.split("-")):
            continue
        if re.fullmatch(r"[\d./-]+", bare):
            continue
        out.append(w)
    return " ".join(out)


def ingredient_chunks(text):
    """Chunks that name something, with or without a strength. More chunks than parsed salts means
    an ingredient was lost, and a composition with a lost ingredient must never be matched."""
    return [c for c in split_chunks(text) if len(re.sub(r"[^a-z]", "", strip_filler(c).lower())) >= 3]


def parse_salt_list(text):
    found = {}
    for chunk in split_chunks(text):
        matches = list(NUM_UNIT.finditer(chunk))
        if not matches:
            continue
        m = matches[-1]
        name = chunk[:m.start()]
        name = re.split(r"\beq\.?\s*to\b|\bequivalent\s+to\b", name, flags=re.I)[-1]
        name = re.split(r"contains\s*:", name, flags=re.I)[-1]
        name = canon_salt(strip_filler(name))
        if len(name) < 3:
            continue
        found.setdefault(name, {"name": name, "strength": canon_number(m.group(1)),
                                "unit": canon_unit(m.group(2))})
    return [found[k] for k in sorted(found)]


def parse_composition(text):
    return {"salts": parse_salt_list(text), "form": detect_form(text),
            "release": detect_release(text), "per": detect_per(text)}
