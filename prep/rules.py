"""Plain-code rules that read a scheme's own eligibility and application text.

No model is involved: these are regular expressions. They find
  - who the scheme is for (women only, an age range, an income limit, groups such as students or farmers),
  - which documents the text mentions.
The page labels both as "from the scheme's text" and links the official page for the full rules.
"""
import re

FEMALE = re.compile(r"(?:\b(?:must|should|shall|has to|needs? to) be (?:an? )?(?:woman|women|female|girls?|widows?|pregnant|"
                    r"mothers?|lactating|unmarried (?:woman|girl)|divorced woman)\b|\bonly (?:for )?(?:women|girls|females?|widows)\b|"
                    r"\b(?:applicant|beneficiary|candidate)s? (?:is|are|should be|must be) (?:an? )?(?:woman|women|female|girls?|widows?)\b)"
                    r"(?![^.\n]{0,40}\b(?:or|and/or)\b)", re.I)
MALE = re.compile(r"\b(male|men|man|boys?|transgender|any gender|all genders|both genders|sons?)\b", re.I)
WOMEN_NAME = re.compile(r"\b(women|woman|girls?|mahila|kanya|beti|ladli|matru)\b", re.I)
NOT_WOMEN_NAME = re.compile(r"\b(boys?|men|male|sons?|fighters?|persons?|students? \(boys|yuvak|shramik|hamaal|parents?|family|teachers?)\b|\w/\s*women", re.I)
OTHER_PERSON = re.compile(r"\b(child|children|daughters?|sons?|ward|dependents?|spouse|husband|deceased|"
                          r"girl child|student's|pupil|bride|groom|bridegroom|parents?|father|mother)\b", re.I)

GROUPS = {
    "student": re.compile(r"\b(students?|studying|pursuing|scholarships?|class (?:[1-9]|1[0-2]|ix|x|xi|xii)(?:th)?\b|"
                          r"(?:pre|post)[- ]?matric|undergraduate|postgraduate|ph\.?d|degree course|diploma course)", re.I),
    "farmer": re.compile(r"\b(farmers?|cultivators?|agricultur\w* land|land ?holding|kisan|krishak|sharecroppers?|"
                         r"tenant farmers?|fishermen|fisher(?:wo)?men|fish farmers?|dairy farmers?|livestock owners?)\b", re.I),
    "worker": re.compile(r"\b(construction workers?|unorgani[sz]ed (?:sector )?workers?|labou?rers?|bocw|"
                         r"building and other construction|street vendors?|domestic workers?|e-?shram|"
                         r"registered workers?|beedi workers?|mine workers?|plantation workers?|migrant workers?|"
                         r"artisans?|weavers?|handloom)\b", re.I),
    "disability": re.compile(r"\b(disabilit\w*|disabled|divyang\w*|handicap\w*|pwds?|benchmark disability|"
                             r"blind\w*|deaf\w*|visually impaired|hearing impaired|locomotor)\b", re.I),
    "sc_st": re.compile(r"\b(scheduled castes?|scheduled tribes?|dalit|adivasi|tribal)\b|\b(SC|ST)\b|\bSC/ST\b"),
    "obc": re.compile(r"\b(OBC|other backward class\w*|backward class\w*|EBC|SEBC|NT|VJNT|DNT|most backward)\b"),
    "minority": re.compile(r"\b(minorit(?:y|ies)|muslims?|christians?|sikhs?|buddhists?|jains?|parsis?)\b", re.I),
    "bpl": re.compile(r"\b(BPL|below (?:the )?poverty line|antyodaya|AAY|priority household)\b", re.I),
    "senior": re.compile(r"\b(senior citizens?|old age|elderly|aged persons?|vriddh\w*)\b", re.I),
}

