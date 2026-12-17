# All-India evaluation set (`eval/questions_india.jsonl`)

Same line format as `eval/questions.jsonl`, plus `state` (the slug from `data/states.json` for where the asker lives):
`qid, need, kind, language, text, gold, also_ok, emergency, state`. Check it with `python3 -I eval/check_questions.py`.

## How it was built
- **Part 1, S01-S16 (80 lines):** 16 needs from 16 states other than Maharashtra. Each is written in English, Hindi,
  Marathi, Tamil and Hinglish, with the same `-EN/-HI/-MA/-TA/-HG` suffixes as the original set. There are 14 state schemes
  (girls' education, a newborn daughter, a student loan, marriage help, money for women, a farmer, a widow,
  a deserted woman, housing, disability, a construction worker, disaster relief) and 2 state legal aid needs.
- **Part 2, P01-P10 (20 lines):** 10 hard national needs, each in two languages, `state: maharashtra`. Each one
  describes the person's situation and shares almost no words with the entry's name.
- **Part 3, Y01-Y10 (10 lines):** hard negatives. They sound like government or help questions, but no entry answers
  them. `gold: []`, `kind: no_match`.
- Every gold was picked by reading the entry's name, summary, eligibility and benefits in
  `data/clean/entries.jsonl`, never by running the search. For a state need, gold is that state's own entry
  (`jurisdiction` equals the asker's state). `also_ok` holds national or related entries that also help.
  Questions are written the way people type on a phone: informal, with slips, and without the scheme's name.
- Counts: 86 scheme, 10 legal, 4 helpline, 10 no_match. By language: English 23, Hindi 22, Tamil 22, Hinglish 22,
  Marathi 21.

## Part 1: state needs (5 languages each)
| # | State | Need | Gold | Also OK |
|---|---|---|---|---|
| S01 | tamil-nadu | Monthly money for a girl from a government school going to college | `scheme:pudhumai-penn-scheme` (Moovalur Ramamirtham Ammaiyar Higher Education Assurance) | - |
| S02 | uttar-pradesh | Money in stages for a newborn daughter | `scheme:ksy` (Kanya Sumangala Yojana) | - |
| S03 | bihar | Loan for higher studies after Class 12 | `scheme:bsccs` (Bihar Student Credit Card) | `scheme:pmvs` |
| S04 | west-bengal | Grant for a poor family's daughter's wedding | `scheme:wbrupashree` (Rupashree Prakalpa) | - |
| S05 | karnataka | Monthly money for the woman head of the household | `scheme:gls` (Griha Lakshmi) | - |
| S06 | odisha | Support for a small farmer or sharecropper | `scheme:kalia` (KALIA) | `scheme:pm-kisan` |
| S07 | assam | Monthly money for a poor widow | `scheme:aos` (Orunodoi 3.0) | `scheme:ignwps` |
| S08 | telangana | Marriage help for a poor SC/ST/BC family's daughter | `scheme:klp` (Kalyana Lakshmi Pathakam) | - |
| S09 | delhi | Pension for a deserted woman with no income | `scheme:dpswdwp` (Delhi Pension Scheme to Women in Distress) | - |
| S10 | gujarat | House for a homeless rural BPL family | `scheme:spay` (Sardar Patel Awas Yojana) | `scheme:pmay-g`, `scheme:daay` |
| S11 | madhya-pradesh | Monthly scholarship for a rural girl with good Class 12 marks | `scheme:gkb` (Gaon Ki Beti) | - |
| S12 | rajasthan | Monthly pension for a person with 40%+ disability | `scheme:cmsasps` (CM Specially Abled Samman Pension) | `scheme:igndps` |
| S13 | haryana | Interest-free house loan for a registered construction worker | `scheme:aphhbocwwb` (Assistance for Purchase of House, HBOCWWB) | - |
| S14 | uttarakhand | Compensation to rebuild a house destroyed by a landslide | `scheme:bhavanuk` (Assistance for Completely Damaged/Destroyed Houses) | `scheme:defamiliesuk` |
| S15 | kerala | Free lawyer: a poor family sued in a land-boundary dispute | `legal:kerala` (KELSA) | `legal:nalsa`, `legal:tele-law` |
| S16 | jharkhand | Free lawyer for bail after a son's arrest | `legal:jharkhand` (JHALSA) | `legal:nalsa`, `legal:tele-law` |

## Part 2: hard national needs (2 languages each)
| # | Languages | Situation as asked | Gold | Also OK |
|---|---|---|---|---|
| P01 | EN, HI | Father borrows for seeds every season; does the government pay farmers a fixed sum? | `scheme:pm-kisan` | `scheme:kcc`, `helpline:pm-kisan` |
| P02 | HG, TA | 30-year-old tailor wants a fixed monthly income after 60 | `scheme:apy` (Atal Pension Yojana) | `scheme:nps-tsep` |
| P03 | HI, MA | The husband who earned for the family died; the family is below the poverty line | `scheme:nfbs` (National Family Benefit Scheme) | `scheme:ignwps` |
| P04 | HG, EN | Cart vendor needs a small loan to restart, with no guarantee | `scheme:pm-svanidhi` | `scheme:pmmy` |
| P05 | EN, TA | Delivery rider wants cheap cover in case of accidental death or a lost limb | `scheme:pmsby` | `scheme:pmjjby` |
| P06 | MA, HG | Hail and unseasonal rain ruin the crop every year | `scheme:pmfby` (PM Fasal Bima) | `scheme:nai`, `helpline:kisan-call-centre` |
| P07 | HI, EN | A hearing aid or wheelchair the family cannot afford | `scheme:sadppfaa` (aids and appliances for disabled persons) | - |
| P08 | TA, HI | Borrows from a moneylender for seed and fertiliser; wants a low-interest bank loan | `scheme:kcc` (Kisan Credit Card) | `helpline:kisan-call-centre` |
| P09 | HG, MA | Cannot withdraw the retirement money deducted from salary at an old job | `helpline:epfo-14470` | `scheme:eps` |
| P10 | TA, EN | Just turned 18 and not on the voters' list | `helpline:voter-1950` | - |

## Part 3: no-match lines
For each line, the data was searched (Python regex over name, summary, eligibility, benefits and tags, in English and Hindi)
to check that no entry answers it.
| # | Lang | State | Text | Why nothing answers it |
|---|---|---|---|---|
| Y01 | EN | maharashtra | us tourist visa interview date is 300 days away... | Visas are issued by foreign embassies. The only entry that mentions a visa is a Rajasthan refund for construction workers going abroad for work. |
| Y02 | HI | maharashtra | an offer-letter format for my private company | No entry covers private hiring. "Offer letter" appears only in the eligibility text of scholarships. |
| Y03 | HG | gujarat | how to start a ₹500 mutual fund SIP | No entry for mutual funds, the share market or SIPs. |
| Y04 | MA | maharashtra | when will the UPSC prelims result come? | Coaching schemes for exam candidates exist, but no entry gives exam results. |
| Y05 | TA | tamil-nadu | today's petrol price in Chennai | Petrol subsidies exist only for other states and groups (Jharkhand, Chandigarh disabled persons, Goa fishermen). None gives fuel prices. |
| Y06 | EN | kerala | Canada PR Express Entry cut-off score | No immigration entry for a foreign country. |
| Y07 | HG | uttar-pradesh | LIC policy surrender value | No LIC or private insurance-policy service. PMJJBY and PMSBY are new cover, not surrender of an existing policy. |
| Y08 | HI | bihar | Patna University semester exam timetable | No university exam service. "Semester" appears only inside scholarship text. |
| Y09 | TA | tamil-nadu | how to get a Singapore work permit | No overseas-employment or emigration entry. The only Singapore hit is an Odisha delegation visit. |
| Y10 | MA | maharashtra | how to download the 7/12 land-record extract online | No land-records service. The 7/12 extract appears only as a required document for Maharashtra farm schemes. |

Hard negatives sit close to real services on purpose. Passport, rail, income tax, Aadhaar and voter helplines and the
Maharashtra RTO and vehicle-registration services do exist, so questions about them were not used as no-match lines.
