"""Session storage (docs/03 §3.4). In memory with a TTL, or SQLite when SESSION_DB is set.

Sessions hold redacted data only (CLAUDE.md §4). One uvicorn worker, so the
per-session asyncio locks are process-local in both implementations.
"""

from __future__ import annotations

import asyncio
import logging
import sqlite3
import threading
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from app.contracts import Session

Clock = Callable[[], datetime]
_log = logging.getLogger("app.store")
PURGE_EVERY = 200  # puts between expiry sweeps


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


class SessionStore(ABC):
    def __init__(self, ttl_hours: int = 24, clock: Clock = utcnow) -> None:
        self._ttl = timedelta(hours=ttl_hours)
        self._clock = clock
        self._locks: dict[str, asyncio.Lock] = {}
        self._lock_mutex = threading.Lock()
        self._puts = 0

    @abstractmethod
    def get(self, session_id: str) -> Session | None: ...

    @abstractmethod
    def _write(self, session: Session) -> None: ...

    @abstractmethod
    def _remove(self, session_id: str) -> None: ...

    @abstractmethod
    def _purge(self, cutoff: datetime) -> list[str]: ...

    def put(self, session: Session) -> None:
        self._write(session)
        self._puts += 1
        if self._puts % PURGE_EVERY == 0:
            self.purge_expired()

    def delete(self, session_id: str) -> None:
        self._remove(session_id)
        self._drop_lock(session_id)

    def purge_expired(self) -> int:
        dead = self._purge(self._clock() - self._ttl)
        for sid in dead:
            self._drop_lock(sid)
        return len(dead)

    def _expired(self, s: Session) -> bool:
        return self._clock() - _aware(s.updated_at) > self._ttl

    def lock(self, session_id: str) -> asyncio.Lock:
        """Per-session lock serialising turns. Only call it for a session that exists."""
        with self._lock_mutex:
            return self._locks.setdefault(session_id, asyncio.Lock())

    def _drop_lock(self, session_id: str) -> None:
        with self._lock_mutex:
            lk = self._locks.get(session_id)
            if lk is not None and not lk.locked():
                self._locks.pop(session_id, None)


class MemorySessionStore(SessionStore):
    def __init__(self, ttl_hours: int = 24, clock: Clock = utcnow) -> None:
        super().__init__(ttl_hours, clock)
        self._data: dict[str, Session] = {}
        self._mutex = threading.Lock()

    def get(self, session_id: str) -> Session | None:
        with self._mutex:
            s = self._data.get(session_id)
            if s is None:
                return None
            if not self._expired(s):
                return s
            self._data.pop(session_id, None)
        self._drop_lock(session_id)
        return None

    def _write(self, session: Session) -> None:
        with self._mutex:
            self._data[session.id] = session

    def _remove(self, session_id: str) -> None:
        with self._mutex:
            self._data.pop(session_id, None)

    def _purge(self, cutoff: datetime) -> list[str]:
        with self._mutex:
            dead = [k for k, s in self._data.items() if _aware(s.updated_at) < cutoff]
            for k in dead:
                self._data.pop(k, None)
            return dead

    def __len__(self) -> int:
        return len(self._data)


def open_sqlite(path: str) -> sqlite3.Connection:
    """One shared connection (single worker); callers serialise with their own mutex."""
    if path != ":memory:":
        Path(path).expanduser().parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    return conn


class SQLiteSessionStore(SessionStore):
    """Sessions as JSON rows at SESSION_DB, same TTL as memory. Survives restarts."""

    def __init__(self, path: str, ttl_hours: int = 24, clock: Clock = utcnow,
                 conn: sqlite3.Connection | None = None) -> None:
        super().__init__(ttl_hours, clock)
        self._conn = conn or open_sqlite(path)
        self._mutex = threading.Lock()
        with self._mutex:
            self._conn.execute(
                "CREATE TABLE IF NOT EXISTS sessions ("
                " id TEXT PRIMARY KEY, updated_at REAL NOT NULL, data TEXT NOT NULL)"
            )
            self._conn.execute("CREATE INDEX IF NOT EXISTS sessions_updated ON sessions(updated_at)")
        self.purge_expired()

    def get(self, session_id: str) -> Session | None:
        with self._mutex:
            row = self._conn.execute("SELECT data FROM sessions WHERE id = ?", (session_id,)).fetchone()
        if row is None:
            return None
        try:
            s = Session.model_validate_json(row[0])
        except ValueError:
            _log.warning('{"event":"store_bad_row"}')
            self.delete(session_id)
            return None
        if self._expired(s):
            self.delete(session_id)
            return None
        return s

    def _write(self, session: Session) -> None:
        data = session.model_dump_json()
        ts = _aware(session.updated_at).timestamp()
        with self._mutex:
            self._conn.execute(
                "INSERT INTO sessions(id, updated_at, data) VALUES (?, ?, ?) "
                "ON CONFLICT(id) DO UPDATE SET updated_at = excluded.updated_at, data = excluded.data",
                (session.id, ts, data),
            )

    def _remove(self, session_id: str) -> None:
        with self._mutex:
            self._conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))

    def _purge(self, cutoff: datetime) -> list[str]:
        ts = cutoff.timestamp()
        with self._mutex:
            dead = [r[0] for r in self._conn.execute("SELECT id FROM sessions WHERE updated_at < ?", (ts,))]
            self._conn.execute("DELETE FROM sessions WHERE updated_at < ?", (ts,))
        return dead

    def __len__(self) -> int:
        with self._mutex:
            return int(self._conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0])


def make_store(ttl_hours: int, session_db: str | None, conn: sqlite3.Connection | None = None,
               clock: Clock = utcnow) -> SessionStore:
    """SQLite if SESSION_DB is set and usable; otherwise memory (never fails startup)."""
    if session_db:
        try:
            return SQLiteSessionStore(session_db, ttl_hours=ttl_hours, clock=clock, conn=conn)
        except (sqlite3.Error, OSError) as exc:
            _log.warning('{"event":"session_db_unusable","error":"%s"}', type(exc).__name__)
    return MemorySessionStore(ttl_hours=ttl_hours, clock=clock)
