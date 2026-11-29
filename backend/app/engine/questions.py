"""Adaptive question choice (docs/03 §4.5, docs/02 §7.3, docs/04 §3). Pure.

Each question maps to one slot. The engine asks ≤ 3, never one whose slot is already
known with confidence ≥ 0.8, and picks the one with the highest expected information
gain about the cause:

    gain(q) = (1 − p_unknown(q)) · I(Cause; Answer)

Cause weights come from the current evidence (prior × 2^evidence, docs/03 §4.4 scoring),
P(answer | cause) from the cause's `requires_any` / `expects` / `bank_said_tags` /
`contradicts` for that slot (uniform when the cause doesn't care), and `p_unknown` is how
often people answer "pata nahi" to that question (bank_said is often unknown). Hard-override
causes (priority < 10: state-side, marked dead) weigh OVERRIDE_BOOST more because missing
them sends people on useless trips. Gains are rounded to 2 decimals; ties go to the
docs/02 §7.3 table order.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from app.contracts import Slots

from .decide import evaluate, is_known, scheme_matches

MAX_QUESTIONS = 3
KNOWN_CONF = 0.8
OVERRIDE_BOOST = 3.0
FIX_PREFIX = "fix:"


@dataclass(frozen=True)
class Question:
    id: str                           # also the prompt key suffix: q.<id>
    slot: str
    values: tuple[str, ...]           # informative answers (unknown is always offered too)
    tiles: tuple[tuple[str, str], ...]  # (tile_id, value)
    families: tuple[str, ...] | None  # scheme families it applies to (None = any)
    p_unknown: float
    icon: dict | None = None

    @property
    def prompt_key(self) -> str:
        return f"q.{self.id}"

    def value_for(self, value: str) -> str:
        """Answer value → the slot value it sets (credited_cant_withdraw: yes → symptom value)."""
        if self.id == "credited_cant_withdraw":
            return "credited_cant_withdraw" if value == "yes" else "unknown"
        return value

    def apply(self, slots: Slots, value: str) -> Slots:
        v = self.value_for(value)
        if self.slot == "bank_said":
            if v == "unknown" or v in slots.bank_said:
                return slots
            return slots.model_copy(update={"bank_said": [*slots.bank_said, v]})
        if v == "unknown" and self.id == "credited_cant_withdraw":
            return slots
        return slots.model_copy(update={self.slot: v})


def _tri(qid: str, slot: str, fam=None, pu=0.3, custom: bool = False) -> Question:
    tiles = ((f"{qid}.yes", "yes"), (f"{qid}.no", "no"), ("unknown", "unknown")) if custom else \
        (("yes", "yes"), ("no", "no"), ("unknown", "unknown"))
    return Question(qid, slot, ("yes", "no"), tiles, fam, pu)


NON_LPG = ("pension", "pm_kisan", "scholarship")

# docs/02 §7.3 order = tie order
QUESTIONS: tuple[Question, ...] = (
    Question("symptom", "symptom", ("stopped", "never_started"),
             (("symptom.stopped", "stopped"), ("symptom.never_started", "never_started"), ("unknown", "unknown")),
             NON_LPG, 0.1),
    _tri("credited_cant_withdraw", "symptom", NON_LPG, 0.2),
    _tri("life_cert_done", "life_cert_done", ("pension",), 0.35),
    Question("biometric_failed", "biometric_failed", ("finger", "face", "no"),
             (("biometric_failed.finger", "finger"), ("biometric_failed.face", "face"),
              ("biometric_failed.no", "no"), ("unknown", "unknown")), ("pension",), 0.25),
    _tri("marked_dead_or_moved", "marked_dead_or_moved", ("pension",), 0.3),
    _tri("others_affected", "others_affected", None, 0.2, custom=True),
    Question("bank_said", "bank_said", ("aadhaar", "kyc", "closed", "name"),
             (("bank_said.aadhaar", "aadhaar"), ("bank_said.kyc", "kyc"), ("bank_said.closed", "closed"),
              ("bank_said.name", "name"), ("unknown", "unknown")), None, 0.6),
    _tri("name_mismatch", "name_mismatch", None, 0.4),
    _tri("account_changed", "account_changed", None, 0.3),
    _tri("account_closed", "account_closed", None, 0.3),
    Question("lpg_auth_done", "lpg_auth_done", ("yes", "no", "tried_failed"),
             (("lpg_auth_done.yes", "yes"), ("lpg_auth_done.no", "no"), ("lpg_auth_done.tried_failed", "tried_failed"),
              ("unknown", "unknown")), ("lpg",), 0.2),
    Question("lpg_symptom", "symptom", ("lpg_full_price", "lpg_subsidy_missing", "lpg_booking_blocked"),
             (("symptom.lpg_full_price", "lpg_full_price"), ("symptom.lpg_subsidy_missing", "lpg_subsidy_missing"),
              ("symptom.lpg_booking_blocked", "lpg_booking_blocked"), ("unknown", "unknown")), ("lpg",), 0.1),
    _tri("mobile_linked", "mobile_linked", None, 0.2),
    _tri("ekyc_done", "ekyc_done", ("pm_kisan",), 0.3),
    _tri("land_seeded", "land_seeded", ("pm_kisan",), 0.4),
)
BY_ID = {q.id: q for q in QUESTIONS}

# Not a diagnostic question: the confirm-fix re-ask for "since when" (docs/08 S3).
SINCE_TILES = (("since.1", 1), ("since.3", 3), ("since.6", 6), ("since.12", 12), ("unknown", None))


def family(scheme: str) -> str:
    return scheme.split("_")[0] if scheme.startswith("pension") else scheme


def diagnostic_asked(asked: list[str]) -> list[str]:
    return [a for a in asked if not a.startswith(FIX_PREFIX) and not a.startswith("x:")]


def applicable_questions(slots: Slots, kn) -> list[Question]:
    fam = family(slots.scheme)
    return [q for q in QUESTIONS if q.families is None or fam in q.families]


def _expectation(cause, q: Question) -> set[str]:
    vals: set[str] = set()
    for c in cause.match.requires_any:
        if c.slot == q.slot:
            vals.add(c.value)
    if q.slot in cause.expects:
        vals.add(cause.expects[q.slot])
    if q.slot == "bank_said":
        vals.update(cause.match.bank_said_tags)
    if q.id == "credited_cant_withdraw":
        vals = {"yes"} if "credited_cant_withdraw" in vals else set()
    vals &= set(q.values)
    if not vals:
        bad = {c.value for c in cause.match.contradicts if c.slot == q.slot}
        if bad & set(q.values):
            vals = set(q.values) - bad
    return vals


def _entropy(ws: list[float]) -> float:
    t = sum(ws)
    if t <= 0:
        return 0.0
    return -sum(w / t * math.log2(w / t) for w in ws if w > 0)


def _weights(slots: Slots, kn, now) -> list[tuple[object, float]]:
    ev = evaluate(slots, kn, now, with_overrides=False)
    out = []
    for s in ev.candidates:
        out.append((s.cause, s.cause.prior * 2 ** max(-2.0, min(6.0, s.score - s.cause.prior))))
    cand_ids = {s.cause.id for s in ev.candidates}
    for c in ev.open:
        if c.id in cand_ids:
            continue
        # evidence for open causes: expects agreement/disagreement only
        sc = 0.0
        for slot, val in c.expects.items():
            if is_known(slots, slot):
                got = getattr(slots, slot)
                sc += 0.5 if ((val in got) if isinstance(got, list) else str(got) == val) else -1.5
        out.append((c, c.prior * 2 ** max(-2.0, sc)))
    return [(c, w * (OVERRIDE_BOOST if c.priority < 10 else 1.0)) for c, w in out if w > 0]


def gain(q: Question, weights: list[tuple[object, float]]) -> float:
    if not weights:
        return 0.0
    rows = []
    for cause, w in weights:
        exp = _expectation(cause, q)
        vals = exp or set(q.values)
        rows.append((w, {v: (1.0 / len(vals) if v in vals else 0.0) for v in q.values}))
    h0 = _entropy([w for w, _ in rows])
    total = sum(w for w, _ in rows)
    cond = 0.0
    for v in q.values:
        col = [w * p[v] for w, p in rows]
        pv = sum(col) / total
        if pv > 0:
            cond += pv * _entropy(col)
    return (1.0 - q.p_unknown) * max(0.0, h0 - cond)


def slot_settled(slots: Slots, q: Question) -> bool:
    if q.id == "credited_cant_withdraw" or q.id in ("symptom", "lpg_symptom"):
        return slots.symptom != "unknown" and slots.confidence.get("symptom", 1.0) >= KNOWN_CONF
    if not is_known(slots, q.slot):
        return False
    return slots.confidence.get(q.slot, 1.0) >= KNOWN_CONF


def ranked(slots: Slots, asked: list[str], kn, now) -> list[tuple[float, int, Question]]:
    weights = _weights(slots, kn, now)
    out = []
    for i, q in enumerate(applicable_questions(slots, kn)):
        if q.id in asked or slot_settled(slots, q):
            continue
        g = round(gain(q, weights), 2)
        if g > 0:
            out.append((g, i, q))
    out.sort(key=lambda t: (-t[0], t[1]))
    return out


# Documented question order (docs/04 §3 items 3–5; PM-KISAN: the three portal flags, S_PMK_PORTAL).
# Where a plan exists, its first unasked question that still has positive gain is asked;
# otherwise the information-gain ranking decides.
QUESTION_PLANS: dict[tuple[str, str], tuple[str, ...]] = {
    ("pension", "stopped"): ("others_affected", "life_cert_done", "biometric_failed"),
    ("pension", "unknown"): ("others_affected", "life_cert_done", "biometric_failed"),
    ("pension", "never_started"): ("bank_said", "account_closed", "account_changed"),
    ("lpg", "*"): ("lpg_symptom", "lpg_auth_done", "mobile_linked"),
    ("pm_kisan", "*"): ("ekyc_done", "land_seeded", "bank_said"),
}


def plan_for(slots: Slots) -> tuple[str, ...]:
    fam = family(slots.scheme)
    return QUESTION_PLANS.get((fam, slots.symptom)) or QUESTION_PLANS.get((fam, "*")) or ()


def next_question(slots: Slots, asked: list[str], kn, now) -> Question | None:
    """The next question, or None (3 asked, or nothing would help)."""
    if len(diagnostic_asked(asked)) >= MAX_QUESTIONS or slots.scheme == "unknown":
        return None
    r = ranked(slots, asked, kn, now)
    if not r:
        return None
    useful = {q.id: q for _, _, q in r}
    for qid in plan_for(slots):
        if qid in useful:
            return useful[qid]
    return r[0][2]


__all__ = ["BY_ID", "MAX_QUESTIONS", "QUESTIONS", "Question", "SINCE_TILES", "applicable_questions",
           "diagnostic_asked", "gain", "next_question", "ranked", "scheme_matches"]
