# Curation notes

## Legal aid and helplines

Retrieved 2026-12-16. Every number is copied from an official page, and each entry's `source_url` names that page.

### Files
- `legal_aid.jsonl`: 41 entries, all verified. It holds NALSA (15100), the Supreme Court Legal Services Committee, all 36 State/UT Legal Services Authorities from the NALSA directory (https://nalsa.gov.in/directory/), the High Court Legal Services Committee in Mumbai, and Tele-Law (14454).
- `helplines.jsonl`: 45 entries, 34 verified and 11 unverified.

### Sources
- Legal aid:
  - nalsa.gov.in: directory, FAQs (the Section 12 eligibility list) and home page.
  - maharashtra.nalsa.gov.in: contact page and directory page 1.
  - tele-law.in: historical background and contact pages.
- Helplines, by source:
  - Emergency and cybercrime: 112.gov.in, mumbaipolice.gov.in, cybercrime.gov.in.
  - Consumer and banking: consumerhelpline.gov.in, RBI FAQ.
  - Workers and farmers: eshram.gov.in, mkisan.gov.in.
  - Gas, power and food: pmuy.gov.in, mahadiscom.in, mahafood.gov.in.
  - Identity, tax and tourism: uidai.gov.in, incometax.gov.in, hcipos.gov.in.
  - PIB press releases and factsheets: 181, 1098, 14567, 14416, 14446, 1933, 14490, 1033, 1950, 139.
  - BMC "Connect 2026" disaster-management directory (dm.mcgm.gov.in PDF): Mumbai police, fire, 108, 1916, 1077, GRP 1512, BEST, Mahanagar Gas.

### Unverified (`verified: false`, with a note on each)
These are well-known numbers that I could not find on a reachable official page:
- 1078 (disaster)
- 1091 (women)
- 104 (health)
- 14555 (Ayushman Bharat)
- 1964 (CVC)
- 1064 (Maharashtra ACB)
- 14470 (EPFO)
- PM-KISAN 155261 / 011-24300606
- MGNREGA 1800-111-555
- Passport 1800-258-1800
- 1969 (Swachh Bharat)

### Corrections and gaps
- The cybercrime helpline is 1930; 155260 is retired.
- De-addiction is 14446. Tele-MANAS is 14416, with its alternate number reproduced exactly as PIB printed it.
- NCW also has the short code 14490, alongside WhatsApp 7827170170.
- The numbers for the Mumbai City and Mumbai Suburban DLSAs are on script-loaded MSLSA directory pages that I could not read, so those entries are omitted. The Mumbai High Court Legal Services Committee entry stands in for them.
- No official page gave a transgender helpline or an animal helpline. BMC lists only NGO animal ambulances. Neither is included.
- Ladakh has no phone number in the NALSA directory, so its entry uses 15100 with a note.
- Odisha, Andaman & Nicobar and Lakshadweep have no website listed, so their `official_url` is the NALSA directory.

## Mumbai civic services

File: `civic.jsonl`, 44 entries (28 Mumbai, 16 Maharashtra-wide), retrieved 2026-12-16. Categories: utilities 8, certificates 7, grievance 6, police 5, transport 5, business 4, food_supply 4, health 3, housing 2. Field order follows `legal_aid.jsonl` plus `application_mode`.

Sources (official only): BMC portal (portal.mcgm.gov.in: Health, Insecticide, Shops & Establishments, Trade licence, Fire NOC pages, home page ticker, Civic Diary 2026 PDF, Aapla Davakhana list PDF), dm.mcgm.gov.in (1916), marg.mcgm.gov.in, ptaxportal/aquaptax.mcgm.gov.in, autodcr.mcgm.gov.in; Aaple Sarkar certificate pages and grievances.maharashtra.gov.in; controllerofrationing-mumbai.gov.in, mahafood.gov.in, rcms.mahafood.gov.in; mumbaipolice.gov.in; mahatrafficechallan.gov.in; mahadiscom.in, bestundertaking.com, adanielectricity.com, tatapower.com; mhada.gov.in; transport.maharashtra.gov.in, parivahan.gov.in; mpcb.gov.in; grahak.maharashtra.gov.in; phd.maharashtra.gov.in and zpjalna.maharashtra.gov.in (MJPJAY).

Verified: 33 entries have a number shown on an official page of that service (some numbers come from a sibling page of the same department, named in `note`, e.g. the rationing Contact Us page, Civic Diary 2026, Mumbai Police footer).

No number on the source page (verified=false, number null): bmc-birth-certificate, bmc-death-certificate, bmc-property-tax, bmc-shop-establishment, bmc-trade-licence, bmc-health-licence, bmc-building-permission, bmc-fire-noc, bmc-hospitals-dispensaries (only Hitguj 022-24131212 in alt_numbers), mumbai-police-tenant-info, mumbai-police-servant-verification.

Caveats: tata-power-mumbai 19123 / 1800-209-5161 sits under a block also labelled "investor helpline" on the page; bmc-pothole-road-complaint uses the general 1916 line (no pothole page found); mpcb 022-67808888 is the head office, not a complaint line; 1967 is described on mahafood.gov.in as for BSNL/MTNL customers. jeevandayee.gov.in, scdrc.maharashtra.gov.in, vahan.parivahan.gov.in and citizen.mahapolice.gov.in failed to load; substitutes are named in each entry. Marathi official names are in `name_hi` (Aaple Sarkar certificates, MJPJAY) with "Marathi" in `note`.
