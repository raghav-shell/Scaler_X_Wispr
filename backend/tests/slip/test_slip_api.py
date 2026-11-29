"""GET /api/case/{id}/… endpoints and the per-session cache (docs/03 §3.1, §5)."""

from __future__ import annotations

import shutil

import pytest
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

from app.api import slip as slip_api
from app.errors import install_error_handlers
from app.slip import render as R
from app.store.sessions import MemorySessionStore

from slipfix import NOW, make_session

HAS_POPPLER = shutil.which("pdftoppm") is not None


@pytest.fixture()
def client(kn):
    app = FastAPI()
    install_error_handlers(app)
    api = APIRouter(prefix="/api")
    api.include_router(slip_api.router)
    app.include_router(api)
    app.state.store = MemorySessionStore(clock=lambda: NOW)
    app.state.knowledge = kn
    R.CACHE._data.clear()
    with TestClient(app) as c:
        c.store = app.state.store  # type: ignore[attr-defined]
        yield c


def put(client, session):
    client.store.put(session)
    return session


def test_unknown_session_is_404_session_not_found(client):
    for path in ("slip.html", "slip.pdf", "slip.png", "consent_form.pdf", "consent_form.html", "escalation.txt"):
        r = client.get(f"/api/case/nope/{path}")
        assert r.status_code == 404, path
        assert r.json()["error"]["code"] == "session_not_found"


def test_undecided_session_is_404(client):
    put(client, make_session("BANK_KYC_FROZEN", decided=False, session_id="undecided"))
    r = client.get("/api/case/undecided/slip.pdf")
    assert r.status_code == 404 and r.json()["error"]["code"] == "session_not_found"


def test_slip_html_and_pdf(client):
    put(client, make_session("BANK_KYC_FROZEN", session_id="s1"))
    r = client.get("/api/case/s1/slip.html")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    assert "/fonts/NotoSansDevanagari-Regular.ttf" in r.text   # browser font URLs
    assert "file://" not in r.text                              # never leak server paths
    assert "no-store" in r.headers["cache-control"]
    r = client.get("/api/case/s1/slip.pdf")
    assert r.status_code == 200 and r.headers["content-type"] == "application/pdf"
    assert r.content.startswith(b"%PDF")


@pytest.mark.skipif(not HAS_POPPLER, reason="pdftoppm not installed")
def test_slip_png(client):
    put(client, make_session("BANK_KYC_FROZEN", session_id="s2"))
    r = client.get("/api/case/s2/slip.png")
    assert r.status_code == 200 and r.headers["content-type"] == "image/png"
    assert r.content[:4] == b"\x89PNG"


def test_unknown_format_is_404(client):
    put(client, make_session("BANK_KYC_FROZEN", session_id="s3"))
    assert client.get("/api/case/s3/slip.docx").status_code == 404
    assert client.get("/api/case/s3/consent_form.png").status_code == 404


def test_consent_form_only_for_form_causes(client):
    put(client, make_session("AADHAAR_NOT_SEEDED_NPCI", session_id="f1"))
    r = client.get("/api/case/f1/consent_form.pdf")
    assert r.status_code == 200 and r.content.startswith(b"%PDF")
    assert client.get("/api/case/f1/consent_form.html").status_code == 200
    put(client, make_session("BANK_KYC_FROZEN", session_id="f2"))
    r = client.get("/api/case/f2/consent_form.pdf")
    assert r.status_code == 404
    # not session_not_found: that would make the client replay the session
    assert r.json()["error"]["code"] == "invalid_request"


def test_escalation_txt(client):
    put(client, make_session("STATE_SIDE_BLOCK", session_id="e1"))
    r = client.get("/api/case/e1/escalation.txt")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    assert "Ref: HS-7K3Q9" in r.text


def test_prerender_fills_cache_and_get_uses_it(client, kn, monkeypatch):
    s = put(client, make_session("AADHAAR_NOT_SEEDED_NPCI", session_id="c1"))
    R.prerender(s, kn)
    key = (s.id, R.decision_hash(s, kn))
    for kind in ("slip.html", "slip.pdf", "escalation.txt", "consent_form.pdf", "consent_form.html"):
        assert R.CACHE.peek(key, kind) is not None, kind
    if HAS_POPPLER:
        assert R.CACHE.peek(key, "slip.png") is not None

    def boom(*a, **k):
        raise AssertionError("should be served from cache")

    monkeypatch.setattr(R, "render_slip", boom)
    r = client.get("/api/case/c1/slip.pdf")
    assert r.status_code == 200 and r.content == R.CACHE.peek(key, "slip.pdf")


def test_prerender_ignores_undecided_and_never_raises(kn, monkeypatch):
    R.prerender(make_session("BANK_KYC_FROZEN", decided=False), kn)
    monkeypatch.setattr(R, "render_slip", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("x")))
    R.prerender(make_session("BANK_KYC_FROZEN", session_id="boom"), kn)  # logs, does not raise


def test_correction_invalidates_cache(client, kn):
    s = put(client, make_session("BANK_KYC_FROZEN", session_id="c2"))
    first = client.get("/api/case/c2/slip.html").text
    assert "Account frozen" in first
    s2 = make_session("AADHAAR_NOT_SEEDED_NPCI", session_id="c2")  # "back" → a new decision
    put(client, s2)
    second = client.get("/api/case/c2/slip.html").text
    assert "Aadhaar not seeded" in second and "Account frozen" not in second
    assert sum(1 for k in R.CACHE._data if k[0] == "c2") == 1  # older render evicted


def test_hash_covers_printed_slots(kn):
    a = make_session("AADHAAR_NOT_SEEDED_NPCI")
    b = make_session("AADHAAR_NOT_SEEDED_NPCI", bank_name="SBI")
    c = make_session("AADHAAR_NOT_SEEDED_NPCI", helper=True)
    d = make_session("AADHAAR_NOT_SEEDED_NPCI", since_months=5)
    hashes = {R.decision_hash(x, kn) for x in (a, b, c, d)}
    assert len(hashes) == 4
    assert R.decision_hash(a, kn) == R.decision_hash(make_session("AADHAAR_NOT_SEEDED_NPCI"), kn)


def test_cache_is_bounded():
    cache = R.DocumentCache(max_entries=3)
    for i in range(5):
        cache.get_or_render((f"s{i}", "h"), "slip.html", lambda: b"x")
    assert len(cache) == 3
    assert cache.peek(("s0", "h"), "slip.html") is None
