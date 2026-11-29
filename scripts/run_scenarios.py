#!/usr/bin/env python3
"""Run backend/tests/scenarios.yaml through the engine and report cause accuracy.

OWNER: qa-evaluator. Prints overall + golden cause accuracy, average user turns and every
failure, and writes docs/submission/scenario_results.md (a deck number) plus
backend/app/data/scenario_results.json (read into Stats.scenario_results for the Providers
screen, DECISIONS #71; only written for a full run, never with --only). Exits 0 when every
scenario passes, 1 when any fails, 2 when the engine/knowledge modules are missing (the
results file is still written, saying so).

    python scripts/run_scenarios.py [--only G1_voice,G2_tap] [--no-write]
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "backend" / "tests"))

import test_scenarios as ts  # noqa: E402  (runner lives with the suite; one implementation)

OUT = ROOT / "docs" / "submission" / "scenario_results.md"
OUT_JSON = ROOT / "backend" / "app" / "data" / "scenario_results.json"


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "0/0"


def avg(xs: list[int]) -> str:
    xs = [x for x in xs if x is not None]
    return f"{sum(xs) / len(xs):.1f}" if xs else "n/a"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated scenario ids")
    ap.add_argument("--no-write", action="store_true",
                    help="don't write docs/submission/scenario_results.md or backend/app/data/scenario_results.json")
    args = ap.parse_args()

    scenarios = ts.load_scenarios()
    if args.only:
        keep = set(args.only.split(","))
        scenarios = [s for s in scenarios if s["id"] in keep]
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%d %H:%M UTC")

    if ts.ENGINE_IMPORT_ERROR:
        msg = f"Engine/knowledge not available yet: {ts.ENGINE_IMPORT_ERROR}"
        print(msg)
        print(f"{len(scenarios)} scenarios defined; none run.")
        if not args.no_write:
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(f"# Scenario results\n\nGenerated {stamp} by `scripts/run_scenarios.py`.\n\n"
                           f"**Not run:** {msg}\n\n{len(scenarios)} scenarios defined in "
                           f"`backend/tests/scenarios.yaml`.\n", encoding="utf-8")
        return 2

    kn = ts.load_knowledge()
    results = [ts.run_scenario(s, kn) for s in scenarios]

    with_cause = [r for r in results if "cause_id" in next(s for s in scenarios if s["id"] == r.id).get("expect", {})]
    golden = [r for r in with_cause if r.golden]
    correct = [r for r in with_cause if r.cause_correct]
    g_correct = [r for r in golden if r.cause_correct]
    passed = [r for r in results if r.ok]
    golden_turns = [r.turns_to_decision for r in golden]

    print(f"Scenarios:            {len(results)}  passed {len(passed)}  failed {len(results) - len(passed)}")
    print(f"Cause accuracy:       {pct(len(correct), len(with_cause))}")
    print(f"Golden accuracy:      {pct(len(g_correct), len(golden))}")
    print(f"Avg turns → decision: all {avg([r.turns_to_decision for r in results])}  golden {avg(golden_turns)}")
    print(f"Avg turns → slip:     golden {avg([r.turns_to_slip for r in golden])}")
    fails = [r for r in results if not r.ok]
    for r in fails:
        print(f"\nFAIL {r.id}  expected {r.expected_cause}  got {r.cause}")
        for f in r.failures:
            print(f"   - {f}")

    if not args.no_write:
        lines = [
            "# Scenario results", "",
            f"Generated {stamp} by `scripts/run_scenarios.py` from `backend/tests/scenarios.yaml` "
            f"(knowledge {getattr(kn, 'version', '?')}). Scripted conversations through the real rule engine, "
            "no keys, no LLM.", "",
            "| Metric | Value |", "|---|---|",
            f"| Scenarios passing every check | {pct(len(passed), len(results))} |",
            f"| Cause accuracy (all scenarios with an expected cause) | {pct(len(correct), len(with_cause))} |",
            f"| Cause accuracy (golden flows G1–G7, voice + tap + mishearing) | {pct(len(g_correct), len(golden))} |",
            f"| Average user turns to the decision (golden) | {avg(golden_turns)} |",
            f"| Average user turns to the slip (golden) | {avg([r.turns_to_slip for r in golden])} |",
            "", "| Scenario | Tags | Expected | Got | Turns→decision | Turns→slip | Pass |", "|---|---|---|---|---|---|---|",
        ]
        for r in results:
            lines.append(f"| {r.id} | {', '.join(r.tags)} | {r.expected_cause} | {r.cause} | "
                         f"{r.turns_to_decision if r.turns_to_decision is not None else '–'} | "
                         f"{r.turns_to_slip if r.turns_to_slip is not None else '–'} | {'yes' if r.ok else 'NO'} |")
        if fails:
            lines += ["", "## Failures", ""]
            for r in fails:
                lines.append(f"- **{r.id}**: " + "; ".join(r.failures))
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"\nWrote {OUT.relative_to(ROOT)}")
        if not args.only:  # a partial run must not overwrite the published numbers
            summary = {
                "passed": len(passed),
                "total": len(results),
                "cause_accuracy": round(len(correct) / len(with_cause), 4) if with_cause else None,
                "golden_accuracy": round(len(g_correct) / len(golden), 4) if golden else None,
                "run_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            OUT_JSON.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
            print(f"Wrote {OUT_JSON.relative_to(ROOT)}")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
