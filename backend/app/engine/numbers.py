"""Number words → ints for Hindi (Devanagari + Latin), Kannada (script + Latin) and English, and the
"since when" duration parser (scout report docs/scout/hindi-number-words-digit-detection.md).

Pure and table driven. Numbers become a duration only next to a unit word
("teen mahine", "2 saal"), so "do" (two / "give") is never misread.
"""

from __future__ import annotations

from datetime import datetime

from .normalize import normalize

# value: spellings (Latin Hinglish + Devanagari). Normalised once at import.
_HI_RAW: dict[int, str] = {
    0: "shunya shoonya sunya sifar zero शून्य",
    1: "ek ik one एक", 2: "do two दो", 3: "teen tin three तीन", 4: "char chaar four चार",
    5: "panch paanch five पांच पाँच", 6: "chhe che chhah chah chheh chhai six छह छः छे",
    7: "saat sat seven सात", 8: "aath ath eight आठ", 9: "nau nine नौ", 10: "das dus ten दस",
    11: "gyarah gyara eleven ग्यारह", 12: "barah bara twelve बारह", 13: "terah tera thirteen तेरह",
    14: "chaudah chauda fourteen चौदह", 15: "pandrah pandra fifteen पंद्रह पन्द्रह",
    16: "solah sola sixteen सोलह", 17: "satrah satra seventeen सत्रह", 18: "atharah athara eighteen अठारह",
    19: "unnis unees nineteen उन्नीस", 20: "bees bis twenty बीस", 21: "ikkis इक्कीस", 22: "bais बाईस",
    23: "teis tees_ तेईस", 24: "chaubis chaubees चौबीस", 25: "pachchis pachis पच्चीस", 26: "chhabbis छब्बीस",
    27: "sattais सत्ताईस", 28: "atthais अट्ठाईस", 29: "untis उनतीस", 30: "tees thirty तीस",
    31: "ikattis इकतीस", 32: "battis बत्तीस", 33: "taintis तैंतीस", 34: "chauntis चौंतीस",
    35: "paintis पैंतीस", 36: "chhattis छत्तीस", 37: "saintis सैंतीस", 38: "artis अड़तीस",
    39: "untalis उनतालीस", 40: "chalis chalees forty चालीस", 41: "iktalis इकतालीस", 42: "bayalis बयालीस",
    43: "taintalis तैंतालीस", 44: "chavalis चवालीस", 45: "paintalis पैंतालीस", 46: "chhiyalis छियालीस",
    47: "saintalis सैंतालीस", 48: "artalis अड़तालीस", 49: "unchas उनचास", 50: "pachas fifty पचास",
    51: "ikyavan इक्यावन", 52: "bavan बावन", 53: "tirpan तिरपन", 54: "chauvan चौवन", 55: "pachpan पचपन",
    56: "chhappan छप्पन", 57: "sattavan सत्तावन", 58: "atthavan अट्ठावन", 59: "unsath उनसठ",
    60: "saath sixty साठ", 61: "iksath इकसठ", 62: "basath बासठ", 63: "tirsath तिरसठ", 64: "chausath चौंसठ",
    65: "painsath पैंसठ", 66: "chhiyasath छियासठ", 67: "sadsath सड़सठ", 68: "adsath अड़सठ",
    69: "unhattar उनहत्तर", 70: "sattar seventy सत्तर", 71: "ikhattar इकहत्तर", 72: "bahattar बहत्तर",
    73: "tihattar तिहत्तर", 74: "chauhattar चौहत्तर", 75: "pachhattar पचहत्तर", 76: "chhihattar छिहत्तर",
    77: "satattar सतहत्तर", 78: "athattar अठहत्तर", 79: "unasi उन्यासी", 80: "assi eighty अस्सी",
    81: "ikyasi इक्यासी", 82: "bayasi बयासी", 83: "tirasi तिरासी", 84: "chaurasi चौरासी", 85: "pachasi पचासी",
    86: "chhiyasi छियासी", 87: "sattasi सत्तासी", 88: "atthasi अट्ठासी", 89: "navasi नवासी",
    90: "nabbe ninety नब्बे", 91: "ikyanve इक्यानवे", 92: "baanve बानवे", 93: "tiranve तिरानवे",
    94: "chauranve चौरानवे", 95: "pachanve पचानवे", 96: "chhiyanve छियानवे", 97: "sattanve सत्तानवे",
    98: "atthanve अट्ठानवे", 99: "ninyanve निन्यानवे", 100: "sau hundred सौ",
}

