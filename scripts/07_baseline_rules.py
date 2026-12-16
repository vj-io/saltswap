"""Predictions of the no-model rules baseline, or of the hybrid: rules on rx, a model on the rest."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.baselines import rule_predict  # noqa: E402
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.schema import dumps  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gold", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--strip-from", help="a model's prediction file; its answers are used on strip rows")
    a = p.parse_args()
    model = {r["id"]: r["output"] for r in read_jsonl(a.strip_from)} if a.strip_from else {}
    rows = [{"id": r["id"], "output": model[r["id"]] if model and r["task"] == "strip" else dumps(rule_predict(r["prompt"]))}
            for r in read_jsonl(a.gold)]
    write_jsonl(a.out, rows)
    print(json.dumps({"out": a.out, "rows": len(rows)}))


if __name__ == "__main__":
    main()
