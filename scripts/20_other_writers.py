"""Labels and prescription lines written by hosted models, not by our generator, for products held out of training.

The generator draws the product, the candidates and the known answer. A hosted model writes the text. Code then asks that every
ingredient and strength is still there, and a second model, which did not write the row, confirms that the text states those facts.

With --whole every kind of row is written, the refusals and questions too, and one file comes out: training rows with --part train,
or a set to score once with --part test. Without it: resolved and unlisted products only, cut into _dev (may be read) and _test."""
import argparse
import difflib
import json
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adaption_common import client, log  # noqa: E402
from saltswap.baselines import _find_freq  # noqa: E402
from saltswap.files import read_jsonl, write_jsonl  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.prompts import parse_candidates, rx_line, strip_prompt  # noqa: E402
from saltswap.seeds import SMUDGE, Generator  # noqa: E402

# credits per million tokens, input and output: docs.adaptionlabs.ai/inference-stacks/models, 17 December 2026
PRICE = {"gemma-4-31b-it": (0.09, 0.34), "glm-5.3-flash": (0.15, 0.50), "nemotron-SEA-LION-v4.8-120b-a12b": (0.08, 0.45),
         "deepseek-v4.1-flash-1017": (0.30, 1.20), "gemma-4-26b-a4b-it": (0.077, 0.26), "qwen4-35b-a3b": (0.12, 0.72),
         "qwen3.5-397b": (0.55, 3.50), "glm-5.2": (1.40, 4.40)}
HOUSEHOLD = ["soap", "shampoo", "biscuits", "floor cleaner", "hair oil", "detergent powder", "instant noodles", "face cream", "toothpaste", "tea",
             "mosquito repellent liquid", "pickle", "talcum powder", "fruit drink", "dishwash bar", "room freshener", "potato chips", "lip balm"]
PACK = ["the foil back of a blister strip, cramped", "the side panel of a carton", "a bottle label", "a small label with the lines broken in odd places",
        "a carton with English and Hindi printing", "a pharmacist's photo that cuts off one edge but keeps the composition"]
SCAN = ["clean, no mistakes", "good, two or three letters misread", "poor, many letters misread the way scanners do (O for 0, l for 1, rn for m, c for e)"]
HAND = ["a hurried doctor in a government hospital, in medical shorthand", "a doctor in Mumbai who mixes Hindi in Latin letters with English",
        "a clinic assistant typing into software", "a relative copying the doctor's slip into a WhatsApp message, with spelling slips",
        "a village doctor who writes the instructions in Hindi script and the medicine name in English", "a specialist who writes neat full English"]


def facts(out, missing=None):
    return "; ".join(s["name"] if s["name"] == missing else f"{s['name']} {s['strength']} {s['unit']}" for s in out["salts"])


def household_ask(rng):
    pack, scan = rng.choice(PACK[1:4]), rng.choice(SCAN)
    return (f"Write the text on the pack of an Indian household or food product ({rng.choice(HOUSEHOLD)}, invented brand) exactly as a phone scanner would "
            f"return it. The text comes from {pack}. Scan quality: {scan}.\nInclude what such packs carry (ingredients, net quantity, dates, price, "
            "storage, maker). It is not a medicine and claims no cure. Return only the text of the pack."), pack.split(",")[0], scan.split(",")[0]


def label_ask(o, brand, rng, missing=None):
    form = {"gastro_resistant": "gastro-resistant (enteric coated) ", "modified": "sustained release "}.get(o["release"], "") + o["form"]
    pack, scan = rng.choice(PACK), rng.choice(SCAN)
    return (f"Write the text on the pack of this Indian medicine exactly as a phone scanner would return it.\nBrand: {brand['name'] if brand else 'none, a generic product'}\n"
            f"Maker: {brand['manufacturer'] if brand else 'leave it out'}\nForm: {form}\nActive ingredients" + (f" in each {o['per']}" if o["per"] else "")
            + f": {facts(o, missing)}\nThe text comes from {pack}. Scan quality: {scan}.\nWrite it the way real Indian packs are printed, with the other things packs carry "
            "(batch, dates, price, storage, warnings). State every active ingredient with its strength, and the form. Add no other active ingredient and never "
            "change what a strength means. "
            + (f"The strength of {missing} is not printed on this pack: name {missing} in the composition without any strength, and do not show its "
               "strength anywhere else. " if missing else "") + "Return only the text of the pack."), pack.split(",")[0], scan.split(",")[0]


