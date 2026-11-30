"""POST /api/turn (docs/03 §0 "one turn", §3.4; PHASE1_INTERFACES §3).

Thin router: validate → rate limit → per-session lock → idempotency by turn_id →
seq ordering → (optional LLM on redacted text, 4 s, circuit breaker) →
engine.step → save → background slip pre-render → one log line (no text).
"""

from __future__ import annotations

import importlib
import importlib.util
import logging
import secrets
import time
from datetime import timezone
from typing import Any, Callable

from fastapi import APIRouter, BackgroundTasks, Depends, Request

from app.api.deps import EnginePort, get_engine, get_knowledge, get_llm, get_stats, get_store
from app.api.limits import turn_rate_limit
from app.contracts import Session, State, TurnRequest, TurnResponse
from app.errors import ApiError
from app.observability import log_event
from app.providers.base import LLMRequest, LLMRouter, default_llm_request, strip_for_llm
from app.store.sessions import SessionStore
from app.store.stats import StatsStore

router = APIRouter()
_log = logging.getLogger("app.turn")

# Free-text turns in these states are worth an LLM extraction; short answers
# (yes/no, tiles) are handled by the lexicon alone.
LLM_STATES = {State.LISTEN_STORY, State.ASK_SCHEME, State.CONFIRM_FIX, State.STATUS_TEXT}
LLM_KINDS = {"speech", "text", "status_text"}

_REF_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"  # base32 (docs/03 §5)


def new_ref() -> str:
    return "HS-" + "".join(secrets.choice(_REF_ALPHABET) for _ in range(5))


def _llm_eligible(session: Session, req: TurnRequest) -> bool:
    return (
        req.kind in LLM_KINDS
        and bool(req.text and req.text.strip())
        and req.stt_source != "demo"
        and session.demo_script_id is None      # demo replays stay deterministic
        and session.state in LLM_STATES
    )


def _llm_request(engine: EnginePort, clean: str, session: Session, kn: Any) -> LLMRequest | None:
    """The provider request, or None (skip the LLM this turn: lexicon only)."""
    if engine.build_llm_request is None:
        return default_llm_request(clean, {"state": session.state.value, "asked": list(session.asked)})
    try:
        built = engine.build_llm_request(clean, session, kn)
    except Exception:  # noqa: BLE001 — never improvise a request; lexicon only (DECISIONS #59)
        _log.warning('{"event":"llm_request_build_failed"}')
        return None
    return built if isinstance(built, LLMRequest) else None


async def _maybe_llm(engine: EnginePort, llm: LLMRouter, session: Session, req: TurnRequest, kn: Any,
                     stats: StatsStore) -> tuple[dict | None, list[str], bool]:
    """Returns (llm_slots, providers_used, sensitive). Only redacted text leaves the process."""
    if not llm.configured or not _llm_eligible(session, req) or engine.redact is None:
        return None, [], False
    clean, sensitive = engine.redact(req.text or "")
    clean = strip_for_llm(clean)  # no last-4 digits in markers, ever (DECISIONS #59)
    if not clean.strip():
        return None, [], sensitive
    llm_req = _llm_request(engine, clean, session, kn)
    if llm_req is None:
        stats.fallback("llm_request_failed", session.tester_tag)
        return None, [], sensitive
    result = await llm.extract(llm_req)
    if result.outcome != "ok":
        stats.fallback(f"llm_{result.outcome}", session.tester_tag)
    used = [result.provider] if result.provider and result.outcome == "ok" else []
    return result.slots, used, sensitive


def _find_prerender() -> Callable[[Session, Any], None] | None:
    """`app.slip.render.prerender(session, kn)` if documents-engineer has written it."""
    if importlib.util.find_spec("app.slip.render") is None:
        return None
    return getattr(importlib.import_module("app.slip.render"), "prerender", None)


