"""Action Slip (A5), consent form (A4) and escalation letter (docs/02 §10, §10.1, §11; docs/03 §5).

Everything printed comes from Knowledge (cause fields, forms.yaml, helplines, sources),
the decision, enumerated session slots, the ref and the date. Free text the person said
(transcripts, RuleHit.detail_en) is never printed. The only free-text slots that may be
printed are bank names on the consent form, and only if they contain no digit.

Public API (docs/PHASE1_INTERFACES §4):
    render_slip(session, kn, now, fmt)            -> bytes   fmt: "html" | "pdf" | "png"
    render_consent_form(session, kn, now, fmt)    -> bytes   fmt: "html" | "pdf"
    render_escalation(session, kn, now)           -> str
    prerender(session, kn)                        -> None    fills the per-session cache
    get_document(session, kn, kind)               -> bytes | str   cached render, used by the router
    form_for(session, kn)                         -> FormChoice | None
"""

from __future__ import annotations

import hashlib
import io
import json
import logging
import re
import threading
from collections import OrderedDict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from app.brand import load_brand
from app.contracts import Decision, Session
from app.slip.pdf import font_face_css, html_to_pdf, pdf_to_png

_log = logging.getLogger("app.slip")

SLIP_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = SLIP_DIR / "templates"
LABELS_PATH = SLIP_DIR / "labels.yaml"

# Cause ids with special print layouts (docs/02 §10, §10.1). Used only when the engine's
# Explanation is not available; the engine's `no_bank_visit` flag wins when it is.
STATE_SIDE_CAUSE = "STATE_SIDE_BLOCK"
PREVIOUS_BANK_CAUSES = frozenset({"AADHAAR_MAPPED_OTHER_ACCOUNT"})
OUTAGE_FRESH_DAYS = 30  # docs/02 §10.2

SlipFormat = Literal["html", "pdf", "png"]
FormFormat = Literal["html", "pdf"]
DocKind = Literal["slip.html", "slip.pdf", "slip.png", "consent_form.html", "consent_form.pdf", "escalation.txt"]


class NotDecided(LookupError):
    """The session has no decision/ref yet."""


class NoForm(LookupError):
    """Neither the cause nor a top-2 alternative has a printable form."""


# ───────────────────────────── labels and templates ─────────────────────────────

class _Keep(dict):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def _fill_brand(value: Any, brand: dict[str, str]) -> Any:
    if isinstance(value, str):
        return value.format_map(_Keep(brand)) if "{product" in value else value
    if isinstance(value, dict):
        return {k: _fill_brand(v, brand) for k, v in value.items()}
    if isinstance(value, list):
        return [_fill_brand(v, brand) for v in value]
    return value


@lru_cache(maxsize=1)
def load_labels() -> dict[str, Any]:
    raw = yaml.safe_load(LABELS_PATH.read_text(encoding="utf-8")) or {}
    return _fill_brand(raw, load_brand())


@lru_cache(maxsize=1)
def _env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(enabled_extensions=("html", "html.j2"), default_for_string=False),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    return env


# ───────────────────────────── small helpers ─────────────────────────────

_PLACEHOLDER = re.compile(r"\{[a-zA-Z_]+\}")
_DIGIT = re.compile(r"\d")


IST = timezone(timedelta(hours=5, minutes=30))  # fixed offset: no tzdata needed in the image


def _decision_date(session: Session, now: datetime | None) -> date:
    """The date printed on the slip and in the QR, in India time."""
    ts = now or session.updated_at
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(IST).date()


def fmt_date(d: date) -> str:
    return f"{d.day} {load_labels()['months_short_en'][d.month - 1]} {d.year}"


def safe_said(value: str | None) -> str:
    """A bank name the person said. Anything with a digit is dropped (privacy), length capped."""
    if not value or _DIGIT.search(value):
        return ""
    return " ".join(value.split())[:40]


def qr_payload(ref: str, cause_id: str, d: date) -> str:
    """Only ref, cause id and date (docs/03 §5). Never personal data."""
    return f"HS|{ref}|{cause_id}|{d.isoformat()}"


def qr_svg(payload: str) -> str:
    import qrcode
    import qrcode.image.svg

    img = qrcode.make(payload, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=1)
    buf = io.BytesIO()
    img.save(buf)
    svg = buf.getvalue().decode("utf-8")
    return re.sub(r"^<\?xml[^>]*\?>\s*", "", svg)


