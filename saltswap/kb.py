"""Knowledge base: brands, generics and the indexes over them."""
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from .files import read_table
from .matchkey import make_key
from .normalize import (NORMALIZER_VERSION, canon_number, detect_form, detect_per, detect_release,
                        ingredient_chunks, parse_composition, parse_salt_list)

DEFAULT_COLUMNS = Path(__file__).resolve().parents[1] / "configs" / "columns.json"

_FAMILY_WORDS = re.compile(
    r"\b(?:tablets?|capsules?|syrups?|suspensions?|injections?|drops?|creams?|ointments?|gels?|"
    r"lotions?|inhalers?|sr|er|xr|cr|mr|pr|xl|dt|md|duo|forte|plus|oral|dry)\b")
_NUMBERS = re.compile(r"(?<![a-z\d])\d+(?:[./]\d+)*\s*(?:mg|mcg|gm|g|ml|iu|%)?(?![a-z\d])")


def brand_family(name):
    s = _NUMBERS.sub(" ", _FAMILY_WORDS.sub(" ", name.lower()))
    s = re.sub(r"[^\w\s&'.-]|_", " ", s)
    return re.sub(r"\s+", " ", " ".join(w.strip("-.") for w in s.split())).strip()


def units_in_pack(label):
    """Tablets, capsules, doses, grams or millilitres in a pack; None when the label does not say."""
    s = str(label or "").lower().replace("’", "'")
    for rx in (r"\bof\s+(\d+(?:\.\d+)?)", r"(\d+(?:\.\d+)?)\s*'\s*s\b",
               r"(\d+(?:\.\d+)?)\s*(?:ml|gms?|g|tablets?|capsules?|mdi?|doses)\b"):
        m = re.search(rx, s)
        if m and float(m.group(1)) > 0:
            return canon_number(m.group(1))
    return 1 if re.match(r"(?:1 )?(?:vial|pre-?\s*filled syringe)\b", s) else None


# "Eye ointment" and "ointment" of one strength are different products. The brand list does not record
# the route, so only drops (where the words add nothing to the match) may carry one.
_ROUTE = re.compile(r"\b(?:eye|ophthalmic|opthalmic|ear|otic|nasal|vaginal|rectal)\b", re.I)
_SLASH_STRENGTHS = re.compile(r"\d[\d.]*\s*(?:mg|mcg|gm|g|iu)?(?:\s*/\s*\d[\d.]*\s*(?:mg|mcg|gm|g|iu)\b)+", re.I)
_VITAMIN_NUMBER = re.compile(r"\b(?:vitamin )?[bdk]\d+\b|\bq10\b|omega-?3|-5-", re.I)


def composition_problem(text, name, salts, form):
    """Why a product must not enter the match index, else None."""
    if len(ingredient_chunks(text)) != len(salts):
        return "ingredient_without_strength"
    if any(re.search(r"\d", _VITAMIN_NUMBER.sub("", s["name"])) or len(s["name"].split()) > 5 for s in salts):
        return "unclear_name"
    if form != "drops" and _ROUTE.search(name):
        return "route_specific"
    if max((g.count("/") + 1 for g in _SLASH_STRENGTHS.findall(name)), default=0) > len(salts):
        return "name_lists_more_strengths"  # "5mg/500mg/5mg" beside two listed ingredients
    return None


def _price(x):
    try:
        v = float(re.sub(r"[^\d.]", "", str(x or "")))
    except ValueError:
        return None
    return v if v > 0 else None


def _default_per(form):
    return {"syrup": "5 ml", "suspension": "5 ml", "drops": "1 ml"}.get(form)


def load_columns(path=None):
    return json.loads(Path(path or DEFAULT_COLUMNS).read_text(encoding="utf-8"))


