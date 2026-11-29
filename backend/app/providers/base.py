"""Provider interfaces, timeouts and the circuit breaker (docs/03 §2, §12).

Rules:
- Startup never probes a provider. Providers are built from env only.
- One attempt per turn per provider; no retries inside a turn (the client
  retries the whole turn with the same turn_id).
- 3 consecutive failures of one provider → degraded for 5 minutes; the
  keyless path is used meanwhile and /api/providers lists it in `degraded`.
- LLM providers receive REDACTED text only (the router redacts first) and only
  extract slots. They never choose a cause, office, document or rule.

STT/TTS adapters (voice-engineer) reuse `CircuitBreaker` through
`request.app.state.breakers.get("sarvam_tts")` etc.
"""

from __future__ import annotations

import asyncio
import json
import re
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable, get_args

from app.contracts import Slots

LLM_TIMEOUT_S = 4.0
BREAKER_THRESHOLD = 3
BREAKER_COOLDOWN_S = 300.0

MonoClock = Callable[[], float]


# ───────────────────────────── circuit breaker ─────────────────────────────

class CircuitBreaker:
    """Consecutive-failure breaker. A success resets the count."""

    def __init__(self, name: str, threshold: int = BREAKER_THRESHOLD,
                 cooldown_s: float = BREAKER_COOLDOWN_S, clock: MonoClock = time.monotonic) -> None:
        self.name = name
        self.threshold = threshold
        self.cooldown_s = cooldown_s
        self._clock = clock
        self._failures = 0
        self._open_until = 0.0
        self._mutex = threading.Lock()

    def available(self) -> bool:
        with self._mutex:
            if self._open_until and self._clock() >= self._open_until:
                # Cooldown over: half-open. One more failure re-opens it.
                self._open_until = 0.0
                self._failures = self.threshold - 1
            return not self._open_until

    @property
    def degraded(self) -> bool:
        return not self.available()

    def record_success(self) -> None:
        with self._mutex:
            self._failures = 0
            self._open_until = 0.0

    def record_failure(self) -> None:
        with self._mutex:
            self._failures += 1
            if self._failures >= self.threshold:
                self._open_until = self._clock() + self.cooldown_s


class BreakerRegistry:
    """One breaker per provider capability, e.g. "sarvam_llm", "sarvam_stt"."""

    def __init__(self, clock: MonoClock = time.monotonic) -> None:
        self._clock = clock
        self._breakers: dict[str, CircuitBreaker] = {}
        self._mutex = threading.Lock()

    def get(self, name: str) -> CircuitBreaker:
        with self._mutex:
            if name not in self._breakers:
                self._breakers[name] = CircuitBreaker(name, clock=self._clock)
            return self._breakers[name]

    def degraded(self) -> list[str]:
        with self._mutex:
            items = list(self._breakers.items())
        return sorted(name for name, b in items if b.degraded)


# ───────────────────────────── LLM slot extraction ─────────────────────────────

class ProviderError(Exception):
    """Any provider failure (HTTP error, bad JSON, empty reply). Message has no user text."""


# Slots the LLM may fill. Never cause_id, office, documents or rules.
LLM_SLOT_FIELDS: tuple[str, ...] = (
    "scheme", "symptom", "since_months", "bank_said", "life_cert_done", "biometric_failed",
    "marked_dead_or_moved", "others_affected", "name_mismatch", "account_changed",
    "account_closed", "lpg_auth_done", "mobile_linked", "ekyc_done", "land_seeded",
)


def _field_schema(name: str) -> dict[str, Any]:
    annotation = Slots.model_fields[name].annotation
    if name == "since_months":
        return {"type": ["integer", "null"]}
    if name == "bank_said":
        return {"type": "array", "items": {"type": "string"}}
    return {"type": "string", "enum": list(get_args(annotation))}


def slot_json_schema() -> dict[str, Any]:
    """Strict JSON schema of the slot delta + per-slot confidence (0..1)."""
    props: dict[str, Any] = {n: _field_schema(n) for n in LLM_SLOT_FIELDS}
    props["confidence"] = {
        "type": "object",
        "properties": {n: {"type": "number"} for n in LLM_SLOT_FIELDS},
        "required": list(LLM_SLOT_FIELDS),
        "additionalProperties": False,
    }
    return {
        "type": "object",
        "properties": props,
        "required": [*LLM_SLOT_FIELDS, "confidence"],
        "additionalProperties": False,
    }


_DEFAULT_SYSTEM = (
    "You extract structured facts from what an Indian welfare beneficiary said (Hindi, Hinglish "
    "or English) about a missing government payment (pension, PM-KISAN, LPG subsidy, scholarship). "
    "Return ONLY a JSON object matching the schema. Use 'unknown' (or null / []) for anything not "
    "clearly stated. Do not guess, do not infer causes, do not give advice. 'since_months' is how "
    "many months ago the problem started. 'bank_said' holds short lowercase tags of what the bank "
    "or office said (aadhaar, kyc, npci, closed, name, dead, biometric). 'confidence' gives 0..1 "
    "for each field. Digits in the text may appear as [REDACTED]; ignore them."
)


