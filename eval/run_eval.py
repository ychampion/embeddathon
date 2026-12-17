"""Evaluate retrieval on eval/questions.jsonl and write eval/results.json + eval/results.md.

IHM_EMBEDDER=param2 .venv/bin/python -m eval.run_eval [--tune]

Question line: {"qid","need","kind","language","text","gold":[ids],"also_ok":[ids],"state"} ; no-match questions have
"gold": []. "state" is where the asker lives (default maharashtra): results are national + that state, as in the app.
The same questions are also scored with no state chosen (all entries at once), reported as "all_india".
Metrics: recall@1 / recall@5 (gold or also_ok), strict recall@1/@5 (gold only), by language;
false-answer rate on no-match questions at the threshold; BM25 keyword baseline (evaluation only).
--tune picks the threshold on the questions and writes it to app/config.json for the active backend.
"""
import argparse
import hashlib
import json
import os
import re
import time
from collections import defaultdict

import numpy as np
from rank_bm25 import BM25Okapi

from app.search import CONFIG, ROOT, Searcher, entry_texts

Q = [os.path.join(ROOT, "eval", "questions.jsonl"), os.path.join(ROOT, "eval", "questions_india.jsonl"),
     os.path.join(ROOT, "eval", "questions_added.jsonl")]


def question_set(q):
    """Which group a question belongs to (see eval/QUESTIONS.md and eval/QUESTIONS_INDIA.md)."""
    if q.get("_file") == "questions_india.jsonl":
        return {"S": "Other states (16 states, 5 languages)", "P": "Hard: life situation, no scheme words",
                "Y": "Hard no-match (sounds like a government need)"}.get(q["qid"][:1], "Other")
    return "No-match" if not q.get("gold") and not q.get("emergency") else "Mumbai resident (30 needs x 5 languages, 6 emergencies)"


def split_of(q):
    """Fixed tuning / held-out split. Every language version of one need goes to the same side, so the cutoffs never
    see a paraphrase of a held-out question; emergency and no-match questions are split one by one. Questions added
    after a failure seen in the live app are their own group and never used for tuning."""
    if q.get("_file") == "questions_added.jsonl":
        return "added"
    key = q["qid"] if (not q.get("gold") or q.get("emergency")) else q["need"]
    return "heldout" if int(hashlib.sha1(key.encode("utf-8")).hexdigest(), 16) % 2 else "tune"


