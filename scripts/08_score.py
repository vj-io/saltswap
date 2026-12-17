"""Score prediction files against gold: results_table.md, summary.json and per-row flags."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.score import SLICES, paired_bootstrap, score  # noqa: E402

COLUMNS = [("safe", "Safe accuracy"), ("unsafe", "Unsafe error"), ("schema_valid", "Schema valid"),
           ("key_ok", "Exact composition"), ("candidate_ok", "Right candidate"),
           ("refusal_precision", "Refusal precision"), ("refusal_recall", "Refusal recall"),
           ("ledger_ok", "Same generic")]


def cell(m):
    if m["value"] is None:
        return "n/a"
    lo, hi = m["ci95"]
    d = 2 if m["n"] >= 1000 else 1
    return f"{100 * m['value']:.{d}f} [{100 * lo:.{d}f}, {100 * hi:.{d}f}]"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gold", required=True)
    p.add_argument("--kb")
    p.add_argument("--pred", nargs="+", required=True, metavar="NAME=PATH")
    p.add_argument("--baseline")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    gold, kb, out = read_jsonl(a.gold), KB.load(a.kb) if a.kb else None, Path(a.out)
    results = {}
    for spec in a.pred:
        name, path = spec.split("=", 1)
        preds = {str(r["id"]): r["output"] for r in read_jsonl(path)}
        results[name] = score(gold, preds, kb)
        write_jsonl(out / f"rows_{name}.jsonl", results[name]["rows"])
    if a.baseline and a.baseline not in results:
        sys.exit(f"--baseline {a.baseline} is not among --pred")
    sha = hashlib.sha256(Path(a.gold).read_bytes()).hexdigest()
    md = [f"Gold: `{Path(a.gold).name}`, {len(gold)} rows, SHA-256 `{sha}`. Percent with Wilson 95% interval.", ""]
    md += table(["System"] + [t for _, t in COLUMNS] + ["Missing"],
                [[n] + [cell(r["report"]["overall"][m]) for m, _ in COLUMNS]
                 + [str(r["report"]["missing_predictions"])] for n, r in results.items()])
    diffs = {}
    if a.baseline:
        base = results[a.baseline]["rows"]
        for n, r in results.items():
            if n != a.baseline:
                diffs[n] = {f: paired_bootstrap(base, r["rows"], f) for f in ("safe", "unsafe")}
        if diffs:
            md += ["", f"Difference from `{a.baseline}`, points, paired bootstrap 95% interval:", ""]
            md += table(["System", "Safe accuracy", "Unsafe error"], [
                [n] + [f"{100 * d[f]['diff']:+.2f} [{100 * d[f]['ci95'][0]:+.2f}, {100 * d[f]['ci95'][1]:+.2f}]"
                       for f in ("safe", "unsafe")] for n, d in diffs.items()])
    md += ["", "Safe accuracy by slice (n in brackets; slices under 50 rows are not interpreted):", ""]
    names = list(results)
    body = []
    for s in SLICES:
        for k in results[names[0]]["report"]["slices"][s]:
            cells = [results[n]["report"]["slices"][s][k]["safe"] for n in names]
            body.append([f"{s}: {k} ({cells[0]['n']})"] + [cell(c) for c in cells])
    md += table(["Slice"] + names, body)
    (out / "results_table.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(
        {"gold_sha256": sha, "n": len(gold), "systems": {n: r["report"] for n, r in results.items()},
         "baseline": a.baseline, "differences": diffs}, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