@dataclass(frozen=True)
class LLMRequest:
    """What an LLM adapter sends. `user` is redacted text only."""

    system: str
    user: str
    schema: dict[str, Any] = field(default_factory=slot_json_schema)
    schema_name: str = "slots"
    max_tokens: int = 600


# Same pattern as app.engine.redact.MARKER_RE (duplicated so providers never import the engine).
# Redaction markers can carry the last 4 digits ("[REDACTED_LAST4:9012]"); those may be stored
# locally but never sent to a third-party LLM (DECISIONS #59).
_MARKER_RE = re.compile(r"\[REDACTED[^\]]*\]")
_LONG_DIGITS_RE = re.compile(r"\d{4,}")


def strip_for_llm(clean_text: str) -> str:
    """Redacted text → text safe for a third-party LLM: markers carry no digits, no 4+ digit runs."""
    return _LONG_DIGITS_RE.sub("[REDACTED]", _MARKER_RE.sub("[REDACTED]", clean_text))


def default_llm_request(clean_text: str, context: dict[str, Any] | None = None) -> LLMRequest:
    """Generic request (the turn router prefers `app.engine.extract_llm.build_llm_request`)."""
    ctx = json.dumps(context or {}, ensure_ascii=False, sort_keys=True)
    return LLMRequest(system=_DEFAULT_SYSTEM, user=f"Context: {ctx}\nUtterance: {strip_for_llm(clean_text)}")


def clean_slot_delta(raw: Any) -> dict[str, Any]:
    """Keep only known slot keys with values valid for `Slots`; drop the rest.

    Final merge policy (lexicon vs LLM) is the engine's job (docs/03 §4.3).
    """
    if not isinstance(raw, dict):
        raise ProviderError("llm reply is not an object")
    out: dict[str, Any] = {}
    for name in LLM_SLOT_FIELDS:
        if name not in raw:
            continue
        try:
            Slots.model_validate({name: raw[name]})
        except ValueError:
            continue
        value = raw[name]
        if value in ("unknown", None, []):
            continue
        if name == "since_months" and not (isinstance(value, int) and 0 <= value <= 240):
            continue
        if name == "bank_said":
            value = sorted({t.strip().lower() for t in value if isinstance(t, str) and 0 < len(t.strip()) <= 24})
            if not value:
                continue
        out[name] = value
    conf = raw.get("confidence")
    if isinstance(conf, dict):
        out["confidence"] = {
            k: max(0.0, min(1.0, float(v))) for k, v in conf.items()
            if k in out and isinstance(v, (int, float)) and not isinstance(v, bool)
        }
    return out


def parse_json_reply(text: str | None) -> dict[str, Any]:
    if not text or not text.strip():
        raise ProviderError("empty llm reply")
    body = text.strip()
    if body.startswith("```"):  # tolerate a fenced reply
        body = body.strip("`")
        body = body[4:] if body.lower().startswith("json") else body
    try:
        return clean_slot_delta(json.loads(body))
    except json.JSONDecodeError as exc:
        raise ProviderError("llm reply is not JSON") from exc


class LLMProvider(ABC):
    """Slot extractor. `name` matches the contract's Providers.llm literal."""

    name: str = "lexicon"
    breaker_name: str = "lexicon_llm"

    @abstractmethod
    async def extract(self, req: LLMRequest) -> dict[str, Any] | None:
        """Return a cleaned slot delta, or raise ProviderError / httpx errors."""


@dataclass
class LLMResult:
    slots: dict[str, Any] | None
    provider: str | None          # provider actually used, if any
    outcome: str                  # "ok" | "none" | "degraded" | "timeout" | "error"


class LLMRouter:
    """Picks the first configured, non-degraded provider. One attempt per turn."""

    def __init__(self, providers: list[LLMProvider], breakers: BreakerRegistry,
                 timeout_s: float = LLM_TIMEOUT_S) -> None:
        self.providers = providers
        self.breakers = breakers
        self.timeout_s = timeout_s

    @property
    def configured(self) -> bool:
        return bool(self.providers)

    def active(self) -> LLMProvider | None:
        for p in self.providers:
            if self.breakers.get(p.breaker_name).available():
                return p
        return None

    async def extract(self, req: LLMRequest) -> LLMResult:
        if not self.providers:
            return LLMResult(None, None, "none")
        provider = self.active()
        if provider is None:
            return LLMResult(None, None, "degraded")
        breaker = self.breakers.get(provider.breaker_name)
        try:
            slots = await asyncio.wait_for(provider.extract(req), timeout=self.timeout_s)
        except asyncio.TimeoutError:
            breaker.record_failure()
            return LLMResult(None, provider.name, "timeout")
        except Exception:  # noqa: BLE001 — any provider failure → keyless path
            breaker.record_failure()
            return LLMResult(None, provider.name, "error")
        breaker.record_success()
        return LLMResult(slots or None, provider.name, "ok")
