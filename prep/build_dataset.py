"""Build data/clean/entries.jsonl from myScheme records plus the curated legal aid, helpline and civic files.

python prep/build_dataset.py
"""
import ast
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.states import CITIES, normalize  # noqa: E402
from prep.rules import derive_docs, derive_rules  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "schemes")
CLEAN = os.path.join(ROOT, "data", "clean")
CURATED = ["legal_aid.jsonl", "helplines.jsonl", "civic.jsonl"]
INDIVIDUAL = {"individual", "family", "farmers", "beekeepers and farmers", "individual and organization",
              "organization / individual", "individual/institution", "community"}
# Same service from two sources: keep the entry with the official helpline number.
SUPERSEDED = {"scheme:mjpjay": "civic:maha-mjpjay-health"}
FIELDS = ["id", "kind", "name_en", "name_hi", "summary_en", "summary_hi", "benefits_en", "eligibility_en",
          "eligibility_hi", "how_to_en", "application_mode", "number", "alt_numbers", "hours", "jurisdiction",
          "department", "benefit_type", "for_individuals", "category", "official_url", "source_url",
          "source_name", "licence", "verified", "retrieved_on", "note", "state", "city", "categories", "tags",
          "rules", "docs", "benefits_hi", "how_to_hi"]


def md_to_text(s, limit=None):
    if not s:
        return None
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = html.unescape(html.unescape(s)).replace("\xa0", " ")
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: m.group(1) if m.group(1).strip() == m.group(2) else f"{m.group(1)} ({m.group(2)})", s)
    s = re.sub(r"\\([_*\[\]()#>-])", r"\1", s)
    s = re.sub(r"^\s*>\s?", "", s, flags=re.M)
    s = re.sub(r"\*\*\*?|__|_\*|\*_", "", s)
    s = re.sub(r"(?:(?<=\s)|^)\*+(?=\s|$)", "", s, flags=re.M)
    s = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "• ", s, flags=re.M)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{2,}", "\n", s).strip()
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0] + " …"
    return s or None


def scheme_entry(en, hi):
    slug = en["slug"]
    sf = (en.get("schemeFor") or "").strip().lower()
    state = None if (en.get("level") or "").lower() == "central" else normalize(en.get("state"))
    if (en.get("level") or "").lower() != "central" and not state:
        print(f"warning: unknown state {en.get('state')!r} for {slug}")
    juris = state or "national"
    return {
        "id": f"scheme:{slug}", "kind": "scheme",
        "name_en": en["name"].strip(), "name_hi": hi["name"].strip() if hi and hi.get("name") else None,
        "summary_en": md_to_text(en.get("briefDescription")),
        "summary_hi": md_to_text(hi.get("briefDescription")) if hi else None,
        "benefits_en": md_to_text(en.get("benefitsMd"), 900),
        "eligibility_en": md_to_text(en.get("eligibilityMd"), 900),
        "eligibility_hi": md_to_text(hi.get("eligibilityMd"), 900) if hi else None,
        "how_to_en": md_to_text(en.get("applicationMd"), 900),
        "benefits_hi": md_to_text(hi.get("benefitsMd"), 900) if hi else None,
        "how_to_hi": md_to_text(hi.get("applicationMd"), 900) if hi else None,
        "application_mode": (en.get("applicationMode") or None),
        "number": None, "alt_numbers": [], "hours": None,
        "jurisdiction": juris, "department": en.get("nodalDept"),
        "benefit_type": en.get("benefitType"),
        "for_individuals": sf in INDIVIDUAL,
        "category": en.get("schemeFor"),
        "official_url": f"https://www.myscheme.gov.in/schemes/{slug}",
        "source_url": f"https://www.myscheme.gov.in/schemes/{slug}",
        "source_name": "myScheme, Government of India",
        "licence": "myScheme content, reproduced accurately with the source acknowledged",
        "verified": None, "retrieved_on": en.get("fetchedAt"), "note": None,
        "references": _refs(en.get("references")),
        "state": state, "city": None,
        "categories": en.get("categories") or [], "tags": (en.get("tags") or [])[:12],
        "rules": derive_rules(en["name"], en.get("briefDescription"), md_to_text(en.get("eligibilityMd"))),
        "docs": derive_docs(md_to_text(en.get("applicationMd")), md_to_text(en.get("eligibilityMd"))),
    }


def _refs(r):
    if isinstance(r, list):
        return r
    try:
        v = ast.literal_eval(r) if r else []
        return v if isinstance(v, list) else []
    except (ValueError, SyntaxError):
        return []


def main():
    entries = []
    for f in sorted(os.listdir(os.path.join(RAW, "en"))):
        en = json.load(open(os.path.join(RAW, "en", f), encoding="utf-8"))
        hp = os.path.join(RAW, "hi", f)
        hi = json.load(open(hp, encoding="utf-8")) if os.path.exists(hp) else None
        entries.append(scheme_entry(en, hi))
    counts = {"scheme": len(entries)}
    for name in CURATED:
        p = os.path.join(CLEAN, name)
        if not os.path.exists(p):
            print(f"warning: {name} missing, skipped")
            continue
        for i, line in enumerate(open(p, encoding="utf-8"), 1):
            if not line.strip():
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError as ex:
                sys.exit(f"{name}:{i}: bad JSON: {ex}")
            e = {k: e.get(k) for k in FIELDS} | {"alt_numbers": e.get("alt_numbers") or []}
            j = (e.get("jurisdiction") or "national").lower()
            e["city"] = j if j in CITIES else None
            e["state"] = CITIES.get(j) or normalize(j)
            if j != "national" and not e["state"]:
                sys.exit(f"{name}:{i}: unknown jurisdiction {j!r}")
            e["jurisdiction"] = e["city"] or e["state"] or "national"
            e["categories"] = e.get("categories") or []
            e["tags"] = e.get("tags") or []
            e["rules"] = e.get("rules") or {}
            e["docs"] = e.get("docs") or []
            if e.get("for_individuals") is None:
                e["for_individuals"] = True
            entries.append(e)
            counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    have = {e["id"] for e in entries}
    entries = [e for e in entries if not (e["id"] in SUPERSEDED and SUPERSEDED[e["id"]] in have)]
    counts = {}
    for e in entries:
        counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    ids = [e["id"] for e in entries]
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        sys.exit(f"duplicate ids: {sorted(dup)[:10]}")
    out = os.path.join(CLEAN, "entries.jsonl")
    with open(out, "w", encoding="utf-8") as fh:
        for e in entries:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"wrote {len(entries)} entries to {out}: {counts}")


if __name__ == "__main__":
    main()
