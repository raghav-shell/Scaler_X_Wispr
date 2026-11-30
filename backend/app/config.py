"""Runtime configuration from environment variables only (docs/03 §2, §12).

Rules:
- An empty string means "not set" (docker-compose passes VAR=${VAR:-}).
- Never probe providers here; startup must not depend on any key or network.
- Every variable read here goes through `_env()` so preflight can check that
  `.env.example` lists all of them.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env(name: str, default: str | None = None) -> str | None:
    value = os.environ.get(name, "")
    value = value.strip()
    return value if value else default


def _int(value: str | None, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


def _bool(value: str | None) -> bool:
    return (value or "").lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    port: int = 3000
    sarvam_api_key: str | None = None
    gemini_api_key: str | None = None
    log_level: str = "info"
    session_ttl_hours: int = 24
    session_db: str | None = None
    debug: bool = False
    gemini_model: str = "gemini-3.5-flash-lite"
    trust_proxy: bool = False      # use X-Forwarded-For for the rate limit (behind an HTTPS proxy)

    @property
    def has_sarvam(self) -> bool:
        return bool(self.sarvam_api_key)

    @property
    def has_gemini(self) -> bool:
        return bool(self.gemini_api_key)


def load_settings() -> Settings:
    return Settings(
        port=_int(_env("PORT"), 3000),
        sarvam_api_key=_env("SARVAM_API_KEY"),
        gemini_api_key=_env("GEMINI_API_KEY"),
        log_level=(_env("LOG_LEVEL", "info") or "info").lower(),
        session_ttl_hours=_int(_env("SESSION_TTL_HOURS"), 24),
        session_db=_env("SESSION_DB"),
        debug=_bool(_env("DEBUG")),
        gemini_model=_env("GEMINI_MODEL", "gemini-3.5-flash-lite") or "gemini-3.5-flash-lite",
        trust_proxy=_bool(_env("TRUST_PROXY")),
    )
