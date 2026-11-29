"""Kannada documents (F19, DECISIONS #65/#66): kn sessions print Kannada + English.

Hindi documents must not change; Kannada falls back to Hindi when a kn value is missing;
privacy, blank fields, page fit and bundled-fonts-only rules hold exactly as for hi.
"""

from __future__ import annotations

import re
import shutil
import subprocess

import pytest

from app.contracts import Alternative
from app.slip import render as R
from app.slip.pdf import font_face_css

from slipfix import NOW, make_session, with_cause
from test_slip_privacy import _assert_clean, _pdf_text, poisoned_session

PDFINFO = shutil.which("pdfinfo")
PDFFONTS = shutil.which("pdffonts")
PDFTOTEXT = shutil.which("pdftotext")
KANNADA = re.compile(r"[ಀ-೿]")
DEVANAGARI = re.compile(r"[ऀ-ॿ]")
NOTE_EN = "Kannada text not yet reviewed by a fluent speaker"


def kn_session(cause_id: str, **kw):
    s = make_session(cause_id, **kw)
    s.lang = "kn"
    return s


def _visible(html: str) -> str:
    return re.sub(r"<[^>]+>", " ", re.sub(r"<style>.*?</style>", " ", html, flags=re.S))


def _pages(pdf: bytes, tmp_path) -> int:
    p = tmp_path / "x.pdf"
    p.write_bytes(pdf)
    out = subprocess.run([PDFINFO, str(p)], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


BUNDLED = {"Noto-Sans-Slip", "Noto-Sans-Slip-Bold", "Noto-Sans-Devanagari-Slip", "Noto-Sans-Devanagari-Slip-Bold",
           "Noto-Sans-Kannada-Slip", "Noto-Sans-Kannada-Slip-Bold"}


def _font_names(pdf: bytes, tmp_path) -> list[str]:
    p = tmp_path / "fonts.pdf"
    p.write_bytes(pdf)
    out = subprocess.run([PDFFONTS, str(p)], capture_output=True, text=True, check=True).stdout
    return [ln.split()[0].split("+")[-1] for ln in out.splitlines()[2:] if ln.strip()]


def _alts(kn, cid):
    return [Alternative(cause_id=a, confidence=0.3, check_hi=kn.cause(a).ask.hi, check_en=kn.cause(a).ask.en,
                        check_kn=kn.cause(a).ask.kn)
            for a in ("AADHAAR_NOT_SEEDED_NPCI", "UNKNOWN_GENERAL_CHECK") if a != cid][:2]


# ───────────── labels ─────────────

def _walk(node, path=""):
    if isinstance(node, dict):
        yield path, node
        for k, v in node.items():
            yield from _walk(v, f"{path}.{k}")


def test_every_printed_label_has_kannada():
    raw = R.load_labels()  # hi labels still carry the kn values alongside
    missing = []
    for path, d in _walk(raw):
        if "hi" in d and "en" in d and not d.get("kn"):
            missing.append(path)
        for k in d:
            if k.endswith("_hi") and not d.get(k[:-3] + "_kn"):
                missing.append(f"{path}.{k}")
    assert not missing, missing


def test_kn_labels_are_kannada_and_hi_labels_untouched():
    kn_l, hi_l = R.load_labels("kn"), R.load_labels("hi")
    assert KANNADA.search(kn_l["slip"]["doc_title"]["hi"])
    assert KANNADA.search(kn_l["consent_form"]["consent_hi"])
    assert hi_l["slip"]["doc_title"]["hi"] == "कार्य पर्ची"
    assert DEVANAGARI.search(hi_l["consent_form"]["consent_hi"])


# ───────────── slip content ─────────────

def test_kn_slip_is_kannada_plus_english(kn):
    h = R.render_slip(kn_session("AADHAAR_NOT_SEEDED_NPCI"), kn, NOW, "html").decode()
    vis = _visible(h)
    assert 'lang="kn"' in h and 'lang="hi"' not in h
    assert kn.cause("AADHAAR_NOT_SEEDED_NPCI").title.kn in vis
    assert kn.cause("AADHAAR_NOT_SEEDED_NPCI").title.en in vis
    assert "Noto Sans Kannada Slip" in h
    assert 'data-test="kn-unreviewed"' in h and NOTE_EN in vis


def test_hi_slip_has_no_kannada_and_no_note(kn):
    h = R.render_slip(make_session("AADHAAR_NOT_SEEDED_NPCI"), kn, NOW, "html").decode()
    assert not KANNADA.search(_visible(h)) and NOTE_EN not in h and "Kannada" not in h
    assert 'lang="kn"' not in h
    assert "Kannada" not in font_face_css("pdf") and "Kannada" in font_face_css("pdf", "kn")


def test_missing_kn_falls_back_to_hindi(kn):
    cause = kn.cause("BANK_KYC_FROZEN")
    k2 = with_cause(kn, "BANK_KYC_FROZEN", title=cause.title.model_copy(update={"kn": None}))
    vis = _visible(R.render_slip(kn_session("BANK_KYC_FROZEN"), k2, NOW, "html").decode())
    assert cause.title.hi in vis and cause.title.en in vis


def test_kn_low_confidence_checks_use_check_kn(kn):
    alts = [Alternative(cause_id="AADHAAR_NOT_SEEDED_NPCI", confidence=0.3, check_hi="हिंदी जाँच",
                        check_en="English check", check_kn="ಕನ್ನಡ ಪರಿಶೀಲನೆ")]
    vis = _visible(R.render_slip(kn_session("BANK_KYC_FROZEN", low=True, alternatives=alts), kn, NOW, "html").decode())
    assert "ಕನ್ನಡ ಪರಿಶೀಲನೆ" in vis and "हिंदी जाँच" not in vis


def test_kn_state_side_layout_and_letter(kn):
    h = R.render_slip(kn_session("STATE_SIDE_BLOCK"), kn, NOW, "html").decode()
    assert h.index('data-test="no-bank-visit"') < h.index('data-test="escalation"')
    assert R.load_labels("kn")["slip"]["no_bank_visit"]["hi"] in _visible(h)
    letter = R.render_escalation(kn_session("STATE_SIDE_BLOCK"), kn, NOW)
    assert R.load_labels("kn")["escalation"]["to_hi"] in letter and NOTE_EN in letter
    assert NOTE_EN not in R.render_escalation(make_session("STATE_SIDE_BLOCK"), kn, NOW)


def test_review_flag_removes_note(kn, monkeypatch):
    real = R.load_labels

    def reviewed(lc="hi"):
        labels = dict(real(lc))
        labels["review"] = {**labels["review"], "kn_reviewed": True}
        return labels

    monkeypatch.setattr(R, "load_labels", reviewed)
    assert R.kn_review_note("kn") is None
    assert NOTE_EN not in R.render_slip(kn_session("BANK_KYC_FROZEN", session_id="s-rev"), kn, NOW, "html").decode()


def test_language_switch_is_not_served_from_cache(kn):
    s = make_session("BANK_KYC_FROZEN", session_id="s-switch")
    hi_html = R.get_document(s, kn, "slip.html", NOW)
    s.lang = "kn"
    kn_html = R.get_document(s, kn, "slip.html", NOW)
    assert hi_html != kn_html and b'lang="kn"' in kn_html
    R.CACHE.drop_session("s-switch")


# ───────────── consent form ─────────────

def _field(h: str, name: str) -> str:
    start = h.index(f'data-test="{name}"')
    return h[start: h.index("</div>", start)]


@pytest.mark.parametrize("cid", ["AADHAAR_NOT_SEEDED_NPCI", "AADHAAR_MAPPED_OTHER_ACCOUNT"])
def test_kn_form_sensitive_fields_blank(kn, cid):
    h = R.render_consent_form(kn_session(cid, bank_name="SBI", previous_bank="Gramin Bank", helper=True),
                              kn, NOW, "html").decode()
    assert KANNADA.search(_visible(h)) and NOTE_EN in h
    for name in ("name", "account", "aadhaar", "signature"):
        block = _field(h, name)
        assert not re.search(r"\d", _visible(block)), name
        assert all(not inner for inner in re.findall(r'<span class="(?:line|b|sign)">([^<]*)</span>', block))
    assert len(re.findall(r'<span class="b"></span>', _field(h, "aadhaar"))) == 12
    assert len(re.findall(r'<span class="b"></span>', _field(h, "account"))) == 18
    assert '<span class="line" style="min-width:45mm" data-test="date"></span>' in h


# ───────────── privacy ─────────────

@pytest.mark.parametrize("cid", ["AADHAAR_NOT_SEEDED_NPCI", "AADHAAR_MAPPED_OTHER_ACCOUNT", "STATE_SIDE_BLOCK",
                                 "UNKNOWN_GENERAL_CHECK"])
def test_kn_documents_never_contain_transcript_digits(kn, cid):
    alts = [Alternative(cause_id="AADHAAR_NOT_SEEDED_NPCI", confidence=0.3, check_hi="जाँच", check_en="check",
                        check_kn="ಪರಿಶೀಲನೆ")]
    s = poisoned_session(cid, low=True, alternatives=alts, helper=True)
    s.lang = "kn"
    _assert_clean(R.render_slip(s, kn, NOW, "html").decode(), "kn slip.html")
    _assert_clean(R.render_escalation(s, kn, NOW), "kn escalation.txt")
    if R.form_for(s, kn):
        _assert_clean(R.render_consent_form(s, kn, NOW, "html").decode(), "kn consent_form.html")


@pytest.mark.skipif(not PDFTOTEXT, reason="poppler-utils not installed")
def test_kn_pdfs_never_contain_transcript_digits(kn, tmp_path):
    s = poisoned_session("AADHAAR_MAPPED_OTHER_ACCOUNT", helper=True)
    s.lang = "kn"
    _assert_clean(_pdf_text(R.render_slip(s, kn, NOW, "pdf"), tmp_path), "kn slip.pdf")
    _assert_clean(_pdf_text(R.render_consent_form(s, kn, NOW, "pdf"), tmp_path), "kn consent_form.pdf")


def test_kn_qr_payload_unchanged(kn, monkeypatch):
    seen = []
    monkeypatch.setattr(R, "qr_svg", lambda payload: seen.append(payload) or "<svg/>")
    R.render_slip(kn_session("BANK_KYC_FROZEN"), kn, NOW, "html")
    assert seen == ["HS|HS-7K3Q9|BANK_KYC_FROZEN|2026-11-29"]


# ───────────── PDF: page fit and fonts ─────────────

@pytest.mark.skipif(not PDFINFO, reason="poppler-utils not installed")
def test_kn_every_cause_fits_like_hi(kn, tmp_path):
    for c in kn.causes:
        plain = _pages(R.render_slip(kn_session(c.id, helper=True), kn, NOW, "pdf"), tmp_path)
        assert plain == (2 if c.id == "STATE_SIDE_BLOCK" else 1), c.id
        worst = kn_session(c.id, verified=False, low=True, alternatives=_alts(kn, c.id), helper=True,
                           state_code="odisha")
        pdf = R.render_slip(worst, kn, NOW, "pdf")
        assert _pages(pdf, tmp_path) == 2, c.id  # slip p1, letter p2
        if PDFFONTS:
            assert set(_font_names(pdf, tmp_path)) <= BUNDLED, c.id


@pytest.mark.skipif(not PDFINFO, reason="poppler-utils not installed")
@pytest.mark.parametrize("cid", ["AADHAAR_NOT_SEEDED_NPCI", "AADHAAR_MAPPED_OTHER_ACCOUNT"])
def test_kn_form_is_one_a4_page(kn, tmp_path, cid):
    pdf = R.render_consent_form(kn_session(cid, previous_bank="Gramin Bank", helper=True), kn, NOW, "pdf")
    p = tmp_path / "f.pdf"
    p.write_bytes(pdf)
    info = subprocess.run([PDFINFO, str(p)], capture_output=True, text=True, check=True).stdout
    assert "(A4)" in info and re.search(r"Pages:\s+1\b", info)


@pytest.mark.skipif(not PDFFONTS, reason="poppler-utils not installed")
@pytest.mark.parametrize("which", ["slip", "form"])
def test_kn_pdf_embeds_only_bundled_noto_fonts(kn, tmp_path, which):
    s = kn_session("AADHAAR_NOT_SEEDED_NPCI", helper=True)
    pdf = R.render_slip(s, kn, NOW, "pdf") if which == "slip" else R.render_consent_form(s, kn, NOW, "pdf")
    p = tmp_path / "x.pdf"
    p.write_bytes(pdf)
    out = subprocess.run([PDFFONTS, str(p)], capture_output=True, text=True, check=True).stdout
    names = [ln.split()[0].split("+")[-1] for ln in out.splitlines()[2:] if ln.strip()]
    assert all(n.startswith(("Noto-Sans-Slip", "Noto-Sans-Devanagari-Slip", "Noto-Sans-Kannada-Slip"))
               for n in names), names
    assert any(n.startswith("Noto-Sans-Kannada-Slip") for n in names)
