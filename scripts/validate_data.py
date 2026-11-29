#!/usr/bin/env python3
"""Schema + cross-reference checks on all knowledge YAML (docs/03 §13). OWNER: knowledge-curator.

Usage: python scripts/validate_data.py [--strict-warnings]
Exit 1 on any error (or on warnings with --strict-warnings). Pure file reads; no network.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))

from app.knowledge.loader import KnowledgeError, load_knowledge  # noqa: E402
from app.knowledge.validate import validate  # noqa: E402

SCENARIOS = ROOT / "backend" / "tests" / "scenarios.yaml"


def main(argv: list[str]) -> int:
    try:
        kn = load_knowledge(strict=False)
    except KnowledgeError as e:
        print(f"[ERROR] {e}")
        return 1
    issues = validate(kn, scenarios_path=SCENARIOS)
    errors = [i for i in issues if i.level == "error"]
    warns = [i for i in issues if i.level == "warn"]
    for i in errors + warns:
        print(i)
    print(
        f"knowledge_version={kn.version} causes={len(kn.causes)} sources={len(kn.sources)} "
        f"helplines={len(kn.helplines)} forms={len(kn.forms)} outages={len(kn.outages)} "
        f"prompts={len(kn.prompts)} → {len(errors)} error(s), {len(warns)} warning(s)"
    )
    if errors or ("--strict-warnings" in argv and warns):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