def _since_month(d: date, months: int) -> str:
    y, m = d.year, d.month - months
    while m <= 0:
        m += 12
        y -= 1
    return f"{load_labels()['months_en'][m - 1]} {y}"


def _fill_since(text: str, session: Session, d: date, lang: str) -> str:
    """Fill the {since} placeholder used in cause text (e.g. STATE_SIDE_BLOCK ask_en)."""
    if "{since}" not in text:
        return text
    L = load_labels()["since"]
    n = session.slots.since_months
    value = (
        L["fill_known"][lang].format(month=_since_month(d, n))
        if n and n > 0
        else L["fill_unknown"][lang]
    )
    return text.replace("{since}", value)


def _scheme_label(scheme: str) -> dict[str, str]:
    schemes = load_labels()["schemes"]
    return schemes.get(scheme, schemes["unknown"])


def problem_text(session: Session) -> dict[str, str]:
    L = load_labels()
    s = session.slots
    scheme = _scheme_label(s.scheme)
    sym = L["symptoms"].get(s.symptom, L["symptoms"]["unknown"])
    out = {}
    for lang in ("hi", "en"):
        text = sym[lang].format(scheme=scheme[lang])
        if s.since_months and s.since_months > 0:
            key = "one_month" if s.since_months == 1 else "months"
            text = f"{text} — {L['since'][key][lang].format(n=s.since_months)}"
        out[lang] = text
    return out


def _require_decided(session: Session) -> Decision:
    if session.decision is None or not session.ref:
        raise NotDecided(session.id)
    return session.decision


# ───────────────────────────── view model ─────────────────────────────

@dataclass(frozen=True)
class FormChoice:
    form: Any            # app.knowledge.models.Form
    cause_id: str        # the cause that brought the form (main cause or top alternative)
    also_take: bool      # True when it comes from a low-confidence alternative


def form_for(session: Session, kn: Any) -> FormChoice | None:
    """The printable form for this decision (docs/02 §10.1).

    The cause's own form; else, on a low-confidence slip, the form of the top
    alternative (main + first alternative = the top 2) as an "also take" item.
    """
    decision = _require_decided(session)
    cause = kn.cause(decision.cause_id)
    if cause.form and cause.form in kn.forms:
        return FormChoice(kn.forms[cause.form], cause.id, also_take=False)
    if decision.low_confidence:
        # Top 2 overall. For the fallback cause (UNKNOWN_GENERAL_CHECK + "also ask" alternatives,
        # docs/04 §3 rule 6) the main cause is not a real candidate, so the top 2 are the alternatives.
        n = 2 if cause.match.fallback else 1
        for alt in decision.alternatives[:n]:
            try:
                alt_cause = kn.cause(alt.cause_id)
            except KeyError:
                continue
            if alt_cause.form and alt_cause.form in kn.forms:
                return FormChoice(kn.forms[alt_cause.form], alt_cause.id, also_take=True)
    return None


def _explanation(session: Session, kn: Any) -> Any | None:
    """The engine's Explanation if engine/explain.py exists (same text as the screen)."""
    try:
        from app.engine.explain import build_explanation  # type: ignore[import-not-found]
    except ImportError:
        return None
    try:
        return build_explanation(session.decision, session.slots, kn, session.id)
    except Exception as exc:  # never let a screen helper break the paper
        _log.warning("build_explanation failed: %s", type(exc).__name__)
        return None


def _helplines(cause: Any, kn: Any) -> list[dict[str, Any]]:
    """Verified first; unverified ones are suffixed and never first (docs/04 §2, DECISIONS #14)."""
    items = [kn.helplines[h] for h in cause.helplines if h in kn.helplines]
    items.sort(key=lambda h: not h.verified)  # stable: keeps the cause's order within each group
    return [{"hi": h.hi, "en": h.en, "verified": h.verified} for h in items]


def _sources(cause: Any, kn: Any) -> list[dict[str, str]]:
    out = []
    for sid in cause.sources:
        src = kn.sources.get(sid)
        if src is not None:
            out.append({"id": sid, "title": src.title, "url": src.url or ""})
    return out


def _scheme_matches(pattern: str, scheme: str) -> bool:
    if pattern == "*":
        return True
    if pattern.endswith("*"):
        return scheme.startswith(pattern[:-1])
    return pattern == scheme


