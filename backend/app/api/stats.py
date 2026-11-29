"""GET /api/stats — aggregate counters only (docs/03 §14)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_stats
from app.contracts import Stats
from app.store.stats import StatsStore

router = APIRouter()


@router.get("/stats", response_model=Stats)
def get_stats_route(stats: StatsStore = Depends(get_stats)) -> Stats:
    return stats.snapshot()
