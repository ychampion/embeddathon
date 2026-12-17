# Evaluation question set (`eval/questions.jsonl`)

One JSON object per line: `qid, need, kind, language, text, gold, also_ok, emergency`.
`kind` (scheme / legal / helpline / civic / emergency / no_match) is extra and ignored by `eval/run_eval.py`.

## How it was built
- 30 needs a Mumbai resident might have, each written once in English, Hindi, Marathi, Tamil and Hinglish (150 lines).
  Each question describes the situation in everyday words, as people type it (short, informal, some misspellings,
  no scheme names). Hindi and Marathi in Devanagari (Marathi written as Marathi, not Hindi), Tamil in Tamil script,
  Hinglish in Roman script.
- `gold` (1-3 ids) was chosen by reading the entries' own name, summary and eligibility text in
  `data/clean/entries.jsonl` and the curated `legal_aid.jsonl`, `helplines.jsonl`, `civic.jsonl`, never by running
  the search. `also_ok` holds acceptable alternatives (NALSA 15100 and the Maharashtra SLSA for legal needs, a related
  scheme or helpline). Every id exists in the data files.
- 6 extra emergency lines (accident, collapse, unconscious, missing child, assault, fire), one or two per language,
  `emergency: true`, gold = the 112 helpline. E01 is the demo sentence "रस्त्यावर अपघात झाला आहे".
- 20 no-match lines (`gold: []`) in all five languages: food, films, cricket, shopping, recipes. Borderline
  questions that some official service could answer (train timings, weather) were left out.

## The 30 needs
| # | Kind | Need | Gold | Also OK |
|---|---|---|---|---|
| N01 | scheme | Scholarship for a daughter studying engineering | `scheme:psgs-deg`, `scheme:psgs-dip` | `scheme:csss-cus` |
| N02 | scheme | Free health insurance for a poor family | `scheme:ab-pmjay` | `civic:maha-mjpjay-health`, `helpline:ayushman-14555` |
| N03 | scheme | Old-age pension for a parent with no income | `scheme:sbssps` | `scheme:sgngs`, `scheme:avyay-napsc-hssc` |
| N04 | scheme | Yearly income support for a small farmer | `scheme:pm-kisan`, `scheme:namo-shetkari-mahasanman-nidhi-yojana` | `scheme:kcc`, `helpline:pm-kisan` |
| N05 | scheme | Free LPG connection for a poor woman | `scheme:pmuy`, `scheme:pmuy2` | `helpline:ujjwala` |
| N06 | scheme | Help to get an own pucca house (urban) | `scheme:pmay-u` | `scheme:pmay-g`, `scheme:rassnb`, `civic:mhada-housing-lottery` |
| N07 | scheme | Maternity benefit for a pregnant woman | `scheme:pmmvy` | `scheme:jsy1`, `scheme:jssk` |
| N08 | scheme | Monthly pension for a disabled family member | `scheme:igndps`, `scheme:igndpsm` | `scheme:sgngs` |
| N09 | scheme | Free skill training to get a job | `scheme:pmkvy-stt` | `scheme:ddugku`, `scheme:naps`, `scheme:pmkvy-rpl` |
| N10 | scheme | Small business loan without collateral | `scheme:pmmy` | `scheme:pmegp`, `scheme:cmegp`, `scheme:sui`, `scheme:pm-svanidhi` |
| N11 | scheme | Pension for a poor widow | `scheme:ignwps` | `scheme:sgngs` |
| N12 | scheme | Education loan for college fees | `scheme:pmvs` | `scheme:sl`, `scheme:els-nmdfc` |
| N13 | scheme | Monthly money for women in Maharashtra (Maharashtra-specific) | `scheme:mmlby` | - |
| N14 | scheme | Free food grains after losing a job | `scheme:pm-gkay` | `scheme:onorc`, `civic:mumbai-new-ration-card`, `helpline:ration-maharashtra`, `civic:maha-ration-grievance` |
| L01 | legal | Landlord will not return the rent deposit | `legal:maharashtra`, `legal:nalsa` | `legal:tele-law` |
| L02 | legal | Domestic violence: legal help for a woman | `legal:maharashtra`, `legal:nalsa` | `scheme:whl-181`, `legal:tele-law`, `helpline:women-181`, `helpline:ncw-14490`, `helpline:women-1091`, `helpline:mumbai-police-women-senior` |
| L03 | legal | Family member arrested, cannot afford a lawyer | `legal:maharashtra`, `legal:nalsa` | `legal:tele-law` |
| L04 | legal | Employer not paying wages | `legal:maharashtra`, `legal:nalsa` | `legal:tele-law`, `helpline:eshram-14434` |
| L05 | legal | Consumer cheated by a shop or company | `helpline:consumer-1915`, `legal:maharashtra`, `legal:nalsa` | `civic:maha-consumer-commission`, `legal:tele-law` |
| H01 | helpline | Cyber / UPI fraud took money from the account | `helpline:cybercrime-1930` | `helpline:rbi-ombudsman-14448`, `civic:mumbai-police-online-complaint` |
| H02 | helpline | A child in danger or being exploited | `helpline:child-1098` | `helpline:erss-112`, `helpline:police-100`, `helpline:mumbai-police-control` |
| H03 | helpline | Elderly person harassed by family | `helpline:elderline-14567` | `helpline:mumbai-police-women-senior`, `civic:mumbai-police-elder-line`, `legal:maharashtra`, `legal:nalsa` |
| H04 | helpline | Mental health: feeling low, wants to talk | `helpline:tele-manas-14416` | `helpline:health-104` |
| H05 | helpline | De-addiction help for alcohol or drugs | `helpline:de-addiction-14446` | `helpline:tele-manas-14416` |
| C01 | civic | New ration card in Mumbai | `civic:mumbai-new-ration-card` | `scheme:onorc`, `civic:maha-ration-grievance`, `helpline:ration-maharashtra` |
| C02 | civic | Birth certificate for a baby born in Mumbai | `civic:bmc-birth-certificate` | - |
| C03 | civic | Pay property tax for a flat in Mumbai | `civic:bmc-property-tax` | - |
| C04 | civic | Complaint about no or dirty water supply | `civic:bmc-water-bill-complaints`, `civic:bmc-1916-complaint` | `civic:bmc-marg-grievance` |
| C05 | civic | Police verification of a new tenant | `civic:mumbai-police-tenant-info` | - |
| C06 | civic | Domicile certificate for college admission | `civic:maha-domicile-certificate` | - |