def _outages(session: Session, kn: Any, d: date) -> list[dict[str, Any]]:
    """Outage notes to print (display only; the engine decides any override)."""
    state = session.slots.state_code
    if not state:
        return []
    out = []
    for o in kn.outages:
        if o.status != "active" or o.state != state.lower():
            continue
        if not any(_scheme_matches(p, session.slots.scheme) for p in o.schemes):
            continue
        try:
            age = (d - date.fromisoformat(o.last_verified)).days
        except ValueError:
            age = OUTAGE_FRESH_DAYS + 1
        src = kn.sources.get(o.source)
        out.append({
            "id": o.id, "summary": {"hi": o.summary.hi, "en": o.summary.en},
            "fresh": 0 <= age <= OUTAGE_FRESH_DAYS,
            "source": src.title if src else o.source, "url": (src.url or "") if src else "",
        })
    return out


def _checks(decision: Decision, ask: dict[str, str]) -> list[dict[str, str]]:
    """Low-confidence slips: the main ask plus the top alternatives' checks, 3 at most."""
    checks = [dict(ask)]
    for alt in decision.alternatives:
        if len(checks) >= 3:
            break
        if alt.check_hi and alt.check_en:
            checks.append({"hi": alt.check_hi, "en": alt.check_en})
    return checks


def _tried(session: Session) -> list[dict[str, str]]:
    T = load_labels()["tried"]
    s = session.slots
    out = []
    if s.life_cert_done == "yes":
        out.append(T["life_cert_done"])
    if s.biometric_failed in ("finger", "face", "both"):
        out.append(T["biometric_failed"])
    if s.lpg_auth_done == "tried_failed":
        out.append(T["lpg_tried_failed"])
    elif s.lpg_auth_done == "yes":
        out.append(T["lpg_auth_done"])
    if s.ekyc_done == "yes":
        out.append(T["ekyc_done"])
    if s.land_seeded == "yes":
        out.append(T["land_seeded"])
    if s.bank_said:
        out.append(T["bank_asked"])
    return out


def slip_context(session: Session, kn: Any, now: datetime | None = None) -> dict[str, Any]:
    decision = _require_decided(session)
    cause = kn.cause(decision.cause_id)
    d = _decision_date(session, now)
    L = load_labels()
    expl = _explanation(session, kn)

    no_bank_visit = bool(expl.no_bank_visit) if expl is not None else cause.id == STATE_SIDE_CAUSE
    unverified = not decision.verified or not cause.verified
    low = decision.low_confidence

    documents = [
        {"hi": kn.docs[doc].hi, "en": kn.docs[doc].en} for doc in cause.documents if doc in kn.docs
    ]
    choice = form_for(session, kn)
    also_take = None
    if choice is not None and choice.also_take:
        also_take = {"hi": choice.form.title.hi, "en": choice.form.title.en}

    ask = {"hi": _fill_since(cause.ask.hi, session, d, "hi"), "en": _fill_since(cause.ask.en, session, d, "en")}
    office = {"hi": cause.office.hi, "en": cause.office.en}
    escalation_page = no_bank_visit or low

    ctx = {
        "brand": load_brand(),
        "L": L["slip"],
        "ref": session.ref,
        "date": fmt_date(d),
        "qr": qr_svg(qr_payload(session.ref, cause.id, d)),
        "problem": problem_text(session),
        "title": {"hi": cause.title.hi, "en": cause.title.en},
        "low_confidence": low,
        "unverified": unverified,
        "no_bank_visit": no_bank_visit,
        "office": office,
        "ask": ask,
        "checks": _checks(decision, ask) if low else [],
        "documents": documents,
        "also_take": also_take,
        "helplines": _helplines(cause, kn),
        "outages": _outages(session, kn, d),
        "sources": _sources(cause, kn),
        "last_verified": cause.last_verified,
        "knowledge_version": kn.version,
        "helper": session.helper_mode or session.slots.helper_mode,
        "escalation_page": escalation_page,
        "letter": escalation_context(session, kn, now) if escalation_page else None,
    }
    return ctx


