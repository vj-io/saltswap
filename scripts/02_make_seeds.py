"""Freeze the test set, then write dev and training seeds that never overlap it."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap import matchkey, normalize, prompts, schema, seeds  # noqa: E402
from saltswap.files import read_jsonl, write_jsonl, write_training_csv  # noqa: E402
from saltswap.kb import KB  # noqa: E402


def mix(rows):
    fields = ("kind", "noise", "lang", "slice", "source")
    return {"rows": len(rows), "task": dict(Counter(r["task"] for r in rows)),
            **{f: dict(Counter(r["meta"][f] for r in rows)) for f in fields}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kb", required=True)
    p.add_argument("--train", type=int, default=3000)
    p.add_argument("--test", type=int, default=600)
    p.add_argument("--dev", type=int, default=300)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--refreeze", action="store_true", help="overwrite an existing frozen test set")
    a = p.parse_args()
    out, kb = Path(a.out_dir), KB.load(a.kb)
    frozen = out / "test_frozen.jsonl"
    if frozen.exists() and not a.refreeze:
        sys.exit(f"{frozen} exists and is frozen; pass --refreeze only after a rule fix")

    write_jsonl(frozen, seeds.Generator(kb, a.seed + 1000).generate(a.test, "test"))
    test = read_jsonl(frozen)
    test_prompts = {r["prompt"] for r in test}
    dev = seeds.Generator(kb, a.seed + 2000).generate(a.dev, "dev", exclude=test_prompts)
    dev_prompts = {r["prompt"] for r in dev}
    train = seeds.Generator(kb, a.seed).generate(a.train, "train", exclude=test_prompts | dev_prompts)
    write_jsonl(out / "dev.jsonl", dev)
    write_jsonl(out / "seeds_train.jsonl", train)
    write_training_csv(out / "seeds_train.csv", train)

    train_prompts = {r["prompt"] for r in train}
    overlap = {"train_test": len(train_prompts & test_prompts), "train_dev": len(train_prompts & dev_prompts),
               "dev_test": len(dev_prompts & test_prompts)}
    manifest = {
        "seed": a.seed, "kb_meta": kb.meta, "overlap": overlap,
        "test_sha256": hashlib.sha256(frozen.read_bytes()).hexdigest(),
        "versions": {"normalizer": normalize.NORMALIZER_VERSION, "key": matchkey.KEY_VERSION,
                     "schema": schema.SCHEMA_VERSION, "prompt": prompts.PROMPT_VERSION,
                     "generator": seeds.GENERATOR_VERSION},
        "mix": {"seeds_train": mix(train), "dev": mix(dev), "test_frozen": mix(test)}}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    if any(overlap.values()):
        sys.exit("overlap is not zero")


if __name__ == "__main__":
    main()
