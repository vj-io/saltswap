"""Ask Adaption's hosted models for other ways to word the two instructions. Code builds every prompt around
them, so the header, the text, the candidates and the answer stay exact. Cost is read from the usage field."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adaption_common import client, log  # noqa: E402
from saltswap.prompts import RX_INSTRUCTION, STRIP_INSTRUCTION  # noqa: E402

# credits per million tokens, input and output: docs.adaptionlabs.ai/inference-stacks/models, 17 December 2026
PRICE = {"gemma-4-31b-it": (0.09, 0.34), "nemotron-SEA-LION-v4.8-120b-a12b": (0.08, 0.45), "glm-5.3-flash": (0.15, 0.50)}
LANGS = ["plain English", "short blunt English", "polite English", "English with numbered steps", "Hindi",
         "Hinglish in Latin letters", "Tamil", "Bengali", "Marathi", "Telugu"]
MUST = {"strip": "read a medicine label, return its exact composition as one JSON object, and refuse if it cannot be read reliably",
        "rx": "match one prescription line to exactly one of the listed candidates, ask for clarification or refuse if the "
              "line does not pin one down, and return one JSON object"}


def usable(text):
    return 40 <= len(text) <= 700 and "JSON" in text and not re.search(r"[<>|`{}]|^(LINE|TEXT|CANDIDATES):", text, re.M)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--per-call", type=int, default=8)
    p.add_argument("--max-credits", type=float, default=1.0)
    p.add_argument("--out", default="data/adapted/wording_bank.json")
    a = p.parse_args()
    c, bank, spent = client(), {"strip": [], "rx": []}, 0.0
    for model, (price_in, price_out) in PRICE.items():
        for lang in LANGS:
            for task, base in (("strip", STRIP_INSTRUCTION), ("rx", RX_INSTRUCTION)):
                if spent >= a.max_credits:
                    raise SystemExit(f"stopped at {spent:.3f} credits")
                ask = (f"Write {a.per_call} different ways to give this instruction, in {lang}. Each must tell the reader to "
                       f"{MUST[task]}. Keep the word JSON in Latin letters. Do not invent field names, examples, medicine "
                       f"names or other rules, and do not use angle brackets, braces, pipes or backticks.\n\nInstruction: "
                       f"{base}\n\nAnswer with a JSON array of {a.per_call} strings and nothing else.")
                try:
                    r = c.chat.completions.create(model=model, messages=[{"role": "user", "content": ask}],
                                                  max_tokens=6000, temperature=0.9).to_dict()
                except Exception as e:  # one refused call must not lose the wordings already paid for
                    print(model, lang, task, type(e).__name__, str(e)[:160], flush=True)
                    continue
                u = r["usage"]
                spent += (u["prompt_tokens"] * price_in + u["completion_tokens"] * price_out) / 1e6
                m = re.search(r"\[.*\]", r["choices"][0]["message"]["content"] or "", re.S)
                try:
                    got = [" ".join(str(t).split()) if "step" not in lang else str(t).strip() for t in json.loads(m.group(0))]
                except (AttributeError, ValueError):
                    got = []
                new = [t for t in got if usable(t) and t not in {w["text"] for w in bank[task]}]
                bank[task] += [{"text": t, "language": lang, "model": model} for t in new]
                print(model, lang, task, len(new), "of", len(got), f"{spent:.4f} credits", flush=True)
    Path(a.out).write_text(json.dumps(bank, ensure_ascii=False, indent=1), encoding="utf-8")
    log("spend", kind="chat_completions", credits_from_usage=round(spent, 4), out=a.out,
        wordings={k: len(v) for k, v in bank.items()})


if __name__ == "__main__":
    main()
