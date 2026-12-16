"""Assemble release/dataset and release/model: exactly the files that will be published, nothing else."""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def card(src, dst):
    text = Path(src).read_text(encoding="utf-8")
    left = re.findall(r"\[(?:[^\]\n]*(?:HERE|FILL|your-|\bn\b|\bN\b|Δ|value|hash)[^\]\n]*)\](?!\()", text)
    if left:
        sys.exit(f"{src} still has placeholders: {left[:5]}")
    dst.write_text(text, encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adapter", required=True, help="checked adapter folder of the chosen run")
    p.add_argument("--systems", nargs="+", required=True, metavar="NAME=RUN_FOLDER", help="each with dev.jsonl and test.jsonl, some with reworded.jsonl")
    p.add_argument("--train", required=True, help="train_gated.jsonl; its gate report and reworded.jsonl sit beside it")
    p.add_argument("--results", required=True, help="results folder of the test set")
    p.add_argument("--out", default="release")
    a = p.parse_args()
    seeds, out, train = ROOT / "data/seeds", Path(a.out), Path(a.train)
    data, model = out / "dataset", out / "model"
    for d in (data / "train", data / "checks", data / "saltbench/predictions", model):
        d.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((seeds / "manifest.json").read_text(encoding="utf-8"))
    if hashlib.sha256((seeds / "test_frozen.jsonl").read_bytes()).hexdigest() != manifest["test_sha256"]:
        sys.exit("test_frozen.jsonl is not the frozen file")
    card(ROOT / "cards/dataset_card.md", data / "README.md")
    card(ROOT / "cards/model_card.md", model / "README.md")
    for src, dst in [(train, "train/train_gated.jsonl"), (train.with_suffix(".gate_report.json"), "train/gate_report.json"),
                     (seeds / "seeds_train.jsonl", "train/seeds_train.jsonl"), (seeds / "manifest.json", "train/manifest.json"),
                     (train.with_name("reworded.jsonl"), "checks/reworded.jsonl"),
                     (seeds / "dev.jsonl", "saltbench/dev.jsonl"), (seeds / "test_frozen.jsonl", "saltbench/test_frozen.jsonl"),
                     (Path(a.results) / "results_table.md", "saltbench/results_table.md")]:
        shutil.copyfile(src, data / dst)
    for spec in a.systems:
        name, run = spec.split("=", 1)
        (data / "saltbench/predictions" / name).mkdir(exist_ok=True)
        for part in ("dev", "test", *(["reworded"] if (Path(run) / "reworded.jsonl").exists() else [])):
            shutil.copyfile(Path(run) / f"{part}.jsonl", data / "saltbench/predictions" / name / f"{part}.jsonl")
    for f in Path(a.adapter).iterdir():
        if f.is_file() and not f.name.startswith(".") and f.name != "README.md":
            shutil.copyfile(f, model / f.name)
    for f in sorted(out.rglob("*")):
        if f.is_file():
            print(f"{f.stat().st_size:>12,}  {f.relative_to(out)}")


if __name__ == "__main__":
    main()