def escalation_context(session: Session, kn: Any, now: datetime | None = None) -> dict[str, Any]:
    decision = _require_decided(session)
    cause = kn.cause(decision.cause_id)
    d = _decision_date(session, now)
    L = load_labels()["escalation"]
    scheme = _scheme_label(session.slots.scheme)
    online = [
        {"hi": h.hi, "en": h.en, "verified": h.verified}
        for hid, h in kn.helplines.items()
        if hid == "cpgrams"
    ]
    for h in _helplines(cause, kn):
        if h not in online:
            online.append(h)
    online.sort(key=lambda h: not h["verified"])
    return {
        "L": L,
        "Lslip": load_labels()["slip"],
        "ref": session.ref,
        "date": fmt_date(d),
        "subject": {"hi": L["subject_hi"].format(scheme=scheme["hi"]), "en": L["subject_en"].format(scheme=scheme["en"])},
        "problem": problem_text(session),
        "tried": _tried(session),
        "title": {"hi": cause.title.hi, "en": cause.title.en},
        "request": {"hi": _fill_since(cause.ask.hi, session, d, "hi"), "en": _fill_since(cause.ask.en, session, d, "en")},
        "online": online,
    }


def _bank_display(name: str, blank: str, lang: str) -> str:
    """"SBI" -> "SBI Bank"; "Gramin Bank" stays as said; nothing said -> a blank line + "Bank"."""
    suffix = load_labels()["consent_form"]["bank_suffix"]
    if name and any(s.lower() in name.lower() for s in suffix.values()):
        return name
    return f"{name or blank} {suffix[lang]}"


def consent_context(session: Session, kn: Any, now: datetime | None = None) -> dict[str, Any]:
    choice = form_for(session, kn)
    if choice is None:
        raise NoForm(session.id)
    F = choice.form
    L = load_labels()["consent_form"]
    scheme = _scheme_label(session.slots.scheme)
    prefill_said = set(F.fields_prefill_if_said)
    bank = safe_said(session.slots.bank_name) if "bank_name" in prefill_said else ""
    prev = safe_said(session.slots.previous_bank) if "previous_bank" in prefill_said else ""
    blank = "________________"
    brand = load_brand()
    return {
        "brand": brand,
        "L": L,
        "title": {"hi": F.title.hi, "en": F.title.en},
        "to": {lang: L[f"to_{lang}"].format(branch=blank, bank=_bank_display(bank, blank, lang)) for lang in ("hi", "en")},
        "show_previous_bank": choice.cause_id in PREVIOUS_BANK_CAUSES,
        "previous_bank": prev,
        "authorise": "authorise_bc_sarpanch_bdo" in F.optional_lines,
        "purpose": scheme,
        "ref": session.ref if "ref" in F.fields_prefill else "",
        "footer_en": F.footer_en,
        "account_boxes": 18,
        "aadhaar_groups": 3,
    }


# ───────────────────────────── renderers ─────────────────────────────

def _render_html(template: str, ctx: dict[str, Any], fmt: str) -> str:
    html = _env().get_template(template).render(font_css=font_face_css(fmt), **ctx)
    return html


def render_slip(session: Session, kn: Any, now: datetime | None, fmt: SlipFormat = "pdf") -> bytes:
    ctx = slip_context(session, kn, now)
    if fmt == "html":
        return _render_html("slip.html.j2", ctx, "html").encode("utf-8")
    pdf = html_to_pdf(_render_html("slip.html.j2", ctx, "pdf"))
    if fmt == "pdf":
        return pdf
    if fmt == "png":
        return pdf_to_png(pdf)
    raise ValueError(f"unknown slip format {fmt!r}")


def render_consent_form(session: Session, kn: Any, now: datetime | None, fmt: FormFormat = "pdf") -> bytes:
    ctx = consent_context(session, kn, now)
    if fmt == "html":
        return _render_html("consent_form.html.j2", ctx, "html").encode("utf-8")
    if fmt == "pdf":
        return html_to_pdf(_render_html("consent_form.html.j2", ctx, "pdf"))
    raise ValueError(f"unknown form format {fmt!r}")


def render_escalation(session: Session, kn: Any, now: datetime | None = None) -> str:
    ctx = escalation_context(session, kn, now)
    return _env().get_template("escalation.txt.j2").render(**ctx)


# ───────────────────────────── per-session cache (docs/03 §5) ─────────────────────────────

def decision_hash(session: Session, kn: Any, now: datetime | None = None) -> str:
    """Hash of everything that is printed, so a correction ("back") never serves a stale slip."""
    s = session.slots
    payload = {
        "decision": session.decision.model_dump(mode="json") if session.decision else None,
        "ref": session.ref,
        "date": _decision_date(session, now).isoformat(),
        "helper": session.helper_mode or s.helper_mode,
        "kn": getattr(kn, "version", ""),
        "slots": s.model_dump(mode="json", include={
            "scheme", "symptom", "since_months", "bank_said", "life_cert_done", "biometric_failed",
            "lpg_auth_done", "ekyc_done", "land_seeded", "state_code", "bank_name", "previous_bank",
        }),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]


