"""Code checks around the model: its own system, always reported beside the model alone.

1. A prescription answer names a candidate, so the composition is read from that candidate's own line.
2. A clean label whose ingredients are all on the public lists is read by the rules, not the model.
"""
import re

from .baselines import _PREFIX, _find_freq, isolate_composition, rule_predict
from .normalize import detect_form, detect_per, detect_release, fold_digits, parse_salt_list
from .prompts import parse_candidates, rx_line, strip_text, task_of
from .schema import make_output
from .seeds import VARIANTS, is_subsequence

LIQUID = {"syrup", "suspension", "drops"}
OPENING = set("""film coated uncoated enteric gastro resistant sustained extended prolonged controlled modified delayed release
dispersible chewable hard soft gelatin tablet capsule vial ampoule sachet ml g of suspension syrup""".split())
_STRENGTH = re.compile(r"\d+(?:[./]\d+)*|(?<![a-z])(?:mg|mcg|gm|g|ml|iu)(?![a-z])|%", re.I)
_FORM_WORDS = re.compile(r"\b(?:tablets?|capsules?|syrups?|suspensions?|injections?|drops?|creams?|ointments?|gels?|lotions?|"
                         r"inhalers?|powders?|oral|dry|dt|md|soft|gelatin|eye|ear)\b", re.I)


def known_names(kb):
    return {s["name"] for group in (kb.brands, kb.generics) for p in group for s in p["salts"]}


def certain(rule, names, text):
    """The rules read every field of a clean label: each ingredient is a listed one, no other listed ingredient
    stands in the composition, and the volume comes from the line that opens it ("Each 5 ml contains")."""
    text = fold_digits(text or "")
    comp = (isolate_composition(text) or "").lower()
    if rule["decision"] != "resolved" or rule["form"] == "other" or not all(s["name"] in names for s in rule["salts"]):
        return False
    read = {s["name"] for s in rule["salts"]}
    if any(n in comp and not any(n in r for r in read) for n in names if len(n) > 5):
        return False
    opening = re.search(r"each([^:\n]{0,60})contains", text, re.I)
    words = set(re.findall(r"[^\W\d][\w]*", opening.group(1).lower())) if opening else {"missing"}
    if not words <= OPENING:  # a damaged "sustaincd release" would be read as a plain tablet
        return False
    volume = bool(words & {"ml", "g"})
    return "(as" not in comp and volume == (rule["per"] is not None) and (volume or rule["form"] not in LIQUID)


def from_candidate(prompt, out):
    """The same answer with the composition taken from the chosen candidate's own line."""
    c = parse_candidates(prompt).get(out["candidate_id"])
    salts = parse_salt_list(c["composition_text"]) if c else []
    if not salts:
        return make_output("refuse", "no_candidate_match", sig=out["sig"])
    form = detect_form(c["name"])
    form = out["form"] if form == "other" else form
    per = detect_per(c["composition_text"]) or {"syrup": "5 ml", "suspension": "5 ml", "drops": "1 ml"}.get(form)
    release = detect_release(c["name"])
    return make_output("resolved", candidate_id=out["candidate_id"], salts=salts, form=form,
                       release=out["release"] if release == "plain" else release, per=per, sig=out["sig"])


def _name_words(text):
    """(letters of the brand itself, its variant words such as SR or Plus), strengths and form words left out."""
    words = re.findall(r"[a-z]+", _STRENGTH.sub(" ", _FORM_WORDS.sub(" ", text)).lower())
    return "".join(w for w in words if w not in VARIANTS), {w for w in words if w in VARIANTS}


def brand_fits(line, candidate_name):
    """The written brand is this candidate's: the same letters, a shortened form of them, or two neighbours
    swapped. Any other letter points at a different medicine, however close it looks."""
    line = fold_digits(line or "")
    _, dose = _find_freq(line)
    token = line[:dose.start()] if dose and dose.start() > 2 else line
    p, (name, variants) = _PREFIX.match(token), _name_words(candidate_name)
    for text in (token[p.end():], token) if p else (token,):  # "T Rosu" may be a tablet of Rosu or the brand T-Rosu
        word, said = _name_words(text)
        if not name or not said <= variants:
            continue
        forms = {word} | {word[:-len(v)] for v in variants if word.endswith(v)}  # "TricareSR" is Tricare SR
        forms |= {w[:i] + w[i + 1] + w[i] + w[i + 2:] for w in set(forms) for i in range(len(w) - 1)}
        if any(w and w[0] == name[0] and is_subsequence(w, name) for w in forms):
            return True
    return False


def checked(prompt, out, names):
    """The model's answer after the checks; `out` is its parsed answer, or None when it was not valid."""
    if task_of(prompt) == "strip":
        rule = rule_predict(prompt)
        return rule if certain(rule, names, strip_text(prompt)) else out
    if out is None or out["decision"] != "resolved":
        return out
    chosen = parse_candidates(prompt).get(out["candidate_id"])
    if not chosen or not brand_fits(rx_line(prompt), chosen["name"]):
        return make_output("refuse", "no_candidate_match", sig=out["sig"])
    return from_candidate(prompt, out)