def gen_smudge(text, rng):
    """The generator's own damage for an unreadable label: every digit of the composition and a quarter of all letters."""
    return "".join(rng.choice(SMUDGE) if c.isdigit() or (c.isalpha() and rng.random() < 0.25) else c for c in text)


def line_ask(row, name, rng, open_question=False):
    sig = json.loads(row["completion"])["sig"]
    hand = rng.choice(HAND)
    days = f"for {sig['days']} days" if sig["days"] else "with no duration given"
    return (f"Write one prescription line as {hand} would write it.\nMedicine: {name}\nHow often: {sig['freq']}, {days}\nKeep the medicine recognisable: you may shorten the "
            "form (Tab, Cap, Syp, Inj), change capitals or make one small spelling slip, but keep the brand, every number in its name and words such as SR, "
            "Plus or Forte. " + ("The prescriber gives no other detail of the medicine: add no strength, no form and no SR or Plus that is not in the name above. "
                                 if open_question else "") + "Write only that one line, nothing else."), hand, "written"


def contradicts(text, o):
    """The text gives a volume ("each ml contains 200 mg") that the product's own data does not have."""
    return o["per"] is None and o["form"] in ("injection", "powder") and bool(re.search(r"\b(?:each|per)\s+(?:\d+(?:\.\d+)?\s*)?m[l1]\b", text, re.I))