def tok(s):
    return re.findall(r"[\wऀ-ॿ஀-௿]+", (s or "").lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tune", action="store_true")
    ap.add_argument("--questions", nargs="+", default=Q)
    ap.add_argument("--query-instruction", default=None,
                    help='Param 2 instruction for questions; "" for none (default: app/config.json)')
    ap.add_argument("--situations", choices=["on", "off"], default=None,
                    help="embed data/situations.json for helplines and legal aid (default: app/config.json)")
    ap.add_argument("--hybrid", type=float, default=None, help="keyword blend weight; 0 = off (default: app/config.json)")
    ap.add_argument("--out", default=None,
                    help="comparison run: write results here and leave app/config.json and eval/results.* untouched")
    ap.add_argument("--latency", type=int, default=30, help="time this many live searches (each embeds its query)")
    a = ap.parse_args()
    qs = [json.loads(l) | {"_file": os.path.basename(f)}
          for f in a.questions if os.path.exists(f) for l in open(f, encoding="utf-8") if l.strip()]
    dup = {q["qid"] for q in qs if sum(x["qid"] == q["qid"] for x in qs) > 1}
    if dup:
        raise SystemExit(f"duplicate question ids: {sorted(dup)[:8]}")
    s = Searcher(query_instruction=a.query_instruction,
                 use_situations=None if a.situations is None else a.situations == "on", hybrid_weight=a.hybrid)
    known = set(s.by_id)
    missing = sorted({g for q in qs for g in q.get("gold", []) + q.get("also_ok", []) if g not in known})
    if missing:
        print(f"warning: {len(missing)} gold ids not in entries: {missing[:8]}")
    qv = s.embed_questions([q["text"] for q in qs], purpose="evaluation questions", use_cache=True)
    docs = [tok(" ".join(t for _, t in entry_texts(e, s.use_eligibility))) for e in s.entries]
    bm25 = BM25Okapi(docs)
    rows = []
    for q, v in zip(qs, qv):
        raw = s.scores(v, q["text"])
        mask = s.allowed(q.get("state", "maharashtra"))
        best = np.where(mask, raw, -2)
        order = np.argsort(-best)[:5]
        ids = [s.entries[i]["id"] for i in order]
        all_ids = [s.entries[i]["id"] for i in np.argsort(-np.where(s.allowed(None), raw, -2))[:5]]
        bm = bm25.get_scores(tok(q["text"]))
        bm = np.where(mask, bm, -1)
        bm_ids = [s.entries[i]["id"] for i in np.argsort(-bm)[:5]]
        em = float((s.emergency_matrix @ v).max())
        ok = set(q.get("gold", [])) | set(q.get("also_ok", []))
        rows.append({"qid": q["qid"], "set": question_set(q), "split": split_of(q), "gold": q.get("gold", []),
                     "top1_name": s.entries[order[0]]["name_en"] if len(order) else None, "language": q["language"], "kind": q.get("kind"),
                     "text": q["text"],
                     "no_match": not q.get("gold"), "all_hit1": bool(all_ids) and all_ids[0] in ok,
                     "all_hit5": bool(ok & set(all_ids)),
                     "top_score": float(best[order[0]]), "emergency_score": em, "top5": ids, "bm25_top5": bm_ids,
                     "hit1": ids[0] in ok, "hit5": bool(ok & set(ids)),
                     "raw_hit1": ids[0] in ok, "raw_hit5": bool(ok & set(ids)),
                     "strict1": ids[0] in set(q.get("gold", [])), "strict5": bool(set(q.get("gold", [])) & set(ids)),
                     "bm25_hit1": bm_ids[0] in ok, "bm25_hit5": bool(ok & set(bm_ids)),
                     "emergency_expected": bool(q.get("emergency")), "ok_ids": sorted(ok)})
    # Cutoffs are tuned on the tuning half only.
    tune_rows = [r for r in rows if r["split"] == "tune"]
    ans = [r for r in tune_rows if not r["no_match"]]
    nom = [r for r in tune_rows if r["no_match"]]
    cfg = json.load(open(CONFIG)) if os.path.exists(CONFIG) else {}
    threshold = cfg.get(s.backend, {}).get("threshold", 0.0)
    sweep = []
    for t in sorted({round(r["top_score"], 3) for r in tune_rows} | {0.0}):
        kept = sum(r["hit1"] and r["top_score"] >= t for r in ans) / max(len(ans), 1)
        false = sum(r["top_score"] >= t for r in nom) / max(len(nom), 1)
        sweep.append({"threshold": t, "answered_correct_at_1": round(kept, 4), "no_match_false_answer_rate": round(false, 4)})
    if a.tune and nom:
        # Highest answered-correct rate among thresholds that wrongly answer at most 10% of no-match questions.
        ok = [x for x in sweep if x["no_match_false_answer_rate"] <= 0.10] or sweep
        threshold = max(ok, key=lambda x: (x["answered_correct_at_1"], -x["threshold"]))["threshold"]
        em_scores = sorted(r["emergency_score"] for r in tune_rows if not r["emergency_expected"])
        em_exp = [r["emergency_score"] for r in tune_rows if r["emergency_expected"]]
        em_t = max(em_scores[-1] + 1e-3 if em_scores else 0.5, 0.0)
        if em_exp and min(em_exp) < em_t:
            em_t = (sorted(em_exp)[0] + em_scores[-1]) / 2 if em_scores else min(em_exp)
        # "Might help" cutoff, at or below the threshold: the most questions with the right answer among the top 3
        # while at most a third of no-match questions are shown any card at all (a wrong confident answer or
        # "might help" cards, which are labelled as uncertain and come with the general helplines). Ties go to the
        # higher cutoff.
        def on_screen(t):
            return sum(r["top_score"] >= t and bool(set(r["ok_ids"]) & set(r["top5"][:3])) for r in ans)
        maybe_ok = [x["threshold"] for x in sweep if x["threshold"] <= threshold
                    and sum(r["top_score"] >= x["threshold"] for r in nom) <= len(nom) / 3]
        maybe_t = max(maybe_ok or [threshold], key=lambda t: (on_screen(t), t))
        cfg.setdefault(s.backend, {})["threshold"] = threshold
        cfg[s.backend]["maybe_threshold"] = maybe_t
        cfg[s.backend]["query_instruction"] = s.query_instruction
        cfg[s.backend]["use_situations"] = s.use_situations
        cfg[s.backend]["hybrid_weight"] = s.hybrid_weight
        cfg[s.backend]["emergency_threshold"] = round(em_t, 4)
        if not a.out:
            json.dump(cfg, open(CONFIG, "w"), indent=2)
        print(f"tuned threshold={threshold} maybe_threshold={maybe_t} emergency_threshold={round(em_t, 4)} -> {CONFIG}")
    # Score what the app would show: below the threshold it says "No exact service found" (unless the
    # emergency check pins 112 first), so a right entry under the threshold does not count.
    em_t_final = cfg.get(s.backend, {}).get("emergency_threshold", 1.01)
    maybe_t = min(cfg.get(s.backend, {}).get("maybe_threshold", threshold), threshold)
    for r in (r for r in rows if not r["no_match"]):
        shown = r["top_score"] >= threshold
        pinned = r["emergency_score"] >= em_t_final and "helpline:erss-112" in r["ok_ids"]
        # On screen at all: a confident answer, the pinned 112 card, or one of the (up to 3) "might help" cards.
        r["on_screen"] = pinned or (r["raw_hit5"] and shown) or (
            r["top_score"] >= maybe_t and bool(set(r["ok_ids"]) & set(r["top5"][:3])))
        r["hit1"] = (r["hit1"] and shown) or pinned
        r["hit5"] = (r["hit5"] and shown) or pinned
        r["strict1"] = r["strict1"] and shown or (pinned and "helpline:erss-112" in r["gold"])
        r["strict5"] = r["strict5"] and shown or (pinned and "helpline:erss-112" in r["gold"])
        r["all_hit1"] = (r["all_hit1"] and shown) or pinned
        r["all_hit5"] = (r["all_hit5"] and shown) or pinned
    def summary(rs):
        a_rs = [r for r in rs if not r["no_match"]]
        n_rs = [r for r in rs if r["no_match"]]
        e_rs = [r for r in rs if r["emergency_expected"]]
        return {"answerable": len(a_rs), "no_match": len(n_rs),
                "recall_at_1": agg(a_rs, "hit1"), "recall_at_5": agg(a_rs, "hit5"), "on_screen": agg(a_rs, "on_screen"),
                "bm25_recall_at_5": agg(a_rs, "bm25_hit5"),
                "honest_no_match": round(sum(r["top_score"] < threshold for r in n_rs) / len(n_rs), 4) if n_rs else None,
                "emergency_caught": f"{sum(r['emergency_score'] >= em_t_final for r in e_rs)}/{len(e_rs)}"}
    agg = lambda rs, k: round(sum(r[k] for r in rs) / max(len(rs), 1), 4)
    splits = {name: summary([r for r in rows if r["split"] == name]) for name in ("tune", "heldout", "added")
              if any(r["split"] == name for r in rows)}
    splits["all"] = summary([r for r in rows if r["split"] != "added"])
    # Everything below is reported on the held-out half (plus the added group in the question-group table).
    report_rows = [r for r in rows if r["split"] == "heldout"]
    ans = [r for r in report_rows if not r["no_match"]]
    nom = [r for r in report_rows if r["no_match"]]
    by_lang = defaultdict(list)
    for r in ans:
        by_lang[r["language"]].append(r)
    table = [{"language": l, "n": len(rs), "recall_at_1": agg(rs, "hit1"), "recall_at_5": agg(rs, "hit5"),
              "strict_recall_at_1": agg(rs, "strict1"), "strict_recall_at_5": agg(rs, "strict5"),
              "bm25_recall_at_1": agg(rs, "bm25_hit1"), "bm25_recall_at_5": agg(rs, "bm25_hit5"),
              "on_screen": agg(rs, "on_screen")}
             for l, rs in sorted(by_lang.items())]
    table.append({"language": "All", "n": len(ans), "recall_at_1": agg(ans, "hit1"), "recall_at_5": agg(ans, "hit5"),
                  "strict_recall_at_1": agg(ans, "strict1"), "strict_recall_at_5": agg(ans, "strict5"),
                  "bm25_recall_at_1": agg(ans, "bm25_hit1"), "bm25_recall_at_5": agg(ans, "bm25_hit5"),
                  "on_screen": agg(ans, "on_screen")})
    false_rate = sum(r["top_score"] >= threshold for r in nom) / max(len(nom), 1)
    by_kind = defaultdict(list)
    for r in ans:
        by_kind[r["kind"] or "other"].append(r)
    kind_table = [{"kind": k, "n": len(rs), "recall_at_1": agg(rs, "hit1"), "recall_at_5": agg(rs, "hit5")}
                  for k, rs in sorted(by_kind.items())]
    by_set = defaultdict(list)
    for r in rows:
        if r["split"] == "heldout":
            by_set[r["set"]].append(r)
        elif r["split"] == "added":
            by_set["Added after a failure in the live app (never tuned on)"].append(r)
    set_table = []
    for name, rs in by_set.items():
        a_rs = [r for r in rs if not r["no_match"]]
        n_rs = [r for r in rs if r["no_match"]]
        set_table.append({"set": name, "n": len(rs),
                          "recall_at_1": agg(a_rs, "hit1") if a_rs else None,
                          "recall_at_5": agg(a_rs, "hit5") if a_rs else None,
                          "bm25_recall_at_5": agg(a_rs, "bm25_hit5") if a_rs else None,
                          "on_screen": agg(a_rs, "on_screen") if a_rs else None,
                          "honest_no_match": round(sum(r["top_score"] < threshold for r in n_rs) / len(n_rs), 4) if n_rs else None})
    lat_search, lat_embed = [], []
    for q in qs[:max(0, a.latency)]:
        s._qcache.clear()
        t0 = time.perf_counter()
        v = s.embed_questions([q["text"]], purpose="evaluation latency", use_cache=False)[0]
        t1 = time.perf_counter()
        s.search(q["text"], state=q.get("state", "maharashtra"), qv=v)
        t2 = time.perf_counter()
        lat_embed.append((t1 - t0) * 1000)
        lat_search.append((t2 - t0) * 1000)
    pq = lambda xs, p: round(float(np.percentile(xs, p)), 1) if xs else None
    latency = {"n": len(lat_search), "search_p50_ms": pq(lat_search, 50), "search_p95_ms": pq(lat_search, 95),
               "embed_p50_ms": pq(lat_embed, 50), "embed_p95_ms": pq(lat_embed, 95)}
    em_rows = [r for r in report_rows if r["emergency_expected"]]
    res = {"available": True, "backend": s.backend, "entries": len(s.entries), "questions": len(rows),
           "threshold": threshold, "maybe_threshold": maybe_t, "query_instruction": s.query_instruction, "use_situations": s.use_situations, "hybrid_weight": s.hybrid_weight, "by_language": table, "by_kind": kind_table, "by_set": set_table, "latency": latency, "splits": splits,
           "all_india": {"recall_at_1": agg(ans, "all_hit1"), "recall_at_5": agg(ans, "all_hit5")},
           "no_match": {"n": len(nom), "false_answer_rate": round(false_rate, 4),
                        "tuning_false_answer_rate": round(sum(r["top_score"] >= threshold for r in tune_rows if r["no_match"])
                                                          / max(sum(r["no_match"] for r in tune_rows), 1), 4),
                        "any_card_rate": round(sum(r["top_score"] >= maybe_t for r in nom) / max(len(nom), 1), 4),
                        "might_help_rate": round(sum(maybe_t <= r["top_score"] < threshold for r in nom) / max(len(nom), 1), 4)},
           "emergency": {"n": len(em_rows), "caught": sum(r["emergency_score"] >= cfg.get(s.backend, {}).get("emergency_threshold", 1.01) for r in em_rows)},
           "summary": f"Held-out half: {len(ans)} questions with a known right answer ({len(by_lang)} languages) and "
                      f"{len(nom)} with no matching service, never used to tune the cutoffs; scored against "
                      f"{len(s.entries)} official entries using {s.backend}.",
           "sweep": sweep, "rows": rows}
    if a.out:
        json.dump(res, open(a.out, "w"), ensure_ascii=False, indent=1)
        print(f"comparison results -> {a.out}")
        return
    json.dump(res, open(os.path.join(ROOT, "eval", "results.json"), "w"), ensure_ascii=False, indent=1)
    md = ["| Split | answerable | no-match | R@1 | R@5 | on screen | BM25 R@5 | honest no-match | emergencies |",
          "|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {k} | {v['answerable']} | {v['no_match']} | {v['recall_at_1']:.0%} | {v['recall_at_5']:.0%} | {v['on_screen']:.0%} | "
           f"{v['bm25_recall_at_5']:.0%} | {'—' if v['honest_no_match'] is None else format(v['honest_no_match'], '.0%')} | "
           f"{v['emergency_caught']} |" for k, v in splits.items()]
    md += ["", "Held-out half below.", ""]
    md += ["| Language | n | R@1 | R@5 | strict R@1 | strict R@5 | BM25 R@1 | BM25 R@5 |", "|---|---|---|---|---|---|---|---|"]
    md += [f"| {t['language']} | {t['n']} | {t['recall_at_1']:.0%} | {t['recall_at_5']:.0%} | {t['strict_recall_at_1']:.0%} | "
           f"{t['strict_recall_at_5']:.0%} | {t['bm25_recall_at_1']:.0%} | {t['bm25_recall_at_5']:.0%} |" for t in table]
    pc = lambda x: "—" if x is None else f"{x:.0%}"
    md += ["", "| Question group | n | R@1 | R@5 | BM25 R@5 | honest no-match |", "|---|---|---|---|---|---|"]
    md += [f"| {t['set']} | {t['n']} | {pc(t['recall_at_1'])} | {pc(t['recall_at_5'])} | {pc(t['bm25_recall_at_5'])} | "
           f"{pc(t['honest_no_match'])} |" for t in set_table]
    md += ["", "| Type | n | R@1 | R@5 |", "|---|---|---|---|"]
    md += [f"| {t['kind']} | {t['n']} | {t['recall_at_1']:.0%} | {t['recall_at_5']:.0%} |" for t in kind_table]
    md += ["", f"No state chosen (all {len(s.entries)} entries): R@1 {res['all_india']['recall_at_1']:.0%}, "
               f"R@5 {res['all_india']['recall_at_5']:.0%}.",
           f"Latency over {latency['n']} live searches: search p50 {latency['search_p50_ms']} ms, p95 {latency['search_p95_ms']} ms; "
           f"embedding call p50 {latency['embed_p50_ms']} ms.",
           f"No-match questions wrongly answered at threshold {threshold}: {false_rate:.0%} of {len(nom)}; "
           f"shown 'might help' cards (cutoff {maybe_t}): {res['no_match']['might_help_rate']:.0%}; "
           f"shown any card: {res['no_match']['any_card_rate']:.0%}.",
           f"Right answer on screen (confident, 112 pinned, or among up to 3 'might help' cards): {agg(ans, 'on_screen'):.0%}.",
           f"Emergency questions with 112 pinned: {res['emergency']['caught']}/{res['emergency']['n']}."]
    open(os.path.join(ROOT, "eval", "results.md"), "w").write(f"Backend: {s.backend}\n\n" + "\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
