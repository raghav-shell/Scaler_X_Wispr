"""GET /api/demo-scripts → [DemoScriptInfo] from demo_scripts.yaml (judge demo picker, docs/08 §8).

Each item carries its scripted `turns` (and `turns_misheard`) so the frontend demo
player replays them through /api/turn (DECISIONS #47). Validated once at startup.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from app.contracts import DemoScriptInfo

router = APIRouter()

_FIELDS = set(DemoScriptInfo.model_fields)


def demo_infos(kn: Any) -> list[DemoScriptInfo]:
    """Raises pydantic.ValidationError on a malformed script (startup fails loudly)."""
    out: list[DemoScriptInfo] = []
    for d in getattr(kn, "demo_scripts", None) or []:
        if not isinstance(d, dict):
            raise ValueError("demo_scripts.yaml: every script must be a mapping")
        out.append(DemoScriptInfo.model_validate({k: v for k, v in d.items() if k in _FIELDS}))
    return out


@router.get("/demo-scripts", response_model=list[DemoScriptInfo])
def demo_scripts(request: Request) -> list[DemoScriptInfo]:
    return request.app.state.demo_infos