# Kannada (F19): Kannada script + common Latin ("Kanglish") spellings. 0–19 and the tens are
# listed; 21–99 are built as <tens stem> + <unit suffix> (ಮೂವತ್ತು → ಮೂವತ್ತ + ೊಂದು = ಮೂವತ್ತೊಂದು).
_KN_BASE: dict[int, str] = {
    0: "ಸೊನ್ನೆ sonne", 1: "ಒಂದು ondu", 2: "ಎರಡು eradu yeradu", 3: "ಮೂರು mooru muru", 4: "ನಾಲ್ಕು nalku naalku",
    5: "ಐದು aidu aydu", 6: "ಆರು aaru", 7: "ಏಳು elu yelu", 8: "ಎಂಟು entu yentu", 9: "ಒಂಬತ್ತು ombattu ombhattu",
    10: "ಹತ್ತು hattu", 11: "ಹನ್ನೊಂದು hannondu", 12: "ಹನ್ನೆರಡು hanneradu", 13: "ಹದಿಮೂರು hadimooru",
    14: "ಹದಿನಾಲ್ಕು hadinalku", 15: "ಹದಿನೈದು hadinaidu", 16: "ಹದಿನಾರು hadinaaru", 17: "ಹದಿನೇಳು hadinelu",
    18: "ಹದಿನೆಂಟು hadinentu", 19: "ಹತ್ತೊಂಬತ್ತು hattombattu", 20: "ಇಪ್ಪತ್ತು ippattu", 30: "ಮೂವತ್ತು moovattu",
    40: "ನಲವತ್ತು nalavattu", 50: "ಐವತ್ತು aivattu", 60: "ಅರವತ್ತು aravattu", 70: "ಎಪ್ಪತ್ತು eppattu",
    80: "ಎಂಬತ್ತು embattu", 90: "ತೊಂಬತ್ತು tombattu", 100: "ನೂರು nooru",
}
_KN_UNIT_SUFFIX = {1: ("ೊಂದು", "ondu"), 2: ("ೆರಡು", "eradu"), 3: ("ಮೂರು", "mooru"), 4: ("ನಾಲ್ಕು", "nalku"),
                   5: ("ೈದು", "aidu"), 6: ("ಾರು", "aaru"), 7: ("ೇಳು", "elu"), 8: ("ೆಂಟು", "entu"),
                   9: ("ೊಂಬತ್ತು", "ombattu")}
KN_WORDS: dict[int, list[str]] = {n: w.split() for n, w in _KN_BASE.items()}
for _tens in range(20, 100, 10):
    _kn_word, _lat = KN_WORDS[_tens][0], KN_WORDS[_tens][1]
    for _u, (_suf, _lsuf) in _KN_UNIT_SUFFIX.items():
        _join = "a" if _u in (3, 4) else ""
        KN_WORDS[_tens + _u] = [_kn_word[:-1] + _suf, _lat[:-1] + _join + _lsuf]

WORD_TO_INT: dict[str, int] = {}
for _n, _words in _HI_RAW.items():
    for _w in _words.split():
        if _w.endswith("_"):
            continue
        WORD_TO_INT.setdefault(normalize(_w), _n)
for _n, _ws in KN_WORDS.items():      # Hindi wins any clash (setdefault); test_kannada checks none matter
    for _w in _ws:
        WORD_TO_INT.setdefault(normalize(_w), _n)

# Fractions only matter for durations ("dedh saal" = 18 months).
_FRACTIONS = {normalize(w): v for w, v in {
    "dedh": 1.5, "derh": 1.5, "डेढ़": 1.5, "dhai": 2.5, "ढाई": 2.5, "adha": 0.5, "aadha": 0.5, "आधा": 0.5,
    "sava": 1.25, "सवा": 1.25,
    "ಒಂದೂವರೆ": 1.5, "onduvare": 1.5, "ಎರಡೂವರೆ": 2.5, "eraduvare": 2.5, "ಅರ್ಧ": 0.5, "ardha": 0.5,
}.items()}

# unit → months per unit
_UNITS_RAW = {
    1.0: "mahina mahine mahino mahinon mahine mahiney mahene month months maheena महीना महीने महीनों माह "
         "ತಿಂಗಳು ತಿಂಗಳ ತಿಂಗಳಿಂದ ತಿಂಗಳಿನಿಂದ ತಿಂಗಳುಗಳಿಂದ ತಿಂಗಳಾಯಿತು ತಿಂಗಳಾಯ್ತು ತಿಂಗಳಾಗಿದೆ ತಿಂಗಳಿಂದಲೂ "
         "tingalu tingala tingalinda thingalu thingalinda tingla tinglinda",
    12.0: "sal saal saalon varsh baras year years साल सालों वर्ष बरस "
          "ವರ್ಷ ವರ್ಷದಿಂದ ವರ್ಷಗಳಿಂದ ವರ್ಷವಾಯಿತು ವರ್ಷಾಯಿತು ವರ್ಷದಿಂದಲೂ varsha varshadinda varshagalinda",
    0.25: "hafta hafte week weeks हफ्ता हफ्ते सप्ताह ವಾರ ವಾರದಿಂದ ವಾರಗಳಿಂದ ವಾರವಾಯಿತು varadinda",
}
UNIT_MONTHS: dict[str, float] = {}
for _m, _words in _UNITS_RAW.items():
    for _w in _words.split():
        UNIT_MONTHS[normalize(_w)] = _m

