"""Candidate retrieval for prescription lines. Simple on purpose; the interface is what matters."""
import re
from collections import defaultdict
from difflib import SequenceMatcher

_PREFIX = re.compile(r"^\s*(?:tablets?|tabs?|capsules?|caps?|syp|syr|syrup|susp|inj|injection|"
                     r"drops?|oint|cream|gel|t|c)(?:\.\s*|\s+)", re.I)


def letters(s):
    return re.sub(r"[^a-z]", "", s.lower())


class Retriever:
    def __init__(self, kb):
        self.kb = kb
        self.by_head = defaultdict(list)
        for fam in kb.brands_by_family:
            if len(letters(fam)) >= 2:
                self.by_head[letters(fam)[:2]].append(fam)

    def candidates(self, line, k=5):
        words = [letters(w) for w in _PREFIX.sub("", line).split()[:2]]
        tokens = {words[0], "".join(words)} if words else set()
        tokens = {t for t in tokens if len(t) >= 2}
        if not tokens:
            return []
        scored = []
        for head in {t[:2] for t in tokens}:
            for fam in self.by_head.get(head, []):
                ratio = max(SequenceMatcher(None, t, letters(fam)).ratio() for t in tokens)
                if ratio >= 0.5:
                    scored.append((-ratio, fam))
        out = []
        for _, fam in sorted(set(scored)):
            for b in sorted(self.kb.brands_by_family[fam], key=lambda b: b["name"]):
                if not b["discontinued"]:
                    out.append(b)
            if len(out) >= k:
                break
        return [(f"C{i}", b) for i, b in enumerate(out[:k], 1)]
