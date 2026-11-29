"""Hindi / Hinglish text normaliser for keyword matching (docs/03 §4.2, scout report
docs/scout/hindi-normalisation-transliteration.md). Pure, no I/O, no dependency.

Both the transcript and every lexicon phrase go through `normalize()`, so spelling
variants on either side fold to the same form:

* Unicode NFC; nukta, ZWJ/ZWNJ removed; chandrabindu → anusvara; candra-o → o.
* Devanagari digits → ASCII digits.
* Devanagari vowel length folded (ी→ि, ू→ु, ई→इ, ऊ→उ) and half nasal + consonant → anusvara
  (पेन्शन → पेंशन), because ASR output varies on exactly these.
* Latin lowercased; hyphens inside Latin words joined ("e-KYC" → "ekyc");
  folds aa→a, ee→i, oo→u, w→v, z→j, ph→f, q→k, doubled letters → one (letters only, never digits).
* Everything else (punctuation, danda, symbols) → space.

Python's ``re`` does not treat Devanagari matras/virama as ``\\w``, so explicit ranges are used.
"""

from __future__ import annotations

import re
import unicodedata

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

_DEV = "ऀ-ॣ०-ॿ"          # Devanagari block without the dandas
_KEEP = re.compile(rf"[^a-z0-9{_DEV}\s]")
_LATIN_HYPHEN = re.compile(r"(?<=[a-z])[-‐‑](?=[a-z])")
_HALF_NASAL = re.compile("[नमणङञ]्(?=[क-ह])")
_DEV_FOLD = str.maketrans({"ी": "ि", "ू": "ु", "ई": "इ", "ऊ": "उ", "ॉ": "ो", "ऑ": "ओ", "ॅ": "े", "ँ": "ं"})
_DROP = dict.fromkeys(map(ord, "़‌‍­"), None)   # nukta, ZWNJ, ZWJ, soft hyphen
_LATIN_WORD = re.compile(r"[a-z]+")
_FOLDS = (("aa", "a"), ("ee", "i"), ("oo", "u"), ("w", "v"), ("z", "j"), ("ph", "f"), ("q", "k"))
_DOUBLE = re.compile(r"([a-z])\1+")
_TOKEN = re.compile(rf"[a-z0-9{_DEV}]+")


def fold_digits(text: str) -> str:
    """Devanagari digits → ASCII (used by redaction before anything else)."""
    return text.translate(DEV_DIGITS)


def _fold_latin(word: str) -> str:
    for a, b in _FOLDS:
        word = word.replace(a, b)
    return _DOUBLE.sub(r"\1", word)


def normalize(text: str) -> str:
    """Return the matching form of ``text``: lowercase, folded, single-spaced."""
    if not text:
        return ""
    t = unicodedata.normalize("NFC", text).translate(_DROP)
    t = t.translate(DEV_DIGITS).lower().translate(_DEV_FOLD)
    t = _HALF_NASAL.sub("ं", t)
    t = _LATIN_HYPHEN.sub("", t)
    t = _KEEP.sub(" ", t)
    t = _LATIN_WORD.sub(lambda m: _fold_latin(m.group()), t)
    return " ".join(t.split())


def tokens(text: str) -> list[str]:
    """Normalised tokens of ``text``."""
    return _TOKEN.findall(normalize(text))


def apply_variants(toks: list[str], variants: dict[str, str]) -> list[str]:
    """Map whole-token spelling variants (``nahin`` → ``nahi``) to one canonical token."""
    return [variants.get(t, t) for t in toks]
