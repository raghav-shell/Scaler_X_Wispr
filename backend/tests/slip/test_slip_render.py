"""Slip / form / letter content rules (docs/02 §10, §10.1, §11; docs/03 §5; docs/04 §2)."""

from __future__ import annotations

import re
import shutil
import subprocess

import pytest

from app.contracts import Alternative
from app.slip import render as R
from app.slip.pdf import pdf_to_png

from slipfix import NOW, REF, make_session, with_cause, with_outage

PDFFONTS = shutil.which("pdffonts")
PDFINFO = shutil.which("pdfinfo")
PDFTOPPM = shutil.which("pdftoppm")

ALTS = [
    Alternative(cause_id="AADHAAR_NOT_SEEDED_NPCI", confidence=0.3,
                check_hi="क्या मेरा आधार NPCI पर इसी खाते से जुड़ा है?", check_en="Is my Aadhaar NPCI-mapped to this account?"),
    Alternative(cause_id="BANK_KYC_FROZEN", confidence=0.2,
                check_hi="क्या खाता KYC की वजह से बंद है?", check_en="Is the account frozen for KYC?"),
    Alternative(cause_id="UNKNOWN_GENERAL_CHECK", confidence=0.1, check_hi="चौथा सवाल", check_en="A fourth question"),
]


def html(session, kn) -> str:
    return R.render_slip(session, kn, NOW, "html").decode("utf-8")


def text_of(html_str: str) -> str:
    body = re.sub(r"<style>.*?</style>", " ", html_str, flags=re.S)
    body = re.sub(r"</?span[^>]*>", "", body)  # inline language spans: no extra space
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))


# ───────────── banners and variants ─────────────

def test_unverified_cause_shows_banner(kn):
    h = html(make_session("PEN_LIFE_CERT_NOT_RECORDED", verified=False), kn)
    assert 'data-test="unverified-banner"' in h
    assert "कृपया काउंटर पर पुष्टि करें" in h and "Please confirm at the counter" in h


def test_verified_cause_has_no_banner(kn):
    h = html(make_session("BANK_KYC_FROZEN"), kn)
    assert 'data-test="unverified-banner"' not in h
    assert 'data-test="no-bank-visit"' not in h


def test_decision_unverified_flag_also_triggers_banner(kn):
    # cause verified in Knowledge, but the decision says unverified (e.g. outage rule)
    h = html(make_session("BANK_KYC_FROZEN", verified=False), kn)
    assert 'data-test="unverified-banner"' in h


def test_unverified_helpline_suffixed_and_never_first(kn):
    # No real cause has both kinds today; list the unverified one first to prove reordering.
    k2 = with_cause(kn, "LPG_NOT_AUTHENTICATED", helplines=["lpg_helpline", "elderline"])
    # Elderline stands in for a verified helpline here (the real data marks it unverified until called)
    k2 = k2.model_copy(update={"helplines": {**k2.helplines, "elderline": k2.helplines["elderline"].model_copy(update={"verified": True})}})
    h = html(make_session("LPG_NOT_AUTHENTICATED", scheme="lpg", symptom="lpg_full_price"), k2)
    block = h[h.index('data-test="helplines"'):]
    block = block[: block.index("</div>")]
    t = text_of(block)
    assert t.index("Elderline 14567") < t.index("LPG grievance 1800-2333-555")
    assert "LPG grievance 1800-2333-555 (पुष्टि करें / please confirm)" in t
    assert "Elderline 14567 (MoSJE) (" not in t  # verified: no suffix


def test_only_unverified_helpline_still_suffixed(kn):
    h = html(make_session("AADHAAR_NOT_SEEDED_NPCI", symptom="never_started"), kn)
    assert "*99*99*1# (पुष्टि करें / please confirm)" in text_of(h)


def test_state_side_no_bank_visit_and_escalation_first(kn):
    h = html(make_session("STATE_SIDE_BLOCK"), kn)
    assert "बैंक जाने की ज़रूरत नहीं" in h and "No bank visit needed" in h
    i_nobank = h.index('data-test="no-bank-visit"')
    i_esc = h.index('data-test="escalation"')
    i_say = h.index("Say at the counter")
    assert i_nobank < i_esc < i_say
    assert 'data-test="go-to"' not in h       # no "go to the bank" line
    assert 'data-test="letter"' in h          # the complaint letter is page 2


