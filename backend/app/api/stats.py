"""GET /api/stats — aggregate counters only (docs/03 §14), plus the last scenario run."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Depends, Request

from app.api.deps import get_stats
from app.contracts import Stats
from app.store.stats import StatsStore

router = APIRouter()

SCENARIO_RESULTS = Path(__file__).resolve().parent.parent / "data" / "scenario_results.json"
_KEYS = ("passed", "total", "cause_accuracy", "golden_accuracy", "run_at")


def load_scenario_results(path: Path = SCENARIO_RESULTS) -> dict[str, float | int | str]:
    """Written by scripts/run_scenarios.py (qa-evaluator). Missing or malformed → {}."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(raw, dict):
        return {}
    out: dict[str, float | int | str] = {}
    for k in _KEYS:
        v = raw.get(k)
        if isinstance(v, bool) or v is None:
            continue
        if isinstance(v, (int, float, str)):
            out[k] = v
    return out


@router.get("/stats", response_model=Stats)
def get_stats_route(request: Request, stats: StatsStore = Depends(get_stats)) -> Stats:
    path = getattr(request.app.state, "scenario_results_path", SCENARIO_RESULTS)
    return stats.snapshot().model_copy(update={"scenario_results": load_scenario_results(path)})
