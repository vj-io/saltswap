"""Label gate: a row returned by Adaptive Data is kept only if code can stand behind its label."""
import json
import re
from collections import Counter

from .baselines import rule_predict
from .kb import brand_family
from .normalize import fold_digits
from .prompts import candidate_block, parse_candidates, rx_line, strip_text, task_of
from .schema import canonical_equal, dumps, extract_json, output_key, validate
from .seeds import part_of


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
        line = rx_line(prompt)
        if not line:
            return "line_missing"
        return "numbers_lost" if _numbers(rx_line(seed["prompt"])) - _numbers(line) else None
    text = strip_text(prompt)
    if text is None:
        return "text_block_missing"
    if json.loads(seed["completion"])["decision"] == "resolved":
        if _numbers(strip_text(seed["prompt"])) - _numbers(text):
            return "numbers_lost"
    return None


def reworded_line(seed, line):
    """The seed row with its prescription line reworded, or None. Kept only when the rules reader finds the
    same candidate, frequency and days in the new line as the seed's answer gives."""
    line = " ".join(line.split())
    if not line or len(line) > 200 or "|" in line:
        return None
    prompt = re.sub(r"^LINE:.*$", lambda m: f"LINE: {line}", seed["prompt"], count=1, flags=re.M)
    if prompt == seed["prompt"] or not canonical_equal(rule_predict(prompt), json.loads(seed["completion"])):
        return None
    return {**seed, "prompt": prompt, "meta": {**seed["meta"], "origin": "line", "seed_id": seed["id"]}}


def held_out_product(prompt, out):
    """True when an invented row teaches a composition or brand family reserved for the test set."""
    # ponytail: the first label line is taken as the brand name; a label without one, or with
    # its lines shuffled, is dropped by chance 15% of the time
    if out["candidate_id"]:
        names = [parse_candidates(prompt)[out["candidate_id"]]["name"]]
    else:
        names = [x for x in (strip_text(prompt) or "").splitlines() if x.strip()][:1]
        names += [re.sub(r"\S*\d\S*", " ", n) for n in names]  # read past damage such as "4O TA8LET"
    return any(part_of(output_key(out), brand_family(n))[0] == "test" for n in names or [""])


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
    return "held_out_product" if held_out_product(prompt, out) else None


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
