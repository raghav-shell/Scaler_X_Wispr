"""Optional LLM slot extraction — pure parts only (docs/03 §4.3, DECISIONS #3, #37).

* `build_llm_request(clean_text, session, kn)` → the provider request (system prompt with
  6 few-shot examples, Hinglish + Devanagari; the user text is ALREADY REDACTED).
* `parse_llm_reply(raw)` → validated slot dict (unknown keys/values dropped).
* `merge(lexicon_delta, llm_slots)` → merged delta. Lexicon wins on conflicts unless the LLM
  confidence is higher AND the lexicon confidence < 0.7. The LLM only fills slots: it can
  never set a cause, office, document or rule — those keys are not even accepted.
The network call itself lives in app/providers (platform-engineer).
"""

from __future__ import annotations

import json
from typing import Any

from app.contracts import Slots

LLM_FIELDS = (
    "scheme", "symptom", "since_months", "bank_said", "life_cert_done", "biometric_failed",
    "marked_dead_or_moved", "others_affected", "name_mismatch", "account_changed",
    "account_closed", "lpg_auth_done", "mobile_linked", "ekyc_done", "land_seeded",
)
BANK_TAGS = ("aadhaar", "npci", "kyc", "closed", "name", "dead", "biometric")
DEFAULT_LLM_CONF = 0.6
LEXICON_WEAK = 0.7

SYSTEM = (
    "You extract structured facts from what an Indian welfare beneficiary (or a helper) said, in Hindi, "
    "Hinglish or English, about a missing government payment (pension, PM-KISAN, LPG subsidy, scholarship). "
    "Extract ONLY the fields of the JSON schema. If a field is not clearly stated, use \"unknown\" "
    "(null for since_months, [] for bank_said). Do not infer causes, offices, documents or advice. "
    "since_months = how many months ago the problem started. bank_said = what the bank/office said, as tags "
    f"from: {', '.join(BANK_TAGS)}. confidence = 0..1 per field. Text like [REDACTED_…] is hidden data; ignore it."
)

FEW_SHOT = [
    ("Meri budhapa pension teen mahine se nahi aayi",
     {"scheme": "pension_oldage", "symptom": "stopped", "since_months": 3}),
    ("पेंशन मंज़ूर हुई थी पर एक बार भी पैसा नहीं आया, बैंक वाले बोले आधार लिंक करो",
     {"scheme": "pension_unknown", "symptom": "never_started", "bank_said": ["aadhaar"]}),
    ("Gas cylinder poore daam par mil raha hai, maine angootha nahi lagwaya",
     {"scheme": "lpg", "symptom": "lpg_full_price", "lpg_auth_done": "no"}),
    ("passbook mein paisa dikhta hai par bank nikalne nahi deta, KYC bolte hain",
     {"scheme": "unknown", "symptom": "credited_cant_withdraw", "bank_said": ["kyc"]}),
    ("हमारे गाँव में सबकी पेंशन रुकी है",
     {"scheme": "pension_unknown", "symptom": "stopped", "others_affected": "yes"}),
    ("Inka PM kisan ka paisa nahi aaya, eKYC nahi hua",
     {"scheme": "pm_kisan", "symptom": "stopped", "ekyc_done": "no"}),
]


def _shot(text: str, partial: dict) -> str:
    full: dict[str, Any] = {f: ("unknown" if f not in ("since_months", "bank_said") else None) for f in LLM_FIELDS}
    full["bank_said"] = []
    full.update(partial)
    full["confidence"] = {f: (0.9 if f in partial else 0.0) for f in LLM_FIELDS}
    return f"Utterance: {text}\nJSON: {json.dumps(full, ensure_ascii=False)}"


def system_prompt() -> str:
    return SYSTEM + "\n\nExamples:\n" + "\n\n".join(_shot(t, p) for t, p in FEW_SHOT)


def build_llm_request(clean_text: str, session, kn=None):
    """Hook used by app/api/turn.py. `clean_text` must already be redacted."""
    from app.providers.base import LLMRequest   # imported lazily; providers are outside the engine

    from .redact import MARKER_RE, redact
    safe, _ = redact(clean_text)                 # belt and braces: redact again
    safe = MARKER_RE.sub("[REDACTED]", safe)     # DECISIONS #59: not even the last 4 digits reach an LLM

    ctx = {"state": session.state.value, "question": next((a for a in reversed(session.asked)
                                                           if not a.startswith("x:")), None)}
    return LLMRequest(system=system_prompt(),
                      user=f"Context: {json.dumps(ctx, sort_keys=True)}\nUtterance: {safe}")


def parse_llm_reply(raw: Any) -> dict:
    """Validate an LLM reply (dict or JSON string) → {field: value, "confidence": {...}}; {} if invalid."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return {}
    if not isinstance(raw, dict):
        return {}
    out: dict[str, Any] = {}
    for f in LLM_FIELDS:
        if f not in raw:
            continue
        v = raw[f]
        if v in ("unknown", None, [], ""):
            continue
        if f == "since_months":
            if isinstance(v, int) and not isinstance(v, bool) and 0 < v <= 240:
                out[f] = v
            continue
        if f == "bank_said":
            if isinstance(v, list):
                tags = [t.strip().lower() for t in v if isinstance(t, str) and t.strip().lower() in BANK_TAGS]
                if tags:
                    out[f] = list(dict.fromkeys(tags))
            continue
        try:
            Slots.model_validate({f: v})
        except ValueError:
            continue
        out[f] = v
    conf = raw.get("confidence")
    if isinstance(conf, dict):
        out["confidence"] = {k: float(c) for k, c in conf.items()
                             if k in out and isinstance(c, (int, float)) and 0 <= c <= 1}
    return out


LLM_OVERRIDE_SLOTS = ("others_affected", "marked_dead_or_moved")   # = decide.OVERRIDE_SLOTS
LLM_OVERRIDE_CAP = 0.75


def merge(lex_delta: dict, llm_slots: dict | None) -> dict:
    """docs/03 §4.3 merge. `lex_delta`: {slot: (value, conf), "_schemes": [(scheme, conf)], …}."""
    if not llm_slots:
        return lex_delta
    llm = parse_llm_reply(llm_slots)
    confs = llm.pop("confidence", {}) or {}
    out = dict(lex_delta)
    for f, v in llm.items():
        c = float(confs.get(f, DEFAULT_LLM_CONF))
        if f in LLM_OVERRIDE_SLOTS:
            # hard-override facts ("whole village", "marked dead") from the LLM alone are never
            # "sure": capped below the 0.8 read-back threshold so the person confirms them first
            # (DECISIONS #62; the AI listens, the person and the rules decide)
            c = min(c, LLM_OVERRIDE_CAP)
        if f == "scheme":
            schemes = list(out.get("_schemes", []))
            if not schemes:
                out["_schemes"] = [(v, c)]
            elif schemes[0][1] < LEXICON_WEAK and c > schemes[0][1]:
                out["_schemes"] = [(v, c)] + schemes[1:]
            continue
        if f == "bank_said":
            cur = list(out.get("bank_said", ([], 0.0))[0])
            out["bank_said"] = (cur + [t for t in v if t not in cur], max(out.get("bank_said", ([], 0.0))[1], c))
            continue
        if f not in out:
            out[f] = (v, c)
        else:
            lv, lc = out[f]
            if lv != v and lc < LEXICON_WEAK and c > lc:
                out[f] = (v, c)
    return out
