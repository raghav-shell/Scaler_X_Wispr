# Scout: Hindi + English number words → digits, and digit-sequence detection for redaction

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
(a) Turn spoken numbers into ints for slots: "teen mahine", "तीन महीने", "do saal", "barah", "बारह" → 3, 3, 2, 12, 12; also English ("three months"). Range needed is small: months/years/count 1–100, plus "dedh/dhai" (1.5/2.5) optional.
(b) Detect Aadhaar-like (12 digits), account-like (9–18 digits) and "OTP/PIN + digits" for redaction before logging/LLM/storage. Digits may be spaced ("1234 5678 9012"), hyphenated, Devanagari (०-९), or spoken as words ("ek do teen char…"). Pure Python, deterministic, no I/O.

## Candidates

| Name | Link | Licence | Last release | Size/platform | Hindi fit | Risks |
|---|---|---|---|---|---|---|
| word2number | https://pypi.org/project/word2number/ | MIT | 1.1, 2017-06 | sdist only, no wheel | English only | Stale; no Hindi. |
| indic-transliteration / indic-nlp-library | see normalisation report | MIT | — | — | No words→number feature found (unverified beyond README) | Not a fit. |
| num2words / indic-num2words | PyPI | LGPL (num2words) | — | — | Reverse direction only (number→words) | Wrong direction, licence. |
| **Own implementation** | — | ours | — | ~80 lines + a YAML/py table | Exact control over Hinglish + Devanagari spellings | We write ~100 table entries. |

No maintained, permissively licensed Python library converting Hindi/Hinglish number words to digits was found. Hindi 1–100 are irregular (each number is its own word: "ikkis", "pachpan", "nabbe"), so the core is a lookup table anyway, which is the whole of any library.

## Recommendation
**Own implementation, no dependency.** Small own code beats a dependency here.

Parsing (in `engine/numbers.py` or inside `extract_rules.py`, pure):
- Table `HI_NUM`: 0–100 in Devanagari and the 1–3 common Latin spellings each (e.g. 12: `बारह, barah, baarah, bara`), plus `sau/सौ`=100, `hazaar/हज़ार`=1000, `dedh/डेढ़`=1.5, `dhai/ढाई`=2.5, `aadha`=0.5. Run the same normaliser (topic 1 report) over the table at load, so `baarah`→`barah` folds match.
- English 0–20, tens, `hundred` (tiny table; skip word2number).
- Only map **unit-adjacent** words to slots ("teen mahine", "2 saal"), so "do" (two / "give") is not misread: require a following unit word (`mahina/mahine/महीने/saal/साल/baar/din`) or a question context expecting a number.

Redaction (in `engine/redact.py`):
1. Normalise Devanagari digits → ASCII first.
2. Collapse spoken digit runs: a sequence of ≥4 single-digit words ("ek do teen char", "एक दो तीन चार", "one two…") → digit string, kept only for detection.
3. Regex on the normalised text with separators allowed:
   `(?<!\d)(?:\d[\s\-.]?){8,17}\d(?!\d)` → count digits: 12 → Aadhaar-like, 9–18 → account-like; replace with `[REDACTED]` keeping at most the last 4 digits.
   `\b(otp|pin|ओटीपी|पिन)\b\D{0,10}\d{4,8}` → redact.
4. Return `(clean_text, flags)`; the flag triggers the spoken "Poora number mat boliye…" prompt.

Install line: none.

Sketch:
```python
DEV = str.maketrans("०१२३४५६७८९", "0123456789")
RUN = re.compile(r"(?<!\d)(?:\d[\s\-.]?){8,17}\d(?!\d)")
def redact(text: str) -> tuple[str, set[str]]:
    t, flags = collapse_spoken_digits(text.translate(DEV)), set()
    def sub(m):
        d = re.sub(r"\D", "", m.group())
        flags.add("aadhaar_like" if len(d) == 12 else "account_like")
        return "[REDACTED-" + d[-4:] + "]"
    t = RUN.sub(sub, t)
    t, n = OTP.subn("[REDACTED-OTP]", t)
    if n: flags.add("otp")
    return t, flags
```
Note: dates ("12 03 2024" = 8 digits) and phone numbers (10 digits) fall in/near the account range. Decide in DECISIONS.md: phone (10 digits starting 6–9) is still redacted (safer), dates under 9 digits are not.

How to test: pytest table with synthetic numbers only (never real ones): spaced, hyphenated, Devanagari, spoken-word runs, mixed scripts, 8-digit date (not redacted), "OTP 4521", "मेरा पिन ४५२१". Property test: output never contains ≥9 consecutive digits after removing separators.

## Rejected
- word2number: English only, unmaintained, no wheel.
- num2words family: wrong direction; num2words is LGPL.

## Request for fetcher
None.
