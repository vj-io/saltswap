"""Seed generator: every label comes from the KB and the generator's own choices.

Nothing here re-reads the rendered text to decide a label.
"""
import hashlib
import random
import re
from collections import defaultdict
from difflib import SequenceMatcher

from .normalize import canon_number, detect_form, detect_release
from .prompts import rx_prompt, strip_prompt
from .retrieve import letters
from .schema import dumps, make_output, output_key

GENERATOR_VERSION = "1.5.1"
SPLIT_SALT = "saltswap-v1"
SMUDGE = "#~▒?"

# Canonical salt -> the way labels print it. Every entry must round-trip through canon_salt.
LABEL_FORMS = {
    "pantoprazole": "Pantoprazole Sodium Sesquihydrate", "amlodipine": "Amlodipine Besilate",
    "metformin": "Metformin Hydrochloride", "atorvastatin": "Atorvastatin Calcium",
    "azithromycin": "Azithromycin Dihydrate", "amoxicillin": "Amoxycillin Trihydrate",
    "clavulanic acid": "Potassium Clavulanate", "cetirizine": "Cetirizine Hydrochloride",
    "levocetirizine": "Levocetirizine Dihydrochloride", "montelukast": "Montelukast Sodium",
    "fexofenadine": "Fexofenadine Hydrochloride", "levothyroxine": "Thyroxine Sodium",
    "ranitidine": "Ranitidine Hydrochloride", "diclofenac": "Diclofenac Sodium",
    "losartan": "Losartan Potassium", "rosuvastatin": "Rosuvastatin Calcium",
    "ondansetron": "Ondansetron Hydrochloride", "ciprofloxacin": "Ciprofloxacin Hydrochloride",
}

SEMISOLID = {"cream", "ointment", "gel", "lotion"}
ORAL_LIQUID = {"syrup", "suspension"}
DESCRIPTOR = {"suspension": "Oral Suspension", "syrup": "Syrup", "drops": "Drops",
              "injection": "Injection", "ointment": "Ointment", "cream": "Cream", "gel": "Gel",
              "lotion": "Lotion", "inhaler": "Inhaler", "powder": "Powder", "tablet": "Tablets",
              "capsule": "Capsules"}
HEADS = {
    ("tablet", "plain"): ["Each film coated tablet contains:", "Each uncoated tablet contains:",
                          "Each tablet contains:"],
    ("tablet", "modified"): ["Each sustained release tablet contains:",
                             "Each prolonged-release tablet contains:",
                             "Each extended release film coated tablet contains:"],
    ("tablet", "gastro_resistant"): ["Each enteric coated tablet contains:",
                                     "Each gastro-resistant tablet contains:"],
    ("capsule", "plain"): ["Each hard gelatin capsule contains:", "Each capsule contains:"],
    ("capsule", "modified"): ["Each sustained release capsule contains:",
                              "Each hard gelatin capsule (extended release) contains:"],
    ("capsule", "gastro_resistant"): ["Each gastro-resistant capsule contains:",
                                      "Each enteric coated capsule contains:"],
    ("injection", None): ["Each vial contains:", "Each ampoule contains:"],
    ("powder", None): ["Each sachet contains:"],
    ("inhaler", None): ["Each metered dose contains:"],
}
TAILS_EN = [
    "Excipients q.s.", "Colour: Titanium Dioxide IP", "Colour: Sunset Yellow FCF",
    "Colours: Red Oxide of Iron and Titanium Dioxide IP",
    "Dosage: As directed by the Physician.", "Store in a cool, dry place. Protect from light.",
    "Store below 30°C.", "Keep out of reach of children.",
    "SCHEDULE H PRESCRIPTION DRUG - CAUTION: Not to be sold by retail without the prescription "
    "of a Registered Medical Practitioner.",
]
TAILS_HI = ["खुराक: चिकित्सक के निर्देशानुसार", "बच्चों की पहुँच से दूर रखें", "ठंडी और सूखी जगह पर रखें"]
PRESERVATIVES = {
    "liquid": ["Sodium Benzoate IP 0.1% w/v", "Methylparaben IP 0.18% w/v", "Propylparaben IP 0.02% w/v"],
    "other": ["Methylparaben IP 0.02% w/w", "Benzyl Alcohol IP 1% w/w", "Chlorocresol IP 0.1% w/w"],
}
NOISE_RATE = {"none": 0.0, "light": 0.06, "medium": 0.14}
DIGIT_SWAP = {"0": "O", "1": "l", "5": "S", "8": "B"}
LETTER_SWAP = {"O": "0", "l": "1", "S": "5", "B": "8", "m": "rn", "e": "c", "i": "l"}

