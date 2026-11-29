# Scout: Hindi/Hinglish normalisation + Devanagari↔Latin transliteration (for keyword matching)

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
`extract_rules.py` must match lexicon keywords whether the transcript comes back in Devanagari ("पेंशन नहीं आई"), Latin Hinglish ("pension nahi aayi") or mixed. Pure Python, `python:3.11-slim`, no model downloads, deterministic, tiny.

Key fact for the design: Chrome Web Speech `hi-IN` usually returns **Devanagari even for English loanwords** ("बैंक", "केवाईसी", "आधार सीडिंग"). So the lexicon must hold Devanagari forms of English words, not only Hindi words.

## Candidates

| Name | Link | Licence | Last release | Size/platform | Hindi fit | Risks |
|---|---|---|---|---|---|---|
| indic-transliteration | https://pypi.org/project/indic-transliteration/ | MIT (PyPI classifier) | 2.3.83, 2026-11-26 | pure-py wheel, ~0.8 MB + deps `regex`, `typer`, `toml`, `roman`, `tqdm`, `backports.functools_lru_cache` | Good scheme-accurate Devanagari→ITRANS/HK/IAST | Output keeps schwa and scheme marks: "पेंशन"→`peMshana`, never `pension`. Not useful for Hinglish matching without an extra skeleton step. Pulls CLI deps we don't need. |
| anyascii | https://pypi.org/project/anyascii/ | ISC (seen in package metadata) | current | pure-py, ~2.5 MB | Drops schwa: "पेंशन नहीं आई"→`pemsn nhim ai`, "तीन महीने से"→`tin mhine se` | Lossy (vowels dropped inconsistently); still not equal to Hinglish spellings. |
| aksharamukha | https://pypi.org/project/aksharamukha/ | **AGPL-3.0** | 2.3, 2024-10 | heavy deps (lxml, fonttools, pykakasi, requests) | Very good | Licence → reject. |
| Unidecode | https://pypi.org/project/Unidecode/ | **GPL-2.0+** | 1.4.0 | pure-py | ok | Licence → reject. |
| indic-nlp-library | https://pypi.org/project/indic-nlp-library/ | MIT | 0.92, 2023-05 | needs pandas, numpy, morfessor, sphinx; external resources dir for many features | Normaliser good | Heavy, stale; resource download for transliteration. Reject. |
| **Own normaliser + dual-script lexicon** | — | ours | — | ~60 lines | Exactly what we need | We must write and test it. |

Smoke test done in `/tmp/scout-all` (py3.11 venv): outputs above are real.

## Recommendation
**Write our own ~60-line normaliser in `engine/extract_rules.py` (or `engine/normalise.py`); add no dependency.** The lexicon (`lexicon.yaml`) lists each keyword in both scripts (`["pension", "पेंशन", "penshan"]`). Normalisation:
1. Unicode NFC; remove nukta (U+093C) and ZWJ/ZWNJ; chandrabindu (ँ) → anusvara (ं).
2. Devanagari digits ०-९ → 0-9 (share with the numbers module).
3. Lowercase Latin; strip punctuation except digits; collapse whitespace.
4. Latin spelling folds: `aa→a`, `ee→i`, `oo→u`, `w→v`, `z→j`, `ph→f`, double consonants → single, trailing `h` drop (`nahin/nahi/nhi`). Apply the same folds to lexicon entries at load time.
5. Optional cross-script fallback: a ~40-entry Devanagari→Latin "skeleton" table (consonants only, matras dropped) used for both sides when exact matching fails. Only add it if scenarios show misses.

Install line: none.

Usage sketch:
```python
import unicodedata, re
DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
FOLDS = [(r"aa", "a"), (r"ee", "i"), (r"oo", "u"), (r"w", "v"), (r"z", "j"), (r"ph", "f"), (r"(.)\1", r"\1")]
def normalise(text: str) -> str:
    t = unicodedata.normalize("NFC", text).replace("़", "").replace("‍", "").replace("‌", "")
    t = t.replace("ँ", "ं").translate(DEV_DIGITS).lower()
    t = re.sub(r"[^\w\s]", " ", t)          # \w keeps Devanagari letters + matras
    for a, b in FOLDS:
        t = re.sub(a, b, t)
    return re.sub(r"\s+", " ", t).strip()
# lexicon entries normalised once at load; match = any(f" {kw} " in f" {t} ") per tag
```
Caveat: `\w` in Python `re` treats Devanagari matras (Mn/Mc) as word chars, which is what we want; verify with a test.

How to test: table-driven pytest with ~30 pairs (Devanagari, Hinglish, mixed, misspelt: "aadhar/aadhaar/आधार", "nahi/nahin/नहीं", "kyc/केवाईसी", "jeevan praman/जीवन प्रमाण") asserting the same lexicon tag fires.

## Rejected
- aksharamukha: AGPL. Unidecode: GPL.
- indic-transliteration: fine licence but scheme output ≠ Hinglish; extra deps for nothing. Keep as a fallback only if we later need proper romanisation for display (we don't; the slip is bilingual from YAML).
- anyascii: lossy, and our own skeleton table is more predictable.
- indic-nlp-library: heavy, stale.

## Request for fetcher
None.
