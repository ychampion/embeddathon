"""Index and search. All matching is cosine similarity between Param 2 vectors; everything else is plain code."""
import json
import os
import re
from collections import OrderedDict

import numpy as np

from . import states
from .embedder import get_embedder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENTRIES = os.path.join(ROOT, "data", "clean", "entries.jsonl")
EMERGENCY = os.path.join(ROOT, "data", "emergency_phrases.json")
SITUATIONS = os.path.join(ROOT, "data", "situations.json")
# Legal aid services that take any case; the Supreme Court and High Court committees only take cases in those courts.
NO_GENERAL_LEGAL_SITUATIONS = {"legal:sclsc", "legal:mumbai-hclsc"}
CONFIG = os.path.join(ROOT, "app", "config.json")
INDEX_DIR = os.path.join(ROOT, "index")

HINGLISH = {"hai", "hain", "kaise", "kya", "kahan", "mujhe", "mera", "meri", "mere", "chahiye", "karna", "karne",
            "banwana", "banana", "nahi", "nahin", "paisa", "kaha", "ke", "ki", "ka", "liye", "ho", "gaya", "gayi",
            "kar", "raha", "rahi", "milega", "milta", "apna", "apni", "batao", "bataye", "koi", "kuch", "wala"}

CARD_FIELDS = ("id", "kind", "name_en", "name_hi", "summary_en", "summary_hi", "benefits_en", "eligibility_en",
               "how_to_en", "number", "alt_numbers", "hours", "jurisdiction", "state", "city", "department",
               "official_url", "source_url", "source_name", "verified", "retrieved_on", "note", "application_mode",
               "categories", "rules", "docs", "eligibility_hi", "benefits_hi", "how_to_hi")


def tok(s):
    """Words for the optional keyword blend: Latin, Devanagari and Tamil letters and digits, lower-cased."""
    return re.findall(r"[\wऀ-ॿ஀-௿]+", (s or "").lower())


def detect_language(q):
    """Script-based badge. Hindi vs Marathi is not guessed (both Devanagari)."""
    dev = len(re.findall(r"[ऀ-ॿ]", q))
    tam = len(re.findall(r"[஀-௿]", q))
    lat = len(re.findall(r"[A-Za-z]", q))
    if tam and tam >= dev:
        return "Tamil"
    if dev:
        return "Hindi or Marathi"
    words = set(re.findall(r"[a-z]+", q.lower()))
    if lat and len(words & HINGLISH) >= 1 and len(words & {"the", "is", "my", "how", "what", "where", "i"}) < 2:
        return "Hinglish"
    return "English" if lat else "Other"


def entry_texts(e, use_eligibility):
    """The texts embedded for one entry (each becomes one vector; score = best vector)."""
    out = [("en", " — ".join(x for x in (e.get("name_en"), e.get("summary_en")) if x))]
    if e.get("name_hi") or e.get("summary_hi"):
        out.append(("hi", " — ".join(x for x in (e.get("name_hi"), e.get("summary_hi")) if x)))
    if use_eligibility and e.get("eligibility_en"):
        out.append(("elig", f"{e['name_en']}: {e['eligibility_en'][:600]}"))
    for lang, t in e.get("_situations", []):
        out.append((f"situations-{lang}", f"{e['name_en']}: {t}"))
    return [(k, t) for k, t in out if t.strip()]


def attach_situations(entries):
    """Add the situations each helpline, legal aid service and ration complaint line covers (data/situations.json),
    in five languages, as extra texts to embed. Not shown on cards."""
    d = json.load(open(SITUATIONS, encoding="utf-8"))
    for e in entries:
        if e["id"] in d["entries"]:
            texts = d["entries"][e["id"]]
        elif e["kind"] == "legal_aid" and e["id"] not in NO_GENERAL_LEGAL_SITUATIONS:
            texts = d["legal_aid_all"]
        else:
            continue
        e["_situations"] = sorted(texts.items())