def test_since_placeholder_filled_if_data_uses_it(kn):
    # The real data dropped "{since}" (DECISIONS #48); the renderer still fills it if it comes back.
    c = kn.cause("STATE_SIDE_BLOCK")
    k2 = with_cause(kn, "STATE_SIDE_BLOCK", ask=c.ask.model_copy(update={"en": "Stalled since {since}. Please reply."}))
    h = html(make_session("STATE_SIDE_BLOCK", since_months=3), k2)
    assert "Stalled since August 2026" in h
    h2 = html(make_session("STATE_SIDE_BLOCK", since_months=None), k2)
    assert "Stalled since several months" in h2


@pytest.mark.parametrize("cause_id", ["STATE_SIDE_BLOCK", "BANK_KYC_FROZEN", "AADHAAR_MAPPED_OTHER_ACCOUNT", "UNKNOWN_GENERAL_CHECK"])
def test_no_unfilled_placeholders(kn, cause_id):
    s = make_session(cause_id, low=True, alternatives=ALTS[:2], helper=True)
    for out in (text_of(html(s, kn)), R.render_escalation(s, kn, NOW)):
        assert not re.search(r"\{[a-zA-Z_]*\}", out), out
    if R.form_for(s, kn):
        form = text_of(R.render_consent_form(s, kn, NOW, "html").decode())
        assert not re.search(r"\{[a-zA-Z_]*\}", form)


def test_low_confidence_lists_check_questions_max_three(kn):
    h = html(make_session("PEN_LIFE_CERT_NOT_RECORDED", low=True, alternatives=ALTS), kn)
    assert "संभावित कारण (पक्का नहीं)" in h
    block = h[h.index('data-test="checks"'): h.index("</ol>")]
    assert block.count("<li>") == 3
    assert "Is my Aadhaar NPCI-mapped to this account?" in block
    assert "Is the account frozen for KYC?" in block
    assert "A fourth question" not in h
    assert "Say at the counter" not in h


def test_low_confidence_form_cause_in_top2_is_also_take(kn):
    s = make_session("PEN_LIFE_CERT_NOT_RECORDED", low=True, alternatives=ALTS)
    h = html(s, kn)
    assert 'data-test="also-take"' in h
    assert "Consent for Aadhaar seeding and DBT (NPCI mapper)" in h
    choice = R.form_for(s, kn)
    assert choice is not None and choice.also_take and choice.cause_id == "AADHAAR_NOT_SEEDED_NPCI"


def test_low_confidence_form_cause_third_is_not_offered(kn):
    alts = [ALTS[1], ALTS[0]]  # form cause is 3rd overall
    s = make_session("PEN_LIFE_CERT_NOT_RECORDED", low=True, alternatives=alts)
    assert R.form_for(s, kn) is None
    assert 'data-test="also-take"' not in html(s, kn)


def test_confident_slip_never_offers_alternative_form(kn):
    s = make_session("PEN_LIFE_CERT_NOT_RECORDED", low=False, alternatives=ALTS)
    assert R.form_for(s, kn) is None


def test_helper_footer(kn):
    assert "Prepared with help of: CSC/BC/relative" in html(make_session("BANK_KYC_FROZEN", helper=True), kn)
    assert "Prepared with help of" not in html(make_session("BANK_KYC_FROZEN"), kn)


def test_footer_has_source_last_verified_version_ref(kn):
    h = html(make_session("BANK_KYC_FROZEN"), kn)
    import html as htmllib

    h = htmllib.unescape(h)
    cause = kn.cause("BANK_KYC_FROZEN")
    for sid in cause.sources:
        assert kn.sources[sid].title in h
        if kn.sources[sid].url:
            assert kn.sources[sid].url in h
    assert f"last verified: {cause.last_verified}" in h
    assert kn.version in h
    assert h.count(REF) >= 2
    assert "Guidance, not an official document" in h


def test_outage_note_for_matching_state(kn):
    o = kn.outages[0]
    active = with_outage(kn, status="active", last_verified="2026-11-20")
    h = html(make_session("STATE_SIDE_BLOCK", state_code=o.state), active)
    assert 'data-test="outage"' in h and o.summary.en.split(" ")[0] in h
    assert "Known state-side payment problem" in h
    assert 'data-test="outage"' not in html(make_session("STATE_SIDE_BLOCK", state_code="bihar"), active)
    stale = with_outage(kn, status="active", last_verified="2026-09-01")
    assert "ask at the counter" in html(make_session("STATE_SIDE_BLOCK", state_code=o.state), stale)
    resolved = with_outage(kn, status="resolved")
    assert 'data-test="outage"' not in html(make_session("STATE_SIDE_BLOCK", state_code=o.state), resolved)


