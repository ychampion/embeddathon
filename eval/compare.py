"""Before/after comparison for docs/evaluation.md: writes eval/ab_improvements.json.

IHM_EMBEDDER=param2 PARAM2_API_URL=... PARAM2_API_KEY=... .venv/bin/python -m eval.compare
Each variant is tuned on the tuning half and scored on the held-out half with run_eval --out, so app/config.json and
eval/results.* (the submitted settings and results) are never touched.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARIANTS = [("before", "Before: entry texts only", ["--situations", "off", "--hybrid", "0"]),
            ("situations", "With situation texts (submitted)", ["--situations", "on", "--hybrid", "0"])] + \
           [(f"hybrid-{w}", f"Situations + keyword blend, weight {w}", ["--situations", "on", "--hybrid", w])
            for w in ("0.05", "0.1", "0.2", "0.3")]


def main():
    out = {}
    for key, label, args in VARIANTS:
        path = os.path.join(ROOT, "logs", f"compare-{key}.json")
        subprocess.run([sys.executable, "-m", "eval.run_eval", "--tune", "--latency", "0", "--out", path, *args],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        r = json.load(open(path, encoding="utf-8"))
        out[key] = {"label": label, "splits": r["splits"], "threshold": r["threshold"],
                    "maybe_threshold": r.get("maybe_threshold"), "hybrid_weight": r.get("hybrid_weight", 0),
                    "use_situations": r.get("use_situations", False),
                    "by_kind_heldout": {t["kind"]: [t["recall_at_1"], t["recall_at_5"]] for t in r["by_kind"]}}
        h = r["splits"]["heldout"]
        print(f"{key:14} held-out R@1 {h['recall_at_1']:.0%} R@5 {h['recall_at_5']:.0%} on screen {h['on_screen']:.0%} "
              f"honest no-match {h['honest_no_match']:.0%}")
    json.dump(out, open(os.path.join(ROOT, "eval", "ab_improvements.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
