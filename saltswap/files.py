"""Small file helpers shared by the scripts."""
import csv
import json
import sys
from pathlib import Path

csv.field_size_limit(min(sys.maxsize, 2**31 - 1))


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_training_csv(path, rows):
    """Columns id, prompt, completion; everything quoted."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["id", "prompt", "completion"])
        for r in rows:
            w.writerow([r.get("id", ""), r["prompt"], r["completion"]])


def platform_rows(rows, seeds):
    """Rows of an Adaptive Data download as id, prompt, completion.

    The platform drops our id column and returns original_* beside enhanced_*, so a row is tied to
    its seed by the original prompt; an invented row has none and gets an empty id.
    """
    ids = {s["prompt"]: s["id"] for s in seeds}

    def pick(r, field):
        new, old = (r.get(f"{k}_{field}") or "" for k in ("enhanced", "original"))
        return new if new.strip() not in ("", "N/A") else old
    return [{"id": ids.get(r.get("original_prompt") or "", ""), "prompt": pick(r, "prompt"),
             "completion": pick(r, "completion")} for r in rows]


def read_table(path):
    if str(path).endswith(".jsonl"):
        return read_jsonl(path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
