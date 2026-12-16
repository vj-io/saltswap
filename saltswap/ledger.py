"""Deterministic price ledger. The model never states a price, a code or a saving."""
from statistics import median

from .matchkey import names_key, near_miss_reason
from .normalize import strength_in_base
from .schema import output_key

_NEAR = ["release_mismatch", "form_mismatch", "strength_mismatch"]  # nearest first


def _distance(a, b):
    """How far apart the strengths are, so the closest strength is named first."""
    va, vb = ({s["name"]: strength_in_base(s["strength"], s["unit"])[0] for s in x["salts"]} for x in (a, b))
    return sum(abs(va[n] - vb[n]) / max(va[n], vb[n]) for n in va if n in vb)


def _near_miss(kb, output):
    names, best = names_key(output["salts"]), None
    for g in kb.generics:
        if len(g["salts"]) != len(output["salts"]) or names_key(g["salts"]) != names:
            continue
        reason = near_miss_reason(output, g)
        if reason in _NEAR:
            rank = (_NEAR.index(reason), _distance(output, g))
            if best is None or rank < best[0]:
                best = (rank, {"drug_code": g["drug_code"], "name": g["name"], "reason": reason})
    return best and best[1]


def lookup(kb, output, brand=None, include_discontinued=False):
    res = {"key": output_key(output), "ja_match": None, "cheapest_brand": None,
           "reference_mrp_per_unit": None, "saving_pct": None, "near_miss": None, "note": None}
    if res["key"] is None:
        res["note"] = "no_resolved_composition"
        return res
    same = [b for b in kb.brands_by_key.get(res["key"], [])
            if include_discontinued or not b["discontinued"]]
    if same:
        b = min(same, key=lambda b: (b["mrp_per_unit"], b["name"]))
        res["cheapest_brand"] = {k: b[k] for k in ("brand_id", "name", "mrp", "mrp_per_unit")}
        res["reference_mrp_per_unit"] = round(median(b["mrp_per_unit"] for b in same), 4)
    if brand:
        res["reference_mrp_per_unit"] = brand["mrp_per_unit"]
    generics = kb.generics_by_key.get(res["key"], [])
    if not generics:
        res["near_miss"] = _near_miss(kb, output)
        res["note"] = "no_exact_generic"
        return res
    g = min(generics, key=lambda g: (g["mrp_per_unit"], g["drug_code"]))
    res["ja_match"] = {k: g[k] for k in ("drug_code", "name", "unit_size", "mrp", "mrp_per_unit")}
    ref = res["reference_mrp_per_unit"]
    if ref:
        res["saving_pct"] = round(100 * (ref - g["mrp_per_unit"]) / ref, 1)
    if g["release"] == "gastro_resistant" and output["release"] != "gastro_resistant":
        res["note"] = "coating_check"
    return res


def monthly_saving(result, units_per_day, days=30):
    if not result["ja_match"] or result["reference_mrp_per_unit"] is None:
        return None
    gap = result["reference_mrp_per_unit"] - result["ja_match"]["mrp_per_unit"]
    return round(gap * units_per_day * days, 2)
