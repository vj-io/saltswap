"""Gate rows returned by Adaptive Data; optionally add all seeds; remove any test or dev prompt."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.files import read_jsonl, read_table, write_jsonl, write_training_csv  # noqa: E402
from saltswap.gate import run_gate  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seeds", required=True)
    p.add_argument("--adapted", required=True)
    p.add_argument("--out", required=True, help="train_gated.jsonl; the CSV and report go beside it")
    p.add_argument("--include-seeds", action="store_true")
    p.add_argument("--test", nargs="*", default=[], help="held-out JSONL files whose prompts must not appear")
    p.add_argument("--ungated-out", help="also write seeds plus the same rows without the gate, for run C only")
    a = p.parse_args()
    seeds, adapted = read_jsonl(a.seeds), read_table(a.adapted)
    kept, report = run_gate(seeds, adapted)
    if a.include_seeds:
        have = {r["prompt"] for r in kept}
        added = [{**s, "meta": {**s["meta"], "origin": "seed"}} for s in seeds if s["prompt"] not in have]
        kept = added + kept
        report["seeds_added"] = len(added)
    held = {r["prompt"] for f in a.test for r in read_jsonl(f)}
    report["held_out_prompts_checked"] = len(held)
    report["removed_matching_held_out"] = sum(r["prompt"] in held for r in kept)
    kept = [r for r in kept if r["prompt"] not in held]
    report["final_rows"] = len(kept)
    if a.ungated_out:
        raw = [r for r in seeds + adapted if r["prompt"] and r["completion"] and r["prompt"] not in held]
        write_training_csv(a.ungated_out, raw)
        report["ungated_rows"] = len(raw)
    out = Path(a.out)
    write_jsonl(out, kept)
    write_training_csv(out.with_suffix(".csv"), kept)
    out.with_suffix(".gate_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
