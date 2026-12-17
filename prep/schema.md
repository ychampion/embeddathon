# Entry schema (`data/clean/entries.jsonl`, one JSON object per line)

| Field | Meaning |
|---|---|
| id | `scheme:<slug>`, `legal:<state>`, `helpline:<name>`, `civic:<name>` |
| kind | scheme, legal_aid, helpline, civic_service |
| name_en, name_hi | Official name; Hindi only when the source has it |
| summary_en, summary_hi | Source's own short description |
| benefits_en, eligibility_en, eligibility_hi, how_to_en | Source text (markdown stripped) |
| application_mode | online / offline / both, when given |
| number, alt_numbers, hours | Phone contact as published |
| jurisdiction | national, maharashtra, mumbai |
| department | Nodal department or authority |
| benefit_type | From myScheme (Cash, Kind, Composite...) |
| for_individuals | false for schemes aimed at institutions or companies |
| category | myScheme category or our own for non-scheme entries |
| official_url | Live official page (myScheme: https://www.myscheme.gov.in/schemes/<slug>) |
| source_url, source_name, licence | Where the record came from and its terms |
| verified | true when the number was seen on an official page |
| retrieved_on | Date the source was read |
| note | Corrections (for example retired numbers) |

Text embedded per entry: `name_en + summary_en`; `name_hi + summary_hi` when Hindi exists; optionally `eligibility_en`. Scored by the best vector.
