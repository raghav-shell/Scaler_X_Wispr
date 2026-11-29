"""Deterministic rule matching with a full decision trace (docs/03 §4.4, §4.7; docs/04 §3).

No LLM ever reaches this module: it reads `Slots` and `Knowledge` only.

Order (docs/04 §3):
1. Hard overrides: STATE_SIDE_BLOCK (others_affected = yes, or an active outage for the
   person's state + scheme verified ≤ 30 days before `now`) → PEN_MARKED_DEAD_OR_MIGRATED
   → decoded status-text tags (longest matched status string wins, ties → priority).
2. Scored rules: `contradicts` eliminates; each satisfied `requires_any` condition adds
   W_REQ, each `supports` W_SUP, each `expects` agreement W_EXP and disagreement −W_MISS,
   plus the cause `prior`. A cause needs ≥ 1 satisfied `requires` to be a candidate.
   confidence = top / (top + second + ε).
3. `decide(final=False)` returns a decision only if confidence ≥ 0.6 and no single
   remaining question answer could change the top cause or push confidence below 0.6.
   `decide(final=True)` always returns one: the top cause, or UNKNOWN_GENERAL_CHECK
   (low confidence) with the top 2–3 causes as alternatives.
"""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass, field
from datetime import date, datetime

from rapidfuzz import fuzz

from app.contracts import Alternative, Decision, RuleHit, Slots

from .normalize import normalize

W_REQ, W_SUP, W_EXP, W_MISS = 2.0, 1.0, 0.5, 1.5
DECIDE_AT = 0.6
FLIP_AT = 0.5           # a question is still worth asking if one answer would make it a near tie
EPS = 1e-6
OUTAGE_MAX_AGE_DAYS = 30
STATE_SIDE = "STATE_SIDE_BLOCK"
MARKED_DEAD = "PEN_MARKED_DEAD_OR_MIGRATED"
FALLBACK = "UNKNOWN_GENERAL_CHECK"
STATUS_MATCH = 85          # token_set_ratio: apply directly (DECISIONS #39, #62)
STATUS_READBACK = 70       # 70–85: read back for confirmation first (DECISIONS #62); < 70 ignored
OVERRIDE_CONF = 0.8        # a hard-override slot must be this sure, or confirmed (DECISIONS #62)
OVERRIDE_SLOTS = ("others_affected", "marked_dead_or_moved")
_POLARITY = {"no", "yes", "not", "inactive", "closed", "invalid", "disable", "pending", "inoperative", "dormant", "mismatch"}

UNSET = {"unknown", "", "None"}


# ───────────────────────────── helpers ─────────────────────────────

def scheme_matches(cause, scheme: str) -> bool:
    if scheme == "unknown":
        return True
    return any(fnmatch.fnmatchcase(scheme, g) for g in cause.schemes)


def slot_value(slots: Slots, slot: str):
    return getattr(slots, slot, None)


def is_known(slots: Slots, slot: str) -> bool:
    v = slot_value(slots, slot)
    if isinstance(v, list):
        return bool(v)
    return v is not None and str(v) not in UNSET


def cond_holds(cond, slots: Slots, cause_id: str | None = None) -> bool:
    if cond.slot == "status":      # DECISIONS #50: satisfied when this cause's own status string matched
        return cause_id is not None and cause_id in slots.status_text_tags
    v = slot_value(slots, cond.slot)
    if isinstance(v, list):
        return cond.value in v
    return v is not None and str(v) == cond.value


def status_tag(cause) -> str:
    """The tag stored in Slots.status_text_tags when a cause's status string matched (DECISIONS #50)."""
    return cause.id


def _tag_cause(tag: str, causes, scheme: str):
    for c in causes:
        if not c.match.fallback and scheme_matches(c, scheme) and status_tag(c) == tag:
            return c
    return None


def _days_old(last_verified: str, now: datetime) -> int | None:
    try:
        return (now.date() - date.fromisoformat(last_verified[:10])).days
    except ValueError:
        return None


# ───────────────────────────── status-text decoder (tier 2) ─────────────────────────────

@dataclass(frozen=True)
class StatusMatch:
    cause_id: str
    string: str
    score: float
    tag: str
    words: int
    priority: int


def _segments(text: str) -> list[str]:
    import re
    parts = re.split(r"[\n;,|]+|\s+(?:and|aur|और)\s+", text or "")
    return [p for p in (normalize(x) for x in parts) if p]


