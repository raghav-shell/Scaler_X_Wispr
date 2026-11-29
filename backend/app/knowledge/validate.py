"""Cross-reference checks on the loaded knowledge (docs/03 §13). OWNER: knowledge-curator.

``validate(kn)`` returns a list of ``Issue``. ``level="error"`` breaks the data; ``"warn"`` is advisory.
``scope="knowledge"`` issues are about curator-owned files (causes/helplines/forms/outages/sources);
``load_knowledge`` raises on those. Other scopes (prompts, demo scripts, scenarios) are reported by
``scripts/validate_data.py`` and the pytest, so a teammate's in-progress file never blocks startup.
"""

from __future__ import annotations

import re
import types
import typing
from dataclasses import dataclass
from datetime import date
from fnmatch import fnmatch
from pathlib import Path
from typing import Literal

import yaml

from app.contracts import SchemeValue, Slots

from .models import Cause, Knowledge

Level = Literal["error", "warn"]

# Hindi lines must use plain words (docs/02 §7.2; knowledge-curator role).
BANNED_HI = re.compile(r"सीड|मैपर|seed|mapper", re.IGNORECASE)
# Counter questions (check_hi) are read by ordinary people: no NPCI either.
BANNED_HI_CHECK = re.compile(r"सीड|मैपर|seed|mapper|NPCI|एनपीसीआई", re.IGNORECASE)
# Kannada lines (F19): same plain-words rule. Stems catch ಸೀಡಿಂಗ್/ಸೀಡ್/ಸೀಡೆಡ್ and ಮ್ಯಾಪರ್/ಮ್ಯಾಪ್ಪರ್/ಮ್ಯಾಪಿಂಗ್.
BANNED_KN = re.compile(r"ಸೀಡ|ಮ್ಯಾಪ|seed|mapper", re.IGNORECASE)
BANNED_KN_CHECK = re.compile(r"ಸೀಡ|ಮ್ಯಾಪ|seed|mapper|NPCI|ಎನ್\u200c?ಪಿಸಿಐ", re.IGNORECASE)
PLACEHOLDER = re.compile(r"\{[^{}]*\}")
# Question prompts: q.<question_id>; ids = slot names the causes test, plus these (docs/02 §7.3).
EXTRA_QUESTION_IDS = ("lpg_symptom", "credited_cant_withdraw")
NON_QUESTION_SLOTS = {"scheme", "since_months", "status_text_tags", "confidence", "helper_mode", "state_code",
                      "bank_name", "previous_bank", "queued_schemes", "out_of_scope_tag", "status"}
# Prompt keys docs/02 §7.2 and docs/08 §10 require (WARN only: prompts.yaml belongs to dialogue-engineer).
REQUIRED_PROMPT_KEYS = (
    "greet", "consent", "confirm", "retry_1", "retry_tiles", "sensitive", "off_topic", "status_ask",
    "explain_intro", "unsure", "state_side", "slip_ready",
    "mic_explain", "mic_denied", "no_speech_support", "example_story", "ask_scheme", "confirm_what_wrong",
    "out_of_scope", "multi_problem", "contradiction", "thinking", "network_lost", "network_retry",
    "explain_ready", "practice_intro", "form_ready", "slip_saved", "another_problem", "done_followup",
    "did_it_work", "did_it_work_yes", "repeat_hint", "back_hint", "restart_confirm",
)
OUTAGE_STALE_DAYS = 30


@dataclass(frozen=True)
class Issue:
    level: Level
    scope: str  # "knowledge" | "prompts" | "demo_scripts" | "scenarios" | "lexicon"
    where: str
    msg: str

    def __str__(self) -> str:
        return f"[{self.level.upper()}] {self.where}: {self.msg}"


