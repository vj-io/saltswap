"""Apply the code checks to a prediction file. The result is a separate system and is always reported beside the model alone.

--pred rules uses the rules reader in place of a model, which shows what the checks do without one."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.baselines import rule_predict  # noqa: E402
from saltswap.checked import checked, checked2, known_names, lookup_names  # noqa: E402
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.schema import dumps, extract_json, validate  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gold", required=True, help="the rows; only their prompts are read")
    p.add_argument("--pred", required=True)
    p.add_argument("--kb", required=True)
    p.add_argument("--version", type=int, choices=[1, 2], default=2)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    names = known_names(KB.load(a.kb))
    table, rows = lookup_names(names), list(read_jsonl(a.gold))
    said = None if a.pred == "rules" else {r["id"]: r["output"] for r in read_jsonl(a.pred)}
    out = []
    for r in rows:
        m = rule_predict(r["prompt"]) if said is None else extract_json(said[r["id"]])
        m = m if m is not None and not validate(m) else None
        o = checked(r["prompt"], m, names) if a.version == 1 else checked2(r["prompt"], m, names, table)
        out.append({"id": r["id"], "output": dumps(o) if o is not None else (said or {}).get(r["id"], "")})
    write_jsonl(a.out, out)
    print(len(out), "rows", a.out)


if __name__ == "__main__":
    main()
