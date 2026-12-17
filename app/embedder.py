"""The single place where text becomes vectors.

Param 2 Embedding is the only AI model the product uses. Every call goes through
`Embedder.embed(texts, purpose)` and is appended to logs/model_calls.jsonl, so the
README's list of model calls can be checked against what actually ran.

Backends:
- "param2": Param 2 Embedding over HTTP. Configure with env vars
  PARAM2_API_URL, PARAM2_API_KEY, PARAM2_MODEL (and PARAM2_BATCH).
- "dev-hash": NOT a model. Deterministic character n-gram hashing used only to test the
  plumbing before the Param 2 key arrives. It refuses to run unless IHM_DEV_EMBEDDER=1,
  and the server shows a "development mode" banner while it is active.
"""
import glob
import hashlib
import json
import os
import threading
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "logs", "model_calls.jsonl")
CACHE_DIR = os.path.join(ROOT, "index", "cache")


class Embedder:
    name = "base"
    dim = None

    def cache_name(self):
        return self.name

    def _embed(self, texts, instruction=None):
        raise NotImplementedError

    def embed(self, texts, purpose, use_cache=True, write_cache=True, instruction=None):
        """Return an (n, d) float32 array of L2-normalised vectors.
        write_cache=False reads the cache but never stores the texts' vectors (used for people's questions).
        instruction: Param 2's task instruction, for questions only (entry texts are embedded without one).
        It is part of the cache key, so vectors made with and without it never mix."""
        texts = [t if t else " " for t in texts]
        ck = (lambda t: t) if not instruction else (lambda t: f"\x00instruction:{instruction}\x00{t}")
        out = [None] * len(texts)
        todo = []
        cache = _Cache(self.cache_name()) if use_cache else None
        for i, t in enumerate(texts):
            v = cache.get(ck(t)) if cache else None
            if v is None:
                todo.append(i)
            else:
                out[i] = v
        if todo:
            batch = int(os.environ.get("PARAM2_BATCH", "32"))
            for s in range(0, len(todo), batch):
                idx = todo[s:s + batch]
                t0 = time.time()
                vecs = np.asarray(self._embed([texts[i] for i in idx], instruction), dtype=np.float32)
                _log({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "backend": self.name, "purpose": purpose,
                      "texts": len(idx), "instruction": bool(instruction), "seconds": round(time.time() - t0, 3)})
                if len(vecs) != len(idx):
                    raise RuntimeError(f"{self.name}: asked for {len(idx)} vectors, got {len(vecs)}")
                for j, i in enumerate(idx):
                    out[i] = vecs[j]
                    if cache and write_cache:
                        cache.put(ck(texts[i]), vecs[j])
                n_done = s // batch + 1
                if cache and n_done % 20 == 0:
                    cache.save()  # a failure later in a long build keeps what is done
                if len(todo) > batch * 10 and (n_done % 20 == 0 or s + batch >= len(todo)):
                    print(f"[{self.name}] {purpose}: {min(s + batch, len(todo))}/{len(todo)} texts", flush=True)
            if cache:
                cache.save()
        m = np.vstack(out).astype(np.float32)
        n = np.linalg.norm(m, axis=1, keepdims=True)
        return m / np.where(n == 0, 1, n)


class Param2Embedder(Embedder):
    """Param 2 Embedding API (OpenAI-style /v1/embeddings)."""
    name = "param2"

    def __init__(self):
        import httpx
        self.url = os.environ.get("PARAM2_API_URL")
        self.key = os.environ.get("PARAM2_API_KEY")
        self.model = os.environ.get("PARAM2_MODEL", "param-2-embedding")
        if not self.url or not self.key:
            raise RuntimeError("PARAM2_API_URL and PARAM2_API_KEY must be set for the param2 backend")
        self.client = httpx.Client(timeout=60)

    def cache_name(self):
        return "param2-" + "".join(c if c.isalnum() or c in "-_." else "_" for c in self.model)

    def _embed(self, texts, instruction=None):
        # OpenAI-style /v1/embeddings; Param 2's server also takes "instruction" (questions only, per the model card).
        body = {"model": self.model, "input": texts}
        if instruction:
            body["instruction"] = instruction
        for attempt in range(4):
            r = self.client.post(self.url, headers={"Authorization": f"Bearer {self.key}"}, json=body)
            if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            r.raise_for_status()
            data = r.json()
            items = data.get("data") or data.get("embeddings") or data
            return [it["embedding"] if isinstance(it, dict) else it for it in items]


class DevHashEmbedder(Embedder):
    """Plumbing test only: hashed character 3-5-grams. Not an AI model; never used for results we report."""
    name = "dev-hash"
    dim = 2048

    def __init__(self):
        if os.environ.get("IHM_DEV_EMBEDDER") != "1":
            raise RuntimeError("dev-hash backend needs IHM_DEV_EMBEDDER=1 (development only)")

    def _embed(self, texts, instruction=None):
        m = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            t = f" {t.lower()} "
            for n in (3, 4, 5):
                for j in range(len(t) - n + 1):
                    h = int.from_bytes(hashlib.blake2b(t[j:j + n].encode(), digest_size=4).digest(), "little")
                    m[i, h % self.dim] += 1.0
        return m


def get_embedder(backend=None):
    backend = backend or os.environ.get("IHM_EMBEDDER", "param2")
    if backend == "param2":
        return Param2Embedder()
    if backend == "dev-hash":
        return DevHashEmbedder()
    raise ValueError(f"unknown embedder backend {backend}")


def _log(rec):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


class _Cache:
    """On-disk cache so each text is embedded once per backend. Held in memory once per process; new vectors
    go to a small extra file, written atomically. Extra files are merged into the main file at start-up."""
    _open = {}
    _lock = threading.Lock()

    def __new__(cls, backend):
        with cls._lock:
            if backend not in cls._open:
                obj = super().__new__(cls)
                obj._load(backend)
                cls._open[backend] = obj
            return cls._open[backend]

    def __init__(self, backend):
        pass

    def _load(self, backend):
        os.makedirs(CACHE_DIR, exist_ok=True)
        self.backend = backend
        self.main = os.path.join(CACHE_DIR, f"{backend}.npz")
        self.new = {}
        self.data = {}
        parts = sorted(glob.glob(os.path.join(CACHE_DIR, f"{backend}.part-*.npz")))
        for f in ([self.main] if os.path.exists(self.main) else []) + parts:
            try:
                with np.load(f, allow_pickle=False) as z:
                    self.data.update(zip(z["keys"].tolist(), z["vecs"]))
            except (OSError, ValueError, KeyError, EOFError) as ex:
                print(f"warning: skipping unreadable cache file {os.path.basename(f)}: {ex}", flush=True)
        if len(parts) > 20 and self.data:
            self._write(self.main, self.data)
            for f in parts:
                os.remove(f)

    @staticmethod
    def _write(path, d):
        keys = list(d)
        tmp = path + f".tmp-{os.getpid()}-{threading.get_ident()}.npz"
        np.savez(tmp, keys=np.array(keys), vecs=np.vstack([d[k] for k in keys]))
        os.replace(tmp, path)

    @staticmethod
    def key(t):
        return hashlib.sha256(t.encode("utf-8")).hexdigest()

    def get(self, t):
        return self.data.get(self.key(t))

    def put(self, t, v):
        with self._lock:
            self.new[self.key(t)] = v
            self.data[self.key(t)] = v

    def save(self):
        with self._lock:
            if not self.new:
                return
            new, self.new = self.new, {}
        self._write(os.path.join(CACHE_DIR, f"{self.backend}.part-{time.time_ns()}-{os.getpid()}.npz"), new)
