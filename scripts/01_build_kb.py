"""Build data/kb/kb.json from the two downloaded lists."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.kb import KB, load_columns, load_overrides  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--brands", required=True)
    p.add_argument("--generics", required=True)
    p.add_argument("--columns")
    p.add_argument("--overrides")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    kb = KB.build(a.brands, a.generics, load_columns(a.columns),
                  load_overrides(a.overrides) if a.overrides else None)
    kb.save(a.out)
    print(json.dumps({"out": a.out, **kb.meta, "coverage": kb.coverage()}, indent=2))
    if not kb.brands or not kb.generics:
        sys.exit("one side of the knowledge base is empty")


if __name__ == "__main__":
    main()
