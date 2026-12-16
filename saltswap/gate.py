"""Label gate: a row returned by Adaptive Data is kept only if code can stand behind its label."""
import json
import re
from collections import Counter

from .baselines import rule_predict
from .normalize import fold_digits
from .prompts import candidate_block, rx_line, strip_text, task_of
from .schema import canonical_equal, dumps, extract_json, output_key, validate


def _numbers(text):
    return Counter(re.findall(r"\d+(?:\.\d+)?", fold_digits(text)))


def check_seeded(seed, prompt):
    """Path A: None when the rewritten prompt still carries the seed's facts, else the reason."""
    if prompt == seed["prompt"]:
        return None
    task = task_of(prompt)
    if task is None:
        return "task_header_missing"
    if task != seed["task"]:
        return "task_header_changed"
    if task == "rx":
        if candidate_block(prompt) != candidate_block(seed["prompt"]):
            return "candidate_block_changed"
        return None if rx_line(prompt) else "line_missing"
    text = strip_text(prompt)
    if text is None:
        return "text_block_missing"
    if json.loads(seed["completion"])["decision"] == "resolved":
        if _numbers(strip_text(seed["prompt"])) - _numbers(text):
            return "numbers_lost"
    return None


def check_unseeded(prompt, completion):
    """Path B: keep only what the rules parser reads the same way."""
    if task_of(prompt) is None:
        return "task_header_missing"
    out = extract_json(completion)
    if out is None:
        return "completion_not_json"
    if validate(out):
        return "schema_invalid"
    if out["decision"] != "resolved":
        return "not_resolved"
    rule = rule_predict(prompt)
    if output_key(rule) is None or output_key(rule) != output_key(out):
        return "rule_parser_disagrees"
    if out["candidate_id"] != rule["candidate_id"]:
        return "rule_parser_disagrees"
    return None


def run_gate(seeds, adapted, id_field="id"):
    by_id, seen, kept, drops = {s["id"]: s for s in seeds}, set(), [], Counter()
    reverted = Counter()
    for i, row in enumerate(adapted):
        prompt, completion = row.get("prompt") or "", row.get("completion") or ""
        if prompt in seen:
            drops["duplicate_prompt"] += 1
            continue
        seen.add(prompt)
        seed = by_id.get(str(row.get(id_field) or ""))
        reason = check_seeded(seed, prompt) if seed else check_unseeded(prompt, completion)
        if reason:
            drops[reason] += 1
            continue
        if seed:
            got = extract_json(completion)
            if got is None or validate(got) or not canonical_equal(got, json.loads(seed["completion"])):
                reverted["n"] += 1
            kept.append({**seed, "id": f"{seed['id']}-a{i}", "prompt": prompt,
                         "meta": {**seed["meta"], "origin": "seeded", "seed_id": seed["id"]}})
        else:
            kept.append({"id": f"exp-{i:06d}", "task": task_of(prompt), "prompt": prompt,
                         "completion": dumps(extract_json(completion)),
                         "meta": {"part": "train", "kind": "resolved", "origin": "expanded"}})
    n = len(adapted)
    return kept, {"in": n, "kept": len(kept), "dropped": n - len(kept),
                  "kept_by_path": dict(Counter(r["meta"]["origin"] for r in kept)),
                  "completion_reverted": reverted["n"], "drop_reasons": dict(drops),
                  "keep_rate": round(len(kept) / n, 4) if n else None}
