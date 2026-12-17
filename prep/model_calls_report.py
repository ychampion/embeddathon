"""Summarise logs/model_calls.jsonl into docs/model_calls.md (every model call, by purpose)."""
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "logs", "model_calls.jsonl")


def main():
    agg = defaultdict(lambda: {"calls": 0, "texts": 0, "first": None, "last": None})
    for line in open(LOG, encoding="utf-8"):
        r = json.loads(line)
        if r.get("backend") != "param2":
            continue
        a = agg[r["purpose"]]
        a["calls"] += 1
        a["texts"] += r["texts"]
        a["first"] = a["first"] or r["ts"]
        a["last"] = r["ts"]
    lines = ["# Param 2 Embedding calls (from logs/model_calls.jsonl)", "",
             "Only Param 2 calls are counted; the dev-hash plumbing backend is not a model and is excluded.", "",
             "| Purpose | API calls | Texts embedded | First | Last |", "|---|---|---|---|---|"]
    for p, a in sorted(agg.items()):
        lines.append(f"| {p} | {a['calls']} | {a['texts']} | {a['first']} | {a['last']} |")
    lines.append(f"| **Total** | {sum(a['calls'] for a in agg.values())} | {sum(a['texts'] for a in agg.values())} | | |")
    out = os.path.join(ROOT, "docs", "model_calls.md")
    open(out, "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
