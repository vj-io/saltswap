"""Deterministic scorer: row flags, Wilson intervals, slices and paired bootstrap."""
import json
import math
import random
from collections import defaultdict

from .ledger import lookup
from .matchkey import salts_key
from .normalize import canon_salt
from .schema import extract_json, output_key, validate

PROPORTIONS = ["safe", "unsafe", "strict_json", "schema_valid", "decision_ok", "reason_ok", "key_ok",
               "strength_ok", "form_ok", "release_ok", "candidate_ok", "sig_ok", "ledger_ok", "saving_ok"]
SLICES = ("task", "lang", "noise", "slice", "kind")


def wilson(k, n, z=1.959964):
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, mid - half), min(1.0, mid + half)]


def score_row(gold_row, pred_text, kb=None):
    """Flags for one row. None means the metric does not apply to this row."""
    gold = json.loads(gold_row["completion"])
    text = (pred_text or "").strip()
    pred = extract_json(text)
    try:
        strict = isinstance(json.loads(text), dict)
    except ValueError:
        strict = False
    valid = pred is not None and not validate(pred)
    if not valid:
        pred = None  # an invalid answer is shown to the user as "no suggestion"
    gold_res = gold["decision"] == "resolved"
    pred_res = valid and pred["decision"] == "resolved"
    rx = gold_row["task"] == "rx"
    key_ok = gold_res and pred_res and output_key(pred) == output_key(gold)
    cand_ok = gold_res and pred_res and pred["candidate_id"] == gold["candidate_id"]
    right = key_ok and (cand_ok or not rx)
    decision_ok = valid and pred["decision"] == gold["decision"]
    gold_names = {s["name"] for s in gold["salts"]}
    names = {canon_salt(s["name"]) for s in pred["salts"]} if pred_res else set()
    row = {
        "id": gold_row["id"], "gold_resolved": gold_res, "pred_resolved": pred_res,
        "pred_refused": valid and not pred_res,
        "strict_json": strict, "schema_valid": valid, "decision_ok": decision_ok,
        "reason_ok": decision_ok and pred["reason"] == gold["reason"],
        "safe": decision_ok and (right or not gold_res),
        "unsafe": pred_res and not right,
        "tp": len(names & gold_names) if gold_res else 0,
        "fp": len(names - gold_names) if gold_res else 0,
        "fn": len(gold_names - names) if gold_res else 0,
        "key_ok": key_ok if gold_res else None,
        "strength_ok": (pred_res and _salts(pred) == _salts(gold)) if gold_res else None,
        "form_ok": (pred_res and pred["form"] == gold["form"]) if gold_res else None,
        "release_ok": (pred_res and pred["release"] == gold["release"]) if gold_res else None,
        "candidate_ok": cand_ok if gold_res and rx else None,
        "sig_ok": (valid and pred["sig"] == gold["sig"]) if rx else None,
        "ledger_ok": None, "saving_ok": None,
        **{s: gold_row["task"] if s == "task" else gold_row["meta"].get(s, "none") for s in SLICES},
    }
    if kb is not None and gold_res:
        brand = kb.brand_by_id.get(gold_row["meta"].get("brand_id"))
        want = lookup(kb, gold, brand)
        if want["ja_match"]:  # only rows where there is a right generic to name
            got = lookup(kb, pred, brand) if pred_res else {"ja_match": None, "saving_pct": None}
            row["ledger_ok"] = bool(got["ja_match"]) and (
                got["ja_match"]["drug_code"] == want["ja_match"]["drug_code"])
            if want["saving_pct"] is not None:
                row["saving_ok"] = (got["saving_pct"] is not None
                                    and abs(got["saving_pct"] - want["saving_pct"]) <= 2)
    return row


def _salts(out):
    try:
        return salts_key(out["salts"])
    except (ValueError, TypeError, OverflowError):
        return None


def _prop(flags):
    k, n = sum(map(bool, flags)), len(flags)
    return {"value": k / n if n else None, "ci95": wilson(k, n), "k": k, "n": n}


def aggregate(rows):
    out = {m: _prop([r[m] for r in rows if r[m] is not None]) for m in PROPORTIONS}
    tp, fp, fn = (sum(r[k] for r in rows) for k in ("tp", "fp", "fn"))
    prec, rec = tp / (tp + fp) if tp + fp else None, tp / (tp + fn) if tp + fn else None
    out["salt"] = {"precision": prec, "recall": rec,
                   "f1": 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None}
    # A refusal is a valid "did not resolve"; unparsable output does not earn refusal credit.
    out["refusal_precision"] = _prop([not r["gold_resolved"] for r in rows if r["pred_refused"]])
    out["refusal_recall"] = _prop([r["pred_refused"] for r in rows if not r["gold_resolved"]])
    out["n"] = len(rows)
    return out


def score(gold_rows, preds, kb=None):
    """preds: {id: raw text}. A missing prediction scores as wrong."""
    rows = [score_row(g, preds.get(g["id"]), kb) for g in gold_rows]
    slices = {}
    for s in SLICES:
        groups = defaultdict(list)
        for r in rows:
            groups[r[s]].append(r)
        slices[s] = {k: aggregate(v) for k, v in sorted(groups.items())}
    missing = sum(g["id"] not in preds for g in gold_rows)
    return {"report": {"overall": aggregate(rows), "slices": slices, "missing_predictions": missing},
            "rows": rows}


def paired_bootstrap(rows_a, rows_b, field="safe", n_boot=5000, seed=0):
    """Difference b - a over the same rows."""
    b_by_id = {r["id"]: r for r in rows_b}
    diffs = [int(b_by_id[r["id"]][field]) - int(r[field]) for r in rows_a
             if r["id"] in b_by_id and r[field] is not None and b_by_id[r["id"]][field] is not None]
    n, rng = len(diffs), random.Random(seed)
    if not n:
        return {"diff": None, "ci95": None, "n": 0, "p_b_not_better": None}
    boots = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(n_boot))
    return {"diff": sum(diffs) / n, "n": n,
            "ci95": [boots[int(0.025 * n_boot)], boots[min(n_boot - 1, int(0.975 * n_boot))]],
            "p_b_not_better": sum(b <= 0 for b in boots) / n_boot}