def test_problem_line_from_slots(kn):
    h = html(make_session("BANK_KYC_FROZEN", symptom="credited_cant_withdraw", since_months=2), kn)
    assert "Old-age pension credited, but cannot withdraw — for 2 months" in h
    assert "वृद्धावस्था पेंशन" in h


def test_product_name_from_brand(kn):
    from app.brand import load_brand
    assert load_brand()["productName"] in html(make_session("BANK_KYC_FROZEN"), kn)


def test_qr_payload_only_ref_cause_date(kn, monkeypatch):
    seen = []
    real = R.qr_svg
    monkeypatch.setattr(R, "qr_svg", lambda p: seen.append(p) or real(p))
    html(make_session("BANK_KYC_FROZEN", bank_name="SBI", state_code="odisha"), kn)
    assert seen == [f"HS|{REF}|BANK_KYC_FROZEN|2026-11-29"]
    assert R.qr_payload(REF, "X", NOW.date()).split("|") == ["HS", REF, "X", "2026-11-29"]
    assert "<svg" in real(seen[0])


def test_undecided_session_raises(kn):
    with pytest.raises(R.NotDecided):
        R.render_slip(make_session("BANK_KYC_FROZEN", decided=False), kn, NOW, "html")


# ───────────── consent form ─────────────

def test_form_only_for_form_causes(kn):
    assert R.form_for(make_session("AADHAAR_NOT_SEEDED_NPCI"), kn) is not None
    assert R.form_for(make_session("AADHAAR_MAPPED_OTHER_ACCOUNT"), kn) is not None
    for cid in ("BANK_KYC_FROZEN", "STATE_SIDE_BLOCK", "UNKNOWN_GENERAL_CHECK", "LPG_NOT_AUTHENTICATED"):
        s = make_session(cid)
        assert R.form_for(s, kn) is None
        with pytest.raises(R.NoForm):
            R.render_consent_form(s, kn, NOW, "html")


def test_previous_bank_line_only_for_mapped_other_account(kn):
    seeded = R.render_consent_form(make_session("AADHAAR_NOT_SEEDED_NPCI", previous_bank="Gramin Bank"), kn, NOW, "html").decode()
    assert 'data-test="previous-bank"' not in seeded
    assert "Gramin Bank" not in seeded
    other = R.render_consent_form(make_session("AADHAAR_MAPPED_OTHER_ACCOUNT", previous_bank="Gramin Bank"), kn, NOW, "html").decode()
    assert 'data-test="previous-bank"' in other and "Gramin Bank" in other
    blank = R.render_consent_form(make_session("AADHAAR_MAPPED_OTHER_ACCOUNT"), kn, NOW, "html").decode()
    assert 'data-test="previous-bank"' in blank


def test_bank_prefilled_only_if_said(kn):
    said = R.render_consent_form(make_session("AADHAAR_NOT_SEEDED_NPCI", bank_name="SBI"), kn, NOW, "html").decode()
    assert "SBI Bank" in said
    unsaid = R.render_consent_form(make_session("AADHAAR_NOT_SEEDED_NPCI"), kn, NOW, "html").decode()
    to = text_of(unsaid[unsaid.index('data-test="to"'):])[:200]
    assert "Branch Manager, ________________ Branch, ________________ Bank" in to
    named = R.render_consent_form(make_session("AADHAAR_NOT_SEEDED_NPCI", bank_name="Gramin Bank"), kn, NOW, "html").decode()
    assert "Gramin Bank Bank" not in named


def test_form_wording_and_footer(kn):
    h = text_of(R.render_consent_form(make_session("AADHAAR_NOT_SEEDED_NPCI"), kn, NOW, "html").decode())
    assert "Request to seed my Aadhaar to my bank account and map it on the NPCI mapper for DBT" in h
    assert "I voluntarily give my consent" in h
    assert "Banking Correspondent / Sarpanch / BDO" in h
    assert "Prepared from the NPCI Aadhaar seeding consent form format" in h
    assert "No Aadhaar, account number or name is stored by" in h
    assert "Purpose / उद्देश्य: वृद्धावस्था पेंशन / Old-age pension" in h
    assert REF in h
    assert "268" not in h and "Circular" not in h


def _field(h: str, name: str) -> str:
    start = h.index(f'data-test="{name}"')
    return h[start: h.index("</div>", start)]


