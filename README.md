# India Help Me

**Describe your problem in your own words, in your own language, and get the official government service that fits: its number, who can apply, what you get, the documents to keep ready and the official link.**

India has thousands of schemes, free legal aid in every state, and a helpline for almost every problem. Most people never find the one meant for them: the information is scattered across hundreds of sites, written in official English, and named in ways nobody searches for. A widow in Madurai does not search for "Indira Gandhi National Widow Pension Scheme". She types "என் கணவர் இறந்துட்டார், பென்ஷன் கிடைக்குமா?"

India Help Me understands the question the way she asks it, in English, Hindi, Marathi, Tamil or Hinglish, and answers with the official entry, word for word. Nothing is generated or made up: every card is the service's own official text, with its source.

<p>
<img src="docs/shots/demo-1.png" width="240" alt="A tenant's deposit dispute asked in Tamil: free legal aid first, labels in Tamil">
<img src="docs/shots/demo-2.png" width="240" alt="A daughter's engineering scholarship asked in Hindi: girls' technical scholarships, in Hindi">
<img src="docs/shots/demo-4.png" width="240" alt="A road accident described in Marathi: the emergency is detected and Call 112 comes first">
</p>

## What it covers

- **3,558 government schemes** from the centre and every state and union territory
- **Free legal aid** in every state: NALSA, every State Legal Services Authority, Tele-Law
- **45 official helplines**: emergency, women, children, senior citizens, mental health, cyber fraud, consumer, ration, pensions, farmers and more
- **City services** for Mumbai and Maharashtra: ration cards, certificates, property tax, water, police verification

3,688 official entries in all, each linked to its official source.

## Who it's for

People who need a government service but don't know its name: daily-wage workers, farmers, tenants, women facing violence, senior citizens, students and parents, people cheated online, families who missed their ration. Many of them type in Hindi, Marathi, Tamil or Hinglish on a basic phone. It is just as useful for the people who help them: Common Service Centre operators, legal aid volunteers, NGO field workers, ward offices and helpdesks.

## Real situations it handles

