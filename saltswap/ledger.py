"""Deterministic price ledger. The model never states a price, a code or a saving."""
from statistics import median, mode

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


def _pack_basis(output, items, units):
    """Items whose unit price can be compared. An injection with no stated volume is priced per
    vial: "1 vial" and "5 ml vial" of the same drug are not the same unit."""
    if output["form"] != "injection" or output["per"] is not None:
        return items
    return [x for x in items if x["units"] == units]


def lookup(kb, output, brand=None, include_discontinued=False):
    res = {"key": output_key(output), "ja_match": None, "cheapest_brand": None,
           "reference_mrp_per_unit": None, "saving_pct": None, "near_miss": None, "note": None}
    if res["key"] is None:
        res["note"] = "no_resolved_composition"
        return res
    same = [b for b in kb.brands_by_key.get(res["key"], [])
            if include_discontinued or not b["discontinued"]]
    generics = kb.generics_by_key.get(res["key"], [])
    if brand and brand["two_listed"] and output["candidate_id"]:
        # The composition came from the brand list, which stops at two ingredients: Glycomet Trio has
        # three. Only a composition read from the strip itself may be matched.
        res["note"] = "two_listed"
        return res
    if brand:
        units = brand["units"]
    elif generics:
        units = generics[0]["units"]
    else:
        units = mode(b["units"] for b in same) if same else None
    same = _pack_basis(output, same, units)
    if same:
        b = min(same, key=lambda b: (b["mrp_per_unit"], b["name"]))
        if not b["two_listed"]:  # never name a brand that may hold a third ingredient
            res["cheapest_brand"] = {k: b[k] for k in ("brand_id", "name", "mrp", "mrp_per_unit")}
        res["reference_mrp_per_unit"] = round(median(b["mrp_per_unit"] for b in same), 4)
    if brand:
        res["reference_mrp_per_unit"] = brand["mrp_per_unit"]
    if not generics:
        res["near_miss"] = _near_miss(kb, output)
        res["note"] = "no_exact_generic"
        return res
    comparable = _pack_basis(output, generics, units)
    g = min(comparable or generics, key=lambda g: (g["mrp_per_unit"], g["drug_code"]))
    res["ja_match"] = {k: g[k] for k in ("drug_code", "name", "unit_size", "mrp", "mrp_per_unit")}
    ref = res["reference_mrp_per_unit"]
    if not comparable:
        res["note"] = "pack_sizes_differ"
    elif ref:
        res["saving_pct"] = round(100 * (ref - g["mrp_per_unit"]) / ref, 1)
    if g["release"] == "gastro_resistant" and output["release"] != "gastro_resistant":
        res["note"] = "coating_check"
    return res


def monthly_saving(result, units_per_day, days=30):
    if result["saving_pct"] is None:
        return None
    gap = result["reference_mrp_per_unit"] - result["ja_match"]["mrp_per_unit"]
    return round(gap * units_per_day * days, 2)
