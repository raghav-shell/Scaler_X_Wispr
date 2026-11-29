"""Session storage (docs/03 §3.4). In-memory with a TTL; SQLite is optional later.

Sessions hold redacted data only (CLAUDE.md §4). One uvicorn worker, so a
process-local dict is the source of truth.
"""

from __future__ import annotations

import asyncio
import threading
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
from typing import Callable

from app.contracts import Session

Clock = Callable[[], datetime]


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class SessionStore(ABC):
    @abstractmethod
    def get(self, session_id: str) -> Session | None: ...

    @abstractmethod
    def put(self, session: Session) -> None: ...

    @abstractmethod
    def delete(self, session_id: str) -> None: ...

    @abstractmethod
    def purge_expired(self) -> int: ...

    def lock(self, session_id: str) -> asyncio.Lock:
        """Per-session lock serialising turns (docs/03 §3.4)."""
        raise NotImplementedError


class MemorySessionStore(SessionStore):
    def __init__(self, ttl_hours: int = 24, clock: Clock = utcnow) -> None:
        self._ttl = timedelta(hours=ttl_hours)
        self._clock = clock
        self._data: dict[str, Session] = {}
        self._locks: dict[str, asyncio.Lock] = {}
        self._mutex = threading.Lock()

    def _expired(self, s: Session) -> bool:
        updated = s.updated_at if s.updated_at.tzinfo else s.updated_at.replace(tzinfo=timezone.utc)
        return self._clock() - updated > self._ttl

    def get(self, session_id: str) -> Session | None:
        with self._mutex:
            s = self._data.get(session_id)
            if s is None:
                return None
            if self._expired(s):
                self._data.pop(session_id, None)
                self._locks.pop(session_id, None)
                return None
            return s

    def put(self, session: Session) -> None:
        with self._mutex:
            self._data[session.id] = session

    def delete(self, session_id: str) -> None:
        with self._mutex:
            self._data.pop(session_id, None)
            self._locks.pop(session_id, None)

    def purge_expired(self) -> int:
        with self._mutex:
            dead = [k for k, s in self._data.items() if self._expired(s)]
            for k in dead:
                self._data.pop(k, None)
                self._locks.pop(k, None)
            return len(dead)

    def lock(self, session_id: str) -> asyncio.Lock:
        with self._mutex:
            return self._locks.setdefault(session_id, asyncio.Lock())

    def __len__(self) -> int:
        return len(self._data)


class SQLiteSessionStore(MemorySessionStore):
    """Placeholder for SESSION_DB (optional). Falls back to memory for now."""

    # TODO(platform-engineer): persist to SQLite at SESSION_DB with the same TTL.


def make_store(ttl_hours: int, session_db: str | None) -> SessionStore:
    if session_db:
        return SQLiteSessionStore(ttl_hours=ttl_hours)
    return MemorySessionStore(ttl_hours=ttl_hours)