def load_brands(path, columns):
    c, out, drops = columns["brands"], [], Counter()
    for row in read_table(path):
        drops["rows"] += 1
        name = (row[c["name"]] or "").strip()
        comps = [t for t in ((row[k] or "").strip() for k in c["compositions"]) if t]
        parsed = [parse_salt_list(t) for t in comps]
        if not comps:
            drops["no_composition"] += 1
            continue
        if not all(parsed):
            drops["unparsed_composition"] += 1
            continue
        pack = (row[c["pack"]] or "").strip()
        mrp, units = _price(row[c["price"]]), units_in_pack(pack)
        if mrp is None or units is None:
            drops["no_unit_price"] += 1
            continue
        text = " + ".join(comps)
        salts = sorted({s["name"]: s for p in reversed(parsed) for s in p}.values(),
                       key=lambda s: s["name"])
        form = detect_form(name)
        if form == "other":
            form = detect_form(pack)
        problem = composition_problem(text, name, salts, form)
        if problem:
            drops[problem] += 1
            continue
        release = detect_release(f"{name} {pack}")  # "strip of 10 capsule sr"
        per = detect_per(text) or _default_per(form)
        out.append({
            "brand_id": str(row[c["id"]]), "name": name, "family": brand_family(name),
            "manufacturer": (row[c["manufacturer"]] or "").strip(), "form": form,
            "release": release, "per": per, "salts": salts, "composition_text": text,
            "pack": pack, "units": units, "mrp": mrp, "mrp_per_unit": round(mrp / units, 4),
            "discontinued": str(row[c["discontinued"]]).strip().lower() in {"true", "1", "yes"},
            "two_listed": len(comps) > 1, "key": make_key(salts, form, release, per)})
        drops["kept"] += 1
    return out, drops


def load_generics(path, columns, overrides=None):
    c, out, drops = columns["generics"], [], Counter()
    for row in read_table(path):
        drops["rows"] += 1
        code, name = str(row[c["code"]]).strip(), (row[c["name"]] or "").strip()
        override = (overrides or {}).get(code)
        text = override or name
        if detect_form(name) == "drops":
            text = _ROUTE.sub(" ", text)
        comp = parse_composition(text)
        if override and comp["form"] == "other":
            comp["form"] = detect_form(name)
        if not comp["salts"]:
            drops["no_salts"] += 1
            continue
        if comp["form"] == "other":
            drops["no_form"] += 1
            continue
        problem = composition_problem(text, name, comp["salts"], comp["form"])
        if problem:
            drops[problem] += 1
            continue
        size = (row[c["unit_size"]] or "").strip()
        mrp, units = _price(row[c["mrp"]]), units_in_pack(size)
        if mrp is None or units is None:
            drops["no_unit_price"] += 1
            continue
        comp["per"] = comp["per"] or _default_per(comp["form"])
        out.append({
            "drug_code": code, "name": name, "group": (row.get(c["group"]) or "").strip(), **comp,
            "unit_size": size, "units": units, "mrp": mrp, "mrp_per_unit": round(mrp / units, 4),
            "key": make_key(comp["salts"], comp["form"], comp["release"], comp["per"])})
        drops["kept"] += 1
    return out, drops


def load_overrides(path):
    return {r["drug_code"].strip(): r["composition"].strip() for r in read_table(path)
            if r.get("composition")}


class KB:
    def __init__(self, brands, generics, meta):
        self.brands, self.generics, self.meta = brands, generics, meta
        self.brand_by_id = {b["brand_id"]: b for b in brands}
        self.brands_by_key = defaultdict(list)
        self.brands_by_family = defaultdict(list)
        self.generics_by_key = defaultdict(list)
        for b in brands:
            self.brands_by_key[b["key"]].append(b)
            self.brands_by_family[b["family"]].append(b)
        for g in generics:
            self.generics_by_key[g["key"]].append(g)

    @classmethod
    def build(cls, brands_csv, generics_csv, columns=None, overrides=None):
        columns = columns or load_columns()
        brands, b_stats = load_brands(brands_csv, columns)
        generics, g_stats = load_generics(generics_csv, columns, overrides)
        return cls(brands, generics, {"built_at": date.today().isoformat(), "normalizer_version": NORMALIZER_VERSION,
                                      "brands": dict(b_stats), "generics": dict(g_stats)})

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"meta": self.meta, "brands": self.brands, "generics": self.generics}, f,
                      ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return cls(d["brands"], d["generics"], d["meta"])

    def coverage(self):
        exact = sum(b["key"] in self.generics_by_key for b in self.brands)
        return {"brands": len(self.brands), "generics": len(self.generics),
                "brand_keys": len(self.brands_by_key), "generic_keys": len(self.generics_by_key),
                "brands_with_exact_generic": exact,
                "share_with_exact_generic": round(exact / max(1, len(self.brands)), 4),
                "two_listed": sum(b["two_listed"] for b in self.brands)}