@pytest.mark.parametrize("cid", ["AADHAAR_NOT_SEEDED_NPCI", "AADHAAR_MAPPED_OTHER_ACCOUNT"])
def test_sensitive_boxes_always_blank(kn, cid):
    s = make_session(cid, bank_name="SBI", previous_bank="Gramin Bank", helper=True)
    h = R.render_consent_form(s, kn, NOW, "html").decode()
    for name in ("name", "account", "aadhaar", "signature"):
        block = _field(h, name)
        assert not re.search(r"\d", text_of(block)), (name, text_of(block))
        assert re.findall(r'<span class="(?:line|b|sign)">([^<]*)</span>', block) == [""] * len(
            re.findall(r'<span class="(?:line|b|sign)">', block))
    assert len(re.findall(r'<span class="b"></span>', _field(h, "aadhaar"))) == 12
    assert len(re.findall(r'<span class="b"></span>', _field(h, "account"))) == 18
    date_line = h[h.index('data-test="date"') - 200: h.index('data-test="date"') + 30]
    assert '<span class="line" style="min-width:45mm" data-test="date"></span>' in date_line


# ───────────── escalation letter ─────────────

def test_escalation_letter(kn):
    s = make_session("PEN_LIFE_CERT_NOT_RECORDED", verified=False, life_cert_done="yes", bank_said=["kyc"])
    t = R.render_escalation(s, kn, NOW)
    assert f"Ref: {REF}" in t and f"संदर्भ: {REF}" in t
    assert "(name)" in t and "____" in t
    assert "Submitted this year's life certificate" in t
    assert "Annual life certificate / verification not recorded" in t
    assert "Please record my annual life verification" in t
    assert "CPGRAMS: pgportal.gov.in" in t
    assert t.index("CPGRAMS") < t.index("Elderline")


def test_escalation_unverified_helpline_suffix(kn):
    t = R.render_escalation(make_session("LPG_NOT_AUTHENTICATED", scheme="lpg"), kn, NOW)
    assert "LPG grievance 1800-2333-555 (पुष्टि करें / please confirm)" in t
    lines = [ln for ln in t.splitlines() if ln.strip().startswith("- ")]
    assert "1800-2333-555" in lines[-1]


# ───────────── PDF: page size, fonts, print ─────────────

def _pdfinfo(pdf: bytes, tmp_path) -> str:
    p = tmp_path / "x.pdf"
    p.write_bytes(pdf)
    return subprocess.run([PDFINFO, str(p)], capture_output=True, text=True, check=True).stdout


