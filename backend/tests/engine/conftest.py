from datetime import datetime, timezone

import pytest

from app.knowledge import load_knowledge

NOW = datetime(2026, 11, 29, 5, 0, tzinfo=timezone.utc)


@pytest.fixture(scope="session")
def kn():
    return load_knowledge()


@pytest.fixture(scope="session")
def lex(kn):
    return kn.lexicon


@pytest.fixture
def now():
    return NOW
