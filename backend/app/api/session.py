from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Request

from app.contracts import (
    Control, Prompt, Screen, Session, SessionCreateRequest, State, Tile, TurnResponse,
)
from app.errors import ApiError
from app.prompts import load_prompts

router = APIRouter()


# PHASE-0 STUB: replaced by engine.state_machine in Phase 1
def _consent_tiles() -> list[Tile]:
    p = load_prompts()
    return [
        Tile(id="yes", label_hi=p["consent_yes"]["hi"], label_en=p["consent_yes"]["en"], icon="check"),
        Tile(id="no", label_hi=p["consent_no"]["hi"], label_en=p["consent_no"]["en"], icon="x"),
    ]


def _consent_response(session: Session) -> TurnResponse:  # PHASE-0 STUB
    p = load_prompts()["consent"]
    return TurnResponse(
        session_id=session.id,
        seq=session.last_seq,
        state=State.CONSENT,
        screen=Screen.consent,
        prompt=Prompt(key="consent", text_hi=p["hi"], text_en=p["en"]),
        options=_consent_tiles(),
        allow_voice=True,
        allow_typing=session.helper_mode,
        controls=[Control.switch_lang],
    )


@router.post("/session", response_model=TurnResponse)
def create_session(body: SessionCreateRequest, request: Request) -> TurnResponse:
    now = datetime.now(timezone.utc)
    session = Session(
        id=uuid.uuid4().hex,
        created_at=now,
        updated_at=now,
        lang=body.lang,
        helper_mode=body.helper_mode,
        channel=body.channel,
        tester_tag=body.tester_tag,
        demo_script_id=body.demo_script_id,
    )
    response = _consent_response(session)
    session.last_response = response
    request.app.state.store.put(session)
    return response


@router.get("/session/{session_id}", response_model=TurnResponse)
def get_session(session_id: str, request: Request) -> TurnResponse:
    session = request.app.state.store.get(session_id)
    if session is None or session.last_response is None:
        raise ApiError(404, "session_not_found", "session_lost", retryable=True)
    return session.last_response
