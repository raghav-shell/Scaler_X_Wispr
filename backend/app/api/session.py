"""POST /api/session, GET /api/session/{id} (docs/03 §3.1) and the DEBUG-only session dump."""

from __future__ import annotations

import re
import uuid
from typing import Any

from app.api.limits import session_rate_limit
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.api.deps import EnginePort, get_engine, get_knowledge, get_stats, get_store
from app.contracts import SessionCreateRequest, TurnResponse
from app.errors import ApiError
from app.observability import log_event
from app.store.sessions import SessionStore
from app.store.stats import StatsStore

router = APIRouter()
debug_router = APIRouter()  # included only when DEBUG=1 (main.py)

# A tester tag is a short code like "T3", never a name (it shows up in /api/stats).
TESTER_TAG_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


def demo_script_ids(request: Request) -> set[str]:
    return {d.id for d in getattr(request.app.state, "demo_infos", [])}


@router.post("/session", response_model=TurnResponse, dependencies=[Depends(session_rate_limit)])
def create_session(
    body: SessionCreateRequest,
    request: Request,
    kn: Any = Depends(get_knowledge),
    engine: EnginePort = Depends(get_engine),
    store: SessionStore = Depends(get_store),
    stats: StatsStore = Depends(get_stats),
) -> TurnResponse:
    if body.demo_script_id is not None and body.demo_script_id not in demo_script_ids(request):
        raise ApiError(422, "invalid_request")  # DECISIONS #46
    if body.tester_tag is not None and not TESTER_TAG_RE.match(body.tester_tag):
        raise ApiError(422, "invalid_request")
    now = request.app.state.clock()
    session_id = uuid.uuid4().hex
    session, response = engine.start(body, kn, now, session_id)
    session = session.model_copy(update={"last_response": response, "last_turn_id": None,
                                         "last_seq": response.seq})
    store.put(session)
    stats.session_started(session.tester_tag)
    log_event("session_start", session_id=session.id, lang=session.lang, helper_mode=session.helper_mode,
              channel=session.channel, demo=bool(session.demo_script_id), state_to=response.state.value)
    return response


@router.get("/session/{session_id}", response_model=TurnResponse)
def get_session(session_id: str, store: SessionStore = Depends(get_store)) -> TurnResponse:
    session = store.get(session_id)
    if session is None or session.last_response is None:
        raise ApiError(404, "session_not_found", retryable=True)
    return session.last_response


@debug_router.get("/debug/session/{session_id}", include_in_schema=False)
def debug_session(session_id: str, store: SessionStore = Depends(get_store)) -> JSONResponse:
    """The stored (already redacted) session. DEBUG=1 only (docs/03 §14)."""
    session = store.get(session_id)
    if session is None:
        raise ApiError(404, "session_not_found", retryable=True)
    return JSONResponse(session.model_dump(mode="json"))
