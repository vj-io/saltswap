"""Turn the hand-written CSV into benchmark rows. The person writes and labels the rows, not a program."""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.files import write_jsonl  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.normalize import parse_composition  # noqa: E402
from saltswap.prompts import rx_prompt, strip_prompt  # noqa: E402
from saltswap.retrieve import Retriever  # noqa: E402
from saltswap.schema import dumps, make_output, output_key, validate  # noqa: E402
from saltswap.seeds import _lang  # noqa: E402


def prepare(rows, kb, out):
    retriever = Retriever(kb)
    for r in rows:
        if r["task"] != "rx" or r["candidates_json"].strip().startswith("["):
            continue
        cands = retriever.candidates(r["text_or_line"])
        r["candidates_json"] = json.dumps([[cid, b["brand_id"]] for cid, b in cands])
        print(f"\n{r['id']}: {r['text_or_line']}")
        for cid, b in cands:
            print(f"  {cid} | {b['name']} | {b['composition_text']}")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def build(r, kb):
    text, rx, sig, brand, args = r["text_or_line"], r["task"] == "rx", None, None, {}
    if rx:
        cands = [(cid, kb.brand_by_id[b]) for cid, b in json.loads(r["candidates_json"])]
        if r["sig_freq"]:
            sig = {"freq": r["sig_freq"], "days": int(r["sig_days"]) if r["sig_days"] else None}
    if r["decision"] == "resolved":
        if rx:
            brand = dict(cands)[r["candidate_id"]]
            args = {"candidate_id": r["candidate_id"], **{k: brand[k] for k in ("salts", "form", "release", "per")}}
        else:
            args = {"salts": json.loads(r["salts_json"]), "form": r["form"], "release": r["release"],
                    "per": r["per"] or None}
    out = make_output(r["decision"], r["reason"] or None, sig=sig, **args)
    problems = validate(out)
    if problems:
        raise ValueError("; ".join(problems))
    if not rx and out["decision"] == "resolved":  # catches typing slips; the label stays the person's
        seen = {s["name"] for s in parse_composition(text)["salts"]}
        if seen and seen != {s["name"] for s in out["salts"]}:
            print(f"check {r['id']}: label names {sorted(s['name'] for s in out['salts'])}, text reads {sorted(seen)}")
    return {"id": r["id"], "task": r["task"], "prompt": rx_prompt(text, cands) if rx else strip_prompt(text),
            "completion": dumps(out),
            "meta": {"part": "handwritten", "kind": r["reason"] or "resolved", "noise": "real", "lang": _lang(text),
                     "slice": "handwritten", "source": "handwritten", "key": output_key(out),
                     "brand_id": brand["brand_id"] if brand else None}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", required=True)
    p.add_argument("--kb", required=True)
    p.add_argument("--prepare", action="store_true", help="fill rx candidates and print them")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    with open(a.csv, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["text_or_line"] and not r["text_or_line"].startswith("<")]
    if not rows:
        sys.exit("no filled rows in the CSV")
    kb = KB.load(a.kb)
    if a.prepare:
        return prepare(rows, kb, a.out)
    built, bad = [], 0
    for r in rows:
        try:
            built.append(build(r, kb))
        except (ValueError, KeyError) as e:
            bad += 1
            print(f"{r['id']}: {e}")
    if bad:
        sys.exit(f"{bad} rows need fixing; nothing was written")
    write_jsonl(a.out, built)
    print(json.dumps({"out": a.out, "rows": len(built)}))


if __name__ == "__main__":
    main()