def _token_present(tok: str, seg_toks: list[str]) -> bool:
    if tok in seg_toks:
        return True
    return len(tok) >= 4 and any(fuzz.ratio(tok, s) >= 80 for s in seg_toks)


def override_sure(slots: Slots, slot: str) -> bool:
    """A hard override fires only when its slot is confident (≥ 0.8) or was confirmed (stored as 1.0)."""
    return slots.confidence.get(slot, 1.0) >= OVERRIDE_CONF


def decode_status(text: str, kn, min_score: float = STATUS_MATCH) -> list[StatusMatch]:
    """Fuzzy-match a read-out SMS / portal line against every cause's status_strings.

    A match needs token_set_ratio ≥ min_score (85 = apply; callers pass 70 for the read-back band), ≥ 2 shared words covering ≥ 60 % of the pattern,
    and every polarity word of the pattern ("No", "not", "inactive"…) present in the text.
    Sorted best first: most pattern words (the longest string), then lower priority number.
    """
    segs = _segments(text)
    if not segs:
        return []
    found: dict[str, StatusMatch] = {}
    for cause in kn.causes:
        for raw in cause.match.status_strings:
            pat = normalize(raw)
            ptoks = pat.split()
            if len(ptoks) < 2:
                continue
            for seg in segs:
                stoks = seg.split()
                score = fuzz.token_set_ratio(seg, pat)
                if score < min_score:
                    continue
                shared = sum(1 for t in ptoks if _token_present(t, stoks))
                if shared < 2 or shared / len(ptoks) < 0.6:
                    continue
                if any(t in _POLARITY and not (t in stoks or (len(t) >= 6 and _token_present(t, stoks)))
                       for t in ptoks):
                    continue
                m = StatusMatch(cause.id, raw, float(score), status_tag(cause), len(ptoks), cause.priority)
                prev = found.get(cause.id)
                if prev is None or (m.words, m.score) > (prev.words, prev.score):
                    found[cause.id] = m
    return sorted(found.values(), key=lambda m: (-m.words, m.priority, -m.score, m.cause_id))


# ───────────────────────────── evaluation ─────────────────────────────

@dataclass
class Scored:
    cause: object
    score: float
    requires: list = field(default_factory=list)
    hits: list[RuleHit] = field(default_factory=list)


@dataclass
class Evaluation:
    override: object | None = None
    override_conf: float = 0.0
    override_hits: list[RuleHit] = field(default_factory=list)
    override_alts: list = field(default_factory=list)
    candidates: list[Scored] = field(default_factory=list)       # ≥1 requires, not eliminated; best first
    open: list = field(default_factory=list)                     # applicable, not eliminated, no requires yet
    eliminated: list[RuleHit] = field(default_factory=list)
    info: list[RuleHit] = field(default_factory=list)            # stale outages etc.

    @property
    def confidence(self) -> float:
        if not self.candidates:
            return 0.0
        top = self.candidates[0].score
        second = self.candidates[1].score if len(self.candidates) > 1 else 0.0
        return max(0.0, min(1.0, top / (top + max(second, 0.0) + EPS)))


def _detail(slot: str, value: str) -> str:
    return f"{slot} = {value}"