@pytest.mark.skipif(not PDFINFO, reason="poppler-utils not installed")
@pytest.mark.parametrize("cid,pages", [("BANK_KYC_FROZEN", 1), ("PEN_LIFE_CERT_NOT_RECORDED", 1), ("STATE_SIDE_BLOCK", 2)])
def test_slip_pdf_is_a5_and_fits_a4(kn, tmp_path, cid, pages):
    pdf = R.render_slip(make_session(cid, helper=True, state_code="odisha"), kn, NOW, "pdf")
    info = _pdfinfo(pdf, tmp_path)
    w, h = map(float, re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts", info).groups())
    assert abs(w - 419.53) < 1 and abs(h - 595.28) < 1          # A5 portrait
    assert int(re.search(r"Pages:\s+(\d+)", info).group(1)) == pages
    # "Fit to page" on A4: same aspect ratio (1:√2), uniform scale ≈1.414, nothing cropped.
    a4w, a4h = 595.28, 841.89
    scale = min(a4w / w, a4h / h)
    assert abs(scale - 1.414) < 0.01 and abs(w * scale - a4w) < 3 and abs(h * scale - a4h) < 3


@pytest.mark.skipif(not PDFINFO, reason="poppler-utils not installed")
def test_form_pdf_is_one_a4_page(kn, tmp_path):
    pdf = R.render_consent_form(make_session("AADHAAR_MAPPED_OTHER_ACCOUNT", previous_bank="Gramin Bank"), kn, NOW, "pdf")
    info = _pdfinfo(pdf, tmp_path)
    assert "(A4)" in info and re.search(r"Pages:\s+1\b", info)


@pytest.mark.skipif(not PDFFONTS, reason="poppler-utils not installed")
@pytest.mark.parametrize("which", ["slip", "form"])
def test_pdf_embeds_only_bundled_noto_fonts(kn, tmp_path, which):
    s = make_session("AADHAAR_NOT_SEEDED_NPCI", helper=True)
    pdf = R.render_slip(s, kn, NOW, "pdf") if which == "slip" else R.render_consent_form(s, kn, NOW, "pdf")
    p = tmp_path / "x.pdf"
    p.write_bytes(pdf)
    out = subprocess.run([PDFFONTS, str(p)], capture_output=True, text=True, check=True).stdout
    names = [ln.split()[0].split("+")[-1] for ln in out.splitlines()[2:] if ln.strip()]
    assert names, out
    assert all(n.startswith(("Noto-Sans-Slip", "Noto-Sans-Devanagari-Slip")) for n in names), names
    assert any(n.startswith("Noto-Sans-Devanagari-Slip") for n in names)


@pytest.mark.skipif(not PDFTOPPM, reason="poppler-utils not installed")
def test_png_and_mono_print(kn):
    s = make_session("STATE_SIDE_BLOCK", verified=False)
    png = R.render_slip(s, kn, NOW, "png")
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    mono = pdf_to_png(R.render_slip(s, kn, NOW, "pdf"), dpi=150, mono=True)
    assert mono[:8] == b"\x89PNG\r\n\x1a\n"


def test_template_uses_no_colour():
    """Black-and-white printing: nothing in the slip CSS depends on colour."""
    css = (R.TEMPLATES_DIR / "slip.html.j2").read_text(encoding="utf-8")
    colours = set(re.findall(r"#[0-9a-fA-F]{3,6}\b", css))
    assert colours <= {"#000"}, colours
    assert "background" not in css


# ───────────── engine Explanation hook ─────────────

def test_engine_explanation_no_bank_visit_flag_is_used(kn, monkeypatch):
    import sys
    import types

    fake = types.ModuleType("app.engine.explain")
    fake.build_explanation = lambda decision, slots, k, sid: types.SimpleNamespace(no_bank_visit=True)
    monkeypatch.setitem(sys.modules, "app.engine.explain", fake)
    h = html(make_session("BANK_KYC_FROZEN"), kn)
    assert 'data-test="no-bank-visit"' in h


def test_engine_explanation_failure_falls_back(kn, monkeypatch):
    import sys
    import types

    def boom(*a):
        raise RuntimeError("x")

    fake = types.ModuleType("app.engine.explain")
    fake.build_explanation = boom
    monkeypatch.setitem(sys.modules, "app.engine.explain", fake)
    assert 'data-test="no-bank-visit"' in html(make_session("STATE_SIDE_BLOCK"), kn)
    assert 'data-test="no-bank-visit"' not in html(make_session("BANK_KYC_FROZEN"), kn)


def test_fallback_cause_offers_form_from_top2_alternatives(kn):
    """UNKNOWN_GENERAL_CHECK + top-2 alternatives (docs/04 §3 rule 6): a form cause 2nd still counts."""
    alts = [ALTS[1], ALTS[0]]  # KYC first, seeding second
    s = make_session("UNKNOWN_GENERAL_CHECK", low=True, alternatives=alts)
    choice = R.form_for(s, kn)
    assert choice is not None and choice.also_take and choice.cause_id == "AADHAAR_NOT_SEEDED_NPCI"
    assert 'data-test="also-take"' in html(s, kn)
    s3 = make_session("UNKNOWN_GENERAL_CHECK", low=True, alternatives=[ALTS[1], ALTS[2], ALTS[0]])
    assert R.form_for(s3, kn) is None


def test_date_is_india_time(kn, monkeypatch):
    from datetime import datetime, timezone

    late_utc = datetime(2026, 11, 29, 20, 0, tzinfo=timezone.utc)  # 01:30 IST on 30 Nov
    seen = []
    real = R.qr_svg
    monkeypatch.setattr(R, "qr_svg", lambda p: seen.append(p) or real(p))
    h = R.render_slip(make_session("BANK_KYC_FROZEN"), kn, late_utc, "html").decode()
    assert "30 Nov 2026" in h and seen[0].endswith("|2026-11-30")


def test_concurrent_pdf_renders(kn):
    from concurrent.futures import ThreadPoolExecutor

    sessions = [make_session(c, session_id=f"t{i}") for i, c in enumerate(
        ["BANK_KYC_FROZEN", "STATE_SIDE_BLOCK", "AADHAAR_NOT_SEEDED_NPCI", "UNKNOWN_GENERAL_CHECK"] * 2)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        pdfs = list(pool.map(lambda s: R.render_slip(s, kn, NOW, "pdf"), sessions))
    assert all(p.startswith(b"%PDF") for p in pdfs)
    assert len(pdfs[0]) == len(pdfs[4])  # same input, same output size
