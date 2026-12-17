"""Join gated row files into one training set, with a share of rows given another wording of the instruction.
Drops duplicate prompts and every prompt found in a held-out file."""
import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.files import read_jsonl, write_jsonl, write_training_csv  # noqa: E402
from saltswap.gate import check_seeded  # noqa: E402
from saltswap.prompts import RX_INSTRUCTION, STRIP_INSTRUCTION, task_of  # noqa: E402

BASE = {"strip": STRIP_INSTRUCTION, "rx": RX_INSTRUCTION}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rows", nargs="+", required=True)
    p.add_argument("--wordings", help="data/adapted/wording_bank.json")
    p.add_argument("--share", type=float, default=0.0)
    p.add_argument("--held-out", nargs="+", required=True)
    p.add_argument("--seed", type=int, default=17)
    p.add_argument("--out", required=True, help="path without extension; .jsonl, .csv and .manifest.json are written")
    a = p.parse_args()
    rng, bank = random.Random(a.seed), json.loads(Path(a.wordings).read_text(encoding="utf-8")) if a.wordings else {}
    held, seen, out, count = {r["prompt"] for f in a.held_out for r in read_jsonl(f)}, set(), [], Counter()
    for path in a.rows:
        for r in read_jsonl(path):
            task, prompt = task_of(r["prompt"]), r["prompt"]
            if prompt in held:
                count["held out"] += 1
                continue
            if bank and rng.random() < a.share and BASE[task] in prompt:
                new = prompt.replace(BASE[task], rng.choice(bank[task])["text"], 1)
                reason = check_seeded(r, new)  # the same gate as Adaptive Data rows; a failed row keeps our wording
                count["reworded instruction" if reason is None else f"rewording refused: {reason}"] += 1
                prompt = prompt if reason else new
            if prompt in seen:
                count["duplicate"] += 1
                continue
            seen.add(prompt)
            count[path] += 1
            out.append({**r, "prompt": prompt})
    rng.shuffle(out)
    write_jsonl(a.out + ".jsonl", out)
    write_training_csv(a.out + ".csv", out)
    report = {"rows": len(out), "counts": dict(count), "args": vars(a),
              "sha256": hashlib.sha256(Path(a.out + ".jsonl").read_bytes()).hexdigest()}
    Path(a.out + ".manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["counts"], indent=2), len(out))


if __name__ == "__main__":
    main()
