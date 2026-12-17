"""Write docs/evaluation.md from eval/results.json (run eval/run_eval.py first).

.venv/bin/python -m eval.write_report
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pct(x):
    return "—" if x is None else f"{x:.0%}"


def main():
    r = json.load(open(os.path.join(ROOT, "eval", "results.json"), encoding="utf-8"))
    if r.get("backend") != "param2":
        print(f"warning: results are from {r.get('backend')}, not Param 2")
    rows = r["rows"]
    ans = [x for x in rows if not x["no_match"]]
    nom = [x for x in rows if x["no_match"]]
    all_ = next(t for t in r["by_language"] if t["language"] == "All")
    lat = r.get("latency") or {}
    out = [
        "# Evaluation",
        "",
        f"Backend: **{r['backend']}** · {r['entries']} official entries · {len(rows)} test questions · "
        f"no-match threshold {r['threshold']} · question instruction: "
        f"{repr(r['query_instruction']) if r.get('query_instruction') else 'none'}.",
        "",
        "## What was measured",
        "",
        "Each test question is written the way a resident would type it, in English, Hindi, Marathi, Tamil or Hinglish, "
        "with the official entry (or entries) that answer it marked by hand after reading the entry. "
        "The questions are split by need into a tuning half and a held-out half (every language version of a need on the same "
        "side). All cutoffs are tuned on the tuning half only; the tables below are the held-out half unless they say otherwise. "
        "A question counts as answered right only if the app would show that entry: above the no-match threshold, "
        "or pinned as the 112 emergency card. Each question is scored with the asker's state chosen (national entries plus "
        "that state's), as in the app; the same questions are also scored with no state chosen.",
        "",
        "- **Right first (R@1):** the marked entry is the first result.",
        "- **Top 5 (R@5):** it is among the five results shown.",
        "- **Honest no-match:** for questions no entry answers, the app says \"No exact service found\" instead of answering.",
        "- **Right answer on screen:** counts what a person sees, including the \"These might help\" tier: when the best "
        "score is below the no-match threshold but above a lower \"might help\" cutoff, the page still says \"No exact service "
        "found\" and then shows the closest three, labelled as uncertain, above the general helplines.",
        "- **Keyword baseline:** BM25 word matching over the same entry texts, used only here for comparison.",
        "",
        "## Headline (held-out half)",
        "",
        f"| Right first | In top 5 | Right answer on screen | Keyword search, top 5 | Honest no-match | Typical search time |",
        f"|---|---|---|---|---|---|",
        f"| {pct(all_['recall_at_1'])} | {pct(all_['recall_at_5'])} | {pct(all_.get('on_screen'))} | {pct(all_['bm25_recall_at_5'])} | "
        f"{pct(1 - r['no_match']['false_answer_rate'])} of {r['no_match']['n']} | "
        f"{lat.get('search_p50_ms', '—')} ms (p95 {lat.get('search_p95_ms', '—')} ms) |",
        "",
        "## Tuning half, held-out half and added questions",
        "",
        "| Split | Questions with an answer | No-match | Right first | Top 5 | On screen | Keyword top 5 | Honest no-match | Emergencies pinned |",
        "|---|---|---|---|---|---|---|---|---|",
    ] + [f"| {k} | {v['answerable']} | {v['no_match']} | {pct(v['recall_at_1'])} | {pct(v['recall_at_5'])} | {pct(v['on_screen'])} | "
         f"{pct(v['bm25_recall_at_5'])} | {pct(v['honest_no_match'])} | {v['emergency_caught']} |" for k, v in r.get("splits", {}).items()] + [
        "",
        "\"added\": questions written after a failure seen in the live app (\"mera rashan nahi hai yeh mahine ka\", no ration this "
        "month); never used for tuning, and written at the same time as the situation texts below, so they show the failure is "
        "fixed rather than how well the method generalises.",
        "",
        "## By question group (held-out half)",
        "",
        "| Group | Questions | Right first | Top 5 | On screen | Keyword top 5 | Honest no-match |",
        "|---|---|---|---|---|---|---|",
    ]
    out += [f"| {t['set']} | {t['n']} | {pct(t['recall_at_1'])} | {pct(t['recall_at_5'])} | {pct(t.get('on_screen'))} | {pct(t['bm25_recall_at_5'])} | "
            f"{pct(t['honest_no_match'])} |" for t in r.get("by_set", [])]
    out += ["", "## By language (held-out half)", "", "| Language | Questions | Right first | Top 5 | On screen | Keyword top 5 |", "|---|---|---|---|---|---|"]
    out += [f"| {t['language']} | {t['n']} | {pct(t['recall_at_1'])} | {pct(t['recall_at_5'])} | {pct(t.get('on_screen'))} | {pct(t['bm25_recall_at_5'])} |"
            for t in r["by_language"]]
    out += ["", "## By type of need (held-out half)", "", "| Type | Questions | Right first | Top 5 |", "|---|---|---|---|"]
    out += [f"| {t['kind']} | {t['n']} | {pct(t['recall_at_1'])} | {pct(t['recall_at_5'])} |" for t in r.get("by_kind", [])]
    if r.get("all_india"):
        out += ["", f"With no state chosen (all {r['entries']} entries compete): right first {pct(r['all_india']['recall_at_1'])}, "
                    f"top 5 {pct(r['all_india']['recall_at_5'])}. Choosing a state, or naming it in the question, is what "
                    "the app does by default."]
    em = r.get("emergency") or {}
    if em.get("n"):
        out += ["", f"Emergency questions with the 112 card pinned first: {em['caught']} of {em['n']}."]
    if lat:
        out += ["", f"Latency, measured on {lat['n']} live searches on a shared, busy build machine: whole search p50 "
                    f"{lat['search_p50_ms']} ms, p95 {lat['search_p95_ms']} ms; of which the Param 2 call p50 "
                    f"{lat['embed_p50_ms']} ms, p95 {lat['embed_p95_ms']} ms."]
    nm = r["no_match"]
    out += ["", "## Cutoffs", "",
            f"- **No-match threshold {r['threshold']}:** the cutoff with the most right-first answers among those that "
            f"answer at most 10% of the tuning half's no-match questions (there {pct(nm.get('tuning_false_answer_rate'))}; "
            f"on the held-out half {pct(nm['false_answer_rate'])} of {nm['n']}).",
            f"- **\"Might help\" cutoff {r.get('maybe_threshold', r['threshold'])}:** the cutoff with the most questions whose right "
            f"answer is among the three closest, while at most a third of no-match questions are shown any card at all (here "
            f"{pct(nm.get('any_card_rate'))}: {pct(nm['false_answer_rate'])} a wrong confident answer and "
            f"{pct(nm.get('might_help_rate'))} \"might help\" cards). Those cards come under \"No exact service found\" with the general helplines, so "
            "showing one wrongly costs a glance, while hiding a right one can cost a person the number they needed. "
            "This budget was chosen after seeing these results."]
    imp_path = os.path.join(ROOT, "eval", "ab_improvements.json")
    if os.path.exists(imp_path):
        imp = json.load(open(imp_path, encoding="utf-8"))
        out += ["", "## Situation texts for helplines and legal aid: before and after", "",
                "Helplines and legal aid entries had English text only, so a Tamil or Marathi question had to match English. "
                "`data/situations.json` adds, for each helpline, every legal aid service and the ration complaint line, the "
                "situations it covers in English, Hindi, Marathi, Tamil and Hinglish; each becomes one more Param 2 vector for that "
                "entry (425 texts). Held-out half, each version with its own cutoffs tuned on the tuning half:", "",
                "| Version | Right first | Top 5 | On screen | Honest no-match | Helplines top 5 | Legal aid top 5 | Schemes top 5 |",
                "|---|---|---|---|---|---|---|---|"]
        for key in ("before", "situations"):
            v = imp[key]; h = v["splits"]["heldout"]; k = v["by_kind_heldout"]
            out.append(f"| {v['label']} | {pct(h['recall_at_1'])} | {pct(h['recall_at_5'])} | {pct(h['on_screen'])} | "
                       f"{pct(h['honest_no_match'])} | {pct(k.get('helpline', [None, None])[1])} | {pct(k.get('legal', [None, None])[1])} | "
                       f"{pct(k.get('scheme', [None, None])[1])} |")
        out += ["", "The situation texts were written by the team from each service's official "
                    "remit, after the test questions existed and with them in view. Lines that echoed a test question were reworded, "
                    "and no situation text now shares a run of four words with any test question (checked mechanically), but "
                    "the helpline and legal aid gains should still be read as optimistic. Tele-Law gets its own advice-only text, "
                    "and the Supreme Court and Bombay High Court committees get none, as they only take cases in those courts.", "",
                "## Keyword blend (off)", "",
                "An optional blend adds a BM25 keyword score (plain word statistics, not a model) to the Param 2 score. The weight "
                "was chosen on the tuning half; it gave no clear gain there, so it is off "
                "(`hybrid_weight: 0` in `app/config.json`).", "",
                "| Keyword weight | Tuning: right first | Tuning: top 5 | Held-out: right first | Held-out: top 5 | Held-out: honest no-match |",
                "|---|---|---|---|---|---|"]
        for key in ("situations", "hybrid-0.05", "hybrid-0.1", "hybrid-0.2", "hybrid-0.3"):
            v = imp[key]; t = v["splits"]["tune"]; h = v["splits"]["heldout"]
            out.append(f"| {v.get('hybrid_weight') or 0} | {pct(t['recall_at_1'])} | {pct(t['recall_at_5'])} | {pct(h['recall_at_1'])} | "
                       f"{pct(h['recall_at_5'])} | {pct(h['honest_no_match'])} |")
    ab_path = os.path.join(ROOT, "eval", "ab_instruction.json")
    if os.path.exists(ab_path):
        ab = json.load(open(ab_path, encoding="utf-8"))
        out += ["", "## Question instruction: with and without", "",
                "Param 2's model card asks for a task instruction on questions and none on documents. Both were run on the same "
                "index and questions (all of them, before the split and the situation texts), each with its own tuned threshold:", "",
                "| Instruction on questions | Right first | Top 5 | Tamil right first | Emergencies caught |", "|---|---|---|---|---|"]
        for v in ab.values():
            out.append(f"| {v['query_instruction']} | {pct(v['recall_at_1'])} | {pct(v['recall_at_5'])} | "
                       f"{pct(v['by_language'].get('Tamil', [None])[0])} | {v['emergency']['caught']} of {v['emergency']['n']} |")
        out += ["", "The app uses the instruction."]
    misses = [x for x in ans if not x["hit5"]]
    by_set = Counter(x["set"] for x in misses)
    out += ["", "## Where it fails", "",
            f"{len(misses)} of {len(ans)} answerable questions do not have the right entry in the top 5 "
            f"({', '.join(f'{n} {s.lower()}' for s, n in by_set.most_common())}). A sample, with what came first:", ""]
    for x in misses[:15]:
        first = "nothing (below threshold)" if x["top_score"] < r["threshold"] else x.get("top1_name") or x["top5"][0]
        out.append(f"- ({x['language']}) {x['text']} → {first}")
    false_ans = [x for x in nom if x["top_score"] >= r["threshold"]]
    if false_ans:
        out += ["", "No-match questions that still got an answer:", ""]
        out += [f"- ({x['language']}) {x['text']} → {x.get('top1_name') or x['top5'][0]}" for x in false_ans[:10]]
    out += ["", "## Limits of this evaluation", "",
            "- The questions and their right answers were written by the team and "
            "checked against the entries; they are not logs from real users.",
            "- The cutoffs are tuned on the tuning half only, but the instruction choice, the situation texts and the \"might help\" "
            "budget were decided with all questions in view, so even the held-out numbers are somewhat optimistic.",
            "- Many misses are right answers scored just under the no-match threshold (for example the cyber crime helpline 1930 "
            "for UPI fraud questions); the \"might help\" tier shows most of them, as the on-screen figure counts.",
            "- Scheme eligibility shown on cards is read from each scheme's text with plain rules and is not scored here.",
            "", "Per-question results: `eval/results.json` (also shown in the app under \"How well it works\")."]
    path = os.path.join(ROOT, "docs", "evaluation.md")
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