def _overrides(slots: Slots, kn, now: datetime, ev: Evaluation) -> None:
    scheme = slots.scheme
    by_id = {c.id: c for c in kn.causes}
    ss = by_id.get(STATE_SIDE)
    if ss is not None and scheme_matches(ss, scheme):
        if slots.others_affected == "yes" and override_sure(slots, "others_affected"):
            ev.override, ev.override_conf = ss, 0.9
            ev.override_hits.append(RuleHit(kind="override", cause_id=ss.id, slot="others_affected", value="yes",
                                            detail_en="others_affected = yes → department-side problem (hard override)",
                                            source_id=(ss.sources or [None])[0]))
            return
        if slots.state_code and scheme != "unknown":
            for o in kn.outages:
                if o.state != slots.state_code or not any(fnmatch.fnmatchcase(scheme, g) for g in o.schemes):
                    continue
                age = _days_old(o.last_verified, now)
                if o.status == "active" and age is not None and 0 <= age <= OUTAGE_MAX_AGE_DAYS:
                    ev.override, ev.override_conf = ss, 0.9
                    ev.override_hits.append(RuleHit(
                        kind="outage", cause_id=ss.id, slot="state_code", value=o.id,
                        detail_en=f"Known outage {o.id}: {o.state} + {scheme}, active, verified {o.last_verified}",
                        source_id=o.source))
                    return
                if o.status == "active":
                    ev.info.append(RuleHit(
                        kind="outage", cause_id=ss.id, slot="state_code", value=o.id,
                        detail_en=f"Stale: outage {o.id} last verified {o.last_verified} (> {OUTAGE_MAX_AGE_DAYS} days); not used",
                        source_id=o.source))
    md = by_id.get(MARKED_DEAD)
    if md is not None and scheme_matches(md, scheme) and scheme != "unknown" and slots.marked_dead_or_moved == "yes" \
            and override_sure(slots, "marked_dead_or_moved"):
        ev.override, ev.override_conf = md, 0.9
        ev.override_hits.append(RuleHit(kind="override", cause_id=md.id, slot="marked_dead_or_moved", value="yes",
                                        detail_en="marked_dead_or_moved = yes → records correction route (hard override)",
                                        source_id=(md.sources or [None])[0]))
        return
    status_causes = []
    for tag in slots.status_text_tags:
        c = _tag_cause(tag, kn.causes, scheme)
        if c is not None and c not in status_causes:
            status_causes.append(c)
    if status_causes:
        top = status_causes[0]
        ev.override, ev.override_conf = top, 0.85
        for c in status_causes:
            ev.override_hits.append(RuleHit(kind="status", cause_id=c.id, slot="status", value=status_tag(c),
                                            detail_en=f"status text matched a known status string of {c.id}",
                                            source_id=(c.sources or [None])[0]))
        ev.override_alts = status_causes[1:]


def _score(cause, slots: Slots) -> tuple[Scored | None, RuleHit | None, bool]:
    """→ (scored if candidate, elimination hit, is_open)."""
    m = cause.match
    for c in m.contradicts:
        if cond_holds(c, slots, cause.id):
            return None, RuleHit(kind="contradicts", cause_id=cause.id, slot=c.slot, value=c.value,
                                 detail_en=f"ruled out: {_detail(c.slot, c.value)}"), False
    req = [c for c in m.requires_any if cond_holds(c, slots, cause.id)]
    if not req:
        is_open = any(not is_known(slots, c.slot) if c.slot != "status" else False for c in m.requires_any)
        return None, None, is_open
    s = Scored(cause, 0.0, req)
    s.score = cause.prior
    counted = set()
    for c in req:
        s.score += W_REQ
        counted.add((c.slot, c.value))
        s.hits.append(RuleHit(kind="requires", cause_id=cause.id, slot=c.slot, value=c.value,
                              detail_en=_detail(c.slot, c.value), source_id=(cause.sources or [None])[0]))
    for c in m.supports:
        if cond_holds(c, slots, cause.id):
            s.score += W_SUP
            counted.add((c.slot, c.value))
            s.hits.append(RuleHit(kind="supports", cause_id=cause.id, slot=c.slot, value=c.value,
                                  detail_en=_detail(c.slot, c.value)))
    sym_vals = {c.value for c in m.requires_any if c.slot == "symptom"}
    if sym_vals and "symptom" not in cause.expects and is_known(slots, "symptom") and slots.symptom not in sym_vals:
        s.score -= W_MISS
        s.hits.append(RuleHit(kind="contradicts", cause_id=cause.id, slot="symptom", value=slots.symptom,
                              detail_en=f"lowers score: this cause's symptom is {' / '.join(sorted(sym_vals))}, got {slots.symptom}"))
    for slot, val in cause.expects.items():
        if (slot, val) in counted or not is_known(slots, slot):
            continue
        got = slot_value(slots, slot)
        if (val in got) if isinstance(got, list) else (str(got) == val):
            s.score += W_EXP
            s.hits.append(RuleHit(kind="supports", cause_id=cause.id, slot=slot, value=val,
                                  detail_en=f"{_detail(slot, val)} (expected)"))
        else:
            s.score -= W_MISS
            s.hits.append(RuleHit(kind="contradicts", cause_id=cause.id, slot=slot, value=str(got),
                                  detail_en=f"lowers score: expected {slot} = {val}, got {got}"))
    return s, None, False