def _prerender_task(kn: Any) -> Callable[[Session], None] | None:
    fn = _find_prerender()
    if fn is None:
        return None

    def run(session: Session) -> None:
        try:
            fn(session, kn)
        except Exception as exc:  # noqa: BLE001 — the slip route renders on demand instead
            log_event("prerender_failed", session_id=session.id, error=type(exc).__name__)

    return run


@router.post("/turn", response_model=TurnResponse, dependencies=[Depends(turn_rate_limit)])
async def post_turn(
    body: TurnRequest,
    request: Request,
    background: BackgroundTasks,
    kn: Any = Depends(get_knowledge),
    engine: EnginePort = Depends(get_engine),
    store: SessionStore = Depends(get_store),
    stats: StatsStore = Depends(get_stats),
    llm: LLMRouter = Depends(get_llm),
) -> TurnResponse:
    t0 = time.perf_counter()
    if store.get(body.session_id) is None:  # before lock(): no locks for unknown ids
        stats.fallback("session_not_found")
        raise ApiError(404, "session_not_found", retryable=True)

    async with store.lock(body.session_id):
        session = store.get(body.session_id)
        if session is None:
            raise ApiError(404, "session_not_found", retryable=True)
        # Idempotent retry: same turn_id → the stored response, engine not re-run.
        if body.turn_id == session.last_turn_id and session.last_response is not None:
            return session.last_response
        if body.seq <= session.last_seq:
            stats.fallback("stale_turn", session.tester_tag)
            raise ApiError(409, "stale_turn", retryable=False)

        llm_slots, providers_used, sensitive_pre = await _maybe_llm(engine, llm, session, body, kn, stats)
        now = request.app.state.clock()
        state_from = session.state
        had_decision = session.decision is not None
        try:
            new_session, response = engine.step(session.model_copy(deep=True), body, kn, now, new_ref, llm_slots)
        except Exception as exc:
            log_event("turn_error", session_id=session.id, seq=body.seq, state_from=state_from.value,
                      event_kind=body.kind, error=type(exc).__name__)
            raise ApiError(500, "internal", retryable=True) from exc

        response = response.model_copy(update={"session_id": session.id, "turn_id": body.turn_id, "seq": body.seq,
                                               "ref": response.ref or new_session.ref})
        new_session = new_session.model_copy(update={
            "id": session.id, "updated_at": now, "last_turn_id": body.turn_id,
            "last_seq": body.seq, "last_response": response,
        })
        store.put(new_session)

    # Outside the lock: stats, pre-render, log.
    stats.turn(body.kind, new_session.tester_tag)
    newly_decided = new_session.decision is not None and (
        not had_decision or new_session.decision != session.decision)
    # time/turns to the slip are measured for the FIRST problem only: a second problem in the same
    # session would count again, from the session start (inflating the median)
    if new_session.decision is not None and not had_decision and new_session.prev_decision is None:
        created = session.created_at if session.created_at.tzinfo else session.created_at.replace(tzinfo=timezone.utc)
        seconds = (now - created).total_seconds()
        stats.session_completed(new_session.decision.cause_id, seconds, body.seq, new_session.tester_tag)
    lang_switched = new_session.decision is not None and new_session.lang != session.lang
    if newly_decided or lang_switched:  # the slip is bilingual but ordered by session lang (DECISIONS #71)
        task = _prerender_task(kn)
        if task is not None:
            background.add_task(task, new_session.model_copy(deep=True))

    log_event(
        "turn",
        session_id=session.id,
        seq=body.seq,
        state_from=state_from.value,
        state_to=response.state.value,
        event_kind=body.kind,
        stt_source=body.stt_source,
        providers_used=providers_used or ["lexicon"],
        latency_ms=round((time.perf_counter() - t0) * 1000, 1),
        cause_id=new_session.decision.cause_id if new_session.decision else None,
        sensitive=bool(response.sensitive_interrupt or sensitive_pre),
    )
    return response
