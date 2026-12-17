"""States and union territories: one slug per state, name lookup and plain-text detection in a question."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATES = json.load(open(os.path.join(ROOT, "data", "states.json"), encoding="utf-8"))
BY_SLUG = {s["slug"]: s for s in STATES}
CITIES = {"mumbai": "maharashtra"}  # city-level jurisdictions and their state

_NAMES = {}
for s in STATES:
    for n in [s["slug"], s["en"], s["hi"], *s["aliases"]]:
        _NAMES[n.lower().strip()] = s["slug"]


def normalize(name):
    """'Tamil Nadu', 'tamil-nadu', 'jammu & kashmir' -> slug; None for national/unknown."""
    if not name:
        return None
    n = name.lower().strip()
    if n in ("national", "central", "india", "all"):
        return None
    if n in CITIES:
        return CITIES[n]
    return _NAMES.get(n) or _NAMES.get(n.replace("-", " ")) or _NAMES.get(n.replace(" ", "-"))


_LATIN = sorted((n for n in _NAMES if re.fullmatch(r"[a-z0-9 .&-]+", n) and len(n) >= 3), key=len, reverse=True)
_LATIN_RE = re.compile(r"(?<![a-z])(" + "|".join(re.escape(n) for n in _LATIN) + r")(?![a-z])")
_OTHER = sorted((n for n in _NAMES if n not in _LATIN and not re.fullmatch(r"[a-z0-9 .&-]+", n)), key=len, reverse=True)


# Bank names that contain a state name but say nothing about where the person lives.
_NOT_PLACES = re.compile(r"punjab (?:national|&|and) (?:bank|sind)|bank of maharashtra|andhra bank|karnataka bank|"
                         r"kerala gramin|tamilnad mercantile|uttar bihar gramin|bengal chemicals")
# Whole words only, so "यूपीआई" (UPI) is not Uttar Pradesh and "असमर्थ" (unable) is not Assam; common Hindi and
# Marathi case endings may follow the name ("मुंबईत", "महाराष्ट्रात", "बिहार में").
_SUFFIX = r"(?:त|ात|मध्ये|मधील|मधे|च्या|चा|ची|चे|ला|ले|में|मे|का|की|के|ने|ही|तील|ातील)?"
_OTHER_RE = [(n, re.compile(r"(?<![\u0900-\u0DFF])" + re.escape(n) + _SUFFIX + r"(?![\u0900-\u0DFF])")) for n in _OTHER]


def find_in_query(q):
    """Return the slug of a state named in the question (plain string match on whole words), else None."""
    low = _NOT_PLACES.sub(" ", (q or "").lower())
    m = _LATIN_RE.search(low)
    if m:
        return _NAMES[m.group(1)]
    for n, rx in _OTHER_RE:
        if rx.search(low):
            return _NAMES[n]
    return None
