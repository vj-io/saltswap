"""Labels and prescription lines written by hosted models, not by our generator, for products held out of training.

The generator draws the product, the candidates and the known answer. A hosted model writes the text. Code then asks that every
ingredient and strength is still there, and a second model, which did not write the row, confirms that the text states those facts. Half of the
rows (_dev) may be read to learn from; the other half (_test) is scored once."""
import argparse
import difflib
import json
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adaption_common import client, log  # noqa: E402
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.prompts import parse_candidates, rx_line, strip_prompt  # noqa: E402
from saltswap.seeds import Generator  # noqa: E402

# credits per million tokens, input and output: docs.adaptionlabs.ai/inference-stacks/models, 17 December 2026
PRICE = {"gemma-4-31b-it": (0.09, 0.34), "glm-5.3-flash": (0.15, 0.50), "nemotron-SEA-LION-v4.8-120b-a12b": (0.08, 0.45),
         "deepseek-v4.1-flash-1017": (0.30, 1.20)}
WRITERS, JUDGE = list(PRICE)[:3], "deepseek-v4.1-flash-1017"
PACK = ["the foil back of a blister strip, cramped", "the side panel of a carton", "a bottle label", "a small label with the lines broken in odd places",
        "a carton with English and Hindi printing", "a pharmacist's photo that cuts off one edge but keeps the composition"]
SCAN = ["clean, no mistakes", "good, two or three letters misread", "poor, many letters misread the way scanners do (O for 0, l for 1, rn for m, c for e)"]
HAND = ["a hurried doctor in a government hospital, in medical shorthand", "a doctor in Mumbai who mixes Hindi in Latin letters with English",
        "a clinic assistant typing into software", "a relative copying the doctor's slip into a WhatsApp message, with spelling slips",
        "a village doctor who writes the instructions in Hindi script and the medicine name in English", "a specialist who writes neat full English"]


def facts(out):
    return "; ".join(f"{s['name']} {s['strength']} {s['unit']}" for s in out["salts"])


def label_ask(row, brand, rng):
    o = json.loads(row["completion"])
    form = {"gastro_resistant": "gastro-resistant (enteric coated) ", "modified": "sustained release "}.get(o["release"], "") + o["form"]
    pack, scan = rng.choice(PACK), rng.choice(SCAN)
    return (f"Write the text on the pack of this Indian medicine exactly as a phone scanner would return it.\nBrand: {brand['name'] if brand else 'none, a generic product'}\n"
            f"Maker: {brand['manufacturer'] if brand else 'leave it out'}\nForm: {form}\nActive ingredients" + (f" in each {o['per']}" if o["per"] else "")
            + f": {facts(o)}\nThe text comes from {pack}. Scan quality: {scan}.\nWrite it the way real Indian packs are printed, with the other things packs carry "
            "(batch, dates, price, storage, warnings). State every active ingredient with its strength, and the form. Add no other active ingredient and never "
            "change what a strength means. Return only the text of the pack."), pack.split(",")[0], scan.split(",")[0]


def line_ask(row, name, rng):
    sig = json.loads(row["completion"])["sig"]
    hand = rng.choice(HAND)
    days = f"for {sig['days']} days" if sig["days"] else "with no duration given"
    return (f"Write one prescription line as {hand} would write it.\nMedicine: {name}\nHow often: {sig['freq']}, {days}\nKeep the medicine recognisable: you may shorten the "
            "form (Tab, Cap, Syp, Inj), change capitals or make one small spelling slip, but keep the brand, every number in its name and words such as SR, "
            "Plus or Forte. Write only that one line, nothing else."), hand, "written"