def explain_sentences(e, lang="en"):
    """Sentences of an entry that can be shown as the reason it matched, in the reader's language where possible."""
    fields = {"en": ("summary_en", "benefits_en", "eligibility_en"),
              "hi": ("summary_hi", "benefits_hi", "eligibility_hi")}
    out = []
    for f in fields.get(lang, fields["en"]) if any(e.get(f) for f in fields.get(lang, fields["en"])) else fields["en"]:
        for s in re.split(r"(?<=[.;।])\s+|\n", e.get(f) or ""):
            s = s.strip(" •-\t")
            if 25 <= len(s) <= 320:
                out.append((f, s))
    return out[:24]


def load_config():
    return json.load(open(CONFIG)) if os.path.exists(CONFIG) else {}


class Searcher:
    def __init__(self, backend=None, use_eligibility=None, query_instruction=None, use_situations=None,
                 hybrid_weight=None):
        self.cfg = load_config()
        self.embedder = get_embedder(backend)
        self.backend = self.embedder.name
        bcfg = self.cfg.get(self.backend, {})
        self.threshold = bcfg.get("threshold", 0.0)
        # Between maybe_threshold and threshold the page says "No exact service found" and still shows the
        # closest few as "These might help".
        self.maybe_threshold = bcfg.get("maybe_threshold", self.threshold)
        self.emergency_threshold = bcfg.get("emergency_threshold", 1.01)
        self.use_eligibility = bcfg.get("use_eligibility", True) if use_eligibility is None else use_eligibility
        self.explain_enabled = bcfg.get("explain", True)
        # Param 2 task instruction for questions (and the question-like emergency phrases); "" means none.
        self.query_instruction = bcfg.get("query_instruction", "") if query_instruction is None else query_instruction
        if self.backend == "param2" and "threshold" in bcfg and "query_instruction" not in bcfg and query_instruction is None:
            print("warning: app/config.json has param2 thresholds but no query_instruction; questions are embedded "
                  "without an instruction, which may not match how the thresholds were tuned", flush=True)
        self.entries = [json.loads(l) for l in open(ENTRIES, encoding="utf-8") if l.strip()]
        self.use_situations = bcfg.get("use_situations", False) if use_situations is None else use_situations
        if self.use_situations:
            attach_situations(self.entries)
        # Optional keyword blend (BM25, plain word statistics, not a model). Off unless hybrid_weight > 0.
        self.hybrid_weight = bcfg.get("hybrid_weight", 0.0) if hybrid_weight is None else hybrid_weight
        self.bm25 = None
        self.by_id = {e["id"]: e for e in self.entries}
        self.state_arr = np.array([e.get("state") or "" for e in self.entries])
        self.kind_arr = np.array([e.get("kind") for e in self.entries])
        self.indiv_arr = np.array([e.get("for_individuals") is not False for e in self.entries])
        rows, texts = [], []
        for i, e in enumerate(self.entries):
            for kind, t in entry_texts(e, self.use_eligibility):
                rows.append(i)
                texts.append(t)
        self.rows = np.array(rows)
        self.matrix = self.embedder.embed(texts, purpose="index entries")
        if self.hybrid_weight:
            from rank_bm25 import BM25Okapi
            self.bm25 = BM25Okapi([tok(" ".join(t for _, t in entry_texts(e, self.use_eligibility))) for e in self.entries])
        em = json.load(open(EMERGENCY, encoding="utf-8"))
        self.emergency_phrases = [p for ps in em["phrases"].values() for p in ps]
        self.emergency_matrix = self.embed_questions(self.emergency_phrases, purpose="index emergency phrases")
        self.emergency_number = em.get("number", "112")
        self.fallback_numbers = em.get("fallback_numbers", ["112", "15100", "1916"])
        self._qcache = OrderedDict()

    def embed_questions(self, texts, purpose, **kw):
        return self.embedder.embed(texts, purpose=purpose, instruction=self.query_instruction or None, **kw)

    def query_vector(self, q):
        """Embed a question once; repeat requests (e.g. the why-matched call) reuse it from memory."""
        if q in self._qcache:
            self._qcache.move_to_end(q)
            return self._qcache[q]
        # Questions are looked up in the cache (demo and test questions are stored there ahead of time) but a
        # person's own question is never written to it.
        v = self.embed_questions([q], purpose="search query", use_cache=True, write_cache=False)[0]
        self._qcache[q] = v
        if len(self._qcache) > 512:
            self._qcache.popitem(last=False)
        return v

    def _find_number(self, number):
        hits = [e for e in self.entries if e.get("kind") in ("helpline", "legal_aid")
                and str(e.get("number") or "").replace(" ", "") == number]
        hits.sort(key=lambda e: e.get("jurisdiction") != "national")
        return hits[0] if hits else None

    def score_entries(self, qv):
        s = self.matrix @ qv
        best = np.full(len(self.entries), -1.0, dtype=np.float32)
        np.maximum.at(best, self.rows, s)
        return best

    def scores(self, qv, q):
        """Score per entry: best Param 2 cosine, plus (only when hybrid_weight > 0) the weighted keyword score
        scaled to 0-1 by its best match."""
        best = self.score_entries(qv)
        if self.bm25 is not None and self.hybrid_weight:
            bm = np.asarray(self.bm25.get_scores(tok(q)), dtype=np.float32)
            top = float(bm.max())
            if top > 0:
                best = best + self.hybrid_weight * bm / top
        return best

    def allowed(self, state=None, kind=None, include_non_individual=False):
        """Which entries can be shown: national ones plus the chosen state's (and its cities')."""
        m = np.ones(len(self.entries), dtype=bool)
        if not include_non_individual:
            m &= self.indiv_arr
        if state and state != "all":
            m &= (self.state_arr == "") | (self.state_arr == state)
        if kind and kind != "all":
            m &= self.kind_arr == kind
        return m

    def search(self, q, k=5, state=None, kind=None, include_non_individual=False, qv=None, detect_state=True):
        """Top k entries. The page asks for 15 and does the optional About-me check itself, in the browser,
        so a person's age, gender or income never reaches the server."""
        q = (q or "").strip()
        if qv is None:
            qv = self.query_vector(q)
        state = states.normalize(state) if state and state != "all" else None
        detected = None
        if not state and detect_state:
            detected = states.find_in_query(q)
            state = detected
        best = self.scores(qv, q)
        scored = np.where(self.allowed(state, kind, include_non_individual), best, -2.0)
        order = [i for i in np.argsort(-scored)[:k] if scored[i] > -2]
        results = [{"id": self.entries[i]["id"], "score": round(float(scored[i]), 4)} for i in order]
        emergency = float((self.emergency_matrix @ qv).max()) if len(self.emergency_phrases) else 0.0
        out = {"query": q, "language": detect_language(q), "backend": self.backend,
               "state": state, "state_detected": detected,
               "emergency": emergency >= self.emergency_threshold, "emergency_score": round(emergency, 4),
               "threshold": self.threshold, "maybe_threshold": self.maybe_threshold, "no_match": False, "maybe": False, "results": results}
        if out["emergency"]:
            e112 = self._find_number(self.emergency_number)
            if e112:
                out["results"] = [{"id": e112["id"], "score": 1.0, "pinned": "emergency"}] + \
                                 [r for r in results if r["id"] != e112["id"]][:k - 1]
        elif not results or results[0]["score"] < self.threshold:
            out["no_match"] = True
            out["maybe"] = bool(results) and results[0]["score"] >= self.maybe_threshold
            out["fallback"] = [e["id"] for e in (self._find_number(n) for n in self.fallback_numbers) if e]
        return out

    def explain(self, q, ids, lang="en"):
        """For each entry, the one sentence of its own text closest to the question (Param 2 cosine)."""
        if not self.explain_enabled:
            return {}
        qv = self.query_vector(q)
        pairs, owners = [], []
        for i in ids:
            for field, s in explain_sentences(self.by_id[i], lang):
                pairs.append((field, s))
                owners.append(i)
        if not pairs:
            return {}
        vecs = self.embedder.embed([s for _, s in pairs], purpose="why-matched sentences")
        sims = vecs @ qv
        out = {}
        for j, i in enumerate(owners):
            if i not in out or sims[j] > out[i]["score"]:
                out[i] = {"field": pairs[j][0], "text": pairs[j][1], "score": round(float(sims[j]), 4)}
        return out

    def card(self, entry_id):
        e = self.by_id[entry_id]
        return {k: e.get(k) for k in CARD_FIELDS}
