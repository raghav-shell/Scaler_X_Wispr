"""POST /api/outcome — anonymous "Did it work?" (docs/08 S9). Counts only; nothing personal kept."""

from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, Depends, Response

from app.api.deps import get_knowledge, get_stats
from app.api.limits import turn_rate_limit
from app.contracts import OutcomeRequest
from app.errors import ApiError
from app.store.stats import StatsStore

router = APIRouter()

REF_RE = re.compile(r"^HS-[A-Z0-9]{5}$")


@router.post("/outcome", status_code=204, response_class=Response, dependencies=[Depends(turn_rate_limit)])
def post_outcome(body: OutcomeRequest, kn: Any = Depends(get_knowledge),
                 stats: StatsStore = Depends(get_stats)) -> Response:
    if not REF_RE.match(body.ref):
        raise ApiError(422, "invalid_request")
    try:
        kn.cause(body.cause_id)
    except Exception as exc:  # noqa: BLE001 — unknown cause id
        raise ApiError(422, "invalid_request") from exc
    stats.outcome(body.outcome)
    return Response(status_code=204)
