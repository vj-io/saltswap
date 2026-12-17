"""Round 2 sets: more training rows, a larger practice set, a second frozen test set. One set per call.

Every new row differs from every prompt already in --seeds-dir. Nothing existing is rewritten.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.files import read_jsonl, write_jsonl, write_training_csv  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.seeds import GENERATOR_VERSION, Generator  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kb", required=True)
    p.add_argument("--seeds-dir", required=True)
    p.add_argument("--part", required=True, choices=["train", "dev", "test"])
    p.add_argument("--name", required=True, help="file name without its ending, for example train2")
    p.add_argument("--rows", type=int, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--spread", type=float, default=0.0)
    p.add_argument("--damage", action="store_true", help="most labels damaged; training rows only")
    p.add_argument("--strip-share", type=float, default=0.45)
    a = p.parse_args()
    folder = Path(a.seeds_dir)
    out, manifest = folder / f"{a.name}.jsonl", folder / "manifest_round2.json"
    if out.exists():
        sys.exit(f"{out} exists; a set is written once")
    if (a.spread or a.damage or a.strip_share != 0.45) and a.part != "train":
        sys.exit("--spread, --damage and --strip-share are for training rows only; practice and test rows keep the original mix")
    seen = {r["prompt"] for f in folder.glob("*.jsonl") for r in read_jsonl(f)}
    rows = Generator(KB.load(a.kb), a.seed, spread=a.spread, damage=a.damage).generate(a.rows, a.part, a.strip_share, seen)
    for r in rows:
        r["id"] = f"{a.name}-{r['id']}"
    write_jsonl(out, rows)
    if a.part == "train":
        write_training_csv(out.with_suffix(".csv"), rows)
    sets = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    names = {s["name"] for r in rows for s in json.loads(r["completion"])["salts"]}
    sets[a.name] = {"part": a.part, "rows": len(rows), "seed": a.seed, "spread": a.spread, "damage": a.damage, "strip_share": a.strip_share,
                    "generator": GENERATOR_VERSION, "ingredient_names": len(names), "prompts_avoided": len(seen),
                    "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}
    manifest.write_text(json.dumps(sets, indent=2), encoding="utf-8")
    print(json.dumps(sets[a.name], indent=2))


if __name__ == "__main__":
    main()
