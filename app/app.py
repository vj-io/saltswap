"""SaltSwap demo: label text -> composition JSON from the model -> prices from the ledger.

Nothing a visitor types is stored or logged. Cached mode needs no GPU.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from saltswap.kb import KB  # noqa: E402
from saltswap.ledger import lookup  # noqa: E402
from saltswap.prompts import strip_prompt, strip_text  # noqa: E402
from saltswap.schema import extract_json, validate  # noqa: E402

REAL_KB, CACHE = ROOT / "data/kb/kb.json", ROOT / "app/cached_examples.json"
ADAPTER = os.environ.get("SALTSWAP_ADAPTER")
BANNER = "## ⚠️ Prices and product codes below are invented test data"
WHY = {"composition_incomplete": "the printed composition is incomplete", "unreadable": "the text is not readable",
       "not_a_medicine": "this is not a medicine label", None: "the answer was not in the agreed format"}


def load_kb():
    """Returns (kb, is_real)."""
    if REAL_KB.exists():
        return KB.load(REAL_KB), True
    return KB.build(ROOT / "fixtures/brands_fixture.csv", ROOT / "fixtures/generics_fixture.csv"), False


def notice(kb, real):
    prices = (f"Prices come from public lists dated {kb.meta['built_at']} and may have changed." if real
              else "Prices here are invented test data.")
    return ("Information only, not medical advice. Check with your doctor or pharmacist before changing any "
            f"medicine. {prices} What you paste here is not stored.")


def ledger_view(kb, raw):
    """Markdown for the ledger panel. Anything but a valid resolved answer gives no suggestion."""
    out = extract_json(raw or "")
    if out is None or validate(out):
        return f"**No suggestion:** {WHY[None]}."
    if out["decision"] != "resolved":
        return f"**No suggestion:** {WHY.get(out['reason'], out['reason'])}."
    r, rows = lookup(kb, out), []
    if r["ja_match"]:
        g = r["ja_match"]
        rows.append(("Jan Aushadhi product, same composition",
                     f"{g['name']} (code {g['drug_code']}), ₹{g['mrp']} for {g['unit_size']}"))
        if r["saving_pct"] is not None:
            rows.append(("Difference per unit against the median listed brand", f"{r['saving_pct']}%"))
    else:
        rows.append(("Jan Aushadhi product, same composition", "none listed"))
        if r["near_miss"]:
            rows.append(("Nearest listed product, **not offered**",
                         f"{r['near_miss']['name']}: {r['near_miss']['reason'].replace('_', ' ')}"))
    if r["cheapest_brand"]:
        rows.append(("Lowest listed brand price", f"{r['cheapest_brand']['name']}, ₹{r['cheapest_brand']['mrp']}"))
    md = "\n".join(["| | |", "|---|---|"] + [f"| {a} | {b} |" for a, b in rows])
    if r["note"] == "coating_check":
        md += "\n\nCoating is not confirmed as the same. Ask the pharmacist."
    return md


def main():
    import gradio as gr
    kb, real = load_kb()
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    live = None
    if ADAPTER:
        from hf_model import generate, load
        live = load("Qwen/Qwen3.5-4B", ADAPTER)

    def run(text):
        prompt = strip_prompt(text)
        hit = cache.get(prompt, {})
        raw = generate(*live, [[{"role": "user", "content": prompt}]])[0] if live else hit.get("saltswap")
        if raw is None:
            return "", "", "This page runs on saved answers. Pick one of the examples."
        return raw, hit.get("base", "No saved base-model answer for this text."), ledger_view(kb, raw)

    with gr.Blocks(title="SaltSwap", analytics_enabled=False) as demo:
        gr.Markdown("# SaltSwap\nReads the composition from medicine label text, or says why it cannot.")
        if not real:
            gr.Markdown(BANNER)
        box = gr.Textbox(label="Label text", lines=5)
        go = gr.Button("Read label", variant="primary")
        ledger = gr.Markdown()
        with gr.Row():
            tuned = gr.Textbox(label="SaltSwap", lines=6)
            base = gr.Textbox(label="Base model, same prompt", lines=6)
        if cache:
            gr.Examples([strip_text(p) for p in cache if strip_text(p)], box)
        gr.Markdown(notice(kb, real))
        go.click(run, box, [tuned, base, ledger], api_name=False)
    demo.launch()


if __name__ == "__main__":
    main()
