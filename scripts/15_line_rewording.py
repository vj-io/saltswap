"""Adaptive Data on the prescription line alone. `make` writes the lines to upload, `gate` puts the returned
lines back into full prompts and keeps those the rules reader reads the same way as the known answer."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.baselines import rule_predict  # noqa: E402
from saltswap.files import read_jsonl, read_table, write_jsonl, write_training_csv  # noqa: E402
from saltswap.gate import reworded_line  # noqa: E402
from saltswap.prompts import rx_line  # noqa: E402
from saltswap.schema import canonical_equal  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=["make", "gate"])
    p.add_argument("--seeds", required=True, help="training rows the lines come from")
    p.add_argument("--rows", type=int, default=3000)
    p.add_argument("--adapted", help="the platform's own file, *.platform.csv")
    p.add_argument("--held-out", nargs="*", default=[])
    p.add_argument("--out", required=True)
    a = p.parse_args()
    seeds = [r for r in read_jsonl(a.seeds) if r["task"] == "rx" and json.loads(r["completion"])["sig"]]
    if a.step == "make":
        rows = [r for r in seeds if canonical_equal(rule_predict(r["prompt"]), json.loads(r["completion"]))]
        write_training_csv(a.out, [{"id": r["id"], "prompt": rx_line(r["prompt"]),
                                    "completion": json.dumps(json.loads(r["completion"])["sig"])} for r in rows[:a.rows]])
        print(f"{min(len(rows), a.rows)} lines of {len(seeds)} with a dose")
        return
    by_id, held = {r["id"]: r for r in seeds}, {r["prompt"] for f in a.held_out for r in read_jsonl(f)}
    kept, seen, count = [], set(held), Counter()
    for i, row in enumerate(read_table(a.adapted)):
        seed, lang = by_id.get(row.get("id")), row.get("target_language") or "original"
        count[lang, "in"] += 1
        new = reworded_line(seed, row.get("enhanced_prompt") or "") if seed else None
        if new and new["prompt"] not in seen:
            seen.add(new["prompt"])
            kept.append({**new, "id": f"{seed['id']}-l{i}", "meta": {**new["meta"], "adapted_language": lang}})
            count[lang, "kept"] += 1
    write_jsonl(a.out, kept)
    print(json.dumps({f"{lang} {what}": n for (lang, what), n in sorted(count.items())}, indent=2))


if __name__ == "__main__":
    main()
