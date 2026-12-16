"""How the demo looks: a square-grid pattern, flat pictograms, big type with a Hindi line under it.

Colour has one meaning each: marigold = a salt read from the label, green = the Jan Aushadhi price,
coral = no answer. Every state also carries words, so nothing depends on colour.
"""
import random
from html import escape

TONES = ["#00463F", "#005A50", "#06695D", "#15776A", "#2C8878"]
SALT = ["#F5B81C", "#FFD97A", "#D9930A", "#FFE9B3", "#B87400"]
FORM = {"tablet": "tablet", "capsule": "capsule"}
RELEASE = {"plain": None, "modified": "slow release", "gastro_resistant": "gastro-resistant"}

CSS = """
.gradio-container{max-width:1120px!important;margin:0 auto!important}
.gradio-container .html-container{padding:0!important}
.ss{--ink:#10211E;--paper:#FBF8EF;--soft:#EFE9DA;--quiet:#4D5F5A;--teal:#005A50;--teal-ink:#005A50;--coral:#B23A17;
  --line:#D8D0BC;--ja:#146C43;color:var(--ink);font-size:17px;line-height:1.45}
.dark .ss{--ink:#F6F1E3;--paper:#10201D;--soft:#1A2E2A;--quiet:#B4C4BE;--teal:#15776A;--teal-ink:#7FD6C4;--coral:#FF9A7A;--line:#2E4641;--ja:#4CC38A}
.ss *{box-sizing:border-box}
.ss-hero{position:relative;overflow:hidden;border-radius:20px;background:#005A50;color:#FBF8EF;min-height:232px;
  display:flex;align-items:flex-end}
.ss-hero svg{position:absolute;inset:0;width:100%;height:100%}
.ss-hero div{position:relative;padding:28px 32px;background:linear-gradient(90deg,#00463F 55%,#00463F00);width:100%}
.ss-hero h1{font-size:clamp(44px,8vw,92px);font-weight:900;letter-spacing:-.045em;line-height:.9;margin:0;color:#FBF8EF}
.ss-hero p{margin:10px 0 0;font-size:20px;font-weight:600;max-width:32ch;color:#FBF8EF}
.ss-hero p[lang=hi]{font-weight:700;font-size:22px;margin-top:8px;color:#FFD97A}
.ss-banner{background:#FFD97A;color:#10211E;font-weight:700;padding:14px 20px;border-radius:12px}
.ss-card{background:var(--paper);border:1px solid var(--line);border-radius:20px;overflow:hidden}
.ss-top{display:grid;grid-template-columns:220px 1fr;gap:28px;padding:28px;align-items:center}
.ss-stage{position:relative;aspect-ratio:1;border-radius:50%;background:var(--teal);overflow:hidden}
.ss-stage svg{position:absolute;inset:0;width:100%;height:100%}
.ss-cover{animation:ss-open .9s cubic-bezier(.16,1,.3,1) .15s both}
.ss-scan{position:absolute;top:0;bottom:0;width:4px;background:#FBF8EF;left:100%;animation:ss-scan .9s cubic-bezier(.16,1,.3,1) .15s both}
@keyframes ss-open{from{clip-path:inset(0 0 0 0)}to{clip-path:inset(0 0 0 100%)}}
@keyframes ss-scan{from{left:0}to{left:100%}}
.ss h2{font-size:15px;font-weight:700;margin:0 0 10px;color:var(--quiet)}
.ss-salts{list-style:none;margin:0;padding:0}
.ss-salts li{display:flex;align-items:baseline;gap:12px;font-size:clamp(22px,3.4vw,34px);font-weight:800;letter-spacing:-.02em;line-height:1.15;padding:5px 0}
.ss-salts i{flex:none;width:16px;height:16px;border-radius:50%;border:2px solid var(--ink)}
.ss-salts b{margin-left:auto;font-weight:800;white-space:nowrap}
.ss-form{margin:12px 0 0;color:var(--quiet)}
.ss-big{font-size:clamp(28px,4.4vw,44px);font-weight:900;letter-spacing:-.03em;line-height:1.05;margin:0 0 8px;color:var(--coral)}
.ss-ledger{background:var(--soft);padding:24px 28px}
.ss-bar{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 16px;margin:0 0 16px}
.ss-bar span{font-weight:600}.ss-bar b{font-weight:800;font-variant-numeric:tabular-nums}
.ss-bar small{grid-column:1/-1;color:var(--quiet);font-size:15px}
.ss-track{grid-column:1/-1;height:18px;border-radius:9px;background:var(--line)}
.ss-fill{height:100%;border-radius:9px;min-width:18px;background:var(--quiet)}
.ss-fill.ja{background:var(--ja)}
.ss-diff{font-size:24px;font-weight:800;letter-spacing:-.02em;margin:4px 0 0}
.ss-note{margin:10px 0 0;color:var(--quiet);font-size:16px}
.ss-foot{color:var(--quiet);font-size:15px}
@media(max-width:640px){.ss-top{grid-template-columns:1fr;padding:20px;gap:18px}.ss-stage{width:150px}.ss-ledger{padding:20px}
  .ss-hero div{padding:22px 20px}}
@media(prefers-reduced-motion:reduce){.ss-cover,.ss-scan{animation:none}.ss-cover{display:none}.ss-scan{display:none}}
"""


