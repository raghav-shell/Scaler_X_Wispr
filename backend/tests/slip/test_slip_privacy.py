"""Privacy: no digit sequence from the person's words ever reaches the paper (CLAUDE.md §4).

Reading of "any digit sequence": every run of 4+ digits (also grouped, e.g. "0123 4567 8901")
in the session transcript. Shorter numbers such as "3 महीने" legitimately appear (since_months).
"""

from __future__ import annotations

import re
import shutil
import subprocess

import pytest

from app.contracts import Alternative, Prompt, RuleHit, Screen, State, TurnResponse
from app.slip import render as R

from slipfix import NOW, SENTINELS, TRANSCRIPT, make_session

PDFTOTEXT = shutil.which("pdftotext")


def _runs(text: str) -> set[str]:
    runs = set(re.findall(r"\d{4,}", text))
    runs |= {m.replace(" ", "") for m in re.findall(r"\d{4}(?: \d{4}){2}", text)}
    runs |= set(re.findall(r"\d{4}(?: \d{4}){2}", text))
    return runs


TRANSCRIPT_RUNS = _runs(TRANSCRIPT) | set(SENTINELS)


def poisoned_session(cause_id: str, **kw):
    """A decided session with sentinels in every field that could hold free text."""
    s = make_session(
        cause_id,
        bank_name="SBI 012345678901",
        previous_bank="1029 Gramin",
        queued_schemes=["10987654321012"],
        out_of_scope_tag="019283",
        bank_said=["kyc"],
        **kw,
    )
    s.slots.confidence["0123 4567 8901"] = 0.5
    s.tester_tag = "T1029"
    s.decision.hits.append(RuleHit(kind="requires", cause_id=cause_id, slot="symptom", value="stopped",
                                   detail_en=f"symptom = stopped (you said '{TRANSCRIPT}')"))
    s.decision.questions_asked.append("012345678901")
    s.last_response = TurnResponse(
        session_id=s.id, seq=3, state=State.SLIP, screen=Screen.slip,
        prompt=Prompt(key="x", text_hi=TRANSCRIPT, text_en=TRANSCRIPT), transcript_redacted=TRANSCRIPT,
    )
    return s


def _pdf_text(pdf: bytes, tmp_path) -> str:
    p = tmp_path / "x.pdf"
    p.write_bytes(pdf)
    return subprocess.run([PDFTOTEXT, "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout


def _assert_clean(text: str, where: str) -> None:
    for run in TRANSCRIPT_RUNS:
        # digit boundaries: "4567" inside the Elderline number 14567 (from Knowledge) is not a leak
        assert not re.search(rf"(?<!\d){re.escape(run)}(?!\d)", text), f"{run!r} leaked into {where}"
    assert TRANSCRIPT[:30] not in text, f"transcript leaked into {where}"


CAUSES = ["AADHAAR_NOT_SEEDED_NPCI", "AADHAAR_MAPPED_OTHER_ACCOUNT", "STATE_SIDE_BLOCK",
          "PEN_LIFE_CERT_NOT_RECORDED", "UNKNOWN_GENERAL_CHECK"]


@pytest.mark.parametrize("cid", CAUSES)
def test_html_and_letter_never_contain_transcript_digits(kn, cid):
    alts = [Alternative(cause_id="AADHAAR_NOT_SEEDED_NPCI", confidence=0.3, check_hi="जाँच", check_en="check")]
    s = poisoned_session(cid, low=True, alternatives=alts, helper=True)
    _assert_clean(R.render_slip(s, kn, NOW, "html").decode(), "slip.html")
    _assert_clean(R.render_escalation(s, kn, NOW), "escalation.txt")
    if R.form_for(s, kn):
        _assert_clean(R.render_consent_form(s, kn, NOW, "html").decode(), "consent_form.html")


@pytest.mark.skipif(not PDFTOTEXT, reason="poppler-utils not installed")
@pytest.mark.parametrize("cid", ["AADHAAR_MAPPED_OTHER_ACCOUNT", "STATE_SIDE_BLOCK"])
def test_pdfs_never_contain_transcript_digits(kn, tmp_path, cid):
    s = poisoned_session(cid, helper=True)
    _assert_clean(_pdf_text(R.render_slip(s, kn, NOW, "pdf"), tmp_path), "slip.pdf")
    if R.form_for(s, kn):
        _assert_clean(_pdf_text(R.render_consent_form(s, kn, NOW, "pdf"), tmp_path), "consent_form.pdf")


def test_bank_names_with_digits_are_dropped(kn):
    s = poisoned_session("AADHAAR_MAPPED_OTHER_ACCOUNT")
    h = R.render_consent_form(s, kn, NOW, "html").decode()
    assert "SBI" not in h and "Gramin" not in h
    assert R.safe_said("SBI") == "SBI"
    assert R.safe_said("SBI 1234") == ""
    assert R.safe_said(None) == ""


def test_bank_name_is_escaped(kn):
    s = make_session("AADHAAR_NOT_SEEDED_NPCI", bank_name="<script>x</script>")
    h = R.render_consent_form(s, kn, NOW, "html").decode()
    assert "<script>" not in h and "&lt;script&gt;" in h


def test_qr_payload_has_no_session_data(kn, monkeypatch):
    seen = []
    real = R.qr_svg
    monkeypatch.setattr(R, "qr_svg", lambda p: seen.append(p) or real(p))
    s = poisoned_session("AADHAAR_NOT_SEEDED_NPCI", state_code="odisha")
    R.render_slip(s, kn, NOW, "html")
    (payload,) = seen
    assert payload == f"HS|{s.ref}|AADHAAR_NOT_SEEDED_NPCI|2026-11-29"
    _assert_clean(payload, "QR")
    for word in ("SBI", "Gramin", "odisha", "pension"):
        assert word not in payload


def test_pdf_fetcher_blocks_network_and_other_files(kn, caplog):
    """Only bundled fonts can be loaded into a PDF; anything else is refused."""
    import logging

    from app.slip.pdf import html_to_pdf

    caplog.set_level(logging.ERROR, logger="weasyprint")
    pdf = html_to_pdf('<img src="http://example.invalid/x.png"><img src="file:///etc/passwd">')
    assert pdf.startswith(b"%PDF")
    msgs = " ".join(r.getMessage() for r in caplog.records)
    assert "blocked" in msgs
    caplog.clear()  # the autouse check would otherwise flag these intentional failures
