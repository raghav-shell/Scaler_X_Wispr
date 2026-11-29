"""GET /api/case/{session_id}/… : the paper the person carries (docs/03 §3.1, §5).

Sync endpoints (FastAPI runs them in the threadpool) because WeasyPrint is CPU-bound.
The cache is filled by `prerender` after the decision; a miss renders on demand.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse, Response

from app.api.deps import get_knowledge, get_store
from app.contracts import Session
from app.errors import ApiError
from app.slip.pdf import RenderUnavailable
from app.slip.render import DocKind, NoForm, NotDecided, get_document

_log = logging.getLogger("app.api.slip")

router = APIRouter()

_MEDIA = {
    "html": "text/html; charset=utf-8",
    "pdf": "application/pdf",
    "png": "image/png",
}
# Private documents: never cached by shared caches; stale after a correction anyway.
_HEADERS = {"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"}


def _decided_session(session_id: str, store: Any) -> Session:
    session = store.get(session_id)
    if session is None or session.decision is None or not session.ref:
        raise ApiError(404, "session_not_found", retryable=False)
    return session


def _serve(session: Session, kn: Any, kind: DocKind, fmt: str, filename: str) -> Response:
    try:
        body = get_document(session, kn, kind)
    except NotDecided:
        raise ApiError(404, "session_not_found", retryable=False) from None
    except NoForm:
        # Not session_not_found: that code makes the client replay the whole session.
        raise ApiError(404, "invalid_request", retryable=False) from None
    except RenderUnavailable as exc:
        _log.warning("render unavailable kind=%s reason=%s", kind, exc)
        raise ApiError(500, "internal", retryable=True) from None
    headers = dict(_HEADERS)
    if fmt in ("pdf", "png"):
        headers["Content-Disposition"] = f'inline; filename="{filename}"'
    return Response(content=body, media_type=_MEDIA[fmt], headers=headers)


def _slip_route(fmt: str):
    def endpoint(session_id: str, store: Any = Depends(get_store), kn: Any = Depends(get_knowledge)) -> Response:
        session = _decided_session(session_id, store)
        return _serve(session, kn, f"slip.{fmt}", fmt, f"slip-{session.ref}.{fmt}")  # type: ignore[arg-type]

    endpoint.__name__ = f"get_slip_{fmt}"
    return endpoint


def _form_route(fmt: str):
    def endpoint(session_id: str, store: Any = Depends(get_store), kn: Any = Depends(get_knowledge)) -> Response:
        session = _decided_session(session_id, store)
        return _serve(session, kn, f"consent_form.{fmt}", fmt, f"consent-form-{session.ref}.{fmt}")  # type: ignore[arg-type]

    endpoint.__name__ = f"get_consent_form_{fmt}"
    return endpoint


# One explicit path per format, as listed in docs/03 §3.1.
for _fmt in ("html", "pdf", "png"):
    router.add_api_route(f"/case/{{session_id}}/slip.{_fmt}", _slip_route(_fmt), methods=["GET"],
                         response_class=Response, responses={200: {"content": {_MEDIA[_fmt].split(";")[0]: {}}}})
for _fmt in ("html", "pdf"):
    router.add_api_route(f"/case/{{session_id}}/consent_form.{_fmt}", _form_route(_fmt), methods=["GET"],
                         response_class=Response, responses={200: {"content": {_MEDIA[_fmt].split(";")[0]: {}}}})


@router.get("/case/{session_id}/escalation.txt", response_class=PlainTextResponse)
def get_escalation(session_id: str, store: Any = Depends(get_store), kn: Any = Depends(get_knowledge)) -> Response:
    session = _decided_session(session_id, store)
    try:
        text = get_document(session, kn, "escalation.txt")
    except NotDecided:
        raise ApiError(404, "session_not_found", retryable=False) from None
    return PlainTextResponse(str(text), headers=_HEADERS)
