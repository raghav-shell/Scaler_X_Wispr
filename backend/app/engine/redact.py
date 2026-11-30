"""Redaction of sensitive numbers BEFORE any extraction, LLM call, log or storage
(CLAUDE.md §4, docs/03 §4.1, DECISIONS #40). Pure.

Detected (digits may be ASCII, Devanagari, Kannada, spaced/hyphenated, or spoken as number
words in Hindi, Kannada or English):
* 12-digit Aadhaar-like run           → ``[REDACTED_LAST4:dddd]``
* 9–18 (or longer) digit account-like  → ``[REDACTED_LAST4:dddd]``
* 10-digit Indian mobile (starts 6–9, optional 91 / 0 prefix) → ``[REDACTED_MOBILE]``
* OTP / PIN / password + 3–8 digits    → ``[REDACTED_OTP]`` (digits dropped entirely)
8-digit date-like runs ("12 03 2024") are left alone (needed for "since when").
"""

from __future__ import annotations

import re
import unicodedata

from .normalize import fold_digits, normalize
from .numbers import digit_string

MARKER_RE = re.compile(r"\[REDACTED[^\]]*\]")

_TOKEN = re.compile(r"[0-9]+|[A-Za-zऀ-ॣ॰-ॿಀ-೿]+")   # Latin, Devanagari, Kannada (F19)
_SEP = re.compile(r"[\s\-.,/–]*")
_OTP_WORDS = {normalize(w) for w in (
    "otp", "pin", "password", "passcode", "mpin", "cvv", "ओटीपी", "पिन", "पासवर्ड", "एमपिन",
    "ಒಟಿಪಿ", "ಓಟಿಪಿ", "ಪಿನ್", "ಪಾಸ್‌ವರ್ಡ್", "ಪಾಸ್ವರ್ಡ್", "ಎಂಪಿನ್",
)}
_FILLERS = {normalize(w) for w in ("aur", "or", "and", "phir", "fir", "then", "और", "फिर", "ಮತ್ತು", "ನಂತರ")}
_MAX_GAP_WORDS = 4  # OTP keyword … up to 4 words … digits


def _tokens(text: str) -> list[tuple[int, int, str, str | None]]:
    out = []
    for m in _TOKEN.finditer(text):
        raw = m.group()
        norm = raw if raw.isdigit() else normalize(raw)
        out.append((m.start(), m.end(), norm, digit_string(norm) if norm else None))
    return out


def _runs(text: str, toks: list) -> list[tuple[int, int, int, int, str]]:
    """Maximal runs of digit tokens separated only by separators → (i0, i1, start, end, digits)."""
    runs, i = [], 0
    while i < len(toks):
        if toks[i][3] is None:
            i += 1
            continue
        j, digits = i, toks[i][3]
        while j + 1 < len(toks):
            k = j + 1
            # a filler word between digit groups ("1234 aur 5678 aur 9012") still joins the run
            if toks[k][3] is None and toks[k][2] in _FILLERS and k + 1 < len(toks) and toks[k + 1][3] is not None:
                k += 1
            if toks[k][3] is None:
                break
            gap = text[toks[j][1]:toks[k][0]]
            if k == j + 1 and _SEP.fullmatch(gap) is None:
                break
            j = k
            digits += toks[j][3]
        runs.append((i, j, toks[i][0], toks[j][1], digits))
        i = j + 1
    return runs


def _classify(digits: str) -> str | None:
    n = len(digits)
    if n < 9:
        return None
    if n == 10 and digits[0] in "6789":
        return "mobile"
    if n == 11 and digits[0] == "0" and digits[1] in "6789":
        return "mobile"
    if n == 12 and digits.startswith("91") and digits[2] in "6789":
        return "mobile"
    if n == 12:
        return "aadhaar"
    return "account"


def redact_detail(text: str) -> tuple[str, list[str]]:
    """Return (clean_text, kinds found) where kinds ⊂ {aadhaar, account, mobile, otp}."""
    if not text:
        return text or "", []
    t = fold_digits(unicodedata.normalize("NFC", text))
    toks = _tokens(t)
    spans: list[tuple[int, int, str]] = []
    kinds: list[str] = []
    runs = _runs(t, toks)
    used_runs: set[int] = set()
    for k, (_i0, _i1, s, e, digits) in enumerate(runs):
        kind = _classify(digits)
        if kind is None:
            continue
        used_runs.add(k)
        kinds.append(kind)
        spans.append((s, e, "[REDACTED_MOBILE]" if kind == "mobile" else f"[REDACTED_LAST4:{digits[-4:]}]"))
    # OTP / PIN: keyword, then a 3–8 digit run within a few words (or right before it).
    for idx, tok in enumerate(toks):
        if tok[2] not in _OTP_WORDS:
            continue
        for k, (i0, i1, s, e, digits) in enumerate(runs):
            if k in used_runs or not 3 <= len(digits) <= 8:
                continue
            if 0 < i0 - idx <= _MAX_GAP_WORDS + 1 or 0 < idx - i1 <= 2:
                used_runs.add(k)
                kinds.append("otp")
                spans.append((s, e, "[REDACTED_OTP]"))
                break
    if not spans:
        return t, []
    spans.sort()
    out, pos = [], 0
    for s, e, rep in spans:
        if s < pos:
            continue
        out.append(t[pos:s])
        out.append(rep)
        pos = e
    out.append(t[pos:])
    return "".join(out), kinds


def redact(text: str) -> tuple[str, bool]:
    """PHASE1_INTERFACES §2: (clean_text, sensitive_found)."""
    clean, kinds = redact_detail(text)
    return clean, bool(kinds)


def strip_markers(text: str) -> str:
    """Remove redaction markers so no extractor ever reads the kept last-4 digits."""
    return MARKER_RE.sub(" ", text)
