# Evaluation

Backend: **param2** · 3688 official entries · 297 test questions · no-match threshold 0.564 · question instruction: 'Retrieve text based on user query.'.

## What was measured

Each test question is written the way a resident would type it, in English, Hindi, Marathi, Tamil or Hinglish, with the official entry (or entries) that answer it marked by hand after reading the entry. The questions are split by need into a tuning half and a held-out half (every language version of a need on the same side). All cutoffs are tuned on the tuning half only; the tables below are the held-out half unless they say otherwise. A question counts as answered right only if the app would show that entry: above the no-match threshold, or pinned as the 112 emergency card. Each question is scored with the asker's state chosen (national entries plus that state's), as in the app; the same questions are also scored with no state chosen.

- **Right first (R@1):** the marked entry is the first result.
- **Top 5 (R@5):** it is among the five results shown.
- **Honest no-match:** for questions no entry answers, the app says "No exact service found" instead of answering.
- **Right answer on screen:** counts what a person sees, including the "These might help" tier: when the best score is below the no-match threshold but above a lower "might help" cutoff, the page still says "No exact service found" and then shows the closest three, labelled as uncertain, above the general helplines.
- **Keyword baseline:** BM25 word matching over the same entry texts, used only here for comparison.

## Headline (held-out half)

| Right first | In top 5 | Right answer on screen | Keyword search, top 5 | Honest no-match | Typical search time |
|---|---|---|---|---|---|
| 59% | 81% | 83% | 43% | 100% of 14 | 120.5 ms (p95 274.2 ms) |

## Tuning half, held-out half and added questions

| Split | Questions with an answer | No-match | Right first | Top 5 | On screen | Keyword top 5 | Honest no-match | Emergencies pinned |
|---|---|---|---|---|---|---|---|---|
| tune | 121 | 16 | 58% | 85% | 87% | 43% | 94% | 1/2 |
| heldout | 135 | 14 | 59% | 81% | 83% | 43% | 100% | 4/4 |
| added | 11 | 0 | 100% | 100% | 100% | 100% | — | 0/0 |
| all | 256 | 30 | 58% | 83% | 85% | 43% | 97% | 5/6 |

"added": questions written after a failure seen in the live app ("mera rashan nahi hai yeh mahine ka", no ration this month); never used for tuning, and written at the same time as the situation texts below, so they show the failure is fixed rather than how well the method generalises.

## By question group (held-out half)

| Group | Questions | Right first | Top 5 | On screen | Keyword top 5 | Honest no-match |
|---|---|---|---|---|---|---|
| Mumbai resident (30 needs x 5 languages, 6 emergencies) | 84 | 71% | 88% | 90% | 50% | — |
| No-match | 11 | — | — | — | — | 100% |
| Other states (16 states, 5 languages) | 35 | 40% | 77% | 77% | 37% | — |
| Hard: life situation, no scheme words | 16 | 31% | 56% | 56% | 19% | — |
| Hard no-match (sounds like a government need) | 3 | — | — | — | — | 100% |
| Added after a failure in the live app (never tuned on) | 11 | 100% | 100% | 100% | 100% | — |

## By language (held-out half)

| Language | Questions | Right first | Top 5 | On screen | Keyword top 5 |
|---|---|---|---|---|---|
| English | 28 | 64% | 82% | 82% | 64% |
| Hindi | 28 | 50% | 79% | 82% | 32% |
| Hinglish | 26 | 58% | 73% | 77% | 46% |
| Marathi | 25 | 56% | 88% | 88% | 40% |
| Tamil | 28 | 64% | 86% | 86% | 32% |
| All | 135 | 59% | 81% | 83% | 43% |

## By type of need (held-out half)

| Type | Questions | Right first | Top 5 |
|---|---|---|---|
| civic | 25 | 84% | 96% |
| emergency | 4 | 100% | 100% |
| helpline | 12 | 100% | 100% |
| legal | 25 | 60% | 72% |
| scheme | 69 | 39% | 75% |

With no state chosen (all 3688 entries compete): right first 44%, top 5 66%. Choosing a state, or naming it in the question, is what the app does by default.

Emergency questions with the 112 card pinned first: 4 of 4.

Latency, measured on 30 live searches on a shared, busy build machine: whole search p50 120.5 ms, p95 274.2 ms; of which the Param 2 call p50 95.4 ms, p95 234.3 ms.

## Cutoffs

- **No-match threshold 0.564:** the cutoff with the most right-first answers among those that answer at most 10% of the tuning half's no-match questions (there 6%; on the held-out half 0% of 14).
- **"Might help" cutoff 0.538:** the cutoff with the most questions whose right answer is among the three closest, while at most a third of no-match questions are shown any card at all (here 14%: 0% a wrong confident answer and 14% "might help" cards). Those cards come under "No exact service found" with the general helplines, so showing one wrongly costs a glance, while hiding a right one can cost a person the number they needed. This budget was chosen after seeing these results.

## Situation texts for helplines and legal aid: before and after

Helplines and legal aid entries had English text only, so a Tamil or Marathi question had to match English. `data/situations.json` adds, for each helpline, every legal aid service and the ration complaint line, the situations it covers in English, Hindi, Marathi, Tamil and Hinglish; each becomes one more Param 2 vector for that entry (425 texts). Held-out half, each version with its own cutoffs tuned on the tuning half:

| Version | Right first | Top 5 | On screen | Honest no-match | Helplines top 5 | Legal aid top 5 | Schemes top 5 |
|---|---|---|---|---|---|---|---|
| Before: entry texts only | 44% | 66% | 76% | 100% | 17% | 28% | 75% |
| With situation texts (submitted) | 59% | 81% | 83% | 100% | 100% | 72% | 75% |

