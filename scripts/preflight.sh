#!/usr/bin/env bash
# Hackathon gate check (docs/03 §15). Run before every tag. Exits non-zero on any failure.
#
#   scripts/preflight.sh               fresh clone of HEAD (what judges get)
#   scripts/preflight.sh --worktree    tracked + untracked-not-ignored files (pre-commit check)
#   scripts/preflight.sh --no-docker   static checks only (secrets, .env.example, line count)
#   scripts/preflight.sh --no-e2e      skip the Playwright smoke (needs npm + a Chromium download)
#
# Portable: bash 3.2 + BSD/GNU tools (no grep -P, mapfile, assoc arrays, sed -i).
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODE="clone"
DOCKER=1
E2E=1
for arg in "$@"; do
  case "$arg" in
    --worktree) MODE="worktree" ;;
    --no-docker) DOCKER=0 ;;
    --no-e2e) E2E=0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

PORT="${PREFLIGHT_PORT:-3000}"
PROJECT="preflight$$"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/preflight.XXXXXX")"
FAILS=0
COMPOSE_UP=0

pass() { printf '  PASS  %s\n' "$1"; }
fail() { printf '  FAIL  %s\n' "$1"; FAILS=$((FAILS + 1)); }
info() { printf '        %s\n' "$1"; }

cleanup() {
  if [ "$COMPOSE_UP" -eq 1 ]; then
    (cd "$WORK/repo" && docker compose -p "$PROJECT" down --volumes --remove-orphans --rmi local >/dev/null 2>&1)
  fi
  rm -rf "$WORK"
}
trap cleanup EXIT INT TERM

# ── 1. fresh copy ──────────────────────────────────────────────────────────
prepare_copy() {
  echo "1. Fresh copy ($MODE)"
  if [ "$MODE" = "clone" ]; then
    git clone --quiet --no-local "$ROOT" "$WORK/repo" || { fail "git clone"; return 1; }
    pass "cloned $(git -C "$ROOT" rev-parse --short HEAD)"
  else
    mkdir -p "$WORK/repo"
    (cd "$ROOT" && git ls-files -co --exclude-standard | while IFS= read -r f; do [ -f "$f" ] && printf '%s\n' "$f"; done \
        | tar -cf - -T - | tar -xf - -C "$WORK/repo") || { fail "copy work tree"; return 1; }
    pass "copied work tree (tracked + untracked, not ignored)"
  fi
  if [ -e "$WORK/repo/.env" ]; then fail ".env present in the copy"; else pass "no .env"; fi
}

# ── 2–3. docker compose up, health, app shell ──────────────────────────────
check_docker() {
  local dir="$1"
  echo "2. docker compose up -d --build (project $PROJECT, no .env, no keys)"
  if ! (cd "$dir" && env -u SARVAM_API_KEY -u GEMINI_API_KEY docker compose -p "$PROJECT" up -d --build >"$WORK/compose.log" 2>&1); then
    fail "compose up"; tail -30 "$WORK/compose.log"; return 1
  fi
  COMPOSE_UP=1
  local i=0 ok=0
  while [ $i -lt 180 ]; do
    if curl -sf "http://localhost:$PORT/api/health" >"$WORK/health.json" 2>/dev/null; then ok=1; break; fi
    sleep 1; i=$((i + 1))
  done
  if [ $ok -eq 1 ]; then pass "/api/health up after ${i}s: $(cat "$WORK/health.json")"
  else fail "/api/health not up within 180s"; (cd "$dir" && docker compose -p "$PROJECT" logs --tail 30); return 1; fi

  echo "3. :$PORT serves our app"
  local brand html
  brand="$(sed -n 's/.*"productName"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$dir/shared/brand.json" | head -1)"
  html="$(curl -sf "http://localhost:$PORT/" || true)"
  case "$html" in *'id="root"'*) pass 'root element id="root"' ;; *) fail 'no id="root" at /' ;; esac
  if [ -n "$brand" ] && printf '%s' "$html" | grep -qF "$brand"; then pass "brand name \"$brand\" in page"
  else fail "brand name \"$brand\" not in page"; fi
  if curl -sf "http://localhost:$PORT/api/providers" | grep -q "SARVAM_API_KEY not set"; then
    pass "/api/providers reports keyless mode"
  else fail "/api/providers keyless note missing"; fi

  echo "4. Playwright smoke"
  if [ "$E2E" -eq 0 ]; then info "skipped (--no-e2e)"; return 0; fi
  if [ ! -f "$dir/e2e/package.json" ]; then fail "e2e/package.json missing"; return 1; fi
  # Smoke = Home + Demo G1 → slip (docs/03 §15). Override with PREFLIGHT_E2E_SPECS="" for the full suite.
  local specs="${PREFLIGHT_E2E_SPECS-tests/01_home.spec.ts tests/02_demo_g1.spec.ts}"
  if ! (cd "$dir/e2e" && npm ci --no-audit --no-fund >"$WORK/e2e-install.log" 2>&1 \
        && npx playwright install chromium >>"$WORK/e2e-install.log" 2>&1); then
    fail "e2e install (npm ci / playwright install)"; tail -20 "$WORK/e2e-install.log"; return 1
  fi
  # shellcheck disable=SC2086
  if (cd "$dir/e2e" && E2E_BASE_URL="http://localhost:$PORT" npx playwright test $specs --reporter=line >"$WORK/e2e.log" 2>&1); then
    pass "playwright smoke: $(tail -3 "$WORK/e2e.log" | tr '\n' ' ')"
  else
    fail "playwright smoke"; tail -40 "$WORK/e2e.log"
  fi
}

