"""The match key: two products are the same medicine only if the whole key is equal."""
from .normalize import canon_salt, canon_unit, strength_in_base

KEY_VERSION = "1"


def release_class(release):
    return "modified" if release == "modified" else "plain"


def _num(x):
    # Six places, not canon_number's four: 0.25 mcg is 0.00025 mg and must not round away.
    return f"{x:.6f}".rstrip("0").rstrip(".")


def _parts(salts):
    out = []
    for s in salts:
        value, unit = strength_in_base(float(s["strength"]), canon_unit(s["unit"]))
        out.append((canon_salt(s["name"]), f"{_num(value)}{unit}"))
    return sorted(out)


def salts_key(salts):
    return "+".join(f"{n}:{v}" for n, v in _parts(salts))


def names_key(salts):
    return "+".join(n for n, _ in _parts(salts))


def make_key(salts, form, release="plain", per=None):
    if not salts:
        return None
    return f"{salts_key(salts)}|{form}|{release_class(release)}|{per or '-'}"


def near_miss_reason(a, b):
    """First difference between two compositions (dicts with salts, form, release, per)."""
    if names_key(a["salts"]) != names_key(b["salts"]):
        return "salt_mismatch"
    if salts_key(a["salts"]) != salts_key(b["salts"]):
        return "strength_mismatch"
    if a["form"] != b["form"]:
        return "form_mismatch"
    if release_class(a["release"]) != release_class(b["release"]):
        return "release_mismatch"
    if (a["per"] or "-") != (b["per"] or "-"):
        return "per_mismatch"
    return None
