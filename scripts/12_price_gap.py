"""How much lower is the exact Jan Aushadhi match, over every brand that has one? Reads the KB only."""
import argparse
import json
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.kb import KB  # noqa: E402
from saltswap.ledger import lookup  # noqa: E402
from saltswap.schema import make_output  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kb", default="data/kb/kb.json")
    p.add_argument("--out", default="runs/price_gap.json")
    a = p.parse_args()
    kb = KB.load(a.kb)
    # A brand the list gives two ingredients for may hold a third, so it is left out.
    brands = [b for b in kb.brands if not b["discontinued"] and not b["two_listed"]]
    matched = [b for b in brands if b["key"] in kb.generics_by_key]
    gaps = []
    for b in matched:
        r = lookup(kb, make_output("resolved", **{k: b[k] for k in ("salts", "form", "release", "per")}), brand=b)
        if r["saving_pct"] is not None:
            gaps.append(r["saving_pct"])
    gaps.sort()
    res = {"kb_built_at": kb.meta["built_at"], "single_ingredient_brands_on_sale": len(brands), "with_exact_generic": len(matched),
           "with_comparable_pack": len(gaps), "median_pct_lower": median(gaps),
           "quartiles_pct_lower": [gaps[len(gaps) // 4], gaps[3 * len(gaps) // 4]],
           "share_where_brand_costs_more": round(100 * sum(g > 0 for g in gaps) / len(gaps), 1)}
    Path(a.out).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
