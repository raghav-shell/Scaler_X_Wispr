"""Slip test fixtures. Helpers live in slipfix.py (importable by name from the tests)."""

from __future__ import annotations

import logging

import pytest

from app.knowledge.models import Knowledge
from slipfix import real_knowledge


@pytest.fixture(scope="session")
def kn() -> Knowledge:
    return real_knowledge()


@pytest.fixture(autouse=True)
def _fail_on_weasyprint_warnings(caplog):
    """A missing font, a blocked URL or a CSS error must fail the test (bundled fonts only)."""
    caplog.set_level(logging.WARNING, logger="weasyprint")
    yield
    bad = [r for r in caplog.records if r.name.startswith("weasyprint") and r.levelno >= logging.WARNING]
    assert not bad, [r.getMessage() for r in bad]
