Backend: param2

| Split | answerable | no-match | R@1 | R@5 | on screen | BM25 R@5 | honest no-match | emergencies |
|---|---|---|---|---|---|---|---|---|
| tune | 121 | 16 | 58% | 85% | 87% | 43% | 94% | 1/2 |
| heldout | 135 | 14 | 59% | 81% | 83% | 43% | 100% | 4/4 |
| added | 11 | 0 | 100% | 100% | 100% | 100% | — | 0/0 |
| all | 256 | 30 | 58% | 83% | 85% | 43% | 97% | 5/6 |

Held-out half below.

| Language | n | R@1 | R@5 | strict R@1 | strict R@5 | BM25 R@1 | BM25 R@5 |
|---|---|---|---|---|---|---|---|
| English | 28 | 64% | 82% | 61% | 75% | 43% | 64% |
| Hindi | 28 | 50% | 79% | 46% | 71% | 21% | 32% |
| Hinglish | 26 | 58% | 73% | 50% | 69% | 31% | 46% |
| Marathi | 25 | 56% | 88% | 56% | 76% | 16% | 40% |
| Tamil | 28 | 64% | 86% | 57% | 82% | 14% | 32% |
| All | 135 | 59% | 81% | 54% | 75% | 25% | 43% |

| Question group | n | R@1 | R@5 | BM25 R@5 | honest no-match |
|---|---|---|---|---|---|
| Mumbai resident (30 needs x 5 languages, 6 emergencies) | 84 | 71% | 88% | 50% | — |
| No-match | 11 | — | — | — | 100% |
| Other states (16 states, 5 languages) | 35 | 40% | 77% | 37% | — |
| Hard: life situation, no scheme words | 16 | 31% | 56% | 19% | — |
| Hard no-match (sounds like a government need) | 3 | — | — | — | 100% |
| Added after a failure in the live app (never tuned on) | 11 | 100% | 100% | 100% | — |

| Type | n | R@1 | R@5 |
|---|---|---|---|
| civic | 25 | 84% | 96% |
| emergency | 4 | 100% | 100% |
| helpline | 12 | 100% | 100% |
| legal | 25 | 60% | 72% |
| scheme | 69 | 39% | 75% |

No state chosen (all 3688 entries): R@1 44%, R@5 66%.
Latency over 30 live searches: search p50 120.5 ms, p95 274.2 ms; embedding call p50 95.4 ms.
No-match questions wrongly answered at threshold 0.564: 0% of 14; shown 'might help' cards (cutoff 0.538): 14%; shown any card: 14%.
Right answer on screen (confident, 112 pinned, or among up to 3 'might help' cards): 83%.
Emergency questions with 112 pinned: 4/4.