VARIANTS = {"sr", "er", "xr", "cr", "mr", "pr", "xl", "dt", "md", "duo", "forte", "plus", "oral", "dry"}
_FORM_WORDS = re.compile(r"\b(?:tablets?|capsules?|syrups?|suspensions?|injections?|drops?|creams?|"
                         r"ointments?|gels?|lotions?|inhalers?)\b", re.I)
_NAME_NUMBER = re.compile(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?")
_STRENGTH_WORD = re.compile(r"\d|(?:mg|mcg|gm|g|ml|iu)(?:/|$)", re.I)  # "200 mg/125 mg" leaves the line whole, not just its 200
PREFIXES = {
    "tablet": ["Tab", "Tab.", "T.", "TAB"], "capsule": ["Cap", "Cap.", "C."],
    "syrup": ["Syp", "Syp.", "Syr"], "suspension": ["Syp", "Susp", "Susp."],
    "injection": ["Inj", "Inj."], "drops": ["Drops"], "cream": ["Cream"],
    "ointment": ["Oint", "Oint."], "gel": ["Gel"],
}
# The forms a prefix points at: "Syp" is written for syrups and suspensions alike.
HINT_FORMS = {"syrup": {"syrup", "suspension"}, "suspension": {"syrup", "suspension"}}

FREQ = {
    "en": {"1-0-0": ["1-0-0", "1 - 0 - 0"], "1-0-1": ["1-0-1", "1 - 0 - 1"], "1-1-1": ["1-1-1"],
           "0-0-1": ["0-0-1"], "OD": ["OD", "od", "once daily", "once a day"],
           "BD": ["BD", "bd", "twice daily", "twice a day"],
           "TDS": ["TDS", "tds", "TID", "three times a day"], "HS": ["HS", "hs", "at bedtime"],
           "SOS": ["SOS", "sos", "if needed"]},
    "hinglish": {"1-0-0": ["subah ek", "sirf subah"], "1-0-1": ["subah shaam", "ek subah ek shaam"],
                 "1-1-1": ["subah dopahar shaam"], "0-0-1": ["raat ko ek", "sirf raat ko"],
                 "OD": ["din me ek baar", "roz ek baar"], "BD": ["din me do baar", "din mein 2 baar"],
                 "TDS": ["din me teen baar", "din mein 3 baar"], "HS": ["sote samay", "sone se pehle"],
                 "SOS": ["zaroorat padne par", "jarurat ho to"]},
    "hi-mixed": {"1-0-0": ["सुबह एक", "सिर्फ़ सुबह"], "1-0-1": ["सुबह-शाम", "एक सुबह एक शाम"],
                 "1-1-1": ["सुबह-दोपहर-शाम"], "0-0-1": ["रात को एक", "सिर्फ़ रात को"],
                 "OD": ["दिन में एक बार"], "BD": ["दिन में दो बार", "दिन में 2 बार"],
                 "TDS": ["दिन में तीन बार", "दिन में 3 बार"], "HS": ["सोते समय", "सोने से पहले"],
                 "SOS": ["ज़रूरत पड़ने पर"]},
}
DAYS = [None, 3, 5, 7, 10, 14, 15, 30]
DUR = {"en": ["x {d}d", "x {d} days", "for {d} days", "{d} days", "x{d}d"],
       "hinglish": ["{d} din", "{d} din tak", "x {d} din"],
       "hi-mixed": ["{d} दिन", "{d} दिन तक"]}
EXTRA = {"en": ["after food", "before food", "p.c."], "hinglish": ["khane ke baad", "khali pet"],
         "hi-mixed": ["खाने के बाद", "खाली पेट"]}


def _hash(text):
    return int(hashlib.md5(text.encode("utf-8")).hexdigest(), 16) / 2 ** 128


def part_of(key, family, split_salt=SPLIT_SALT):
    if _hash(f"{split_salt}|key|{key}") < 0.10:
        return "test", "unseen_composition"
    if _hash(f"{split_salt}|family|{family}") < 0.15:
        return "test", "unseen_brand"
    return "train", "train"


def name_numbers(name):
    return set(_NAME_NUMBER.findall(name))


def name_variants(name):
    return {w for w in re.findall(r"[a-z]+", name.lower()) if w in VARIANTS}


def pin(family_candidates, number_tokens, form_hint=None, variants=frozenset()):
    """Same-brand candidates that still fit the line; exactly one means it is pinned down.

    Numbers first, then the form prefix, then variant words (SR, Plus): a line that says
    "Glycomet 500" means the plain product when both plain and SR are listed. A bare name pins
    the one sibling whose own name has no number.
    """
    pool = [b for b in family_candidates if set(number_tokens) <= name_numbers(b["name"])]
    if form_hint:
        forms = HINT_FORMS.get(form_hint, {form_hint})
        pool = [b for b in pool if b["form"] in forms] or pool
    pool = [b for b in pool if name_variants(b["name"]) == set(variants)] or pool
    if not number_tokens:
        bare = [b for b in pool if not name_numbers(b["name"])]
        pool = bare if len(bare) == 1 else pool
    return pool


def is_subsequence(short, long):
    it = iter(long)
    return all(c in it for c in short)


def similar(a, b):
    return SequenceMatcher(None, a, b).ratio()


_NOT_A_NAME = re.compile(r"\b(?:janaushadhi|combipack|powder|dusting|inhalation|inhaler|nebuliser|alkalyser|mouth|sustained|extended|"
                         r"rela?e?ase|long acting|gastro-resistance|dry|ir|i p|preservative|or|mg|mcg|ml)\b|^hydrochloride$|-$")


def clean_names(p):
    """False when a source list glued a brand, form or unit word to an ingredient ("clonazepam mouth dissolving"):
    the answer key would be wrong, so such a product makes no row."""
    return not any(_NOT_A_NAME.search(s["name"]) for s in p["salts"])


def _usable(b):
    """Products whose printed name states what the label must say."""
    name = b["name"]
    return (not b["discontinued"] and b["form"] != "other" and len(name) <= 45 and clean_names(b)
            and "|" not in name + b["manufacturer"] + b["composition_text"]
            and re.fullmatch(r"[A-Za-z][\w .&'+/-]*", name) is not None
            and detect_form(name) == b["form"] and detect_release(name) == b["release"]
            and len(letters(b["family"])) >= 3 and len(b["family"].split()) <= 3)


class Generator:
    """`spread` is for training rows only: that share of products is drawn evenly over ingredient
    names and over form and release, and that share of candidate lists holds the closest
    look-alikes. `damage` is for training rows only too: most labels are damaged. With both off the
    rows are the ones generator 1.4.1 writes."""

    def __init__(self, kb, seed=7, split_salt=SPLIT_SALT, spread=0.0, damage=False):
        self.kb, self.rng, self.count, self.spread = kb, random.Random(f"saltswap|{seed}"), 0, spread
        self.noise_mix = {"none": 10, "light": 40, "medium": 50} if damage else {"none": 30, "light": 45, "medium": 25}
        self.brands = {"train": [], "test": []}
        self.generics = {"train": [], "test": []}
        self.slice_of = {}
        self.allowed = {"train": [], "test": []}  # what a prompt of this part may show
        for b in kb.brands:
            if not _usable(b):
                continue
            part, sl = part_of(b["key"], b["family"], split_salt)
            self.slice_of[b["brand_id"]] = sl
            self.brands[part].append(b)
            self.allowed["test"].append(b)
            if part == "train":
                self.allowed["train"].append(b)
        for g in filter(clean_names, kb.generics):
            fam = "ja:" + g["drug_code"]
            part, sl = part_of(g["key"], fam, split_salt)
            self.slice_of[fam] = sl
            self.generics[part].append(g)
        self.by_family, self.by_head = {}, {}
        for part, pool in self.allowed.items():
            fams, heads = defaultdict(list), defaultdict(list)
            for b in pool:
                fams[b["family"]].append(b)
                heads[letters(b["family"])[:3]].append(b)
            self.by_family[part], self.by_head[part] = fams, heads
        self.groups = {}
        for part, pool in self.brands.items() if spread else ():
            names, kinds = defaultdict(list), defaultdict(list)
            for b in pool:
                kinds[b["form"], b["release"]].append(b)
                for s in b["salts"]:
                    names[s["name"]].append(b)
            self.groups[part] = [list(names.values()), list(kinds.values())]

    # ---- shared -------------------------------------------------------------------------

    def _pick(self, weighted):
        names = list(weighted)
        return self.rng.choices(names, [weighted[n] for n in names])[0]

    def _row(self, part, task, prompt, output, **meta):
        self.count += 1
        base = {"part": part, "slice": "none", "kind": output["reason"] or "resolved", "noise": "none",
                "lang": "en", "key": None, "n_salts": 0, "brand_id": None, "source": "none"}
        return {"id": f"{part}-{task}-{self.count:06d}", "task": task, "prompt": prompt,
                "completion": dumps(output), "meta": {**base, **meta}}

    # ---- strip --------------------------------------------------------------------------

    def _brand(self, pool):
        rng = self.rng
        if self.spread and rng.random() < self.spread:
            names, kinds = self.groups[pool]
            return rng.choice(rng.choice(names if rng.random() < 0.7 else kinds))
        return rng.choice(self.brands[pool])

    def _product(self, pool):
        rng = self.rng
        if self.generics[pool] and (rng.random() < 0.25 or not self.brands[pool]):
            g = rng.choice(self.generics[pool])
            ref = "ja:" + g["drug_code"]
            return {**g, "title": "", "manufacturer": "", "ref": ref, "source": "ja"}
        b = self._brand(pool)
        return {**b, "title": b["name"], "ref": b["brand_id"], "source": "brand"}

    def _strength(self, value, unit, form):
        """(printed text, value, unit): the completion carries the unit as printed."""
        rng, v = self.rng, canon_number(value)
        if unit == "mg" and v >= 500 and v % 250 == 0 and rng.random() < 0.08:
            v, unit = canon_number(v / 1000), "g"
        elif unit == "mcg" and v >= 1 and rng.random() < 0.05:
            v, unit = canon_number(v / 1000), "mg"
        faces = {"mg": ["{} mg", "{}mg", "{} MG", "{} mg"], "g": ["{} g", "{} gm", "{}g"],
                 "mcg": ["{} mcg", "{}mcg", "{} µg", "{} microgram"], "iu": ["{} IU", "{}IU", "{} I.U."],
                 "%": ["{}% w/w"] if form in SEMISOLID else ["{}% w/v"] if form != "powder" else ["{}%"]}
        return rng.choice(faces[unit]).format(v), v, unit

    def _ingredients(self, p):
        rng, out = self.rng, []
        for s in rng.sample(p["salts"], len(p["salts"])):
            text, v, unit = self._strength(s["strength"], s["unit"], p["form"])
            name, tag = s["name"].title(), rng.choice(["IP", "IP", "BP", "USP"])
            if s["name"] in LABEL_FORMS and rng.random() < 0.7:
                eq = rng.choice(["eq. to", "eq. to", "equivalent to", "Eq. to"])
                name = f"{LABEL_FORMS[s['name']]} {tag} {eq} {name}"
            else:
                name = f"{name} {tag}"
            out.append((name, text, {"name": s["name"], "strength": v, "unit": unit}))
        return out

    def _head(self, p):
        form, per = p["form"], p["per"]
        if form in ("tablet", "capsule"):
            return self.rng.choice(HEADS[form, p["release"]])
        if per:
            return f"Each {per[2:] if per.startswith('1 ') else per} contains:"
        return self.rng.choice(HEADS.get((form, None), [f"{DESCRIPTOR[form]} contains:"]))

    def _tails(self, p):
        rng = self.rng
        tails = rng.sample(TAILS_EN, rng.randint(1, 3)) + rng.sample(TAILS_HI, rng.choice([0, 0, 1]))
        batch = "".join(rng.choices("ACDEFGHJKLMNPQRTUVWXYZ", k=2)) + str(rng.randint(1000, 99999))
        month, year = rng.randint(1, 12), rng.randint(2024, 2026)
        lines = [f"B.No. {batch}  Mfg. {month:02d}/{year}  Exp. {month:02d}/{year + 2}",
                 f"M.R.P. Rs. {p['mrp']:.2f} incl. of all taxes"]
        if p["manufacturer"]:
            lines.append(f"{rng.choice(['Mfd. by:', 'Manufactured by:', 'Marketed by:'])} {p['manufacturer']}")
        return tails + lines

    def _compose(self, p, ingredients):
        """(title lines, composition head, ingredient text). Ingredients are (name, strength)."""
        rng = self.rng
        head = self._head(p)
        joined = rng.choice([", ", "; ", "\n"]).join(f"{n} {s}".strip() for n, s in ingredients)
        liquid = p["form"] in ORAL_LIQUID | {"drops"}
        if rng.random() < (0.5 if liquid else 0.08):
            actives = {s["name"] for s in p["salts"]}
            clause = rng.choice(PRESERVATIVES["liquid" if liquid else "other"])
            if not any(a in clause.lower() for a in actives):
                joined += f", {clause} (as preservative)"
        if p["form"] in ORAL_LIQUID and rng.random() < 0.4:
            joined += rng.choice([". ", "\n"]) + "In a flavoured syrupy base q.s."
        title = [p["title"].upper() if rng.random() < 0.5 else p["title"]] if p["title"] else []
        if detect_form("\n".join(title + [head])) != p["form"]:
            title.append(DESCRIPTOR[p["form"]])
        return title, head, joined

    def _layout(self, title, composition, tails):
        body = [composition] + tails
        if self.rng.random() < 0.3:
            self.rng.shuffle(body)
        return "\n".join(title + body)

    def _noise(self, text, level):
        rate, rng = NOISE_RATE[level], self.rng
        if not rate:
            return text
        text = re.sub(r"(?<=\d) (?=(?:mg|mcg|g|gm|IU|MG)\b)",
                      lambda m: "" if rng.random() < 0.3 else " ", text)
        tokens = re.split(r"(\s+)", text)
        for i, tok in enumerate(tokens):
            if tok.strip() and rng.random() < rate:
                tokens[i] = self._swap(tok)
        if rng.random() < 0.4:
            spaces = [i for i, t in enumerate(tokens) if t == " "]
            for i in rng.sample(spaces, min(len(spaces), rng.randint(1, 2))):
                tokens[i] = "\n"
        return "".join(tokens)

    def _swap(self, tok):
        """Swap one confusable character; never delete a digit or destroy a whole number."""
        digits = sum(c.isdigit() for c in tok)
        spots = []
        for i, c in enumerate(tok):
            if c in DIGIT_SWAP and digits >= 2:
                spots.append((i, DIGIT_SWAP[c]))
            elif c in LETTER_SWAP and (not digits or not LETTER_SWAP[c].isdigit()):
                spots.append((i, LETTER_SWAP[c]))
        if not spots:
            return tok
        i, new = self.rng.choice(spots)
        return tok[:i] + new + tok[i + 1:]

    def _smudge(self, text, only_digits=False):
        rng = self.rng
        return "".join(rng.choice(SMUDGE) if (c.isdigit() if only_digits else
                                              c.isalnum() and rng.random() < 0.25) else c for c in text)

    def strip_row(self, part):
        pool, rng = ("train" if part == "train" else "test"), self.rng
        kind = self._pick({"resolved": 78, "composition_incomplete": 7, "unreadable": 8, "not_a_medicine": 7})
        if kind == "not_a_medicine":
            text = self._household()
            return self._row(part, "strip", strip_prompt(text), make_output("refuse", kind), lang=_lang(text))
        while True:
            p = self._product(pool)
            ingr = self._ingredients(p)
            printed = [(n, s) for n, s, _ in ingr]
            if kind == "composition_incomplete":
                i = rng.randrange(len(printed))
                printed[i] = (printed[i][0], "")
            title, head, joined = self._compose(p, printed)
            tails = self._tails(p)
            clean = "\n".join(title + [head, joined] + tails)
            # The clean label must state the form and release the answer gives.
            if detect_form(clean) == p["form"] and detect_release(clean) == p["release"]:
                break
        noise = "none"
        if kind == "unreadable":
            joined = self._smudge(joined, only_digits=True)
        text = self._layout(title, head + rng.choice([" ", "\n"]) + joined, tails)
        if kind == "unreadable":
            text, noise = self._smudge(text), "smudged"
        if kind == "resolved":
            noise = self._pick(self.noise_mix)
            text = self._noise(text, noise)
            out = make_output("resolved", salts=[s for _, _, s in ingr], form=p["form"],
                              release=p["release"], per=p["per"])
            assert output_key(out) == p["key"], (p["key"], output_key(out))
        else:
            out = make_output("refuse", kind)
        return self._row(part, "strip", strip_prompt(text), out, slice=self.slice_of[p["ref"]],
                         noise=noise, lang=_lang(text), key=p["key"], n_salts=len(p["salts"]),
                         brand_id=p["ref"], source=p["source"])

    def _household(self):
        rng = self.rng
        kind = rng.choice(["food", "cosmetic", "household"])
        brand = rng.choice(["Shakti", "Anand", "Nandini's", "Royal", "Swad", "Gopal", "Himgiri", "Sunehra",
                            "Daily", "Kaveri", "Aroma", "Green Leaf", "Utsav", "Pahadi", "Chandan"])
        net = rng.choice([50, 75, 100, 150, 200, 250, 400, 500, 750, 900])
        if kind == "food":
            product = rng.choice(["Masala Oats", "Glucose Biscuits", "Mango Pickle", "Turmeric Powder",
                                  "Instant Noodles", "Roasted Chana", "Tomato Ketchup", "Besan",
                                  "Multigrain Atta", "Filter Coffee", "Poha Chivda", "Honey"])
            parts = ["Wheat Flour (62%)", "Sugar", "Edible Vegetable Oil", "Iodised Salt", "Spices (3%)",
                     "Milk Solids 2%", "Rice Flour", "Acidity Regulator (INS 330)", "Dried Mango",
                     "Raising Agent (INS 500)", "Jaggery", "Garlic Powder"]
            extra = [f"Energy {rng.randint(90, 560)} kcal per 100 g, Protein {rng.randint(1, 24)} g",
                     f"FSSAI Lic. No. {rng.randint(10**13, 10**14 - 1)}"]
            unit = "g"
        elif kind == "cosmetic":
            product = rng.choice(["Herbal Shampoo", "Aloe Face Wash", "Sandal Soap", "Talc", "Hair Oil",
                                  "Rose Water", "Lip Balm", "Sunscreen SPF 30", "Hand Wash"])
            parts = ["Aqua", "Glycerin", "Sodium Laureth Sulfate", "Fragrance", "Cocamidopropyl Betaine",
                     "Aloe Vera Extract 1%", "Coconut Oil", "Citric Acid", "CI 19140", "Phenoxyethanol"]
            extra = ["For external use only.", f"Cosmetic Lic. No. C/{rng.randint(100, 9999)}"]
            unit = rng.choice(["ml", "g"])
        else:
            product = rng.choice(["Dishwash Bar", "Floor Cleaner", "Detergent Powder", "Agarbatti",
                                  "Mosquito Coil", "Glass Cleaner", "Toilet Cleaner", "Camphor"])
            parts = ["Surfactants 12%", "Soda Ash", "Perfume", "Colour", "Fillers", "Pine Oil 2%",
                     "Transfluthrin 0.88% w/w", "Hydrochloric Acid 10.5% w/w", "Water"]
            extra = ["Keep away from food and children.", f"Customer care: 1800-{rng.randint(100, 999)}-{rng.randint(1000, 9999)}"]
            unit = rng.choice(["ml", "g"])
        lines = [f"Ingredients: {', '.join(rng.sample(parts, rng.randint(3, 6)))}",
                 f"Net {'Wt.' if unit == 'g' else 'Vol.'} {net} {unit}",
                 f"M.R.P. Rs. {rng.randint(10, 480)}.00 incl. of all taxes",
                 f"Best before {rng.choice([3, 6, 9, 12, 18, 24])} months from packaging. "
                 f"Pkd. {rng.randint(1, 12):02d}/{rng.randint(2024, 2026)}"] + extra
        if rng.random() < 0.3:
            lines.append("ठंडी और सूखी जगह पर रखें")
        rng.shuffle(lines)
        title = f"{brand} {product}"
        return "\n".join([title.upper() if rng.random() < 0.5 else title] + lines)

    # ---- rx -----------------------------------------------------------------------------

    def _distractors(self, pool, target, n, blocked):
        """n products from other families: look-alikes first, then random."""
        rng, out, names = self.rng, [], set()
        head = list(self.by_head[pool].get(letters(target["family"])[:3], [])) if target else []
        rng.shuffle(head)
        if self.spread and target and rng.random() < self.spread:
            fam = letters(target["family"])
            head = sorted(head[:300], key=lambda b: -similar(letters(b["family"]), fam))
        want_alike = rng.randint(1, n) if n else 0
        for b in head[:50]:
            if len(out) >= want_alike:
                break
            if b["name"] not in names and not blocked(b):
                out.append(b)
                names.add(b["name"])
        for _ in range(500):
            if len(out) >= n:
                break
            b = rng.choice(self.allowed[pool])
            if b["name"] not in names and not blocked(b):
                out.append(b)
                names.add(b["name"])
        return out

    def _brand_token(self, target, others):
        """How the prescriber wrote the brand; only spellings that still point at one family."""
        rng, fam = self.rng, letters(target["family"])
        words = [w for w in _FORM_WORDS.sub(" ", target["name"]).split() if w.strip("-.")]
        keep_number = bool(name_numbers(target["name"])) and rng.random() < 0.65
        if not keep_number:
            words = [w for w in words if not _STRENGTH_WORD.match(w)] or words
            keep_number = any(_NAME_NUMBER.match(w) for w in words)
        token = " ".join(words)
        if "-" in token:
            token = rng.choice([token, token.replace("-", " "), token.replace("-", "")])
        first = re.match(r"[A-Za-z]+", token)
        short = None
        if first and first.group(0).lower() == fam and len(fam) >= 6 and rng.random() < 0.25:
            word = first.group(0)
            short = (word[0] + re.sub("[aeiouAEIOU]", "", word[1:]) if rng.random() < 0.5
                     else word[:rng.randint(4, 5)] + ".")
            s = letters(short)
            if len(s) < 4 or s == fam or any(is_subsequence(s, o) for o in others):
                short = None
            else:
                token = short + token[len(word):]
        if not short and first and len(first.group(0)) >= 5 and rng.random() < 0.15:
            word = first.group(0)
            i = rng.randrange(1, len(word) - 1)
            typo = word[:i] + word[i + 1:] if rng.random() < 0.5 else word[:i] + word[i + 1] + word[i] + word[i + 2:]
            t = letters(typo)
            rest = fam[len(word):] if fam.startswith(word.lower()) else ""
            if typo != word and all(similar(t + rest, o) + 0.05 < similar(t + rest, fam) for o in others):
                token = typo + token[len(word):]
        token = rng.choice([token, token, token.upper(), token.lower()])
        return token, (name_numbers(target["name"]) if keep_number else set())

    def _dose(self):
        """(text, sig, language)."""
        rng = self.rng
        lang = self._pick({"en": 0.5, "hinglish": 0.3, "hi-mixed": 0.2})
        freq, days = rng.choice(list(FREQ["en"])), rng.choice(DAYS)
        parts = [rng.choice(FREQ[lang][freq])]
        if lang != "en" and days and re.fullmatch(r"\d-\d-\d", freq) and rng.random() < 0.4:
            parts = [freq]
        if days:
            parts.append(rng.choice(DUR[lang]).format(d=days))
        if rng.random() < 0.25:
            parts.append(rng.choice(EXTRA[lang]))
        return " ".join(parts), {"freq": freq, "days": days}, lang

    def rx_row(self, part):
        pool, rng = ("train" if part == "train" else "test"), self.rng
        kind = self._pick({"not_a_medicine": 6, "no_candidate_match": 14, "in": 80})
        total = rng.randint(3, 6)
        if kind == "not_a_medicine":
            line, lang = self._advice()
            block = self._distractors(pool, None, total, lambda b: False)
            return self._row(part, "rx", rx_prompt(line, _ids(block)), make_output("refuse", kind), lang=lang)
        target = self._brand(pool)
        fam = letters(target["family"])
        if kind == "no_candidate_match":
            def blocked(b):  # nothing a reader could take for the named brand
                o = letters(b["family"])
                return (b["family"] == target["family"] or o == fam or similar(o, fam) >= 0.9
                        or (o[0] == fam[0] and is_subsequence(fam, o)))
            siblings, shown = [], []
        else:
            def blocked(b):
                return b["family"] == target["family"] or letters(b["family"]) == fam
            siblings = [b for b in self.by_family[pool][target["family"]] if b["name"] != target["name"]]
            siblings = list({b["name"]: b for b in siblings}.values())
            siblings = rng.sample(siblings, min(len(siblings), rng.randint(0, 2)))
            shown = [target] + siblings
        block = shown + self._distractors(pool, target, total - len(shown), blocked)
        rng.shuffle(block)
        others = {letters(b["family"]) for b in block if b["family"] != target["family"]}
        token, numbers = self._brand_token(target, others)
        prefix = rng.choice(PREFIXES[target["form"]]) if target["form"] in PREFIXES and rng.random() < 0.6 else ""
        dose, sig, lang = self._dose()
        line = " ".join(x for x in (prefix, token, dose) if x)
        cands = _ids(block)
        if kind == "no_candidate_match":
            out = make_output("refuse", kind, sig=sig)
        else:
            left = pin(shown, numbers, target["form"] if prefix else None, name_variants(target["name"]))
            if len(left) == 1:
                b = left[0]
                if pool == "test" and self.slice_of[b["brand_id"]] == "train":
                    return self.rx_row(part)  # the answer must be a product training never saw
                cid = next(c for c, x in cands if x is b)
                out = make_output("resolved", candidate_id=cid, salts=b["salts"], form=b["form"],
                                  release=b["release"], per=b["per"], sig=sig)
                target = b
            else:
                out = make_output("needs_clarification", "ambiguous_product", sig=sig)
        return self._row(part, "rx", rx_prompt(line, cands), out, slice=self.slice_of[target["brand_id"]],
                         lang=lang, key=target["key"], n_salts=len(target["salts"]),
                         brand_id=target["brand_id"], source="brand")

    def _advice(self):
        rng, d = self.rng, self.rng.choice([2, 3, 5, 7, 10, 14, 15, 21, 30])
        lang = self._pick({"en": 0.5, "hinglish": 0.3, "hi-mixed": 0.2})
        tests = ["CBC", "LFT", "KFT", "HbA1c", "TSH", "Lipid profile", "Urine R/M", "FBS / PPBS", "ECG",
                 "X-ray chest PA view", "USG abdomen", "Serum creatinine", "Vitamin B12 level", "ESR"]
        t = ", ".join(rng.sample(tests, rng.randint(1, 3)))
        lines = {
            "en": [f"Adv: {t}", f"{t} - repeat after {d} days", f"Review after {d} days", "Plenty of oral fluids",
                   f"Low salt diet, walk {d * 2} min daily", "Avoid oily and spicy food", f"Bed rest {d} days",
                   f"Follow up in OPD after {d} days with {t}", "Steam inhalation twice daily",
                   f"Check BP daily for {d} days", "Warm saline gargles 3 times a day"],
            "hinglish": [f"{t} karwa ke laayein", f"{d} din baad dikhayein", "namak kam khayein, paani zyada piyein",
                         f"roz {d * 2} minute tehlein", "tala hua khana band", f"{d} din aaram karein",
                         f"{t} report ke saath {d} din baad aayein", "garam paani se gargle din me 3 baar"],
            "hi-mixed": [f"{t} की जाँच करवाएं", f"{d} दिन बाद दिखाएं", "नमक कम लें, पानी ज़्यादा पिएं",
                         f"रोज़ {d * 2} मिनट टहलें", "तला हुआ खाना बंद", f"{d} दिन आराम करें",
                         f"{t} रिपोर्ट के साथ {d} दिन बाद आएं", "भाप लें, दिन में 2 बार"],
        }
        return rng.choice(lines[lang]), lang

    # ---- all ----------------------------------------------------------------------------

    def generate(self, n, part="train", strip_share=0.45, exclude=()):
        """n rows with distinct prompts, none of them in `exclude`."""
        seen, rows, tries = set(exclude), [], 0
        while len(rows) < n:
            tries += 1
            if tries > 50 * n + 1000:
                raise RuntimeError(f"only {len(rows)} distinct rows for part={part}; the pool is too small")
            row = self.strip_row(part) if self.rng.random() < strip_share else self.rx_row(part)
            if row["prompt"] not in seen:
                seen.add(row["prompt"])
                rows.append(row)
        return rows


def _ids(block):
    return [(f"C{i}", b) for i, b in enumerate(block, 1)]


def _lang(text):
    return "hi-mixed" if re.search("[ऀ-ॿ]", text) else "en"
