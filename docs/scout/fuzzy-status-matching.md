# Scout: fuzzy matching of portal/SMS status strings

Date: 2026-11-29 · Scout: open-source-scout · Status: decided

## Need and constraints
Tier-2 input: user reads out or types a status message ("Payment failed – Aadhaar not seeded with bank (NPCI)", "Account inactive", "KYC pending"). Match it against known status patterns in YAML with token-set style scoring. Must run in `python:3.11-slim` with wheels for linux/amd64 **and** linux/arm64, no compiler at build.

## Candidates

| Name | Link | Licence | Last release | Size/platform | Hindi fit | Risks |
|---|---|---|---|---|---|---|
| **rapidfuzz** | https://pypi.org/project/rapidfuzz/ · https://github.com/rapidfuzz/RapidFuzz | MIT (PyPI metadata) | 3.14.6, 2026-08-30 | ~4.3 MB installed; cp311 manylinux wheels for x86_64 **and** aarch64 (+ musllinux) confirmed on PyPI; no required deps | Works on Unicode strings; `token_set_ratio("पेंशन नहीं आई","पेंशन आई नहीं")` = 100 in our test | `requires_python >=3.11` for this release; fine for 3.11, pin it. |
| thefuzz | https://pypi.org/project/thefuzz/ | MIT | 0.22.1, 2024-01 | wrapper that depends on rapidfuzz | same | Extra layer for nothing. |
| jellyfish | https://pypi.org/project/jellyfish/ | MIT | 1.3.0, 2026-10 | wheels amd64+arm64 | Edit distances/phonetic (English phonetics) | No token-set ratio. |
| difflib (stdlib) | Python docs | PSF | — | 0 MB | ok | No token-set; slower; would need our own token logic. Fine fallback. |

Smoke test (py3.11 venv, `/tmp/scout-all`), vs "Payment failed: Aadhaar not seeded with bank account (NPCI)", `processor=utils.default_process`:
- "aadhaar not seeded" → token_set 100
- "Payment Failed - Aadhaar Not Seeded" → 100
- "AADHAR NOT SEEDED IN NPCI" → 75 (spelling "aadhar" costs points)
- "account inactive" → 61 (a different status; must not match)

## Recommendation
**rapidfuzz 3.14.x.** `rapidfuzz==3.14.6` in `backend/requirements.txt`.

Use it on text already passed through our normaliser (topic 1), which folds `aadhar/aadhaar`, so the 75 case becomes 100. Threshold ≥ 85 for a match, 70–85 → treat as low confidence and read back for confirmation; below 70 → no match. Pick the best pattern with `process.extractOne`; ties resolved by YAML order (deterministic).

```python
from rapidfuzz import fuzz, process
PATTERNS = {p_norm: status_id for ...}  # built once from YAML at load
def match_status(text: str) -> tuple[str | None, float]:
    hit = process.extractOne(normalise(text), PATTERNS.keys(), scorer=fuzz.token_set_ratio)
    if not hit or hit[1] < 70:
        return None, 0.0
    return PATTERNS[hit[0]], hit[1] / 100
```
Caveat: token_set_ratio gives 100 when the shorter string's tokens are a subset; very short inputs ("failed") would score 100 against many patterns. Require ≥2 content tokens or ≥ the pattern's key token (e.g. "seeded") before accepting.

How to test: pytest with ~20 real-format status strings (from docs/04 sources, synthetic values only) incl. misspellings, Devanagari readings ("आधार सीडेड नहीं"), and negatives that must stay below threshold.

## Rejected
- thefuzz: only wraps rapidfuzz.
- jellyfish: no token-set scoring.
- difflib: workable fallback but slower and needs own token logic; no reason to prefer it given rapidfuzz has arm64 wheels.

## Request for fetcher
None.