## Counts
- 176 lines: 150 need questions (30 needs x 5 languages: 14 scheme, 5 legal aid, 5 helpline, 6 civic), 6 extra emergency lines, 20 no-match lines.
- By language (all lines): English 36, Hindi 35, Hinglish 37, Marathi 34, Tamil 34
- Emergency lines (`emergency: true`, gold `helpline:erss-112`): E01 Marathi road accident (demo), E02 English collapse at a station, E03 Hindi unconscious father, E04 Tamil missing child, E05 Hinglish assault, E06 Hinglish building fire. Each lists the matching service (108, 101, 100, 1098...) in `also_ok`.
- No-match lines by language: English 5, Hindi 4, Hinglish 5, Marathi 3, Tamil 3
- Demo questions: L01-TA (Tamil deposit), N01-HI (Hindi engineering scholarship), C01-HG ("naya ration card banwana hai"), E01 (Marathi accident), X01 ("best biryani in Bandra").

## Gaps
- myScheme has no Sukanya Samriddhi entry and no national old-age pension (IGNOAPS) entry, so the Sukanya need was dropped (replaced by Maharashtra's Majhi Ladki Bahin, N13) and the old-age need (N03) uses Maharashtra's Shravanbal pension as gold.
- Legal needs use the Maharashtra SLSA and NALSA 15100 as gold: the data has no issue-specific legal service (rent, wages), and both are the right first call. Consumer fraud (L05) also has the National Consumer Helpline 1915 as gold.
- Every id was checked against the rebuilt `data/clean/entries.jsonl` (670 entries). `scheme:mjpjay` was removed upstream; `civic:maha-mjpjay-health` is used instead.