def pattern(cols=14, rows=4, cell=80, seed=11):
    """Discs, half-discs and capsules on a square grid, five tones of one hue, each row shifted."""
    rng, out = random.Random(seed), []
    for r in range(rows):
        shift = rng.choice([0, cell // 2, -cell // 2])
        for c in range(-1, cols + 1):
            x, y, r0 = c * cell + shift, r * cell, cell / 2
            a, b = rng.sample(TONES, 2)
            out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{a}"/>')
            k = rng.randrange(6)
            if k == 0:
                out.append(f'<circle cx="{x + r0}" cy="{y + r0}" r="{r0}" fill="{b}"/>')
            elif k == 1:
                out.append(f'<path d="M{x} {y + cell}a{r0} {r0} 0 0 1 {cell} 0z" fill="{b}"/>')
            elif k == 2:
                out.append(f'<path d="M{x} {y}h{cell}a{cell} {cell} 0 0 1 -{cell} {cell}z" fill="{b}"/>')
            elif k == 3:
                out.append(f'<rect x="{x + 12}" y="{y + 26}" width="{cell - 24}" height="28" rx="14" fill="{b}"/>')
            elif k == 4:
                out += [f'<circle cx="{x + 20 + 40 * (i % 2)}" cy="{y + 20 + 40 * (i // 2)}" r="11" fill="{b}"/>' for i in range(4)]
    return (f'<svg viewBox="0 0 {cols * cell} {rows * cell}" preserveAspectRatio="xMidYMid slice" '
            f'aria-hidden="true">{"".join(out)}</svg>')


def hero(banner=None):
    warn = f'<p class="ss-banner" role="note">{escape(banner)}</p>' if banner else ""
    return (f'<div class="ss">{warn}<header class="ss-hero">{pattern()}<div><h1>SaltSwap</h1>'
            '<p>Reads the salts on a medicine label, or says why it cannot.</p>'
            '<p lang="hi">पत्ते पर लिखा साल्ट पढ़ता है।</p></div></header></div>')


def _pill(n, form):
    """The product as a pictogram. One band per salt; the plain cover wipes off behind the scan line."""
    n = max(n, 1)
    shape = ('<rect x="52" y="78" width="136" height="84" rx="42"/>' if form == "capsule" else
             '<path d="M120 46c34 44 48 66 48 88a48 48 0 0 1-96 0c0-22 14-44 48-88z"/>' if form in
             ("syrup", "suspension", "drops", "injection", "lotion") else
             '<rect x="62" y="62" width="116" height="116" rx="30"/>' if form in ("cream", "ointment", "gel") else
             '<circle cx="120" cy="120" r="66"/>')
    w = 140 / n
    bands = "".join(f'<rect x="{50 + i * w:.1f}" y="40" width="{w + .5:.1f}" height="160" fill="{SALT[i % 5]}"/>' for i in range(n))
    return shape, bands


def stage(n, form, read=True):
    shape, bands = _pill(n, form)
    clip = f'<defs><clipPath id="ss-shape">{shape}</clipPath></defs>'
    blank = f'<g fill="#FBF8EF">{shape}</g>'
    if not read:
        mark = '<path d="M98 98l44 44M142 98l-44 44" stroke="#B23A17" stroke-width="14" stroke-linecap="round"/>'
        return f'<div class="ss-stage"><svg viewBox="0 0 240 240" aria-hidden="true">{blank}{mark}</svg></div>'
    return (f'<div class="ss-stage"><svg viewBox="0 0 240 240" aria-hidden="true">{clip}<g clip-path="url(#ss-shape)">{bands}</g></svg>'
            f'<svg class="ss-cover" viewBox="0 0 240 240" aria-hidden="true"><rect width="240" height="240" fill="#005A50"/>{blank}</svg>'
            '<span class="ss-scan"></span></div>')


def refusal(reason):
    return ('<section class="ss"><div class="ss-card"><div class="ss-top">' + stage(0, None, read=False) +
            f'<div><p class="ss-big">No suggestion</p><p>SaltSwap stopped because {escape(reason)}.</p>'
            '<p class="ss-form">It shows no price when it is not sure of the composition.</p></div></div></div></section>')


def _bar(label, small, per_unit, unit, top, ja=False):
    width = max(2, round(100 * per_unit / top))
    return (f'<div class="ss-bar"><span>{escape(label)}</span><b>₹{per_unit:.2f} per {unit}</b>'
            f'<div class="ss-track"><div class="ss-fill{" ja" if ja else ""}" style="width:{width}%"></div></div>'
            f'<small>{escape(small)}</small></div>')


def answer(out, r):
    """A resolved composition and what the ledger found for it."""
    salts = "".join(f'<li><i style="background:{SALT[i % 5]}"></i>{escape(s["name"])}<b>{s["strength"]} {s["unit"]}</b></li>'
                    for i, s in enumerate(out["salts"]))
    form = ", ".join(x for x in (out["form"], RELEASE.get(out["release"]), out["per"] and f"per {out['per']}") if x)
    unit = ("tablet" if out["form"] == "tablet" else "capsule" if out["form"] == "capsule" else
            "g" if out["form"] in ("cream", "ointment", "gel") else "ml" if out["per"] else "unit")
    g, ref, led = r["ja_match"], r["reference_mrp_per_unit"], ""
    if g and r["saving_pct"] is not None:
        top = max(ref, g["mrp_per_unit"])
        led = (_bar("Median listed brand", "Same composition, all listed brands", ref, unit, top) +
               _bar("Jan Aushadhi", f"{g['name']}, code {g['drug_code']}, ₹{g['mrp']} for {g['unit_size']}", g["mrp_per_unit"], unit, top, True))
        p = r["saving_pct"]
        led += (f'<p class="ss-diff">{p:g}% lower per {unit}</p>' if p > 0 else
                f'<p class="ss-diff">Not lower: the generic costs {-p:g}% more per {unit}</p>' if p < 0 else '<p class="ss-diff">Same price</p>')
    elif g:
        led = f'<p>{escape(g["name"])}, code {escape(g["drug_code"])}, ₹{g["mrp"]} for {escape(g["unit_size"])}</p>'
        led += '<p class="ss-note">Pack sizes differ, so prices are not compared.</p>' if r["note"] == "pack_sizes_differ" else ""
    else:
        led = '<p>No Jan Aushadhi product is listed with exactly this composition.</p>'
        if r["near_miss"]:
            led += (f'<p class="ss-note">Nearest listed product, not offered: {escape(r["near_miss"]["name"])} '
                    f'({escape(r["near_miss"]["reason"].replace("_", " "))}).</p>')
    if r["note"] == "coating_check":
        led += '<p class="ss-note">Coating is not confirmed as the same. Ask the pharmacist.</p>'
    if r["cheapest_brand"]:
        b = r["cheapest_brand"]
        led += f'<p class="ss-note">Lowest listed brand price: {escape(b["name"])}, ₹{b["mrp_per_unit"]:.2f} per {unit}.</p>'
    return (f'<section class="ss"><div class="ss-card"><div class="ss-top">{stage(len(out["salts"]), out["form"])}'
            f'<div><h2>Read from the label</h2><ul class="ss-salts">{salts}</ul><p class="ss-form">{escape(form)}</p></div></div>'
            f'<div class="ss-ledger"><h2>Same composition on the price lists</h2>{led}</div></div></section>')
