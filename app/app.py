"""SaltSwap demo: label text -> composition JSON from the model -> checks against the label -> prices from the ledger.

Nothing a visitor types is stored or logged. Cached mode needs no GPU.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "app")]
import look  # noqa: E402
from saltswap.checked import checked3, known_brands, known_names, lookup_names, parsed  # noqa: E402
from saltswap.kb import KB  # noqa: E402
from saltswap.ledger import lookup  # noqa: E402
from saltswap.prompts import strip_prompt, strip_text  # noqa: E402

REAL_KB, CACHE = ROOT / "data/kb/kb.json", ROOT / "app/cached_examples.json"
ADAPTER = os.environ.get("SALTSWAP_ADAPTER")
BANNER = "Prices and product codes below are invented test data."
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


def ledger_view(kb, prompt, raw):
    """HTML for the answer panel: the model's answer after the checks. Anything but a valid resolved answer gives no suggestion."""
    names = known_names(kb)
    out = checked3(prompt, parsed(raw or ""), names, lookup_names(names), known_brands(kb))
    if out is None:
        return look.refusal(WHY[None])
    if out["decision"] != "resolved":
        return look.refusal(WHY.get(out["reason"], out["reason"].replace("_", " ")))
    return look.answer(out, lookup(kb, out))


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
            return "", "", '<p class="ss">This page runs on saved answers. Pick one of the examples.</p>'
        return raw, hit.get("base", "No saved base-model answer for this text."), ledger_view(kb, prompt, raw)

    font = gr.themes.GoogleFont
    theme = gr.themes.Base(primary_hue="teal", neutral_hue="stone", text_size="lg", radius_size="lg",
                           font=[font("Inter Tight", [400, 600, 700, 800, 900]), font("Mukta", [700, 800]), "sans-serif"],
                           font_mono=[font("DM Mono"), "monospace"]).set(
        body_background_fill="#F4EFE2", body_background_fill_dark="#0A1614",
        block_background_fill="#FBF8EF", block_background_fill_dark="#10201D",
        input_background_fill="#FFFFFF", input_background_fill_dark="#0A1614",
        border_color_primary="#D8D0BC", border_color_primary_dark="#2E4641",
        button_primary_background_fill="#005A50", button_primary_background_fill_dark="#15776A",
        button_primary_background_fill_hover="#00463F", button_primary_background_fill_hover_dark="#005A50",
        button_primary_text_color="#FBF8EF", button_primary_text_color_dark="#FBF8EF")
    with gr.Blocks(title="SaltSwap", analytics_enabled=False) as demo:
        gr.HTML(look.hero(None if real else BANNER), padding=False)
        box = gr.Textbox(label="Text from the strip or bottle", lines=5)
        go = gr.Button("Read label", variant="primary", size="lg")
        panel = gr.HTML(padding=False)
        examples = gr.Column()
        with gr.Accordion("What each model returned, before the checks", open=False), gr.Row():
            tuned = gr.Textbox(label="SaltSwap", lines=6)
            base = gr.Textbox(label="Base model, given six worked examples", lines=6)
        if cache:
            with examples:
                gr.Examples([strip_text(p) for p in cache if strip_text(p)], box, [tuned, base, panel], run,
                            run_on_click=True, cache_examples=False, label="Pick a label to read. The text is generated, not copied from real packs.")
        gr.HTML(f'<p class="ss ss-foot">{notice(kb, real)}</p>', padding=False)
        go.click(run, box, [tuned, base, panel], api_name=False)
    demo.launch(theme=theme, css=look.CSS)


if __name__ == "__main__":
    main()
