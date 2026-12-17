"""Apply the code checks to a prediction file. The result is a separate system and is always reported beside the model alone.

--pred rules uses the rules reader in place of a model, which shows what the checks do without one.
The checks need only two name lists from the knowledge base. --names reads them from the file released with the data, so the
checks run without building it; --write-names makes that file."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.baselines import rule_predict  # noqa: E402
from saltswap.checked import checked, checked3, known_brands, known_names, lookup_names, parsed  # noqa: E402
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.schema import dumps  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--kb")
    source.add_argument("--names", help="names.json from the data repository")
    p.add_argument("--write-names", metavar="OUT", help="write the two name lists of --kb and exit")
    p.add_argument("--gold", help="the rows; only their prompts are read")
    p.add_argument("--pred")
    p.add_argument("--version", type=int, choices=[1, 3], default=3)
    p.add_argument("--out")
    a = p.parse_args()
    if a.names:
        names, brands = (set(json.loads(Path(a.names).read_text(encoding="utf-8"))[k]) for k in ("names", "brands"))
    else:
        kb = KB.load(a.kb)
        names, brands = known_names(kb), known_brands(kb)
    if a.write_names:
        Path(a.write_names).write_text(json.dumps({"names": sorted(names), "brands": sorted(brands)}), encoding="utf-8")
        return print(len(names), "ingredient names,", len(brands), "brand names", a.write_names)
    if not (a.gold and a.pred and a.out):
        p.error("--gold, --pred and --out are needed")
    table, rows = lookup_names(names), list(read_jsonl(a.gold))
    said = None if a.pred == "rules" else {r["id"]: r["output"] for r in read_jsonl(a.pred)}
    out = []
    for r in rows:
        m = rule_predict(r["prompt"]) if said is None else parsed(said[r["id"]])
        o = checked(r["prompt"], m, names) if a.version == 1 else checked3(r["prompt"], m, names, table, brands)
        out.append({"id": r["id"], "output": dumps(o) if o is not None else (said or {}).get(r["id"], "")})
    write_jsonl(a.out, out)
    print(len(out), "rows", a.out)


if __name__ == "__main__":
    main()