_MONTHS_RAW = {
    1: "january jan janvari जनवरी", 2: "february feb farvari फरवरी", 3: "march mar marc मार्च",
    4: "april apr aprail अप्रैल", 5: "may mai_ मई", 6: "june jun जून", 7: "july jul julai जुलाई",
    8: "august aug agast अगस्त", 9: "september sep sept सितंबर सितम्बर", 10: "october oct aktubar अक्टूबर",
    11: "november nov नवंबर नवम्बर", 12: "december dec disambar दिसंबर दिसम्बर",
}
MONTH_NAMES: dict[str, int] = {}
for _m, _words in _MONTHS_RAW.items():
    for _w in _words.split():
        if not _w.endswith("_"):
            MONTH_NAMES[normalize(_w)] = _m
# Kannada month names; "since March" is one fused token (ಮಾರ್ಚ್‌ನಿಂದ, ಜನವರಿಯಿಂದ) or name + ಇಂದ/ನಿಂದ.
_KN_MONTHS = {1: "ಜನವರಿ", 2: "ಫೆಬ್ರವರಿ", 3: "ಮಾರ್ಚ್", 4: "ಏಪ್ರಿಲ್", 5: "ಮೇ", 6: "ಜೂನ್", 7: "ಜುಲೈ", 8: "ಆಗಸ್ಟ್",
              9: "ಸೆಪ್ಟೆಂಬರ್", 10: "ಅಕ್ಟೋಬರ್", 11: "ನವೆಂಬರ್", 12: "ಡಿಸೆಂಬರ್"}
MONTH_SINCE: dict[str, int] = {}
for _m, _name in _KN_MONTHS.items():
    MONTH_NAMES[normalize(_name)] = _m
    for _suf in ("ನಿಂದ", "ಯಿಂದ", "ಇಂದ", "ದಿಂದ"):
        MONTH_SINCE[normalize(_name + _suf)] = _m
for _ambiguous in ("mar", "jan", "sep"):     # "mar" = died, "jan" = people: need "se" right after
    MONTH_NAMES.pop(_ambiguous, None)

_SE = {normalize(w) for w in ("se", "से", "since", "from", "ಇಂದ", "ನಿಂದ", "inda", "ninda")}
_YEAR_WORDS = {normalize(w) for w in ("saal bhar", "sal bhar")}


def word_to_int(token: str) -> int | None:
    """One normalised token → int (digits or number word), else None."""
    if token.isdigit():
        return int(token)
    return WORD_TO_INT.get(token)


def digit_string(token: str) -> str | None:
    """A token as spoken digits for redaction: "1234" → "1234", "teen" → "3", "barah" → "12"."""
    if token.isascii() and token.isdigit():
        return token
    n = WORD_TO_INT.get(token)
    if n is None or n >= 100:
        return None
    return str(n)


def parse_since_months(toks: list[str], now: datetime | None = None) -> int | None:
    """Months since the problem started, from normalised tokens; None if not said.

    "teen mahine" → 3; "do teen mahine" → 3 (upper bound); "dedh saal" → 18; "6 hafte" → 2;
    "saal bhar" → 12; "march se" (with ``now``) → months since that March.
    """
    for i, tok in enumerate(toks):
        unit = UNIT_MONTHS.get(tok)
        if unit is not None and i > 0:
            prev = toks[i - 1]
            val: float | None = None
            n = word_to_int(prev)
            if n is not None and n <= 100:
                val = float(n)
            elif prev in _FRACTIONS:
                val = _FRACTIONS[prev]
            if val is not None:
                return max(1, round(val * unit))
        if tok in ("bhar",) and i > 0 and UNIT_MONTHS.get(toks[i - 1]) == 12.0:
            return 12
    for i, tok in enumerate(toks):
        unit = UNIT_MONTHS.get(tok)
        if unit == 12.0 and i > 0 and toks[i - 1] in {normalize("pichle"), normalize("pichhle"), normalize("पिछले"), "last"}:
            return 12
        if unit == 1.0 and i > 0 and toks[i - 1] in {"ek", normalize("एक")}:
            return 1
    if now is not None:
        for tok in toks:
            m = MONTH_SINCE.get(tok)
            if m is not None:
                diff = (now.month - m) % 12
                return diff if diff > 0 else 1   # "<this month> se" = since this month, not a year
        for i, tok in enumerate(toks[:-1]):
            m = MONTH_NAMES.get(tok)
            if m is not None and toks[i + 1] in _SE:
                diff = (now.month - m) % 12
                return diff if diff > 0 else 1   # "<this month> se" = since this month, not a year
    return None