NUM = r"(\d{1,3})"
AGE_SENT = re.compile(r"\b(age|aged|years? old|years? of age)\b", re.I)
AGE_RANGE = re.compile(r"(?:between\s*" + NUM + r"\s*(?:years?)?\s*(?:and|&|to|-|–)|" + NUM + r"\s*(?:years?)?\s*(?:to|-|–))\s*" + NUM + r"\s*years?", re.I)
AGE_MIN_LOOSE = re.compile(r"\bminimum age\b[^.\d]{0,30}?" + NUM + r"\s*years?", re.I)
AGE_MAX_LOOSE = re.compile(r"\b(?:maximum|upper) age(?: limit)?\b[^.\d]{0,30}?" + NUM + r"\s*years?", re.I)
AGE_MIN = re.compile(r"(?:above|over|at least|minimum(?: age)?(?: of)?(?: is)?|not less than|more than|attained(?: the age of)?|"
                     r"completed)\s*" + NUM + r"\s*years?|" + NUM + r"\s*years?(?: of age)?\s*(?:or|and) (?:above|more|older)", re.I)
AGE_MAX = re.compile(r"(?:below|under|less than|not (?:be )?more than|not exceed\w*|maximum(?: age)?(?: of)?(?: is)?|"
                     r"up ?to|upper age limit(?: of)?(?: is)?)\s*" + NUM + r"\s*years?", re.I)
INCOME = re.compile(r"income[^.;\n]{0,80}?(?:not (?:be )?(?:more|exceed)\w*(?: than)?|less than|below|up ?to|upto|"
                    r"maximum(?: of)?|within|does not exceed|under|≤|<)\s*(?:of\s*)?(?:rs\.?|₹|inr)?\s*([\d][\d,]*(?:\.\d+)?)\s*"
                    r"(lakhs?|lacs?|crores?|/-)?", re.I)

DOCS = [
    ("aadhaar", re.compile(r"aadha?ar|\buid\b", re.I), "Aadhaar card", "आधार कार्ड"),
    ("bank", re.compile(r"bank (?:account|passbook|details|statement)|passbook|cancell?ed cheque|\bifsc\b", re.I),
     "Bank passbook or account details", "बैंक पासबुक / खाता विवरण"),
    ("photo", re.compile(r"photograph|passport[- ]size photo|\bphotos?\b", re.I), "Passport-size photo", "पासपोर्ट साइज़ फ़ोटो"),
    ("income", re.compile(r"income certificate|income proof|proof of income|salary slip|income tax return|\bitr\b", re.I),
     "Income certificate", "आय प्रमाण पत्र"),
    ("caste", re.compile(r"caste certificate|community certificate|tribe certificate|caste validity", re.I),
     "Caste certificate", "जाति प्रमाण पत्र"),
    ("domicile", re.compile(r"domicile|residen(?:ce|tial) (?:certificate|proof)|proof of (?:residence|address)|address proof", re.I),
     "Domicile or address proof", "निवास / पते का प्रमाण"),
    ("ration", re.compile(r"ration card", re.I), "Ration card", "राशन कार्ड"),
    ("disability", re.compile(r"disability certificate|\budid\b|certificate of disability", re.I),
     "Disability certificate (UDID)", "दिव्यांगता प्रमाण पत्र (UDID)"),
    ("age", re.compile(r"birth certificate|age proof|proof of age|date of birth (?:certificate|proof)", re.I),
     "Birth certificate or age proof", "जन्म प्रमाण पत्र / आयु प्रमाण"),
    ("bpl", re.compile(r"bpl (?:card|certificate|ration)|antyodaya (?:card|ration)", re.I), "BPL card", "बीपीएल कार्ड"),
    ("marks", re.compile(r"mark ?sheets?|marks? (?:card|memo)|admission (?:letter|receipt|proof)|fee receipt|bonafide", re.I),
     "Marksheet or admission proof", "मार्कशीट / प्रवेश प्रमाण"),
    ("land", re.compile(r"land records?|7/12|satbara|khatauni|land ownership|record of rights|\bpatta\b|khasra|jamabandi", re.I),
     "Land record", "भूमि अभिलेख"),
    ("pan", re.compile(r"\bPAN\b(?: card)?"), "PAN card", "पैन कार्ड"),
    ("voter", re.compile(r"voter (?:id|card)|\bepic\b|electoral photo", re.I), "Voter ID", "मतदाता पहचान पत्र"),
    ("death", re.compile(r"death certificate", re.I), "Death certificate", "मृत्यु प्रमाण पत्र"),
    ("marriage", re.compile(r"marriage certificate|marriage registration", re.I), "Marriage certificate", "विवाह प्रमाण पत्र"),
    ("labour", re.compile(r"labou?r card|worker(?:'s)? (?:registration|identity) card|bocw registration|e-?shram card", re.I),
     "Worker registration card", "श्रमिक पंजीकरण कार्ड"),
]
DOC_LABELS = {k: {"en": en, "hi": hi} for k, _, en, hi in DOCS}


