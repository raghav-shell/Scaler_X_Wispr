#!/usr/bin/env bash
# One-time developer setup for a fresh clone (any account / any coding agent).
# Needs: Python 3.11, Node 20+, Docker. No API keys required.
set -euo pipefail
cd "$(dirname "$0")/.."

say() { printf '\n== %s\n' "$*"; }

say "Python 3.11 venv + backend deps"
if command -v uv >/dev/null 2>&1; then
  uv venv --python 3.11 backend/.venv
  uv pip install --python backend/.venv/bin/python -r backend/requirements.txt
else
  PY=$(command -v python3.11 || true)
  [ -n "$PY" ] || { echo "Python 3.11 not found (install it or uv)"; exit 1; }
  "$PY" -m venv backend/.venv
  backend/.venv/bin/pip install -q -r backend/requirements.txt
fi

say "Frontend deps"
(cd frontend && npm ci)

say "e2e deps + Playwright Chromium"
(cd e2e && npm ci && npx playwright install chromium)

say "Quick checks"
(cd backend && .venv/bin/python -m pytest -q -o addopts="" | tail -1)
backend/.venv/bin/python scripts/validate_data.py | tail -1
scripts/gen_api_types.sh --check | tail -1
(cd frontend && npx tsc --noEmit && echo "tsc OK")

say "Docker"
if docker info >/dev/null 2>&1; then
  echo "Docker daemon OK — run: docker compose up --build  (then open http://localhost:3000)"
else
  echo "Docker daemon not reachable — start Docker Desktop before running the app or e2e."
fi

say "Done. Next: read HANDOFF.md (and CLAUDE.md or AGENTS.md)."
