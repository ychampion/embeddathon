"""One Param 2 call to check the API shape: 3 texts in 3 scripts, prints dimension and cross-lingual similarity.

IHM_EMBEDDER=param2 PARAM2_API_URL=... PARAM2_API_KEY=... .venv/bin/python prep/param2_smoke.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.embedder import get_embedder  # noqa: E402

texts = ["scholarship for my daughter's engineering studies",
         "बेटी की इंजीनियरिंग पढ़ाई के लिए छात्रवृत्ति",
         "best biryani in Bandra"]
e = get_embedder("param2")
m = e.embed(texts, purpose="smoke test", use_cache=False)
print("dim", m.shape[1])
print("en-hi same need cosine", round(float(m[0] @ m[1]), 4))
print("en vs unrelated cosine", round(float(m[0] @ m[2]), 4))
