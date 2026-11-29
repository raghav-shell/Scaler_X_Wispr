"""Helpers for slip tests: the real Knowledge plus decided sessions. All numbers here are obviously fake."""

from __future__ import annotations

from datetime import datetime, timezone

from app.contracts import Alternative, Decision, Session, Slots
from app.knowledge.models import Knowledge

NOW = datetime(2026, 11, 29, 10, 30, tzinfo=timezone.utc)
REF = "HS-7K3Q9"

# Obviously fake digit sentinels (leading 0/1, grouped forms) planted in every free-text field.
SENTINELS = [
    "012345678901",        # Aadhaar-like 12 digits
    "0123 4567 8901",      # grouped
    "10987654321012",      # account-like 14 digits
    "019283",              # OTP-like
    "1029",                # last-4-like
]
TRANSCRIPT = (
    "Meri pension March se nahi aayi. Aadhaar 0123 4567 8901 hai, khata 10987654321012, "
    "OTP 019283 aaya tha, aakhri char 1029. SBI 012345678901 branch."
)


def real_knowledge() -> Knowledge:
    """The real, final data in backend/app/data (DECISIONS #48). No copies in tests."""
    from app.knowledge import load_knowledge

    return load_knowledge()


def with_cause(kn: Knowledge, cause_id: str, **update) -> Knowledge:
    """A copy of the knowledge with one cause's fields replaced (to exercise layout rules)."""
    causes = [c.model_copy(update=update) if c.id == cause_id else c for c in kn.causes]
    return kn.model_copy(update={"causes": causes})


def with_outage(kn: Knowledge, **update) -> Knowledge:
    """A copy with the (first) outage entry changed, e.g. status="active"."""
    outages = [kn.outages[0].model_copy(update=update)] + list(kn.outages[1:])
    return kn.model_copy(update={"outages": outages})


def make_session(cause_id: str, *, verified: bool = True, low: bool = False,
                 alternatives: list[Alternative] | None = None, helper: bool = False,
                 session_id: str = "s-test-1", ref: str | None = REF, decided: bool = True,
                 **slot_kw) -> Session:
    slots = Slots(**{"scheme": "pension_oldage", "symptom": "stopped", "since_months": 3, **slot_kw})
    decision = None
    if decided:
        decision = Decision(cause_id=cause_id, confidence=0.45 if low else 0.9, low_confidence=low,
                            alternatives=alternatives or [], verified=verified)
    return Session(id=session_id, created_at=NOW, updated_at=NOW, helper_mode=helper,
                   slots=slots, decision=decision, ref=ref if decided else None)