def _literal_values(tp: object) -> set[str] | None:
    """Allowed string values of a Literal (or list[Literal]) slot annotation; None = free text."""
    origin = typing.get_origin(tp)
    if origin is Literal:
        return {str(a) for a in typing.get_args(tp)}
    if origin in (list, typing.Union, types.UnionType):
        vals: set[str] = set()
        free = False
        for a in typing.get_args(tp):
            if a is type(None):
                continue
            v = _literal_values(a)
            if v is None:
                free = True
            else:
                vals |= v
        return None if free or not vals else vals
    return None


def slot_domains() -> dict[str, set[str] | None]:
    """Slot name → allowed values, introspected from contracts.Slots."""
    return {name: _literal_values(f.annotation) for name, f in Slots.model_fields.items()}


SCHEME_VALUES = {str(v) for v in typing.get_args(SchemeValue)}
# Condition slots a cause may use besides Slots fields: decoded status-text tags.
EXTRA_CONDITION_SLOTS = {"status"}


def _is_date(s: str) -> bool:
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _hi_fields(c: Cause) -> dict[str, str]:
    return {"title_hi": c.title.hi, "explain_hi": c.explain.hi, "office.hi": c.office.hi, "ask_hi": c.ask.hi}


def _all_strings(obj: object) -> set[str]:
    out: set[str] = set()
    if isinstance(obj, str):
        out.add(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out |= _all_strings(k) | _all_strings(v)
    elif isinstance(obj, (list, tuple, set)):
        for v in obj:
            out |= _all_strings(v)
    return out


def validate(kn: Knowledge, scenarios_path: Path | None = None, today: date | None = None) -> list[Issue]:
    issues: list[Issue] = []

    def err(where: str, msg: str, scope: str = "knowledge") -> None:
        issues.append(Issue("error", scope, where, msg))

    def warn(where: str, msg: str, scope: str = "knowledge") -> None:
        issues.append(Issue("warn", scope, where, msg))

    domains = slot_domains()
    today = today or date.today()

    # ── causes ──
    fallbacks = [c for c in kn.causes if c.match.fallback]
    if len(fallbacks) != 1:
        err("causes.yaml", f"expected exactly one fallback cause, found {[c.id for c in fallbacks]}")
    seen_status: dict[str, str] = {}
    bank_said_used: set[str] = set()
    for c in kn.causes:
        w = f"causes.yaml:{c.id}"
        for d in c.documents:
            if d not in kn.docs:
                err(w, f"unknown document id '{d}'")
        for h in c.helplines:
            if h not in kn.helplines:
                err(w, f"unknown helpline id '{h}'")
        for s in c.sources:
            if s not in kn.sources:
                err(w, f"unknown source id '{s}'")
        if c.form is not None and c.form not in kn.forms:
            err(w, f"unknown form id '{c.form}'")
        for g in c.schemes:
            if not any(fnmatch(v, g) for v in SCHEME_VALUES):
                err(w, f"scheme glob '{g}' matches no SchemeValue")
        if not _is_date(c.last_verified):
            err(w, f"last_verified '{c.last_verified}' is not YYYY-MM-DD")
        if not c.documents:
            warn(w, "no documents to carry")

        # text: no template placeholders, plain Hindi
        if c.check is None and not c.match.fallback:
            err(w, "non-fallback cause has no check_hi/check_en (counter question for alternatives)")
        if c.check is not None and BANNED_HI_CHECK.search(c.check.hi):
            err(w, "check_hi uses jargon (NPCI/seeding/mapper/सीड/मैपर); use plain Hindi")
        for fld, lt in (("title", c.title), ("explain", c.explain), ("office", c.office), ("ask", c.ask), ("check", c.check)):
            if lt is None:
                continue
            for lang in ("hi", "en"):
                if "{" in getattr(lt, lang) or "}" in getattr(lt, lang):
                    err(w, f"{fld}_{lang} contains a {{placeholder}}; the engine fills nothing in cause text")
        for fld, text in _hi_fields(c).items():
            if BANNED_HI.search(text):
                err(w, f"{fld} uses jargon (seeding/mapper/सीड/मैपर); use plain Hindi")
        n_sent = len([s for s in re.split(r"[।.?!]+", c.explain.hi) if s.strip()])
        if n_sent > 2:
            warn(w, f"explain_hi has {n_sent} sentences (spoken limit is 2)")

        # match conditions and expects reference real slots/values
        if not c.match.fallback and not c.match.requires_any:
            err(w, "non-fallback cause has empty requires_any (can never be chosen)")
        conds = [("requires_any", x) for x in c.match.requires_any] + \
                [("supports", x) for x in c.match.supports] + \
                [("contradicts", x) for x in c.match.contradicts]
        for kind, cond in conds:
            if cond.slot in EXTRA_CONDITION_SLOTS:
                continue
            if cond.slot not in domains:
                err(w, f"{kind}: slot '{cond.slot}' does not exist in contracts.Slots")
                continue
            allowed = domains[cond.slot]
            if allowed is not None and cond.value not in allowed:
                err(w, f"{kind}: {cond.slot}={cond.value!r} not in {sorted(allowed)}")
            if cond.slot == "bank_said":
                bank_said_used.add(cond.value)
        for slot, value in c.expects.items():
            if slot not in domains:
                err(w, f"expects: slot '{slot}' does not exist in contracts.Slots")
            elif domains[slot] is not None and value not in domains[slot]:
                err(w, f"expects: {slot}={value!r} not in {sorted(domains[slot])}")
        bank_said_used.update(c.match.bank_said_tags)

        # status strings: specific phrases, unique across causes (case-insensitive)
        for s in c.match.status_strings:
            key = " ".join(s.lower().split())
            if len(key.split()) < 2:
                err(w, f"status string {s!r} is a lone generic word (needs ≥2 words)")
            if key in seen_status:
                err(w, f"status string {s!r} duplicates one in {seen_status[key]} (case-insensitive)")
            else:
                seen_status[key] = c.id
        if c.match.status_strings and not any(x.slot == "status" for x in c.match.requires_any):
            warn(w, "has status_strings but no {status: …} tag in requires_any; the decoder must map strings to this cause directly")

        # ── Kannada (F19): missing → warn (falls back to Hindi); placeholders / jargon → error ──
        missing_kn = [f"{fld}_kn" for fld, lt in (("title", c.title), ("explain", c.explain), ("office", c.office),
                                                   ("ask", c.ask), ("check", c.check))
                      if lt is not None and not lt.kn]
        if missing_kn:
            warn(w, f"missing Kannada: {', '.join(missing_kn)} (kn sessions fall back to Hindi)")
        for fld, lt in (("title", c.title), ("explain", c.explain), ("office", c.office), ("ask", c.ask)):
            if lt is not None and lt.kn:
                _check_kn_text(err, w, f"{fld}_kn", lt.kn)
        if c.check is not None and c.check.kn:
            _check_kn_text(err, w, "check_kn", c.check.kn, banned=BANNED_KN_CHECK)
        if c.explain.kn:
            n_sent_kn = len([s for s in re.split(r"[।.?!]+", c.explain.kn) if s.strip()])
            if n_sent_kn > 2:
                warn(w, f"explain_kn has {n_sent_kn} sentences (spoken limit is 2)")

    # ── forms ──
    for fid, f in kn.forms.items():
        w = f"forms.yaml:{fid}"
        for s in f.sources:
            if s not in kn.sources:
                err(w, f"unknown source id '{s}'")
        if not _is_date(f.last_verified):
            err(w, f"last_verified '{f.last_verified}' is not YYYY-MM-DD")
        if BANNED_HI.search(f.title.hi):
            err(w, "title_hi uses jargon (seeding/mapper/सीड/मैपर)")
        for must in ("aadhaar_no", "account_no"):
            if must not in f.fields_blank_always:
                err(w, f"'{must}' must be in fields_blank_always (privacy)")
        if f.title.kn:
            _check_kn_text(err, w, "title_kn", f.title.kn)
        else:
            warn(w, "missing Kannada: title_kn (kn sessions fall back to Hindi)")
        overlap = set(f.fields_blank_always) & (set(f.fields_prefill) | set(f.fields_prefill_if_said))
        if overlap:
            err(w, f"fields both blank-always and pre-filled: {sorted(overlap)}")

    # ── docs / helplines Hindi ──
    for did, d in kn.docs.items():
        if BANNED_HI.search(d.hi):
            err(f"causes.yaml:DOCS.{did}", "hi uses jargon (seeding/mapper/सीड/मैपर)")
    for hid, h in kn.helplines.items():
        if BANNED_HI.search(h.hi):
            err(f"helplines.yaml:{hid}", "hi uses jargon (seeding/mapper/सीड/मैपर)")
    for fname, items in (("causes.yaml:DOCS", kn.docs), ("helplines.yaml", kn.helplines)):
        for iid, item in items.items():
            if item.kn:
                _check_kn_text(err, f"{fname}.{iid}" if "DOCS" in fname else f"{fname}:{iid}", "kn", item.kn)
            else:
                warn(f"{fname}.{iid}" if "DOCS" in fname else f"{fname}:{iid}",
                     "missing Kannada: kn (kn sessions fall back to Hindi)")

    # ── sources ──
    for sid, s in kn.sources.items():
        if s.url is None:
            warn(f"sources.yaml:{sid}", "no URL (SourceRef.url is required in contracts; engine must handle None)")
        elif not s.url.startswith("https://"):
            warn(f"sources.yaml:{sid}", f"URL is not https: {s.url}")

    # ── outages ──
    ids: set[str] = set()
    for o in kn.outages:
        w = f"outages.yaml:{o.id}"
        if o.id in ids:
            err(w, "duplicate outage id")
        ids.add(o.id)
        if o.source not in kn.sources:
            err(w, f"unknown source id '{o.source}'")
        if not _is_date(o.last_verified):
            err(w, f"last_verified '{o.last_verified}' is not YYYY-MM-DD")
        elif o.status == "active" and (today - date.fromisoformat(o.last_verified)).days > OUTAGE_STALE_DAYS:
            warn(w, f"active but last_verified older than {OUTAGE_STALE_DAYS} days: will not override; re-check")
        if o.since is not None and not re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", o.since):
            err(w, f"since '{o.since}' must be YYYY-MM or YYYY-MM-DD")
        if o.status == "active" and o.since is None:
            warn(w, "active outage without a start month (since)")
        for g in o.schemes:
            if not any(fnmatch(v, g) for v in SCHEME_VALUES):
                err(w, f"scheme glob '{g}' matches no SchemeValue")
        if BANNED_HI.search(o.summary.hi):
            err(w, "summary_hi uses jargon (seeding/mapper/सीड/मैपर)")
        if o.summary.kn:
            _check_kn_text(err, w, "summary_kn", o.summary.kn)
        else:
            warn(w, "missing Kannada: summary_kn (kn sessions fall back to Hindi)")

    # ── lexicon (dialogue-engineer): bank_said tags the causes rely on should be producible ──
    if kn.lexicon:
        lex_strings = _all_strings(kn.lexicon)
        for tag in sorted(bank_said_used):
            if tag not in lex_strings:
                warn("lexicon.yaml", f"bank_said tag '{tag}' used by causes.yaml never appears in lexicon.yaml", "lexicon")
    else:
        warn("lexicon.yaml", "missing or empty", "lexicon")

    # ── prompts (dialogue-engineer) ──
    for key in REQUIRED_PROMPT_KEYS:
        if key not in kn.prompts:
            warn("prompts.yaml", f"missing key '{key}' (docs/02 §7.2 / docs/08 §10)", "prompts")

    # Kannada prompts (F19): one summary warning for missing kn; a kn line may only use placeholders that
    # its hi/en lines use, with {x_kn} matching {x_hi}/{x_en} (prompts keep engine placeholders such as {scheme_hi}, so `{…}` itself is allowed).
    no_kn = sorted(k for k, v in kn.prompts.items() if not v.kn)
    if no_kn:
        head = ", ".join(no_kn[:8]) + (" …" if len(no_kn) > 8 else "")
        warn("prompts.yaml", f"{len(no_kn)} of {len(kn.prompts)} prompts have no kn (fall back to Hindi): {head}",
             "prompts")
    for key, v in kn.prompts.items():
        if not v.kn:
            continue
        # {x_kn} is the Kannada counterpart of {x_hi}/{x_en}; compare by base name.
        base = lambda t: {re.sub(r"_(hi|en|kn)\}$", "}", m) for m in PLACEHOLDER.findall(t)}  # noqa: E731
        extra = base(v.kn) - base(v.hi) - base(v.en)
        if extra:
            err("prompts.yaml", f"'{key}'.kn uses placeholders not in hi/en: {sorted(extra)}", "prompts")
        if BANNED_KN.search(v.kn):
            warn("prompts.yaml", f"'{key}'.kn uses jargon (ಸೀಡ…/ಮ್ಯಾಪ…/seed/mapper); use plain Kannada", "prompts")

    # every question slot has a prompt q.<id> (hi+en guaranteed by the loader)
    qids = set(EXTRA_QUESTION_IDS)
    for c in kn.causes:
        for cond in (*c.match.requires_any, *c.match.supports, *c.match.contradicts):
            qids.add(cond.slot)
        qids.update(c.expects)
    for qid in sorted(qids - NON_QUESTION_SLOTS):
        if f"q.{qid}" not in kn.prompts:
            err("prompts.yaml", f"question '{qid}' has no prompt 'q.{qid}'", "prompts")

    # ── demo scripts (dialogue-engineer) ──
    cause_ids = {c.id for c in kn.causes}
    for i, d in enumerate(kn.demo_scripts):
        exp = d.get("expected_cause_id") if isinstance(d, dict) else None
        if exp is not None and exp not in cause_ids:
            err(f"demo_scripts.yaml:{d.get('id', i)}", f"expected_cause_id '{exp}' is not a cause", "demo_scripts")

    # ── scenarios (qa-evaluator): every cause needs ≥1 (WARN while the file is being written) ──
    if scenarios_path is not None:
        if not scenarios_path.exists():
            warn("scenarios.yaml", f"{scenarios_path} not found; cannot check scenario coverage", "scenarios")
        else:
            try:
                raw = yaml.safe_load(scenarios_path.read_text(encoding="utf-8")) or []
            except yaml.YAMLError as e:
                warn("scenarios.yaml", f"YAML error: {e}", "scenarios")
                raw = []
            if isinstance(raw, dict):
                raw = raw.get("scenarios", [])
            covered: set[str] = set()
            for s in raw if isinstance(raw, list) else []:
                if isinstance(s, dict):
                    exp = (s.get("expect") or {}).get("cause_id")
                    if exp:
                        if exp not in cause_ids:
                            err(f"scenarios.yaml:{s.get('id')}", f"expect.cause_id '{exp}' is not a cause", "scenarios")
                        covered.add(exp)
            for cid in sorted(cause_ids - covered):
                warn("scenarios.yaml", f"cause {cid} has no scenario", "scenarios")

    return issues


def _check_kn_text(err, where: str, fld: str, text: str, banned: re.Pattern = BANNED_KN) -> None:
    """Curator-owned Kannada text: no {placeholders} (the engine fills nothing there) and no jargon."""
    if "{" in text or "}" in text:
        err(where, f"{fld} contains a {{placeholder}}; the engine fills nothing in this text")
    if banned.search(text):
        err(where, f"{fld} uses jargon (ಸೀಡ…/ಮ್ಯಾಪ…/seed/mapper{'/NPCI' if banned is BANNED_KN_CHECK else ''}); use plain Kannada")


def knowledge_errors(issues: list[Issue]) -> list[Issue]:
    return [i for i in issues if i.level == "error" and i.scope == "knowledge"]