def kept(row, text, name, o, missing=None):
    """Code check, separate from the checks under test: numbers present, names recognisable."""
    flat = re.sub(r"[^a-z0-9]", "", text.lower())
    nums = {float(n) for n in re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?<=\d)[Oo]|[Oo](?=\d)", "0", re.sub(r"(?<=\d)[lI|]|[lI|](?=\d)", "1", text)))}

    def near(word):
        w = re.sub(r"[^a-z0-9]", "", word.lower())
        return any(difflib.SequenceMatcher(None, w, flat[i:i + len(w)]).ratio() >= 0.75 for i in range(max(1, len(flat) - len(w) + 1)))
    if row["task"] == "strip":
        return not contradicts(text, o) and all(near(s["name"]) and bool({s["strength"], s["strength"] / 1000, s["strength"] * 1000} & nums) == (s["name"] != missing)
                   for s in o["salts"])
    if row["meta"]["kind"] == "ambiguous_product" and len(re.findall(r"\d+(?:\.\d+)?\s*(?:mg|mcg|ml|g)\b", text, re.I)) > 0:
        return False
    return "\n" not in text and len(text) <= 160 and "|" not in text and near(name.split()[0]) and {float(n) for n in re.findall(r"\d+(?:\.\d+)?", name)} <= nums


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kb", required=True)
    p.add_argument("--rows", type=int, default=1400, help="rows to ask for; about half survive the checks at worst")
    p.add_argument("--seed", type=int, default=5003)
    p.add_argument("--max-credits", type=float, required=True)
    p.add_argument("--whole", action="store_true", help="every kind of row, one file")
    p.add_argument("--part", choices=["train", "test"], default="test", help="which side the products come from")
    p.add_argument("--writers", nargs="+", choices=PRICE, default=list(PRICE)[:3])
    p.add_argument("--judge", choices=PRICE, default="deepseek-v4.1-flash-1017")
    p.add_argument("--workers", type=int, default=24)
    p.add_argument("--batch", type=int, default=8, help="rows in one call; the platform limits calls, not tokens")
    p.add_argument("--per-minute", type=float, default=24, help="calls started a minute; the account's limit is 25 per clock minute, all models together")
    p.add_argument("--out", required=True, help="prefix; writes _dev.jsonl and _test.jsonl, or with --whole .jsonl; and _report.json")
    a = p.parse_args()
    if Path(a.out + "_test.jsonl").exists() or Path(a.out + ".jsonl").exists():
        sys.exit("the set exists; it is written once")
    if a.judge in a.writers:
        sys.exit("a model cannot judge its own rows")
    kb, c, rng, spent = KB.load(a.kb), client(), random.Random(a.seed), [0.0]
    took, failed = {}, {}  # seconds of each answered call and the errors, by model
    seen = {r["prompt"] for f in Path("data/seeds").glob("*.jsonl") for r in read_jsonl(f)}
    gen = Generator(kb, a.seed, spread=0.5 if a.part == "train" else 0.0)
    if a.whole:
        rows = [r for r in gen.generate(a.rows, "train" if a.part == "train" else "dev", exclude=seen) if not (r["task"] == "rx" and r["meta"]["kind"] == "not_a_medicine")]
    else:
        rows = [r for r in gen.generate(a.rows * 2, "dev", exclude=seen) if r["meta"]["kind"] in ("resolved", "no_candidate_match")][:a.rows]
    generic = {"ja:" + g["drug_code"]: g for g in kb.generics}

    c, gate, slot = c.with_options(max_retries=0, timeout=400), threading.Lock(), [time.time()]

    def my_turn():
        with gate:
            slot[0] = max(slot[0], time.time()) + 60 / a.per_minute
            wait = slot[0] - time.time()
        time.sleep(wait)

    def say(model, text, limit=4000):
        for attempt in range(8):
            my_turn()
            if spent[0] >= a.max_credits:
                return None
            began = time.time()
            try:
                r = c.chat.completions.create(model=model, messages=[{"role": "user", "content": text}], max_tokens=limit, temperature=0.8 if model != a.judge else 0).to_dict()
                u = r["usage"]
                took.setdefault(model, []).append(time.time() - began)
                spent[0] += (u["prompt_tokens"] * PRICE[model][0] + u["completion_tokens"] * PRICE[model][1]) / 1e6
                return (r["choices"][0]["message"]["content"] or "").split("</think>")[-1].strip().strip("`").strip()
            except Exception as e:  # provider errors leave the row out; they are counted in the report
                error = e
                failed[f"{model} {type(e).__name__}"] = failed.get(f"{model} {type(e).__name__}", 0) + 1
                time.sleep(61 - time.time() % 60 if "429" in str(e) else 5)  # the count starts again at the full minute
        print("failed:", model, type(error).__name__, str(error)[:120], flush=True)
        return None

    def prepare(row, r2):
        """(what to ask the writer, the facts the text must hold) or the reason there is nothing to ask."""
        o, brand, kind, missing = json.loads(row["completion"]), kb.brand_by_id.get(row["meta"]["brand_id"]), row["meta"]["kind"], None
        name = parse_candidates(row["prompt"])[o["candidate_id"]]["name"] if o["candidate_id"] else brand["name"] if brand else ""
        if row["task"] == "strip" and kind != "not_a_medicine":
            p = brand or generic[row["meta"]["brand_id"]]  # the product's own facts, also when the answer is a refusal
            o = {"salts": p["salts"], "form": p["form"], "release": p["release"], "per": p["per"]}
            if kind == "composition_incomplete":
                missing, brand = r2.choice(p["salts"])["name"], None  # no brand: its name may carry the strength
        if kind == "ambiguous_product":
            line = rx_line(row["prompt"])
            _, dose = _find_freq(line)
            name = line[:dose.start()].strip() if dose else line
        ask, style, quality = household_ask(r2) if row["task"] == "strip" and kind == "not_a_medicine" else \
            label_ask(o, brand, r2, missing) if row["task"] == "strip" else line_ask(row, name, r2, kind == "ambiguous_product")
        return ask, {"o": o, "name": name, "missing": missing, "style": style, "noise": "smudged" if kind == "unreadable" else quality}

    def question(row, text, f):
        o, name, kind = f["o"], f["name"], row["meta"]["kind"]
        if kind == "not_a_medicine":
            return f"A pack says:\n<<<\n{text}\n>>>\nIs this a household, food or cosmetic product and not a medicine?"
        if f["missing"]:
            return f"A label says:\n<<<\n{text}\n>>>\nDoes this label name {f['missing']} and give no strength for it anywhere?"
        if kind == "ambiguous_product":
            return f"A prescription line says: {text}\nIs this line for \"{name}\", without any strength, form or word such as SR or Plus that is not in those " \
                   "quotes? Small spelling slips and the dose instructions do not count."
        if row["task"] == "rx":
            return f"A prescription line says: {text}\nIs this line for the medicine \"{name}\", with the same strength and the same words such as SR or Plus, " \
                   "allowing for a spelling slip?"
        return (f"A label says:\n<<<\n{text}\n>>>\nDoes this label state exactly these active ingredients and strengths, allowing for scanning mistakes in letters: "
                f"{facts(o)}" + (f", in each {o['per']}" if o["per"] else "") + f"? Is the product a "
                f"{o['release'].replace('_', ' ') + ' ' if o['release'] != 'plain' else ''}{o['form']}"
                + (", and not sustained release or enteric coated" if o["release"] == "plain" else "") + "? Preservatives and colours do not count.")

    def parts(text, n):
        """The answers of one call, cut at their '=== 3 ===' headings."""
        got = re.split(r"^\W*===\s*(\d+)\s*===\W*$", text or "", flags=re.M)
        found = {int(i): t.strip().strip("`").strip() for i, t in zip(got[1::2], got[2::2])}
        return [found.get(i + 1, "") for i in range(n)]

    def build(batch):
        writer, rows_, why, good = batch[0][1], [r for r, _, _ in batch], [None] * len(batch), []
        asks = [prepare(r, r2) for r, _, r2 in batch]
        texts = parts(say(writer, f"Here are {len(batch)} separate writing tasks. Start each answer with its own heading line, === 1 ===, === 2 === and so on, "
                          "and write nothing else between them. Make each one different in layout.\n\n"
                          + "\n\n".join(f"=== {i} ===\n{q}" for i, (q, _) in enumerate(asks, 1)), 30000), len(batch))
        for i, (row, text, (_, f)) in enumerate(zip(rows_, texts, asks)):
            why[i] = "no answer" if not text else "facts lost" if row["meta"]["kind"] != "not_a_medicine" and not kept(row, text, f["name"], f["o"], f["missing"]) else None
        ask = [i for i, w in enumerate(why) if w is None]
        said = say(a.judge, "Answer every question on its own line, as '1: yes' or '1: no', and write nothing else.\n\n"
                   + "\n\n".join(f"Question {i + 1}. {question(rows_[i], texts[i], asks[i][1])}" for i in ask), 8000) if ask else ""
        verdict = {int(i): v.lower() for i, v in re.findall(r"^\W*(?:question\s*)?(\d+)\W+(yes|no)\b", said or "", re.I | re.M)}
        for i in ask:
            row, text, f = rows_[i], texts[i], asks[i][1]
            if verdict.get(i + 1) != "yes":
                why[i] = "judge said no" if i + 1 in verdict else "no verdict"
                continue
            if row["meta"]["kind"] == "unreadable":
                text = gen_smudge(text, random.Random(row["id"]))
            prompt = strip_prompt(text) if row["task"] == "strip" else row["prompt"].replace(f"LINE: {rx_line(row['prompt'])}", f"LINE: {text}", 1)
            if row["task"] == "rx" and rx_line(prompt) != text:
                why[i] = "line not placed"
                continue
            why[i] = "kept"
            good.append({**row, "prompt": prompt, "meta": {**row["meta"], "writer": writer, "style": f["style"], "noise": f["noise"],
                                                           "lang": "hi-mixed" if re.search("[ऀ-ॿ]", text) else "en"}})
        return why, good

    jobs = [(r, a.writers[i // a.batch % len(a.writers)], random.Random(rng.random())) for i, r in enumerate(rows)]
    why, out, n = {}, [], 0
    with ThreadPoolExecutor(a.workers) as pool:
        for done in as_completed([pool.submit(build, jobs[i:i + a.batch]) for i in range(0, len(jobs), a.batch)]):  # a slow call holds nothing up
            reasons, good = done.result()
            for w in reasons:
                why[w] = why.get(w, 0) + 1
            out, n = out + good, n + len(reasons)
            print(n, why, f"{spent[0]:.3f} credits", {m: f"{len(t)} x {sum(t) / len(t):.0f}s" for m, t in took.items()}, failed, flush=True)
            if a.whole:
                write_jsonl(a.out + ".part.jsonl", out)
    tag = Path(a.out).name
    if a.whole:
        write_jsonl(a.out + ".jsonl", [{**r, "id": f"{tag}-{r['id']}"} for r in out])
    for half, part in () if a.whole else ((0, "_dev"), (1, "_test")):
        write_jsonl(a.out + part + ".jsonl", [{**r, "id": f"{tag}-{r['id']}"} for r in out[half::2]])
    Path(a.out + "_report.json").write_text(json.dumps({"asked": len(jobs), "outcome": why, "writers": a.writers, "judge": a.judge, "args": vars(a), "credits": round(spent[0], 4)}, indent=2))
    log("spend", kind="chat_completions", credits_from_usage=round(spent[0], 4), out=a.out, rows=len(out))
    print(why, f"{spent[0]:.3f} credits")


if __name__ == "__main__":
    main()
