"""Greedy predictions with transformers and PEFT: {id, output} JSONL plus a meta file."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.prompts import FEW_SHOT_NOTE  # noqa: E402

KINDS = ["resolved", "ambiguous_product", "no_candidate_match", "composition_incomplete", "unreadable",
         "not_a_medicine"]


def few_shot_examples(path, n):
    """One worked example per kind, from training seeds only."""
    rows, out = read_jsonl(path), []
    for kind in (KINDS * (n // len(KINDS) + 1))[:n]:
        used = {r["id"] for r in out}
        out.append(next(r for r in rows if r["meta"]["kind"] == kind and r["id"] not in used))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gold", required=True)
    p.add_argument("--base", default="Qwen/Qwen3.5-4B")
    p.add_argument("--adapter")
    p.add_argument("--few-shot", type=int, default=0)
    p.add_argument("--examples", default="data/seeds/seeds_train.jsonl")
    p.add_argument("--describe-schema", action="store_true")
    p.add_argument("--max-new-tokens", type=int, default=256)
    p.add_argument("--batch-size", type=int, default=16)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    from hf_model import generate, load
    gold = read_jsonl(a.gold)
    head = [{"role": "system", "content": FEW_SHOT_NOTE}] if a.describe_schema or a.few_shot else []
    for r in few_shot_examples(a.examples, a.few_shot) if a.few_shot else []:
        head += [{"role": "user", "content": r["prompt"]}, {"role": "assistant", "content": r["completion"]}]
    tok, model = load(a.base, a.adapter)
    order, outputs, start = sorted(gold, key=lambda r: len(r["prompt"])), {}, time.time()
    for i in range(0, len(order), a.batch_size):
        part = order[i:i + a.batch_size]
        texts = generate(tok, model, [head + [{"role": "user", "content": r["prompt"]}] for r in part],
                         a.max_new_tokens)
        outputs.update({r["id"]: t for r, t in zip(part, texts)})
        print(f"{len(outputs)}/{len(gold)} {time.time() - start:.0f}s", flush=True)
    write_jsonl(a.out, [{"id": r["id"], "output": outputs[r["id"]]} for r in gold])
    import peft
    import torch
    import transformers
    meta = {"gold_sha256": hashlib.sha256(Path(a.gold).read_bytes()).hexdigest(), "rows": len(gold),
            "seconds": round(time.time() - start), "args": vars(a),
            "versions": {"torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__}}
    Path(a.out).with_suffix(".meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