The situation texts were written by the team from each service's official remit, after the test questions existed and with them in view. Lines that echoed a test question were reworded, and no situation text now shares a run of four words with any test question (checked mechanically), but the helpline and legal aid gains should still be read as optimistic. Tele-Law gets its own advice-only text, and the Supreme Court and Bombay High Court committees get none, as they only take cases in those courts.

## Keyword blend (off)

An optional blend adds a BM25 keyword score (plain word statistics, not a model) to the Param 2 score. The weight was chosen on the tuning half; it gave no clear gain there, so it is off (`hybrid_weight: 0` in `app/config.json`).

| Keyword weight | Tuning: right first | Tuning: top 5 | Held-out: right first | Held-out: top 5 | Held-out: honest no-match |
|---|---|---|---|---|---|
| 0 | 58% | 85% | 59% | 81% | 100% |
| 0.05 | 58% | 83% | 61% | 84% | 93% |
| 0.1 | 60% | 82% | 59% | 83% | 86% |
| 0.2 | 45% | 66% | 41% | 67% | 86% |
| 0.3 | 36% | 55% | 34% | 56% | 86% |

## Question instruction: with and without

Param 2's model card asks for a task instruction on questions and none on documents. Both were run on the same index and questions (all of them, before the split and the situation texts), each with its own tuned threshold:

| Instruction on questions | Right first | Top 5 | Tamil right first | Emergencies caught |
|---|---|---|---|---|
| none | 40% | 66% | 33% | 3 of 6 |
| Retrieve text based on user query. | 49% | 71% | 49% | 5 of 6 |

The app uses the instruction.

## Where it fails

43 of 267 answerable questions do not have the right entry in the top 5 (23 mumbai resident (30 needs x 5 languages, 6 emergencies), 13 other states (16 states, 5 languages), 7 hard: life situation, no scheme words). A sample, with what came first:

- (Hindi) मेरी माँ 70 साल की हैं, कोई कमाई नहीं है, बुढ़ापा पेंशन कैसे मिलेगी? → Grant In Aid To Old Age Home
- (Hinglish) mummy 70 saal ki hai koi income nahi, budhapa pension kaise milega → RMEWF-Financial Assistance For Ex-Servicemen In Penury
- (English) want to start a small tailoring shop, need loan of 50000 without security → Virasat Loan Scheme of NMDFC
- (Hindi) छोटी सी सिलाई की दुकान खोलनी है, बिना गारंटी 50 हजार का लोन कैसे मिलेगा? → LIDCOM Margin Money Loan Scheme
- (Marathi) छोटं शिवणकामाचं दुकान सुरू करायचंय, तारणाशिवाय ५० हजार कर्ज कसं मिळेल? → Micro Credit Finance
- (Marathi) माझ्या नवऱ्याचं मागच्या वर्षी निधन झालं, विधवा पेन्शन कशी मिळेल? → RMEWF-Financial Assistance For Ex-Servicemen In Penury
- (Tamil) என் கணவர் போன வருஷம் இறந்துட்டார், விதவை ஓய்வூதியம் எப்படி வாங்குவது? → Funeral Assistance
- (Hinglish) husband ki death ho gayi, vidhwa pension ke liye kaha apply kare → Funeral Assistance
- (Hindi) बेटे का अच्छे कॉलेज में दाखिला हुआ है पर फीस बहुत है, पढ़ाई का लोन चाहिए → Padho Pardesh
- (Marathi) मुलाला चांगल्या कॉलेजात प्रवेश मिळाला पण फी जास्त आहे, शैक्षणिक कर्ज हवंय → Padho Pardesh
- (Tamil) மகனுக்கு நல்ல கல்லூரியில் சீட் கிடைச்சிருக்கு, ஃபீஸ் அதிகம், கல்விக் கடன் வேணும் → Padho Pardesh
- (English) landlord not returning my 1 lakh deposit after i vacated the flat, what can i do → nothing (below threshold)
- (Hindi) मकान मालिक घर खाली करने के बाद भी डिपॉजिट वापस नहीं कर रहा, क्या करूँ? → nothing (below threshold)
- (Marathi) घर सोडून दोन महिने झाले, घरमालक डिपॉझिट परत देत नाही, काय करू? → nothing (below threshold)
- (Tamil) வீட்டை காலி பண்ணியும் ஹவுஸ் ஓனர் அட்வான்ஸ் பணத்தை திருப்பி தர மாட்டேங்கிறார், என்ன செய்யலாம்? → nothing (below threshold)

No-match questions that still got an answer:

- (Marathi) जमिनीचा सातबारा उतारा ऑनलाइन कसा डाउनलोड करायचा? → SVAMITVA Yojana (Survey of Villages and Mapping with Improvised Technology in Village Areas)

## Limits of this evaluation

- The questions and their right answers were written by the team and checked against the entries; they are not logs from real users.
- The cutoffs are tuned on the tuning half only, but the instruction choice, the situation texts and the "might help" budget were decided with all questions in view, so even the held-out numbers are somewhat optimistic.
- Many misses are right answers scored just under the no-match threshold (for example the cyber crime helpline 1930 for UPI fraud questions); the "might help" tier shows most of them, as the on-screen figure counts.
- Scheme eligibility shown on cards is read from each scheme's text with plain rules and is not scored here.

Per-question results: `eval/results.json` (also shown in the app under "How well it works").