NEG_MAX = re.compile(r"\bnot (?:be )?(?:more than|above|over|older than|exceed\w*)", re.I)
NEG_MIN = re.compile(r"\bnot (?:be )?(?:less than|below|under|younger than)", re.I)
COND = re.compile(r"^\W*(?:\(?[a-z]\)\s*|\(?or\)?\s*-?\s*)?(?:for|if|in case|or|where)\b|\b(?:relax\w*|died|death|membership|experience|of service|service period)\b", re.I)
WOMEN_COND = re.compile(r"\b(?:if|in (?:the )?case|at least|percent|one-third|earmark\w*|reserv\w*|preference|priority)\b|%", re.I)


def _sentences(text):
    return [s for s in re.split(r"(?<=[.;])\s+|\n|•", text or "") if s.strip()]


def _income_inr(num, unit):
    try:
        v = float(num.replace(",", ""))
    except ValueError:
        return None
    u = (unit or "").lower()
    if u.startswith("lakh") or u.startswith("lac"):
        v *= 100000
    elif u.startswith("crore"):
        v *= 10000000
    elif v < 100:  # "2.5" with no unit is almost always lakh in these texts, but too ambiguous: skip
        return None
    return int(v) if 10000 <= v <= 50000000 else None


def derive_rules(name, summary, eligibility):
    """Who the scheme is for, read from its own eligibility text. Missing = not stated / not detected."""
    elig = eligibility or ""
    out = {}
    female = any(FEMALE.search(x) and not WOMEN_COND.search(x) for x in _sentences(elig)) or (WOMEN_NAME.search(name or "") and not NOT_WOMEN_NAME.search(name or ""))
    if female and not MALE.search(elig):
        out["women_only"] = True
    lo, hi = None, None
    for s in _sentences(elig):
        if not AGE_SENT.search(s) or OTHER_PERSON.search(s) or COND.search(s):
            continue
        s = NEG_MIN.sub("at least", NEG_MAX.sub("up to", s))
        m = AGE_RANGE.search(s)
        a, b = (int(m.group(1) or m.group(2)), int(m.group(3))) if m else (0, 0)
        if m and 0 <= a < b <= 120:
            lo = a if lo is None else max(lo, a)
            hi = b if hi is None else min(hi, b)
            continue
        m = AGE_MIN.search(s)
        m2 = None if m else AGE_MIN_LOOSE.search(s)
        if m or m2:
            v = int(m.group(1) or m.group(2)) if m else int(m2.group(1))
            if 0 < v <= 100:
                lo = v if lo is None else max(lo, v)
        m = AGE_MAX.search(s) or AGE_MAX_LOOSE.search(s)
        if m:
            v = int(m.group(1))
            if 0 < v <= 120:
                hi = v if hi is None else min(hi, v)
    if lo is not None and hi is not None and lo >= hi:
        lo = hi = None
    if lo is not None and lo > 0:
        out["min_age"] = lo
    if hi is not None:
        out["max_age"] = hi
    for m in INCOME.finditer(elig):
        v = _income_inr(m.group(1), m.group(2))
        if v and re.search(r"month|p\.\s?m\.|per mensem", elig[max(0, m.start() - 40):m.end() + 25], re.I):
            v *= 12
        if v:
            out["max_income"] = max(out.get("max_income", v), v)
    gtext = "\n".join(x for x in _sentences(elig) if not re.search(r"relax\w*|reserv\w*|preference|priority|concession", x, re.I))
    groups = [g for g, rx in GROUPS.items() if rx.search(gtext)]
    if lo is not None and lo >= 55 and "senior" not in groups:
        groups.append("senior")
    if groups:
        out["groups"] = groups
    return out


def derive_docs(*texts):
    blob = "\n".join(t for t in texts if t)
    return [k for k, rx, _, _ in DOCS if rx.search(blob)]