def evaluate(slots: Slots, kn, now: datetime, with_overrides: bool = True) -> Evaluation:
    ev = Evaluation()
    if with_overrides:
        _overrides(slots, kn, now, ev)
    for cause in kn.causes:
        if cause.match.fallback or not scheme_matches(cause, slots.scheme):
            continue
        sc, elim, is_open = _score(cause, slots)
        if elim is not None:
            ev.eliminated.append(elim)
        elif sc is not None:
            ev.candidates.append(sc)
        elif is_open:
            ev.open.append(cause)
    ev.candidates.sort(key=lambda s: (-s.score, s.cause.priority, s.cause.id))
    return ev


# ───────────────────────────── decision ─────────────────────────────

def _alt(cause, conf: float) -> Alternative:
    txt = getattr(cause, "check", None) or cause.ask      # counter question; the ask if no check text
    return Alternative(cause_id=cause.id, confidence=round(conf, 3), check_hi=txt.hi, check_en=txt.en,
                       check_kn=getattr(txt, "kn", None) or txt.hi)      # Kannada, Hindi fallback (DECISIONS #66)


def _shares(ev: Evaluation) -> list[tuple[object, float]]:
    pos = [(s.cause, max(s.score, 0.0)) for s in ev.candidates]
    total = sum(w for _, w in pos) or 1.0
    return [(c, w / total) for c, w in pos]


def _trace(ev: Evaluation, chosen_id: str) -> list[RuleHit]:
    hits = list(ev.override_hits)
    for s in ev.candidates:
        hits.extend(s.hits)
    hits.extend(ev.eliminated)
    hits.extend(ev.info)
    # chosen cause's hits first, rest in deterministic order
    return sorted(hits, key=lambda h: (h.cause_id != chosen_id,))


# docs/04 §3.2: money credited but can't withdraw → prefer the KYC-frozen cause without more questions.
PREFERRED_BY_SYMPTOM = {"credited_cant_withdraw": "BANK_KYC_FROZEN"}


def could_change(slots: Slots, kn, now: datetime, top_id: str, questions) -> bool:
    """True if one answer to a still-open question would change the top cause or make it a near tie."""
    if PREFERRED_BY_SYMPTOM.get(slots.symptom) == top_id:
        return False
    for q in questions:
        if is_known(slots, q.slot):
            continue
        for value in q.values:
            sim = q.apply(slots, value)
            ev = evaluate(sim, kn, now, with_overrides=False)
            if not ev.candidates or ev.candidates[0].cause.id != top_id or ev.confidence < FLIP_AT:
                return True
    return False


def decide(slots: Slots, kn, now: datetime, final: bool) -> Decision | None:
    if slots.scheme == "unknown" and not final:
        return None
    ev = evaluate(slots, kn, now)
    if ev.override is not None:
        c = ev.override
        alts = [_alt(a, 0.3) for a in ev.override_alts[:2]]
        if not alts:
            alts = [_alt(s.cause, conf) for s, (_, conf) in zip(ev.candidates, _shares(ev)) if s.cause.id != c.id][:2]
        return Decision(cause_id=c.id, confidence=ev.override_conf, low_confidence=False, alternatives=alts,
                        verified=c.verified, hits=_trace(ev, c.id))
    conf = ev.confidence
    if ev.candidates and conf >= DECIDE_AT:
        top = ev.candidates[0].cause
        if not final:
            from .questions import applicable_questions
            if could_change(slots, kn, now, top.id, applicable_questions(slots, kn)):
                return None
        shares = _shares(ev)
        alts = [_alt(c, s) for c, s in shares[1:3] if s > 0]
        return Decision(cause_id=top.id, confidence=round(conf, 3), low_confidence=False, alternatives=alts,
                        verified=top.verified, hits=_trace(ev, top.id))
    if not final:
        return None
    fb = kn.cause(FALLBACK)
    if ev.candidates:
        alts = [_alt(c, s) for c, s in _shares(ev)[:3]]
    else:
        opened = sorted(ev.open, key=lambda c: (-c.prior, c.priority, c.id))[:3]
        total = sum(c.prior for c in opened) or 1.0
        alts = [_alt(c, c.prior / total) for c in opened]
    hits = _trace(ev, fb.id)
    hits.insert(0, RuleHit(kind="requires", cause_id=fb.id, detail_en=(
        f"no cause reached confidence {DECIDE_AT} (best {conf:.2f}) after the questions → counter checklist")))
    return Decision(cause_id=fb.id, confidence=round(conf, 3), low_confidence=True, alternatives=alts,
                    verified=fb.verified, hits=hits)
