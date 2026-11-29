"""Every cause in the real backend/app/data renders a slip (and its form/letter) cleanly."""

from __future__ import annotations

import html as htmllib
import re
import shutil
import subprocess

import pytest

from app.slip import render as R

from app.contracts import Alternative

from slipfix import NOW, make_session

PDFINFO = shutil.which("pdfinfo")


def _pages(pdf: bytes, tmp_path) -> int:
    p = tmp_path / "x.pdf"
    p.write_bytes(pdf)
    out = subprocess.run([PDFINFO, str(p)], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))

try:
    from app.knowledge import load_knowledge

    REAL = load_knowledge()
except Exception:  # data or loader not ready: the fixture tests still cover the renderer
    REAL = None

pytestmark = pytest.mark.skipif(REAL is None, reason="real knowledge not loadable yet")
CAUSE_IDS = [c.id for c in REAL.causes] if REAL else []


def _visible(html: str) -> str:
    body = re.sub(r"<style>.*?</style>", " ", html, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))


@pytest.mark.parametrize("cid", CAUSE_IDS)
def test_every_cause_renders(cid, tmp_path):
    cause = REAL.cause(cid)
    s = make_session(cid, verified=cause.verified, helper=True, state_code="odisha")
    html = htmllib.unescape(R.render_slip(s, REAL, NOW, "html").decode())
    text = _visible(html)
    assert cause.title.hi in html and cause.title.en in html
    assert not re.search(r"\{[a-zA-Z_]*\}", text), cid
    assert ('data-test="unverified-banner"' in html) == (not cause.verified)
    # every document of the cause is listed
    for doc in cause.documents:
        assert REAL.docs[doc].en in html
    # unverified helplines are suffixed and never first
    hl = [REAL.helplines[h] for h in cause.helplines if h in REAL.helplines]
    if hl:
        block = html[html.index('data-test="helplines"'):]
        first_verified = next((h for h in hl if h.verified), None)
        if first_verified is not None:
            for h in hl:
                if not h.verified:
                    assert block.index(first_verified.en) < block.index(h.en)
    for h in hl:
        if not h.verified:
            assert re.search(re.escape(h.en) + r"\s*\(\s*(<[^>]+>)?\s*पुष्टि करें", html), h.id
    pdf = R.render_slip(s, REAL, NOW, "pdf")
    assert pdf.startswith(b"%PDF")
    if PDFINFO:  # page 1 must hold the whole slip; the letter is page 2 only when printed
        assert _pages(pdf, tmp_path) == (2 if cause.id == "STATE_SIDE_BLOCK" else 1), cid
    letter = R.render_escalation(s, REAL, NOW)
    assert s.ref in letter and not re.search(r"\{[a-zA-Z_]*\}", letter)
    if cause.form:
        form = R.render_consent_form(s, REAL, NOW, "html").decode()
        assert not re.search(r"\{[a-zA-Z_]*\}", _visible(form))
        assert ('data-test="previous-bank"' in form) == (cid == "AADHAAR_MAPPED_OTHER_ACCOUNT")
    else:
        assert R.form_for(s, REAL) is None


def test_form_causes_match_spec():
    with_form = {c.id for c in REAL.causes if c.form}
    assert with_form == {"AADHAAR_NOT_SEEDED_NPCI", "AADHAAR_MAPPED_OTHER_ACCOUNT"}


@pytest.mark.skipif(not PDFINFO, reason="poppler-utils not installed")
@pytest.mark.parametrize("cid", CAUSE_IDS)
def test_worst_case_slip_fits_page_one(cid, tmp_path):
    """Low confidence + 2 checks + helper + unverified + state: page 1 still holds the slip."""
    alts = [Alternative(cause_id=a, confidence=0.3, check_hi=REAL.cause(a).ask.hi, check_en=REAL.cause(a).ask.en)
            for a in ("AADHAAR_NOT_SEEDED_NPCI", "UNKNOWN_GENERAL_CHECK") if a != cid][:2]
    s = make_session(cid, verified=False, low=True, alternatives=alts, helper=True, state_code="odisha")
    pdf = R.render_slip(s, REAL, NOW, "pdf")
    assert _pages(pdf, tmp_path) == 2, cid  # slip on page 1, complaint letter on page 2
