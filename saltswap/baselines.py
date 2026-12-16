"""A no-model baseline: a composition parser and a fuzzy brand matcher.

It is the honest "why not regex?" reference, so it applies every reading rule a careful author
of such a tool would (docs/05 section 2), and it stops where regex stops: damaged text.
"""
import re
from difflib import SequenceMatcher

from .kb import brand_family
from .normalize import (NUM_UNIT, detect_form, detect_per, detect_release, fold_digits,
                        parse_salt_list, split_chunks, strip_filler)
from .prompts import parse_candidates, rx_line, strip_text, task_of
from .retrieve import letters
from .schema import make_output
from .seeds import SMUDGE, name_numbers, name_variants, pin

_HEAD = re.compile(r"contains[^:\n]{0,40}:", re.I)
_STOP = re.compile(r"excipients|in a flavoured|q\.\s?s\.|\bcolou?rs?\b|\bdosage\b|\bstore\b|\bkeep\b|"
                   r"\bschedule\b|\bb\.\s?no|\bbatch\b|\bm\.?r\.?p|\bmfd|\bmfg|\bmanufactured\b|\bmarketed\b|"
                   r"खुराक|बच्चों|ठंडी", re.I)
_LINE_END_STRENGTH = re.compile(rf"({NUM_UNIT.pattern})\s*\n", re.I)

_PREFIX = re.compile(r"^\s*(tab|t|cap|c|syp|syr|susp|inj|drops|cream|oint|gel)(?:\.\s*|\s+)", re.I)
_PREFIX_FORM = {"tab": "tablet", "t": "tablet", "cap": "capsule", "c": "capsule", "syp": "syrup",
                "syr": "syrup", "susp": "suspension", "inj": "injection", "drops": "drops",
                "cream": "cream", "oint": "ointment", "gel": "gel"}

# Longest wordings first inside each entry; order matters (1-1-1 before 1-0-1 before 1-0-0).
_FREQ = [
    (None, r"\b([01])\s*-\s*([01])\s*-\s*([01])\b"),
    ("SOS", r"\bsos\b|if needed|when required|zaroorat|jarurat|ज़रूरत|जरूरत"),
    ("HS", r"\bhs\b|at bedtime|\bsote\b|\bsone\b|सोते|सोने"),
    ("TDS", r"\btds\b|\btid\b|three times|thrice|(?:\bdin mein |\bdin me )?\b(?:teen|3) baar|(?:दिन में )?(?:तीन|3) बार"),
    ("BD", r"\bbd\b|\bbid\b|twice|(?:\bdin mein |\bdin me )?\b(?:do|2) baar|(?:दिन में )?(?:दो|2) बार"),
    ("OD", r"\bod\b|once|(?:\bdin mein |\bdin me |\broz )?\bek baar|(?:दिन में )?एक बार"),
    ("1-1-1", r"subah\W+dopahar\W+shaam|सुबह\W+दोपहर\W+शाम"),
    ("1-0-1", r"(?:ek\s+)?subah\W+(?:ek\s+)?shaam|(?:एक\s+)?सुबह[\s-]+(?:एक\s+)?शाम"),
    ("0-0-1", r"(?:sirf\s+)?\braat\b|(?:सिर्फ़\s+)?रात"),
    ("1-0-0", r"(?:sirf\s+)?\bsubah\b|(?:सिर्फ़\s+)?सुबह"),
]
_FREQ = [(f, re.compile(p, re.I)) for f, p in _FREQ]
_DAYS = re.compile(r"(\d+)\s*(?:days?\b|d\b|din\b(?!\s+me)|दिन(?!\s*में))", re.I)


def isolate_composition(text):
    m = _HEAD.search(text)
    if not m:
        return None
    comp = text[m.end():]
    stop = _STOP.search(comp)
    comp = comp[:stop.start()] if stop else comp
    comp = _LINE_END_STRENGTH.sub(r"\1; ", comp + "\n")  # ingredients one per line
    return ", ".join(c for c in re.split(r"[,;]", comp) if "preservative" not in c.lower()).strip()


def _ingredient_chunks(comp):
    return [c for c in split_chunks(comp) if len(letters(strip_filler(c))) >= 3]


def rule_strip(prompt):
    text = fold_digits(strip_text(prompt) or "")
    comp = isolate_composition(text)
    if any(c in (comp if comp is not None else text) for c in SMUDGE):
        return make_output("refuse", "unreadable")
    if comp is None:
        return make_output("refuse", "not_a_medicine")
    salts = parse_salt_list(comp)
    if not salts or len(salts) < len(_ingredient_chunks(comp)):
        return make_output("refuse", "composition_incomplete")
    form = detect_form(text)
    return make_output("resolved", salts=salts, form=form, release=detect_release(text),
                       per=detect_per(text))


def _find_freq(line):
    for freq, rx in _FREQ:
        m = rx.search(line)
        if m:
            return (freq or "-".join(m.groups())), m
    return None, None


def parse_sig(line):
    line = fold_digits(line)
    freq, m = _find_freq(line)
    if not freq:
        return None
    days = _DAYS.search(line[:m.start()] + " " + line[m.end():])
    return {"freq": freq, "days": int(days.group(1)) if days else None}


def rule_rx(prompt, min_ratio=0.72):
    line, cands = fold_digits(rx_line(prompt) or ""), parse_candidates(prompt)
    sig = parse_sig(line)
    _, m = _find_freq(line)
    token = line[:m.start()] if m else line
    p = _PREFIX.match(token)
    hint = _PREFIX_FORM[p.group(1).lower()] if p else None
    token = token[p.end():] if p else token
    word = letters(brand_family(token))
    recs = [{"cid": cid, "name": c["name"], "comp": c["composition_text"], "form": detect_form(c["name"]),
             "family": letters(brand_family(c["name"]))} for cid, c in cands.items()]
    ratio = {r["family"]: SequenceMatcher(None, word, r["family"]).ratio() for r in recs}
    best = max(ratio.values(), default=0)
    if not word or best < min_ratio:
        return make_output("refuse", "no_candidate_match", sig=sig)
    pool = pin([r for r in recs if ratio[r["family"]] == best], name_numbers(token), hint,
               name_variants(token))
    if len(pool) != 1:
        return make_output("needs_clarification", "ambiguous_product", sig=sig)
    r = pool[0]
    per = detect_per(r["comp"]) or {"syrup": "5 ml", "suspension": "5 ml", "drops": "1 ml"}.get(r["form"])
    return make_output("resolved", candidate_id=r["cid"], salts=parse_salt_list(r["comp"]), form=r["form"],
                       release=detect_release(r["name"]), per=per, sig=sig)


def rule_predict(prompt):
    return {"strip": rule_strip, "rx": rule_rx}[task_of(prompt)](prompt)
