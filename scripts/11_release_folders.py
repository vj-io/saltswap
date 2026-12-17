"""Assemble release/dataset and release/model from configs/release.json: exactly the files that will be published, nothing else."""
import argparse
import glob
import gzip
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def copy(src, dst):
    """A card must have no blank left. Several sources are joined. A target ending in .gz is compressed."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    data = b"".join((ROOT / s).read_bytes() for s in ([src] if isinstance(src, str) else src))
    if dst.name == "README.md":
        left = re.findall(r"\{\{\w+\}\}|\[(?:FILL|KEEP)[^\]]*\]|\[X%?\]", data.decode("utf-8"))
        if left:
            sys.exit(f"{src} still has blanks: {left[:5]}")
    dst.write_bytes(gzip.compress(data, mtime=0) if dst.suffix == ".gz" else data)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", default="configs/release.json")
    p.add_argument("--out", default="release")
    a = p.parse_args()
    conf, out = json.loads((ROOT / a.config).read_text(encoding="utf-8")), Path(a.out)
    for f, sha in conf["frozen"].items():
        if hashlib.sha256((ROOT / f).read_bytes()).hexdigest() != sha:
            sys.exit(f"{f} is not the frozen file")
    if out.exists():
        shutil.rmtree(out)
    for dst, src in conf["files"].items():
        copy(src, out / dst)
    for part, run in conf["predictions"].items():  # "test2": {system: file}
        for system, src in run.items():
            copy(src, out / "dataset/saltbench/predictions" / system / f"{part}.jsonl")
    for f in glob.glob(str(ROOT / conf["adapter"] / "*")):
        if Path(f).is_file() and Path(f).name != "README.md":
            copy(f, out / "model" / Path(f).name)
    for f in sorted(out.rglob("*")):
        if f.is_file():
            print(f"{f.stat().st_size:>12,}  {f.relative_to(out)}")


if __name__ == "__main__":
    main()
