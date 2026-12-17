"""Validate eval/questions_india.jsonl.

Run from anywhere:  python3 -I eval/check_questions.py [path/to/questions.jsonl]
Checks: every line parses with the exact field set, every gold/also_ok id exists in
data/clean/entries.jsonl, every state slug is in data/states.json, qids are unique,
and the part counts are 80 (S..) / 20 (H..) / 10 (Y..). Exits 1 on any failure.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QFILE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "eval" / "questions_india.jsonl"
FIELDS = ["qid", "need", "kind", "language", "text", "gold", "also_ok", "emergency", "state"]
KINDS = {"scheme", "legal", "helpline", "civic", "no_match"}
LANGS = {"English", "Hindi", "Marathi", "Tamil", "Hinglish"}
SUFFIX = {"EN": "English", "HI": "Hindi", "MA": "Marathi", "TA": "Tamil", "HG": "Hinglish"}

entries = {}
with open(ROOT / "data" / "clean" / "entries.jsonl", encoding="utf-8") as f:
    for line in f:
        e = json.loads(line)
        entries[e["id"]] = e
states = {s["slug"] for s in json.load(open(ROOT / "data" / "states.json", encoding="utf-8"))}

errors = []
rows = []
with open(QFILE, encoding="utf-8") as f:
    for n, line in enumerate(f, 1):
        try:
            r = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {n}: does not parse ({exc})")
            continue
        rows.append(r)
        q = r.get("qid", f"line {n}")
        if list(r.keys()) != FIELDS:
            errors.append(f"{q}: fields {list(r.keys())} != {FIELDS}")
        if r.get("kind") not in KINDS:
            errors.append(f"{q}: bad kind {r.get('kind')!r}")
        if r.get("language") not in LANGS:
            errors.append(f"{q}: bad language {r.get('language')!r}")
        if not str(r.get("text", "")).strip():
            errors.append(f"{q}: empty text")
        if r.get("emergency") is not False:
            errors.append(f"{q}: emergency should be false")
        if r.get("state") not in states:
            errors.append(f"{q}: unknown state slug {r.get('state')!r}")
        for key in ("gold", "also_ok"):
            for i in r.get(key, []):
                if i not in entries:
                    errors.append(f"{q}: {key} id {i!r} not in entries.jsonl")
        overlap = set(r.get("gold", [])) & set(r.get("also_ok", []))
        if overlap:
            errors.append(f"{q}: ids in both gold and also_ok: {sorted(overlap)}")
        if r.get("kind") == "no_match":
            if r.get("gold") or r.get("also_ok"):
                errors.append(f"{q}: no_match line must have empty gold and also_ok")
        elif not r.get("gold"):
            errors.append(f"{q}: empty gold on a {r.get('kind')} line")
        if "-" in q and SUFFIX.get(q.split("-")[1]) != r.get("language"):
            errors.append(f"{q}: suffix does not match language {r.get('language')}")
        # State needs: gold must be for that state, or national.
        if q.startswith("S"):
            for i in r.get("gold", []):
                j = entries.get(i, {}).get("jurisdiction")
                if j not in (r.get("state"), "national"):
                    errors.append(f"{q}: gold {i} jurisdiction {j!r} != state {r.get('state')!r}")

dups = [q for q, c in Counter(r.get("qid") for r in rows).items() if c > 1]
if dups:
    errors.append(f"duplicate qids: {dups}")
parts = Counter(str(r.get("qid", "?"))[0] for r in rows)
want = {"S": 80, "P": 20, "Y": 10}
for p, c in want.items():
    if parts.get(p, 0) != c:
        errors.append(f"part {p}: {parts.get(p, 0)} lines, expected {c}")
if set(parts) - set(want):
    errors.append(f"unexpected qid prefixes: {sorted(set(parts) - set(want))}")
s_states = {r["state"] for r in rows if str(r.get("qid", "")).startswith("S")}
if "maharashtra" in s_states or len(s_states) < 12:
    errors.append(f"part S states: {sorted(s_states)} (need >= 12, no maharashtra)")

print(f"{QFILE.name}: {len(rows)} lines, parts {dict(sorted(parts.items()))}")
print("kinds:", dict(Counter(r.get("kind") for r in rows)))
print("languages:", dict(Counter(r.get("language") for r in rows)))
print(f"part S states ({len(s_states)}):", ", ".join(sorted(s_states)))
if errors:
    print(f"FAIL: {len(errors)} problem(s)")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("OK: all checks passed")
