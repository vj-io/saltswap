"""Prompt formats v1 and the parsers the gate and the rules baseline use."""
import re

PROMPT_VERSION = "1"

STRIP_HEADER = "[SaltSwap v1 | task=strip]"
RX_HEADER = "[SaltSwap v1 | task=rx]"
STRIP_INSTRUCTION = ("Read the medicine label text. Return one JSON object with the exact "
                     "composition. If it cannot be read reliably, refuse.")
RX_INSTRUCTION = ("Resolve the prescription line to exactly one candidate. If the line does not pin "
                  "down one candidate, ask for clarification or refuse. Return one JSON object.")

FEW_SHOT_NOTE = """You read Indian medicine text and answer with one minified JSON object and nothing else.
Keys, in this order: decision, reason, candidate_id, salts, form, release, per, sig.
- decision: "resolved", "needs_clarification" or "refuse".
- reason: null when resolved; "ambiguous_product" for needs_clarification; for refuse one of "no_candidate_match", "not_a_medicine", "unreadable", "composition_incomplete".
- candidate_id: for task=rx when resolved, the id of the chosen candidate such as "C2"; otherwise null.
- salts: list of {"name","strength","unit"} sorted by name; empty unless resolved. name is the active ingredient in lower case without its salt form ("Pantoprazole Sodium eq. to Pantoprazole 40 mg" is pantoprazole, 40, mg). strength is a number. unit is one of mcg, mg, g, iu, ml, %. Copy the unit as printed; do not convert. Leave out preservatives, colours and excipients.
- form: one of suspension, syrup, drops, injection, ointment, cream, gel, lotion, inhaler, powder, capsule, tablet, other; null unless resolved.
- release: "plain", "modified" (sustained, extended, prolonged, controlled; SR, ER, XR, CR, MR, PR) or "gastro_resistant" (enteric coated, gastro-resistant, delayed release); null unless resolved.
- per: the volume or weight the strength refers to for liquids and semisolids, such as "5 ml"; otherwise null. Use "5 ml" for a syrup or suspension and "1 ml" for drops when none is stated.
- sig: for task=rx, {"freq","days"} copied from the line; freq is like "1-0-0" or one of OD, BD, TDS, HS, SOS; days is an integer or null. null for task=strip and when the line is not a medicine.
Refuse when an ingredient has no strength (composition_incomplete), when digits are destroyed (unreadable), when the text is not a medicine (not_a_medicine), or when the named brand is not among the candidates (no_candidate_match). If several candidates fit the line, use needs_clarification.
Never output a price, a product code or a saving."""


def strip_prompt(text):
    return f"{STRIP_HEADER}\n{STRIP_INSTRUCTION}\nTEXT:\n<<<\n{text}\n>>>"


def candidate_line(cid, brand):
    return f"{cid} | {brand['name']} | {brand['manufacturer']} | {brand['composition_text']}"


def rx_prompt(line, candidates):
    block = "\n".join(candidate_line(cid, b) for cid, b in candidates)
    return f"{RX_HEADER}\n{RX_INSTRUCTION}\nLINE: {line}\nCANDIDATES:\n{block}"


def task_of(prompt):
    head = prompt.lstrip().split("\n", 1)[0].strip()
    return {STRIP_HEADER: "strip", RX_HEADER: "rx"}.get(head)


def candidate_block(prompt):
    parts = re.split(r"^CANDIDATES:[ \t]*$", prompt, maxsplit=1, flags=re.M)
    return parts[1].strip() if len(parts) == 2 else ""


def parse_candidates(prompt):
    out = {}
    for line in candidate_block(prompt).split("\n"):
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 4 and re.fullmatch(r"C\d+", parts[0]):
            out[parts[0]] = dict(zip(("name", "manufacturer", "composition_text"), parts[1:]))
    return out


def strip_text(prompt):
    m = re.search(r"<<<\n(.*)\n>>>", prompt, re.S)
    return m.group(1) if m else None


def rx_line(prompt):
    m = re.search(r"^LINE:[ \t]*(.*)$", prompt, re.M)
    return m.group(1).strip() if m else None
