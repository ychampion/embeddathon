"""Embed the demo and example questions ahead of time, so they keep working after the Param 2 access window.

IHM_EMBEDDER=param2 PARAM2_API_URL=... PARAM2_API_KEY=... .venv/bin/python prep/warm_cache.py
Also runs each through the search once so their why-matched sentences are cached too.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.search import ROOT, Searcher  # noqa: E402

d = json.load(open(os.path.join(ROOT, "app", "static", "demo.json"), encoding="utf-8"))
qs = list(dict.fromkeys([x[1] for x in d["examples"]] + [x["q"] for x in d["demo"]]))
s = Searcher()
s.embed_questions(qs, purpose="demo questions")
for q in qs:
    for state in ("all", "maharashtra"):
        r = s.search(q, k=15, state=state)
        ids = [x["id"] for x in r["results"] if not x.get("pinned")][:5]
        for lang in ("en", "hi"):
            s.explain(q, ids, lang)
print(f"cached {len(qs)} demo questions and their why-matched sentences for {s.backend}")