def kept(row, text, name):
    """Code check, separate from the checks under test: numbers present, names recognisable."""
    flat = re.sub(r"[^a-z0-9]", "", text.lower())
    nums = {float(n) for n in re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d)[Oo]|[Oo](?=\d)", "0", re.sub(r"(?<=\d)[lI|]|[lI|](?=\d)", "1", text)))}

    def near(word):
        w = re.sub(r"[^a-z0-9]", "", word.lower())
        return any(difflib.SequenceMatcher(None, w, flat[i:i + len(w)]).ratio() >= 0.75 for i in range(max(1, len(flat) - len(w) + 1)))
    if row["task"] == "strip":
        return all(near(s["name"]) and {s["strength"], s["strength"] / 1000, s["strength"] * 1000} & nums
                   for s in json.loads(row["completion"])["salts"])
    return "\n" not in text and len(text) <= 160 and "|" not in text and near(name.split()[0]) and {float(n) for n in re.findall(r"\d+(?:\.\d+)?", name)} <= nums


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kb", required=True)
    p.add_argument("--rows", type=int, default=1400, help="rows to ask for; about half survive the checks at worst")
    p.add_argument("--seed", type=int, default=5003)
    p.add_argument("--max-credits", type=float, required=True)
    p.add_argument("--out", required=True, help="prefix; writes _dev.jsonl, _test.jsonl and _report.json")
    a = p.parse_args()
    if Path(a.out + "_test.jsonl").exists():
        sys.exit("the set exists; it is written once")
    kb, c, rng, spent = KB.load(a.kb), client(), random.Random(a.seed), [0.0]
    seen = {r["prompt"] for f in Path("data/seeds").glob("*.jsonl") for r in read_jsonl(f)}
    rows = [r for r in Generator(kb, a.seed).generate(a.rows * 2, "dev", exclude=seen) if r["meta"]["kind"] == "resolved" or
            r["meta"]["kind"] == "no_candidate_match"][:a.rows]

    def say(model, text, limit=4000):
        for attempt in range(6):
            if spent[0] >= a.max_credits:
                return None
            try:
                r = c.chat.completions.create(model=model, messages=[{"role": "user", "content": text}], max_tokens=limit, temperature=0.8 if model != JUDGE else 0).to_dict()
                u = r["usage"]
                spent[0] += (u["prompt_tokens"] * PRICE[model][0] + u["completion_tokens"] * PRICE[model][1]) / 1e6
                return (r["choices"][0]["message"]["content"] or "").split("</think>")[-1].strip().strip("`").strip()
            except Exception as e:  # provider errors leave the row out; they are counted in the report
                error = e
                time.sleep(5 * 2 ** attempt)
        print("failed:", model, type(error).__name__, str(error)[:120], flush=True)
        return None

    def build(job):
        row, writer, r2 = job
        o, brand = json.loads(row["completion"]), kb.brand_by_id.get(row["meta"]["brand_id"])
        name = parse_candidates(row["prompt"])[o["candidate_id"]]["name"] if o["candidate_id"] else brand["name"] if brand else ""
        ask, style, quality = label_ask(row, brand, r2) if row["task"] == "strip" else line_ask(row, name, r2)
        text = say(writer, ask)
        if not text:
            return "no answer", None
        if not kept(row, text, name):
            return "facts lost", None
        if row["task"] == "strip":
            q = f"A label says:\n<<<\n{text}\n>>>\nDoes this label state exactly these active ingredients and strengths, allowing for scanning mistakes in letters: {facts(o)}" + \
                (f", in each {o['per']}" if o["per"] else "") + f"? Is the product a {o['release'].replace('_', ' ') + ' ' if o['release'] != 'plain' else ''}{o['form']}" + \
                (", and not sustained release or enteric coated" if o["release"] == "plain" else "") + "? Preservatives and colours do not count. Answer yes or no."
        else:
            q = f"A prescription line says: {text}\nIs this line for the medicine \"{name}\", with the same strength and the same words such as SR or Plus, allowing for a spelling slip? Answer yes or no."
        verdict = say(JUDGE, q)
        if not verdict or not verdict.lower().lstrip("*_ ").startswith("yes"):
            return "judge said no" if verdict else "no verdict", None
        prompt = strip_prompt(text) if row["task"] == "strip" else row["prompt"].replace(f"LINE: {rx_line(row['prompt'])}", f"LINE: {text}", 1)
        if row["task"] == "rx" and rx_line(prompt) != text:
            return "line not placed", None
        return "kept", {**row, "prompt": prompt, "meta": {**row["meta"], "writer": writer, "style": style, "noise": quality,
                                                         "lang": "hi-mixed" if re.search("[ऀ-ॿ]", text) else "en"}}

    jobs = [(r, WRITERS[i % 3], random.Random(rng.random())) for i, r in enumerate(rows)]
    why, out = {}, []
    with ThreadPoolExecutor(24) as pool:
        for n, (w, r) in enumerate(pool.map(build, jobs), 1):
            why[w] = why.get(w, 0) + 1
            out += [r] if r else []
            if n % 50 == 0:
                print(n, why, f"{spent[0]:.3f} credits", flush=True)
    for half, part in ((0, "_dev"), (1, "_test")):
        write_jsonl(a.out + part + ".jsonl", [{**r, "id": "other-" + r["id"]} for r in out[half::2]])
    Path(a.out + "_report.json").write_text(json.dumps({"asked": len(jobs), "outcome": why, "writers": WRITERS, "judge": JUDGE, "credits": round(spent[0], 4)}, indent=2))
    log("spend", kind="chat_completions", credits_from_usage=round(spent[0], 4), out=a.out, rows=len(out))
    print(why, f"{spent[0]:.3f} credits")


if __name__ == "__main__":
    main()
