"""A large hosted model on the same rows, with the same worked examples the untrained 4B model gets. The yardstick for what
training bought. Stops at --max-credits; cost is read from the usage field."""
import argparse
import importlib
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adaption_common import client, log  # noqa: E402
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.prompts import FEW_SHOT_NOTE  # noqa: E402

# credits per million tokens, input and output: docs.adaptionlabs.ai/inference-stacks/models, 17 December 2026
PRICE = {"qwen3.5-397b": (0.55, 3.50), "glm-5.2": (1.40, 4.40), "qwen4-35b-a3b": (0.12, 0.72), "gemma-4-31b-it": (0.09, 0.34)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gold", required=True)
    p.add_argument("--model", choices=PRICE, required=True)
    p.add_argument("--examples", default="data/seeds/seeds_train.jsonl")
    p.add_argument("--few-shot", type=int, default=6)
    p.add_argument("--rows", type=int)
    p.add_argument("--max-credits", type=float, required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    c, rows, (price_in, price_out) = client(), list(islice(read_jsonl(a.gold), a.rows)), PRICE[a.model]
    head = [{"role": "system", "content": FEW_SHOT_NOTE}]
    for r in importlib.import_module("06_predict").few_shot_examples(a.examples, a.few_shot):
        head += [{"role": "user", "content": r["prompt"]}, {"role": "assistant", "content": r["completion"]}]
    done = {r["id"]: r for r in read_jsonl(a.out)} if Path(a.out).exists() else {}
    spent = 0.0

    def ask(r):
        for attempt in range(4):
            try:
                x = c.chat.completions.create(model=a.model, messages=head + [{"role": "user", "content": r["prompt"]}],
                                              max_tokens=6000, temperature=0).to_dict()
                text = x["choices"][0]["message"]["content"] or ""
                return {"id": r["id"], "output": text.split("</think>")[-1].strip()}, x["usage"]
            except Exception as e:  # provider errors are retried, then reported as missing, never scored as an answer
                error = f"{type(e).__name__}: {str(e)[:200]}"
        return error, None

    todo = [r for r in rows if r["id"] not in done]
    with ThreadPoolExecutor(32) as pool:
        for i in range(0, len(todo), 64):
            if spent >= a.max_credits:
                print(f"stopped at {spent:.3f} credits")
                break
            for got, u in pool.map(ask, todo[i:i + 64]):
                if u is None:
                    print("failed:", got, flush=True)
                    continue
                done[got["id"]] = got
                spent += (u["prompt_tokens"] * price_in + u["completion_tokens"] * price_out) / 1e6
            write_jsonl(a.out, [done[r["id"]] for r in rows if r["id"] in done])
            print(f"{len(done)}/{len(rows)} {spent:.3f} credits", flush=True)
    log("spend", kind="chat_completions", model=a.model, credits_from_usage=round(spent, 4), out=a.out, rows=len(done))


if __name__ == "__main__":
    main()
