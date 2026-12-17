"""Fetch all myScheme scheme records (central and every state) from the public mirror.

Source: github.com/rmunna/sarkar-sahay, data/schemes/_detail (English) and _detail_hi (Hindi),
a mirror of myScheme (https://www.myscheme.gov.in). Only myScheme's own fields are kept, plus the
category and tag labels myScheme gives each scheme (data/schemes/myscheme.json in the mirror).

python prep/fetch_schemes.py            -> data/raw/schemes/{en,hi}/<slug>.json + data/raw/schemes/SOURCE.txt
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import date

REPO = "https://github.com/rmunna/sarkar-sahay"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "raw", "schemes")


FIELDS = ["slug", "name", "shortTitle", "level", "state", "nodalDept", "schemeFor", "targetBeneficiaries",
          "benefitType", "briefDescription", "descriptionMd", "benefitsMd", "eligibilityMd", "exclusionsMd",
          "applicationMode", "applicationMd", "references", "fetchedAt"]


def read_record(path):
    """Parse a regular JSON file only (no symlinks); keep only myScheme fields."""
    if os.path.islink(path) or not os.path.isfile(path) or not path.endswith(".json"):
        return None
    try:
        rec = json.load(open(path, encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    return {k: rec.get(k) for k in FIELDS} if isinstance(rec, dict) and rec.get("slug") else None


def write_record(rec, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1)


def keep(rec):
    return True


def load_meta(path):
    """slug -> {categories, tags} from the mirror's myscheme.json (myScheme's own labels only)."""
    if os.path.islink(path) or not os.path.isfile(path):
        return {}
    out = {}
    for x in json.load(open(path, encoding="utf-8")):
        slug = x.get("msSlug")
        det = x.get("detail") or {}
        if slug:
            out[slug] = {"categories": [c for c in x.get("categories") or [] if isinstance(c, str)],
                         "tags": [t for t in det.get("tags") or [] if isinstance(t, str)]}
    return out


def main():
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    try:
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", REPO, tmp], check=True)
        subprocess.run(["git", "-C", tmp, "sparse-checkout", "set", "data/schemes"], check=True)
        commit = subprocess.run(["git", "-C", tmp, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        os.makedirs(os.path.join(OUT, "en"), exist_ok=True)
        os.makedirs(os.path.join(OUT, "hi"), exist_ok=True)
        kept = set()
        meta = load_meta(os.path.join(tmp, "data", "schemes", "myscheme.json"))
        src_en = os.path.join(tmp, "data", "schemes", "_detail")
        for f in sorted(os.listdir(src_en)):
            rec = read_record(os.path.join(src_en, f))
            if rec and keep(rec):
                rec |= meta.get(rec["slug"], {"categories": [], "tags": []})
                write_record(rec, os.path.join(OUT, "en", f))
                kept.add(f)
        src_hi = os.path.join(tmp, "data", "schemes", "_detail_hi")
        n_hi = 0
        for f in sorted(os.listdir(src_hi)) if os.path.isdir(src_hi) else []:
            rec = read_record(os.path.join(src_hi, f)) if f in kept else None
            if rec:
                write_record(rec, os.path.join(OUT, "hi", f))
                n_hi += 1
        with open(os.path.join(OUT, "SOURCE.txt"), "w") as fh:
            fh.write(f"{REPO} commit {commit}, fetched {date.today().isoformat()}\n"
                     "Content: myScheme, Government of India (https://www.myscheme.gov.in).\n")
        print(f"kept {len(kept)} schemes, {n_hi} with Hindi, {sum(1 for f in kept if f[:-5] in meta)} with categories")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
