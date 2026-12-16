"""Saved answers for the demo: the first dev label of each kind and noise level, right or wrong.

Brands the source lists two ingredients for are skipped, because the list may hide a third (Riomet Trio).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.files import read_jsonl  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gold", default="data/seeds/dev.jsonl")
    p.add_argument("--model", required=True, help="prediction file of the chosen model")
    p.add_argument("--base", required=True, help="prediction file of the base model with examples")
    p.add_argument("--out", default="app/cached_examples.json")
    a = p.parse_args()
    ours, base = ({r["id"]: r["output"] for r in read_jsonl(f)} for f in (a.model, a.base))
    seen, cache = set(), {}
    for r in read_jsonl(a.gold):
        slot = (r["meta"]["kind"], r["meta"].get("noise"))
        may_hide_one = r["meta"].get("source") == "brand" and r["meta"].get("n_salts") == 2
        if r["task"] == "strip" and slot not in seen and not may_hide_one:
            seen.add(slot)
            cache[r["prompt"]] = {"saltswap": ours[r["id"]], "base": base[r["id"]]}
            print(r["id"], *slot)
    Path(a.out).write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