# ── 5. secret scan ─────────────────────────────────────────────────────────
SECRET_RE='AIza[0-9A-Za-z_-]{35}|(^|[^A-Za-z0-9_/-])sk-[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{36}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(SARVAM|GEMINI)_API_KEY[[:space:]]*[=:][[:space:]]*["'"'"']?[A-Za-z0-9_-]{16,}'

check_secrets() {
  local dir="$1"
  echo "5. Secret scan"
  local hits
  hits="$(cd "$dir" && grep -rEIn --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=.venv \
      --exclude-dir=.cache --exclude-dir=research --exclude='package-lock.json' --exclude='.env.example' \
      -e "$SECRET_RE" . 2>/dev/null | grep -v 'your-[a-z]*-key-here' | head -20)"
  if [ -z "$hits" ]; then pass "no key-like strings in the tree"; else fail "key-like strings in the tree:"; printf '%s\n' "$hits"; fi

  if git -C "$ROOT" rev-parse --git-dir >/dev/null 2>&1; then
    hits="$(git -C "$ROOT" log -p --all -- . ':(exclude)*package-lock.json' ':(exclude).env.example' 2>/dev/null \
        | grep -E -e "$SECRET_RE" | grep -v 'your-[a-z]*-key-here' | head -10)"
    if [ -z "$hits" ]; then pass "no key-like strings in git history"; else fail "key-like strings in git history:"; printf '%s\n' "$hits"; fi
    if git -C "$ROOT" ls-files | grep -Eq '(^|/)\.env$'; then fail ".env is tracked by git"; else pass ".env not tracked"; fi
  fi
}

# ── 6. .env.example completeness ───────────────────────────────────────────
check_env_example() {
  local dir="$1" missing="" var
  echo "6. .env.example lists every var config.py reads"
  [ -f "$dir/.env.example" ] || { fail ".env.example missing"; return; }
  for var in $(grep -oE '_env\("[A-Z0-9_]+"' "$dir/backend/app/config.py" | sed 's/_env("//; s/"//' | sort -u); do
    grep -Eq "^${var}=" "$dir/.env.example" || missing="$missing $var"
  done
  if [ -z "$missing" ]; then pass "all config.py vars present"; else fail "missing in .env.example:$missing"; fi
}

# ── 7. own-code line count ─────────────────────────────────────────────────
check_line_count() {
  local dir="$1" total
  echo "7. Own-code line count (backend + frontend + scripts; no generated/vendored/lock files)"
  total="$(cd "$dir" && find backend/app backend/tests frontend/src scripts e2e \
      -type f \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.css' -o -name '*.sh' \
                 -o -name '*.j2' -o -name '*.html' \) \
      -not -path '*/node_modules/*' -not -path '*/.venv/*' -not -path '*/static/*' \
      -not -path '*/__pycache__/*' -not -name '*.gen.ts' -not -name '*.d.ts' 2>/dev/null \
      | xargs cat 2>/dev/null | grep -cv '^[[:space:]]*$')"
  info "$total non-blank lines"
  if [ "${total:-0}" -ge 300 ]; then pass "≥300 lines of own code"; else fail "under 300 lines of own code"; fi
}

echo "Preflight: $ROOT"
prepare_copy || exit 1
DIR="$WORK/repo"
if [ "$DOCKER" -eq 1 ]; then check_docker "$DIR"; else echo "2–4. Docker checks skipped (--no-docker)"; fi
check_secrets "$DIR"
check_env_example "$DIR"
check_line_count "$DIR"

echo "8. Tear down"
if [ "$COMPOSE_UP" -eq 1 ]; then
  (cd "$DIR" && docker compose -p "$PROJECT" down --volumes --remove-orphans --rmi local >/dev/null 2>&1) && pass "compose down"
  COMPOSE_UP=0
fi

if [ "$FAILS" -eq 0 ]; then echo "PREFLIGHT PASS"; exit 0; fi
echo "PREFLIGHT FAIL ($FAILS)"; exit 1
