"""Output schema v1: one minified JSON object."""
import json
import re

from .matchkey import make_key
from .normalize import FORMS, canon_number, canon_salt, canon_unit

SCHEMA_VERSION = "1"
KEY_ORDER = ["decision", "reason", "candidate_id", "salts", "form", "release", "per", "sig"]
REASONS = {
    "resolved": [None],
    "needs_clarification": ["ambiguous_product"],
    "refuse": ["no_candidate_match", "not_a_medicine", "unreadable", "composition_incomplete"],
}
DECISIONS = list(REASONS)
UNITS = ["mcg", "mg", "g", "iu", "ml", "%"]
RELEASES = ["plain", "modified", "gastro_resistant"]


def make_output(decision, reason=None, candidate_id=None, salts=None, form=None,
                release=None, per=None, sig=None):
    resolved = decision == "resolved"
    clean = [{"name": canon_salt(s["name"]), "strength": canon_number(s["strength"]),
              "unit": canon_unit(s["unit"])} for s in (salts or [])] if resolved else []
    return {
        "decision": decision, "reason": reason,
        "candidate_id": candidate_id if resolved else None,
        "salts": sorted(clean, key=lambda s: s["name"]),
        "form": form if resolved else None, "release": release if resolved else None,
        "per": per if resolved else None, "sig": sig,
    }


def dumps(obj):
    return json.dumps({k: obj[k] for k in KEY_ORDER}, ensure_ascii=False, separators=(",", ":"))


def extract_json(text):
    """First balanced JSON object in raw model text, else None."""
    text = text or ""
    start = text.find("{")
    while start != -1:
        try:
            obj, _ = json.JSONDecoder().raw_decode(text, start)
            return obj
        except ValueError:
            start = text.find("{", start + 1)
    return None


def _number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate(obj):
    if not isinstance(obj, dict):
        return ["not an object"]
    problems = [f"missing key {k}" for k in KEY_ORDER if k not in obj]
    problems += [f"extra key {k}" for k in obj if k not in KEY_ORDER]
    if problems:
        return problems
    decision = obj["decision"]
    if not isinstance(decision, str) or decision not in REASONS:
        return ["bad decision"]
    if obj["reason"] not in REASONS[decision]:
        problems.append("reason not allowed for decision")
    cid = obj["candidate_id"]
    if cid is not None and not (isinstance(cid, str) and re.fullmatch(r"C\d+", cid)):
        problems.append("bad candidate_id")
    salts = obj["salts"]
    if not isinstance(salts, list):
        return problems + ["salts is not a list"]
    if decision == "resolved":
        if not salts:
            problems.append("resolved without salts")
        if obj["form"] not in FORMS:
            problems.append("bad form")
        if obj["release"] not in RELEASES:
            problems.append("bad release")
        if obj["per"] is not None and not isinstance(obj["per"], str):
            problems.append("bad per")
    elif salts or cid is not None or any(obj[k] is not None for k in ("form", "release", "per")):
        problems.append("composition on a non-resolved output")
    for s in salts:
        if not isinstance(s, dict) or set(s) != {"name", "strength", "unit"}:
            problems.append("bad salt object")
            continue
        if not isinstance(s["name"], str) or not s["name"].strip():
            problems.append("bad salt name")
        if not _number(s["strength"]) or not s["strength"] > 0:
            problems.append("bad strength")
        if s["unit"] not in UNITS:
            problems.append("bad unit")
    sig = obj["sig"]
    if sig is not None:
        if not isinstance(sig, dict) or set(sig) != {"freq", "days"}:
            problems.append("bad sig")
        else:
            if not isinstance(sig["freq"], str):
                problems.append("bad sig freq")
            if sig["days"] is not None and (not isinstance(sig["days"], int)
                                            or isinstance(sig["days"], bool)):
                problems.append("bad sig days")
    return problems


def output_key(obj):
    """Match key of a valid resolved output, else None. Never raises."""
    if validate(obj) or obj["decision"] != "resolved":
        return None
    try:
        return make_key(obj["salts"], obj["form"], obj["release"], obj["per"])
    except (ValueError, TypeError, OverflowError):
        return None


def canonical_equal(a, b):
    return output_key(a) == output_key(b) and all(
        a.get(k) == b.get(k) for k in ("decision", "reason", "candidate_id", "sig"))