class DocumentCache:
    """LRU of rendered documents keyed by (session_id, decision hash). Memory only."""

    def __init__(self, max_entries: int = 128) -> None:
        self._max = max_entries
        self._data: OrderedDict[tuple[str, str], dict[str, bytes | str]] = OrderedDict()
        self._locks: dict[tuple[str, str], threading.Lock] = {}
        self._mutex = threading.Lock()

    def _entry(self, key: tuple[str, str]) -> tuple[dict[str, bytes | str], threading.Lock]:
        with self._mutex:
            # A new decision for a session supersedes its older renders.
            for old in [k for k in self._data if k[0] == key[0] and k != key]:
                self._data.pop(old, None)
                self._locks.pop(old, None)
            entry = self._data.get(key)
            if entry is None:
                entry = {}
                self._data[key] = entry
                while len(self._data) > self._max:
                    dead, _ = self._data.popitem(last=False)
                    self._locks.pop(dead, None)
            else:
                self._data.move_to_end(key)
            lock = self._locks.setdefault(key, threading.Lock())
            return entry, lock

    def get_or_render(self, key: tuple[str, str], kind: str, render: Any) -> bytes | str:
        entry, lock = self._entry(key)
        with lock:
            if kind not in entry:
                entry[kind] = render()
            return entry[kind]

    def peek(self, key: tuple[str, str], kind: str) -> bytes | str | None:
        with self._mutex:
            entry = self._data.get(key)
            return None if entry is None else entry.get(kind)

    def drop_session(self, session_id: str) -> None:
        with self._mutex:
            for k in [k for k in self._data if k[0] == session_id]:
                self._data.pop(k, None)
                self._locks.pop(k, None)

    def __len__(self) -> int:
        return len(self._data)


CACHE = DocumentCache()


def get_document(session: Session, kn: Any, kind: DocKind, now: datetime | None = None) -> bytes | str:
    """Cached render. Raises NotDecided / NoForm. Rendering on a miss keeps GET independent of prerender."""
    _require_decided(session)
    key = (session.id, decision_hash(session, kn, now))
    if kind == "slip.png":
        pdf = CACHE.get_or_render(key, "slip.pdf", lambda: render_slip(session, kn, now, "pdf"))
        return CACHE.get_or_render(key, kind, lambda: pdf_to_png(pdf))  # type: ignore[arg-type]
    if kind.startswith("slip."):
        fmt = kind.split(".", 1)[1]
        return CACHE.get_or_render(key, kind, lambda: render_slip(session, kn, now, fmt))  # type: ignore[arg-type]
    if kind.startswith("consent_form."):
        if form_for(session, kn) is None:
            raise NoForm(session.id)
        fmt = kind.split(".", 1)[1]
        return CACHE.get_or_render(key, kind, lambda: render_consent_form(session, kn, now, fmt))  # type: ignore[arg-type]
    if kind == "escalation.txt":
        return CACHE.get_or_render(key, kind, lambda: render_escalation(session, kn, now))
    raise ValueError(f"unknown document kind {kind!r}")


def prerender(session: Session, kn: Any) -> None:
    """Render the slip (HTML/PDF/PNG), the form and the letter into the cache when the decision is made.

    Called as a background task after a turn (docs/03 §5). Never raises: a failure here
    only means the GET endpoint renders on demand.
    """
    if session.decision is None or not session.ref:
        return
    kinds: list[DocKind] = ["slip.html", "slip.pdf", "slip.png", "escalation.txt"]
    try:
        if form_for(session, kn) is not None:
            kinds += ["consent_form.pdf", "consent_form.html"]
    except Exception:  # pragma: no cover - defensive
        pass
    for kind in kinds:
        try:
            get_document(session, kn, kind)
        except Exception as exc:
            _log.warning("prerender %s failed: %s", kind, type(exc).__name__)


__all__ = [
    "CACHE", "DocumentCache", "FormChoice", "NoForm", "NotDecided", "decision_hash", "form_for",
    "get_document", "prerender", "qr_payload", "render_consent_form", "render_escalation",
    "render_slip", "slip_context",
]