| Someone says | India Help Me gives |
|---|---|
| "வீட்டு உரிமையாளர் டெபாசிட் தரவில்லை, இலவச சட்ட உதவி வேண்டும்" (Tamil: my landlord won't return my deposit, I need free legal help) | NALSA's free legal aid line 15100 and Tele-Law, with call buttons, labels in Tamil |
| "बेटी की इंजीनियरिंग पढ़ाई के लिए छात्रवृत्ति" (Hindi: scholarship for my daughter's engineering) | The Pragati scholarships for girls in technical education, shown in Hindi, with who can apply and the documents to keep ready |
| "mera rashan nahi hai yeh mahine ka" (Hinglish: I didn't get this month's ration) | Maharashtra's ration / PDS complaint helplines |
| "someone took money from my bank account online" | The national cyber crime helpline 1930, first |
| "रस्त्यावर अपघात झाला आहे" (Marathi: there's been an accident on the road) | A red Call 112 card at the top, before anything else |
| "widow pension in Tamil Nadu" | Tamil Nadu's widow pension schemes, with the state picked up from the question |
| "monthly pension for senior citizens above 60", with About me set to age 35 | Pensions for people over 60 moved to "Probably not for you", with the reason |
| "cricket score today" | "No exact service found" and the general helplines, never a made-up answer |

<p>
<img src="docs/shots/ration.png" width="240" alt="A Hinglish question about missing ration: the ration complaint helplines first">
<img src="docs/shots/demo-7.png" width="240" alt="About me set: schemes the person cannot get move to 'Probably not for you' with the reason">
<img src="docs/shots/demo-8.png" width="240" alt="A near match: it says so, and still shows the closest services under 'These might help'">
</p>

## Features

- **Ask in your own words and language.** English, Hindi, Marathi, Tamil and Hinglish; the labels follow the language of the question.
- **Your state, automatically.** Pick it, or just name it in the question ("widow pension in Tamil Nadu"): results are national services plus that state's.
- **Emergencies first.** If the question sounds like an emergency, a red Call 112 card comes first.
- **What fits you (optional, private).** Add age, gender, family income, student, farmer, worker, disability, SC/ST, OBC, minority or BPL card. Each scheme's stated rules are checked on the phone itself, and the details never leave it. Schemes you probably can't get move to a separate list with the reason, so nothing disappears silently.
- **Why it matched.** The one sentence of the official text closest to your question is highlighted on the card.
- **Act on it.** Tap to call, open the official page, see what you get and who can apply, tick off the documents to keep ready, share on WhatsApp, print a one-page slip, or save it so the number works offline.
- **Honest when nothing fits.** It says no exact service was found, shows the closest few as "These might help" when they are close, and always gives the general helplines (112, NALSA 15100).
- **Made for basic phones.** A light single page, larger-text button, installable as an app.

## How it works

India Help Me runs on one AI model: **Param 2 Embedding**, BharatGen's multilingual embedding model built for Indian languages. It turns every official entry, and each question, into a vector; the closest entries are shown word for word.

1. **Index.** Each entry is embedded once: its English name and summary, its Hindi text where it exists, its eligibility, and for helplines and legal aid the situations they cover in five languages (`data/situations.json`). An entry's score is its best vector's similarity to the question.
2. **Search.** One Param 2 call per question, sent with Param 2's query instruction. Top results among national entries plus the person's state.
3. **Why it matched.** The top results' sentences are embedded and the closest one is highlighted.
4. **Emergency check.** The question is compared with fixed emergency phrases in all five languages; if it is close, Call 112 goes on top.
5. **Nothing fits.** Below a tuned cutoff it says so; just under it, the closest few appear as "These might help".

Everything else is plain code: state detection, the eligibility rules and the About-me check, the language badge, filters and cutoffs. No LLM, other embedding model or re-ranker runs anywhere in the product.

### Every model call

Every call goes through one function, `Embedder.embed()` in `app/embedder.py`, and is logged in `logs/model_calls.jsonl` (time, purpose, number of texts; never the text of a person's question).

| When | Purpose (as logged) | Texts embedded | How often |
|---|---|---|---|
| Building the index (cached on disk after the first run) | `index entries` | Per entry: English name + summary, Hindi text where it exists, eligibility, and for helplines, legal aid and the ration complaint line one text per language of the situations they cover | Once per entry text |
| Start-up | `index emergency phrases` | The fixed emergency phrases in `data/emergency_phrases.json` | Once (cached) |
| Each search | `search query` | The person's question, with Param 2's query instruction | 1 per question |
| After each search | `why-matched sentences` | Sentences (up to 24 each) of the top results | 1 batch per search; cached, so repeat results cost nothing |
| Evaluation | `evaluation questions`, `evaluation latency` | The test questions; 30 uncached to time real searches | Once (cached); per evaluation run |
| `prep/warm_cache.py` | `demo questions` | The demo and example questions | Once (cached) |
| Setup checks | `smoke test`, `API format check` | 3 + 2 fixed texts | Once each |

Exact counts for this build: `docs/model_calls.md`. A plumbing backend, `dev-hash`, hashes character n-grams for offline development; it is not a model, refuses to start unless `IHM_DEV_EMBEDDER=1`, and shows a "development mode" banner when used.

## How well it works

**Test queries:** 286 questions written the way residents ask, each with the right official answer marked by hand after reading the entries (`eval/questions.jsonl`, `eval/questions_india.jsonl`):
- 30 everyday needs of a Mumbai resident, each asked in English, Hindi, Marathi, Tamil and Hinglish (150), plus 6 emergencies
- 16 needs from 16 other states, in all five languages (80)
- 20 hard paraphrases that describe a life situation without any scheme words
- 30 questions no service answers (food, cricket, films, shopping), where the right result is "nothing fits"

**Languages tested:** English, Hindi, Marathi, Tamil and Hinglish (Hindi in Roman letters).

**What the product returned:** every question with India Help Me's first result, whether it was right, and keyword search's first result is in [`eval/outputs.md`](eval/outputs.md). Full per-question results, including the top 5: `eval/results.json`.

**How often it was right, compared with keyword search** (BM25 over exactly the same entry texts), all 256 questions that have a right answer:

| Language | Questions | Right service first | Right service in top 5 | Keyword search: right first | Keyword search: top 5 |
|---|---|---|---|---|---|
| English | 52 | 63% | 83% | 48% | 69% |
| Hindi | 51 | 55% | 84% | 27% | 37% |
| Marathi | 50 | 58% | 84% | 18% | 38% |
| Tamil | 51 | 55% | 80% | 14% | 27% |
| Hinglish | 52 | 60% | 85% | 27% | 42% |
| **All** | **256** | **58%** | **83%** | **27%** | **43%** |

- Right answer on screen (including "These might help"): 85%.
- "Nothing fits" questions answered honestly: 29 of 30.
- Emergencies with the Call 112 card first: 5 of 6.
- Typical search: 121 ms, of which the Param 2 call is 95 ms.

India Help Me finds the right service first twice as often as keyword search overall, and three to four times as often in Marathi and Tamil, where keywords barely work.

A few of the questions, with what came back:

| Question | Language | India Help Me, first result | Keyword search, first result |
|---|---|---|---|
| माझी मुलगी इंजिनिअरिंगला आहे, मुलींसाठी काही शिष्यवृत्ती मिळते का? | Marathi | ✓ Pragati Scholarship for Girl Students (Technical Degree) | ✗ Mukhyamantri Majhi Ladki Bahin Yojana |
| रस्त्यावर अपघात झाला आहे | Marathi | ✓ Call 112 card pinned first | ✗ Police – 100 |
| என் 6 வயது மகனை மார்க்கெட்டில் காணவில்லை | Tamil | ✓ Call 112 card pinned first, Child Helpline 1098 | ✗ One Nation One Ration Card Helpline |
| பீகார்ல 12வது பாஸ் பண்ணிட்டேன், மேல படிக்க ஃபீஸ் கட்ட காசு இல்ல, மாணவர்களுக்கு அரசு கடன் கிடைக்குமா? | Tamil | ✓ Bihar Student Credit Card Scheme | ✗ |
| mera rashan nahi hai yeh mahine ka | Hinglish | ✓ Maharashtra Ration / PDS Complaint Helpline | ✓ Ration / PDS complaint helpline 1967 |
| best biryani in Bandra | English | ✓ "No exact service found" | — |

Tables by question group and type of need, the tuning / held-out split (held-out: 59% first, 81% top 5, keyword 43%) and how the cutoffs were set: [`docs/evaluation.md`](docs/evaluation.md). The app shows the same results on its "How well it works" page.

<img src="docs/shots/eval.png" width="240" alt="The 'How well it works' page">

## Where it's going

- **All 22 scheduled languages.** Param 2 Embedding already covers Bengali, Telugu, Kannada, Malayalam, Gujarati, Punjabi, Odia, Urdu and more; the next step is labels and situation texts in each.
- **Voice.** Ask by speaking, for people who don't type.
- **WhatsApp.** The same search as a WhatsApp number, where most people already are.
- **Every city.** Civic services for more cities after Mumbai: ration offices, certificates, municipal complaints.
- **Always current.** Scheme data refreshed automatically from official sources, with "checked on" dates on every card.
- **Help desks and NGOs.** A mode for Common Service Centres, legal aid clinics and NGO field workers who help many people a day.

## Run it

```bash
uv venv .venv --python 3.12 && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python prep/fetch_schemes.py && .venv/bin/python prep/build_dataset.py
export IHM_EMBEDDER=param2 PARAM2_API_URL=https://<param2-host>/v1/embeddings PARAM2_MODEL=param2-embedding PARAM2_API_KEY=...
.venv/bin/python -m eval.run_eval --tune        # build the index, evaluate, tune the cutoffs
.venv/bin/python prep/warm_cache.py             # pre-embed the demo questions
.venv/bin/uvicorn app.server:app --port 8731 --no-access-log    # open http://localhost:8731
```

Entry vectors and the demo questions are cached on disk, so once built the app starts and answers them without calling the API. A new question needs one Param 2 call; if the service can't be reached, the page says so and points to the demo questions.

## Privacy

Only the question text reaches the server, to be embedded. The server keeps no questions: a person's question is never written to the cache, the model-call log records no text, and the server runs without an access log. About-me details and saved services stay on the phone.

## Data and credits

Scheme data: myScheme, Government of India, via the public mirror github.com/rmunna/sarkar-sahay. Legal aid: NALSA and the State Legal Services Authorities. Helplines and city services: official government websites. Every card links to its source and shows the date it was checked. Libraries: FastAPI, Uvicorn, NumPy, httpx, rank-bm25. Fonts: Instrument Sans, Noto Sans Devanagari, Noto Sans Tamil (Google Fonts, OFL).
