"""India Help Me web server.

IHM_EMBEDDER=param2 PARAM2_API_URL=... PARAM2_API_KEY=... .venv/bin/uvicorn app.server:app --port 8090
"""
import json
import os

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse

from prep.rules import DOC_LABELS

from . import states
from .search import ROOT, Searcher

app = FastAPI(title="India Help Me")
STATIC = os.path.join(os.path.dirname(__file__), "static")
_searcher = None


def searcher():
    global _searcher
    if _searcher is None:
        _searcher = Searcher()
    return _searcher


@app.on_event("startup")
def _warm():
    searcher()


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"), headers={"Cache-Control": "no-cache"})


@app.get("/manifest.webmanifest")
def manifest():
    return FileResponse(os.path.join(STATIC, "manifest.webmanifest"), media_type="application/manifest+json")


@app.get("/icon.svg")
def icon():
    return FileResponse(os.path.join(STATIC, "icon.svg"), media_type="image/svg+xml")


@app.get("/sw.js")
def service_worker():
    return FileResponse(os.path.join(STATIC, "sw.js"), media_type="text/javascript", headers={"Cache-Control": "no-cache"})


@app.get("/demo.json")
def demo_questions():
    return FileResponse(os.path.join(STATIC, "demo.json"), media_type="application/json", headers={"Cache-Control": "no-cache"})


def _model_unavailable(ex):
    print(f"embedding failed: {type(ex).__name__}: {ex}", flush=True)
    return JSONResponse({"error": "model_unavailable"}, status_code=503)


@app.get("/api/info")
def info():
    s = searcher()
    kinds = {}
    for e in s.entries:
        kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
    per_state = {}
    for e in s.entries:
        if e.get("state"):
            per_state[e["state"]] = per_state.get(e["state"], 0) + 1
    return {"backend": s.backend, "dev_mode": s.backend != "param2", "entries": len(s.entries), "kinds": kinds,
            "threshold": s.threshold, "maybe_threshold": s.maybe_threshold, "query_instruction": s.query_instruction,
            "docs": DOC_LABELS,
            "states": [{"slug": x["slug"], "en": x["en"], "hi": x["hi"], "entries": per_state.get(x["slug"], 0)}
                       for x in states.STATES],
            "national": sum(1 for e in s.entries if not e.get("state")),
            "credit": "Scheme data: myScheme, Government of India. Legal aid: NALSA. "
                      "Helplines and city services: official government websites."}


@app.get("/api/search")
def search(q: str = Query(..., min_length=1, max_length=300), state: str = "all", kind: str = "all",
           k: int = 5, include_non_individual: bool = False, detect: bool = True):
    s = searcher()
    try:
        r = s.search(q, k=max(1, min(k, 15)), state=state, kind=kind,
                     include_non_individual=include_non_individual, detect_state=detect)
    except Exception as ex:  # the Param 2 service is down or the access window has ended
        return _model_unavailable(ex)
    r["cards"] = [s.card(x["id"]) | {"score": x["score"], "pinned": x.get("pinned")} for x in r["results"]]
    r["fallback_cards"] = [s.card(i) for i in r.get("fallback", [])]
    return r


@app.get("/api/explain")
def explain(q: str = Query(..., min_length=1, max_length=300), ids: str = Query(..., max_length=2000), lang: str = "en"):
    s = searcher()
    wanted = [i for i in ids.split(",") if i in s.by_id][:8]
    try:
        return s.explain(q.strip(), wanted, "hi" if lang == "hi" else "en")
    except Exception as ex:
        return _model_unavailable(ex)


@app.get("/api/entry/{entry_id:path}")
def entry(entry_id: str):
    s = searcher()
    if entry_id not in s.by_id:
        raise HTTPException(404)
    return s.card(entry_id)


@app.get("/api/eval")
def eval_results():
    p = os.path.join(ROOT, "eval", "results.json")
    if not os.path.exists(p):
        return JSONResponse({"available": False})
    return json.load(open(p))
