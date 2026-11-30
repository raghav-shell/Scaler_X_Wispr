"""Aggregate usage counters (docs/03 §14). Memory, or SQLite when SESSION_DB is set.

Only counters and numeric samples (seconds to slip, turns to slip) are kept,
per bucket: "" (everyone) and each tester_tag. Never transcripts, digits,
session ids or personal data.
"""

from __future__ import annotations

import sqlite3
import statistics
import threading
from collections import defaultdict

from app.contracts import Stats, StatsBucket

ALL = ""
# TurnRequest.kind → input mode (controls are not an input mode)
INPUT_MODES = {"speech": "voice", "tile": "tiles", "text": "typed", "status_text": "typed", "dtmf": "keypad"}
MAX_SAMPLES = 5000  # per bucket and metric (memory); keeps the store bounded


class StatsStore:
    """Counters: (bucket, metric, key) → int. Samples: (bucket, metric) → [float]."""

    def __init__(self, conn: sqlite3.Connection | None = None) -> None:
        self._conn = conn
        self._mutex = threading.Lock()
        self._counters: dict[tuple[str, str, str], int] = defaultdict(int)
        self._samples: dict[tuple[str, str], list[float]] = defaultdict(list)
        if conn is not None:
            with self._mutex:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS stats_counters (bucket TEXT NOT NULL, metric TEXT NOT NULL,"
                    " key TEXT NOT NULL, value INTEGER NOT NULL, PRIMARY KEY (bucket, metric, key))"
                )
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS stats_samples (bucket TEXT NOT NULL, metric TEXT NOT NULL,"
                    " value REAL NOT NULL)"
                )

    @property
    def persistent(self) -> bool:
        return self._conn is not None

    # ── low-level ──
    def _inc(self, buckets: list[str], metric: str, key: str = "", n: int = 1) -> None:
        with self._mutex:
            for b in buckets:
                if self._conn is not None:
                    self._conn.execute(
                        "INSERT INTO stats_counters(bucket, metric, key, value) VALUES (?, ?, ?, ?) "
                        "ON CONFLICT(bucket, metric, key) DO UPDATE SET value = value + excluded.value",
                        (b, metric, key, n),
                    )
                else:
                    self._counters[(b, metric, key)] += n

    def _sample(self, buckets: list[str], metric: str, value: float) -> None:
        with self._mutex:
            for b in buckets:
                if self._conn is not None:
                    self._conn.execute(
                        "INSERT INTO stats_samples(bucket, metric, value) VALUES (?, ?, ?)", (b, metric, value)
                    )
                    # same bound as memory: keep the newest MAX_SAMPLES rows per bucket and metric
                    self._conn.execute(
                        "DELETE FROM stats_samples WHERE bucket = ? AND metric = ? AND rowid NOT IN "
                        "(SELECT rowid FROM stats_samples WHERE bucket = ? AND metric = ? ORDER BY rowid DESC LIMIT ?)",
                        (b, metric, b, metric, MAX_SAMPLES),
                    )
                else:
                    lst = self._samples[(b, metric)]
                    lst.append(value)
                    if len(lst) > MAX_SAMPLES:
                        del lst[: len(lst) - MAX_SAMPLES]

    @staticmethod
    def _buckets(tester_tag: str | None) -> list[str]:
        return [ALL, tester_tag] if tester_tag else [ALL]

    # ── events ──
    def session_started(self, tester_tag: str | None = None) -> None:
        self._inc(self._buckets(tester_tag), "sessions_started")

    def turn(self, kind: str, tester_tag: str | None = None) -> None:
        mode = INPUT_MODES.get(kind)
        if mode:
            self._inc(self._buckets(tester_tag), "input_mode", mode)

    def session_completed(self, cause_id: str, seconds: float, turns: int, tester_tag: str | None = None) -> None:
        b = self._buckets(tester_tag)
        self._inc(b, "sessions_completed")
        self._inc(b, "cause", cause_id)
        self._sample(b, "seconds_to_slip", max(0.0, float(seconds)))
        self._sample(b, "turns", float(turns))

    def fallback(self, name: str, tester_tag: str | None = None) -> None:
        self._inc(self._buckets(tester_tag), "fallback", name)

    def outcome(self, outcome: str) -> None:
        self._inc([ALL], "outcome", outcome)

    # ── read ──
    def _rows(self) -> tuple[list[tuple[str, str, str, int]], list[tuple[str, str, float]]]:
        with self._mutex:
            if self._conn is not None:
                counters = list(self._conn.execute("SELECT bucket, metric, key, value FROM stats_counters"))
                samples = list(self._conn.execute("SELECT bucket, metric, value FROM stats_samples"))
                return counters, samples
            counters = [(b, m, k, v) for (b, m, k), v in self._counters.items()]
            samples = [(b, m, v) for (b, m), vs in self._samples.items() for v in vs]
            return counters, samples

    def snapshot(self) -> Stats:
        counters, samples = self._rows()
        data: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(dict))
        values: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
        for b, m, k, v in counters:
            data[b][m][k] = v
        for b, m, v in samples:
            values[b][m].append(v)

        def bucket(b: str) -> StatsBucket:
            d, s = data[b], values[b]
            started = sum(d["sessions_started"].values()) if "sessions_started" in d else 0
            completed = sum(d["sessions_completed"].values()) if "sessions_completed" in d else 0
            modes = dict(d["input_mode"]) if "input_mode" in d else {}
            total_modes = sum(modes.values())
            return StatsBucket(
                sessions_started=started,
                sessions_completed=completed,
                completion_rate=round(min(1.0, completed / started), 3) if started else 0.0,
                median_seconds_to_slip=_median(s.get("seconds_to_slip")),
                median_turns=_median(s.get("turns")),
                input_mode_share={k: round(v / total_modes, 3) for k, v in sorted(modes.items())} if total_modes else {},
                fallback_counts=dict(sorted(d["fallback"].items())) if "fallback" in d else {},
                cause_distribution=dict(sorted(d["cause"].items())) if "cause" in d else {},
                outcomes=dict(sorted(d["outcome"].items())) if "outcome" in d else {},
            )

        overall = bucket(ALL)
        tags = sorted({b for b, *_ in counters if b != ALL})
        return Stats(**overall.model_dump(), by_tester_tag={t: bucket(t) for t in tags})


def _median(xs: list[float] | None) -> float | None:
    return round(statistics.median(xs), 1) if xs else None
