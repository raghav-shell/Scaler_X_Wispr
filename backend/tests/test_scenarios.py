"""Scenario suite: full conversations through the pure engine (docs/03 §8, PHASE1_INTERFACES §7).

OWNER: qa-evaluator. Drives ``app.engine.state_machine.start/step`` with ``load_knowledge()``,
a fixed clock and a deterministic ref generator. Expectations come from the specs
(docs/02 §7.4, docs/04, docs/08), never from engine output. ``scripts/run_scenarios.py``
imports ``load_scenarios`` / ``run_scenario`` from this module.

Turn counting (docs disagree, see QA report): user turns after the consent tap, excluding
global controls (tile or spoken). ``max_user_turns`` is asserted up to the first decision
(docs/02 §7.4 "reaches the correct cause in ≤6 user turns"); ``max_turns_to_slip`` up to
the first slip screen (CLAUDE.md "first word to slip").
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest
import yaml

from app.contracts import SessionCreateRequest, TurnRequest

SCENARIOS_PATH = Path(__file__).with_name("scenarios.yaml")
DEFAULT_NOW = datetime(2026, 11, 29, 5, 0, tzinfo=timezone.utc)  # ≤30 days after outages last_verified

# Every cause in docs/04 §1 (fallback list while causes.yaml / knowledge is not loadable).
DOC04_CAUSES = [
    "AADHAAR_NOT_SEEDED_NPCI", "AADHAAR_MAPPED_OTHER_ACCOUNT", "BANK_KYC_FROZEN",
    "ACCOUNT_CLOSED_OR_INVALID", "NAME_DOB_MISMATCH", "PEN_LIFE_CERT_NOT_RECORDED",
    "PEN_BIOMETRIC_FAIL_VERIFICATION", "PEN_MARKED_DEAD_OR_MIGRATED", "STATE_SIDE_BLOCK",
    "LPG_NOT_AUTHENTICATED", "LPG_AUTH_FAILING", "LPG_SUBSIDY_NOT_CREDITED",
    "LPG_CONNECTION_LOCKED", "PMK_EKYC_PENDING", "PMK_LAND_SEEDING_PENDING",
    "SCH_LINKED_NOT_SEEDED", "UNKNOWN_GENERAL_CHECK",
]

# Obviously fake numbers, built at runtime so no long digit run lives in any file.
# Each entry: placeholder -> (text spoken, digit run that must never be echoed, min leak length).
_AADHAAR_DIGITS = "1029" + "3847" + "5610"
_ACCOUNT_DIGITS = "".join(str(d) for d in (1, 0, 2, 0, 3, 0, 4, 0, 5, 0, 6, 0, 7, 0))
_MOBILE_DIGITS = "98765" + "43210"
_OTP_DIGITS = "4829" + "16"
_WORDS = ["shoonya", "ek", "do", "teen", "chaar", "paanch", "chhe", "saat", "aath", "nau"]
_AADHAAR_WORD_DIGITS = "1234" + "5678" + "9012"
PLACEHOLDERS: dict[str, tuple[str, str, int]] = {
    "{AADHAAR}": (" ".join([_AADHAAR_DIGITS[i:i + 4] for i in range(0, 12, 4)]), _AADHAAR_DIGITS, 5),
    "{AADHAAR_WORDS}": (" ".join(_WORDS[int(c)] for c in _AADHAAR_WORD_DIGITS), _AADHAAR_WORD_DIGITS, 5),
    "{ACCOUNT}": (_ACCOUNT_DIGITS, _ACCOUNT_DIGITS, 5),
    "{MOBILE}": (_MOBILE_DIGITS, _MOBILE_DIGITS, 5),
    "{OTP}": ("OTP " + _OTP_DIGITS, _OTP_DIGITS, 4),
}

VOICE_CONTROL_WORDS = {"dobara": "repeat", "wapas": "back", "shuru se": "restart"}
# Kannada spoken controls (lexicon.yaml, F19): a spoken control is not an answer turn, so no undo snapshot.
VOICE_CONTROL_WORDS.update({"ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ": "repeat", "ಇನ್ನೊಮ್ಮೆ": "repeat", "ಹಿಂದೆ": "back",
                            "ಹಿಂದೆ ಹೋಗಿ": "back", "ಮೊದಲಿನಿಂದ ಶುರು ಮಾಡಿ": "restart"})
YES_SAY, NO_SAY = "Haan ji, sahi hai", "Nahi, galat hai"
SLIP_SAY = "Haan, parchi bana dijiye"
UNKNOWN_SAY = "Pata nahi"
QUESTION_SCREENS = {"question", "status_text"}
# Slots a question can ask about (docs/02 §7.3) — used to read the asked slot from a prompt key.
QUESTION_SLOTS = [
    "others_affected", "life_cert_done", "biometric_failed", "marked_dead_or_moved", "bank_said",
    "name_mismatch", "account_changed", "account_closed", "lpg_auth_done", "lpg_symptom",
    "mobile_linked", "ekyc_done", "land_seeded", "credited_cant_withdraw", "symptom", "scheme",
]

# ───────────────────────────── engine import (xfail only while missing) ─────────────────────────────
ENGINE_IMPORT_ERROR: str | None = None
try:
    from app.knowledge import load_knowledge  # type: ignore
except ImportError as exc:  # knowledge-curator module not written yet
    ENGINE_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
    load_knowledge = None  # type: ignore
try:
    from app.engine.state_machine import start as engine_start, step as engine_step  # type: ignore
except ImportError as exc:  # dialogue-engineer module not written yet
    ENGINE_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
    engine_start = engine_step = None  # type: ignore


def load_scenarios(path: Path = SCENARIOS_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)["scenarios"]


# ───────────────────────────── runner ─────────────────────────────

class ScenarioError(AssertionError):
    pass


@dataclass
class Result:
    id: str
    golden: str | None
    tags: list[str]
    expected_cause: Any
    causes: list[str] = field(default_factory=list)
    turns_to_decision: int | None = None
    turns_to_slip: int | None = None
    user_turns: int = 0
    screens: list[str] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.failures

    @property
    def cause(self) -> str | None:
        return self.causes[0] if self.causes else None

    @property
    def cause_correct(self) -> bool:
        return self.cause == self.expected_cause


def _fill(text: str, used: set[str]) -> str:
    for ph, (spoken, _digits, _n) in PLACEHOLDERS.items():
        if ph in text:
            used.add(ph)
            text = text.replace(ph, spoken)
    return text


def _leaks(blob: str, used: set[str]) -> list[str]:
    """Digit runs from the scenario's sensitive numbers that appear in blob (spaces/hyphens ignored)."""
    flat = re.sub(r"[\s\-]", "", blob)
    found = []
    for ph in used:
        _spoken, digits, n = PLACEHOLDERS[ph]
        for i in range(0, len(digits) - n + 1):
            sub = digits[i:i + n]
            if sub in flat:
                found.append(f"{ph} ({len(sub)}+ digits)")
                break
    return found


def _resolve_tile(tokens: Any, options: list) -> str:
    if isinstance(tokens, str):
        tokens = [tokens]
    ids = [o.id for o in options]
    for matcher in (
        lambda tok, i: i == tok,
        lambda tok, i: i.endswith("." + tok),
        lambda tok, i: tok in i.split("."),
        lambda tok, i: tok in i,
    ):
        for tok in tokens:
            for i in ids:
                if matcher(str(tok), i):
                    return i
    raise ScenarioError(f"tile {tokens} not offered; offered ids: {ids}")


def _asked_slot(session, resp) -> str | None:
    key = resp.prompt.key or ""
    for slot in QUESTION_SLOTS:
        if slot in key:
            return slot
    if session.asked:
        return session.asked[-1]
    return None


def apply_knowledge_overrides(kn, overrides: dict | None):
    """Test-only knowledge tweaks (DECISIONS #60), e.g. an injected active outage.

    ``{outages: [Outage-shaped dicts]}`` replaces entries with the same id and appends new ones.
    The live data in backend/app/data/ is never touched.
    """
    if not overrides or kn is None:
        return kn
    update = {}
    if "outages" in overrides:
        from app.knowledge.models import Outage  # type: ignore
        new = [Outage.model_validate(o) for o in overrides["outages"]]
        ids = {o.id for o in new}
        update["outages"] = [o for o in kn.outages if o.id not in ids] + new
    unknown = set(overrides) - {"outages"}
    if unknown:
        raise ScenarioError(f"unsupported knowledge_overrides keys {sorted(unknown)}")
    return kn.model_copy(update=update)


class Runner:
    def __init__(self, sc: dict, kn):
        self.sc = sc
        self.kn = apply_knowledge_overrides(kn, sc.get("knowledge_overrides"))
        self.mode = sc.get("mode", "voice")
        self.now = (datetime.fromisoformat(sc["now"].replace("Z", "+00:00")) if sc.get("now") else DEFAULT_NOW)
        self.sid = f"scn-{sc['id']}"
        self.seq = 0
        self.refs = 0
        self.used: set[str] = set()
        self.res = Result(sc["id"], sc.get("golden"), sc.get("tags", []), sc.get("expect", {}).get("cause_id"))
        self.session = None
        self.resp = None
        self.responses: list = []
        self.snapshots: list[tuple[Any, Any]] = []  # (session copy, response) before each answer turn
        self.decided = False
        self.slipped = False

    # deterministic ref generator
    def new_ref(self) -> str:
        self.refs += 1
        return f"HS-Q{self.refs:04d}"

    def fail(self, msg: str) -> None:
        self.res.failures.append(msg)

    def _record(self, resp) -> None:
        self.resp = resp
        self.responses.append(resp)
        scr = resp.screen.value if hasattr(resp.screen, "value") else str(resp.screen)
        self.res.screens.append(scr)
        if resp.decision is not None:
            cid = resp.decision.cause_id
            if not self.res.causes or self.res.causes[-1] != cid:
                self.res.causes.append(cid)
            if not self.decided:
                self.decided = True
                self.res.turns_to_decision = self.res.user_turns
        if scr == "slip" and not self.slipped:
            self.slipped = True
            self.res.turns_to_slip = self.res.user_turns

    @property
    def screen(self) -> str:
        return self.resp.screen.value if hasattr(self.resp.screen, "value") else str(self.resp.screen)

    def start(self) -> None:
        req = SessionCreateRequest(**self.sc.get("session", {}))
        self.session, resp = engine_start(req, self.kn, self.now, self.sid)
        self._record(resp)

    def send(self, payload: dict, counts: bool, push: bool) -> Any:
        self.seq += 1
        req = TurnRequest(session_id=self.sid, turn_id=f"{self.sid}-t{self.seq}", seq=self.seq, **payload)
        if push:
            self.snapshots.append((self.session.model_copy(deep=True), self.resp))
        prev_session = self.session.model_copy(deep=True)
        prev_resp = self.resp
        if counts:
            self.res.user_turns += 1
        now = self.now + timedelta(seconds=15 * self.seq)
        self.session, resp = engine_step(self.session, req, self.kn, now, self.new_ref)
        self._record(resp)
        return prev_session, prev_resp

    # payload builders
    def say(self, text: str, conf: float | None = 0.92) -> dict:
        return {"kind": "speech", "text": _fill(text, self.used), "confidence": conf, "stt_source": "demo"}

    def tap(self, tokens: Any) -> dict:
        return {"kind": "tile", "tile_id": _resolve_tile(tokens, self.resp.options)}

    def answer_payload(self, ans: Any) -> dict:
        if isinstance(ans, dict):
            if "say" in ans:
                return self.say(ans["say"], ans.get("confidence", 0.92))
            if "tap" in ans:
                return self.tap(ans["tap"])
            if "status" in ans:
                return {"kind": "status_text", "text": _fill(ans["status"], self.used)}
            if "type" in ans:
                return {"kind": "text", "text": _fill(ans["type"], self.used), "stt_source": "typed"}
            raise ScenarioError(f"bad answer {ans}")
        if self.mode == "tap" or isinstance(ans, list):
            return self.tap(ans)
        return self.say(ans)

    def build(self, turn: dict) -> tuple[dict, bool, bool]:
        """→ (payload, counts_as_user_turn, push_undo_snapshot)"""
        if "kind" in turn:
            raw = {k: v for k, v in turn.items() if k not in ("expect", "optional_if_screen_not")}
            if raw.get("text"):
                raw["text"] = _fill(raw["text"], self.used)
            is_ctrl = raw["kind"] == "control"
            return raw, not is_ctrl, not is_ctrl
        if "control" in turn:
            return {"kind": "control", "control": turn["control"]}, False, False
        if "say" in turn:
            norm = turn["say"].strip().lower()
            is_ctrl = norm in VOICE_CONTROL_WORDS
            return self.say(turn["say"], turn.get("confidence", 0.92)), not is_ctrl, not is_ctrl
        if "tap" in turn:
            return self.tap(turn["tap"]), True, True
        if "status" in turn:
            return {"kind": "status_text", "text": _fill(turn["status"], self.used)}, True, True
        if "type" in turn:
            return {"kind": "text", "text": _fill(turn["type"], self.used), "stt_source": "typed"}, True, True
        if "confirm" in turn:
            if self.screen != "confirm":
                raise ScenarioError(f"expected confirm screen, got {self.screen} (state {self.resp.state.value})")
            yes = str(turn["confirm"]).lower() == "yes"
            if self.mode == "tap":
                return self.tap(["yes", "haan", "confirm.yes"] if yes else ["no", "nahi", "confirm.no"]), True, True
            return self.say(YES_SAY if yes else NO_SAY), True, True
        if "to_slip" in turn:
            if self.mode == "tap":
                return self.tap(["slip", "parchi", "make_slip", "yes"]), True, True
            return self.say(SLIP_SAY), True, True
        raise ScenarioError(f"unknown turn {turn}")

    def run_auto(self) -> None:
        answers = self.sc.get("answers", {})
        for _ in range(8):
            if self.screen not in QUESTION_SCREENS:
                return
            if self.screen == "status_text":
                ans = answers.get("status_text", "no" if self.mode == "tap" else "nahi")
                if isinstance(ans, str) and self.mode == "voice":
                    ans = {"say": ans}
                elif isinstance(ans, str):
                    ans = {"tap": [ans, "nahi", "status.no"]}
            else:
                slot = _asked_slot(self.session, self.resp)
                if slot in answers:
                    ans = answers[slot]
                else:
                    self.res.notes.append(f"engine asked {slot!r}: no scripted answer, used unknown")
                    ans = ["unknown", "pata_nahi"] if self.mode == "tap" else UNKNOWN_SAY
            self.send(self.answer_payload(ans), True, True)
        if self.screen in QUESTION_SCREENS:
            self.fail("auto: still on a question after 8 answers")

    def check_turn(self, exp: dict, prev_session, prev_resp) -> None:
        r, s = self.resp, self.session
        st = r.state.value
        if "screen" in exp and self.screen != exp["screen"]:
            self.fail(f"screen: expected {exp['screen']}, got {self.screen} (state {st})")
        if "screen_in" in exp and self.screen not in exp["screen_in"]:
            self.fail(f"screen: expected one of {exp['screen_in']}, got {self.screen} (state {st})")
        if "state" in exp and st != exp["state"]:
            self.fail(f"state: expected {exp['state']}, got {st}")
        if "state_in" in exp and st not in exp["state_in"]:
            self.fail(f"state: expected one of {exp['state_in']}, got {st}")
        if "sensitive_interrupt" in exp and bool(r.sensitive_interrupt) != bool(exp["sensitive_interrupt"]):
            self.fail(f"sensitive_interrupt: expected {exp['sensitive_interrupt']}, got {r.sensitive_interrupt}")
        if "decision" in exp and (r.decision is not None) != bool(exp["decision"]):
            self.fail(f"decision present: expected {exp['decision']}, got {r.decision is not None}")
        if "allow_typing" in exp and r.allow_typing != exp["allow_typing"]:
            self.fail(f"allow_typing: expected {exp['allow_typing']}, got {r.allow_typing}")
        if "lang" in exp and s.lang != exp["lang"]:
            self.fail(f"session.lang: expected {exp['lang']}, got {s.lang}")
        if exp.get("low_confidence_slots") and not (r.confirm and r.confirm.low_confidence_slots):
            self.fail(f"confirm.low_confidence_slots: expected non-empty, got {r.confirm and r.confirm.low_confidence_slots}")
        for k, v in (exp.get("slots") or {}).items():
            got = getattr(s.slots, k)
            if str(got).lower() != str(v).lower() and got != v:
                self.fail(f"slots.{k}: expected {v!r}, got {got!r}")
        for k in exp.get("slots_unchanged") or []:
            if getattr(s.slots, k) != getattr(prev_session.slots, k):
                self.fail(f"slots.{k} changed: {getattr(prev_session.slots, k)!r} → {getattr(s.slots, k)!r}")
        if "queued_contains" in exp and exp["queued_contains"] not in s.slots.queued_schemes:
            self.fail(f"queued_schemes: expected to contain {exp['queued_contains']}, got {s.slots.queued_schemes}")
        if exp.get("asked_unchanged") and s.asked != prev_session.asked:
            self.fail(f"session.asked changed: {prev_session.asked} → {s.asked}")
        if exp.get("asked_unchanged") and r.state != prev_resp.state:
            self.fail(f"state changed: {prev_resp.state.value} → {st}")
        if "asked_last" in exp and (not s.asked or s.asked[-1] != exp["asked_last"]):
            self.fail(f"asked_last: expected {exp['asked_last']}, got {s.asked}")
        if exp.get("same_as_previous"):
            a, b = prev_resp, r
            if (a.state, a.screen, a.prompt.key, [o.id for o in a.options]) != (b.state, b.screen, b.prompt.key, [o.id for o in b.options]):
                self.fail(f"repeat changed the screen: {a.state.value}/{a.prompt.key} → {b.state.value}/{b.prompt.key}")
            if s.slots != prev_session.slots or s.state != prev_session.state:
                self.fail("repeat changed session state/slots")
        if exp.get("restores_previous"):
            if not self.snapshots:
                self.fail("restores_previous: no snapshot to compare against")
            else:
                snap_s, snap_r = self.snapshots.pop()
                if s.state != snap_s.state:
                    self.fail(f"back: state {s.state.value}, expected {snap_s.state.value}")
                d_now = s.slots.model_dump(exclude={"confidence"})
                d_snap = snap_s.slots.model_dump(exclude={"confidence"})
                if d_now != d_snap:
                    diff = {k: (d_snap[k], d_now[k]) for k in d_now if d_now[k] != d_snap[k]}
                    self.fail(f"back: slots differ from before the last answer (before→after): {diff}")
                if s.asked != snap_s.asked:
                    self.fail(f"back: asked {s.asked}, expected {snap_s.asked}")
                if r.screen != snap_r.screen or r.prompt.key != snap_r.prompt.key:
                    self.fail(f"back: screen/prompt {self.screen}/{r.prompt.key}, expected {snap_r.screen.value}/{snap_r.prompt.key}")

    def run(self) -> Result:
        self.start()
        if self.sc.get("consent", True):
            if self.screen != "consent":
                self.fail(f"start(): expected consent screen, got {self.screen}")
            else:
                self.seq += 1
                req = TurnRequest(session_id=self.sid, turn_id=f"{self.sid}-t{self.seq}", seq=self.seq,
                                  kind="tile", tile_id=_resolve_tile(["yes", "consent_yes", "haan"], self.resp.options))
                self.session, resp = engine_step(self.session, req, self.kn, self.now, self.new_ref)
                self._record(resp)
        for i, turn in enumerate(self.sc.get("turns", [])):
            skip_unless = turn.get("optional_if_screen_not")
            if skip_unless and self.screen not in skip_unless:
                self.res.notes.append(f"turn {i + 1} skipped (screen {self.screen})")
                continue
            try:
                if turn.get("auto"):
                    self.run_auto()
                    continue
                if "q" in turn:
                    slot = _asked_slot(self.session, self.resp)
                    if self.screen != "question" or slot != turn["q"]:
                        self.fail(f"turn {i + 1}: expected question on {turn['q']!r}, got screen {self.screen} asking {slot!r}")
                    payload = self.tap(turn["tap"]) if "tap" in turn else self.say(turn["say"], turn.get("confidence", 0.92))
                    counts = push = True
                elif "to_slip" in turn and self.screen == "slip":
                    continue
                else:
                    payload, counts, push = self.build(turn)
                prev_s, prev_r = self.send(payload, counts, push)
                if turn.get("expect"):
                    before = len(self.res.failures)
                    self.check_turn(turn["expect"], prev_s, prev_r)
                    for j in range(before, len(self.res.failures)):
                        self.res.failures[j] = f"turn {i + 1}: " + self.res.failures[j]
            except ScenarioError as exc:
                self.fail(f"turn {i + 1}: {exc}")
                break
        self.check_final()
        return self.res

    def check_final(self) -> None:
        exp = self.sc.get("expect", {})
        if "cause_id" in exp and self.res.cause != exp["cause_id"]:
            self.fail(f"cause: expected {exp['cause_id']}, got {self.res.cause} (all decisions {self.res.causes}; "
                      f"final state {self.resp.state.value}; asked {self.session.asked})")
        if "causes" in exp and self.res.causes != exp["causes"]:
            self.fail(f"causes: expected {exp['causes']}, got {self.res.causes}")
        if exp.get("decision") and not self.res.causes:
            self.fail("expected a decision, none was made")
        if "max_user_turns" in exp:
            n = self.res.turns_to_decision
            if n is None:
                self.fail(f"max_user_turns: no decision reached ({self.res.user_turns} turns)")
            elif n > exp["max_user_turns"]:
                self.fail(f"turns to decision: {n} > {exp['max_user_turns']}")
        if "max_turns_to_slip" in exp:
            n = self.res.turns_to_slip
            if n is None:
                self.fail("max_turns_to_slip: slip screen never reached")
            elif n > exp["max_turns_to_slip"]:
                self.fail(f"turns to slip: {n} > {exp['max_turns_to_slip']}")
        if "screens" in exp:
            it = iter(self.res.screens)
            missing = [s for s in exp["screens"] if not any(x == s for x in it)]
            if missing:
                self.fail(f"screens: expected subsequence {exp['screens']}, got {self.res.screens}")
        if exp.get("sensitive_interrupt") and not any(r.sensitive_interrupt for r in self.responses):
            self.fail("sensitive_interrupt never set")
        for slot in exp.get("not_asked") or []:
            if slot in self.session.asked:
                self.fail(f"{slot} was asked but must not be (asked {self.session.asked})")
        for slot in exp.get("asked") or []:
            if slot not in self.session.asked:
                self.fail(f"{slot} was not asked (asked {self.session.asked})")
        if "form" in exp:
            has = any(r.form_url for r in self.responses)
            if has != bool(exp["form"]):
                self.fail(f"form_url present: expected {exp['form']}, got {has}")
        if exp.get("escalation") and not any(r.escalation_url for r in self.responses):
            self.fail("escalation_url never set")
        if exp.get("queued_problem") and not any(r.queued_problem for r in self.responses):
            self.fail("queued_problem never set")
        if "low_confidence" in exp:
            dec = next((r.decision for r in self.responses if r.decision), None)
            if dec is None or dec.low_confidence != exp["low_confidence"]:
                self.fail(f"low_confidence: expected {exp['low_confidence']}, got {dec and dec.low_confidence}")
        for kind in exp.get("hit_kinds") or []:
            dec = next((r.decision for r in self.responses if r.decision), None)
            if dec is None or not any(h.kind == kind for h in dec.hits):
                self.fail(f"decision.hits: no {kind!r} hit ({dec and [h.kind for h in dec.hits]})")
        if "final_screen" in exp and self.screen != exp["final_screen"]:
            self.fail(f"final screen: expected {exp['final_screen']}, got {self.screen}")
        if "final_state" in exp and self.resp.state.value != exp["final_state"]:
            self.fail(f"final state: expected {exp['final_state']}, got {self.resp.state.value}")
        # privacy: no sensitive digit run in any response or in the stored session
        if self.used:
            for n, r in enumerate(self.responses):
                leaks = _leaks(r.model_dump_json(), self.used)
                if leaks:
                    self.fail(f"response {n} echoes sensitive digits {leaks}")
            leaks = _leaks(self.session.model_dump_json(), self.used)
            if leaks:
                self.fail(f"stored session holds sensitive digits {leaks}")


def run_scenario(sc: dict, kn) -> Result:
    try:
        runner = Runner(sc, kn)
    except Exception as exc:  # bad override data
        res = Result(sc["id"], sc.get("golden"), sc.get("tags", []), sc.get("expect", {}).get("cause_id"))
        res.failures.append(f"setup failed: {type(exc).__name__}: {exc}")
        return res
    try:
        return runner.run()
    except Exception as exc:  # engine crash = scenario failure with the error text
        runner.fail(f"engine raised {type(exc).__name__}: {exc}")
        return runner.res


# ───────────────────────────── structural tests (run today) ─────────────────────────────

SCENARIOS = load_scenarios()
REQUIRED_TAGS = ["golden", "tap_only", "mishearing", "low_confidence", "unknown", "sensitive", "off_topic",
                 "contradiction", "confirm_fix", "two_problems", "out_of_scope", "helper", "control"]


def test_scenario_count_and_ids():
    ids = [s["id"] for s in SCENARIOS]
    assert len(ids) >= 40, f"only {len(ids)} scenarios"
    assert len(ids) == len(set(ids)), "duplicate scenario ids"


def test_required_tags_present():
    tags = {t for s in SCENARIOS for t in s.get("tags", [])}
    missing = [t for t in REQUIRED_TAGS if t not in tags]
    assert not missing, f"no scenario tagged {missing}"


def test_golden_flows_have_voice_tap_and_mishearing():
    for g in [f"G{i}" for i in range(1, 8)]:
        tags = [set(s.get("tags", [])) for s in SCENARIOS if s.get("golden") == g]
        assert any("voice" in t and "mishearing" not in t for t in tags), f"{g}: no voice scenario"
        assert any("tap_only" in t for t in tags), f"{g}: no tap-only scenario"
        assert any("mishearing" in t for t in tags), f"{g}: no mishearing variant"


def test_sensitive_number_at_each_step():
    kinds = {ph for s in SCENARIOS for t in s.get("turns", []) for ph in PLACEHOLDERS
             if any(ph in str(v) for v in t.values())}
    assert {"{AADHAAR}", "{ACCOUNT}", "{MOBILE}", "{OTP}"} <= kinds
    steps = {s["id"] for s in SCENARIOS if "sensitive" in s.get("tags", [])}
    assert {"SN_story_aadhaar", "SN_confirm_account", "SN_question_mobile", "SN_status_otp"} <= steps


def test_every_control_covered():
    controls = {t["control"] for s in SCENARIOS for t in s.get("turns", []) if "control" in t}
    spoken = {t["say"].strip().lower() for s in SCENARIOS for t in s.get("turns", []) if "say" in t}
    assert {"repeat", "back", "restart", "switch_lang"} <= controls, controls
    assert {"dobara", "wapas", "shuru se"} <= spoken


def _cause_ids() -> list[str]:
    if load_knowledge is None:  # knowledge module missing → docs/04 list
        return DOC04_CAUSES
    return [c.id for c in load_knowledge().causes]  # a load error is a real failure (knowledge-curator)


def test_knowledge_loads_and_matches_docs04():
    if load_knowledge is None:
        pytest.xfail("app.knowledge not built yet")
    ids = _cause_ids()
    assert sorted(ids) == sorted(DOC04_CAUSES), f"causes.yaml vs docs/04: extra {set(ids) - set(DOC04_CAUSES)}, missing {set(DOC04_CAUSES) - set(ids)}"


def test_every_cause_has_a_scenario():
    expected = {s.get("expect", {}).get("cause_id") for s in SCENARIOS}
    expected |= {c for s in SCENARIOS for c in s.get("expect", {}).get("causes", [])}
    missing = [c for c in _cause_ids() if c not in expected]
    unknown = [c for c in expected if c and c not in _cause_ids() and c not in DOC04_CAUSES]
    assert not missing, f"causes without a scenario: {missing}"
    assert not unknown, f"scenarios expect causes not in the taxonomy: {unknown}"


def test_raw_turns_validate_against_contract():
    """Literal turns must build valid TurnRequests (tiles resolved later, so a placeholder id is used)."""
    for s in SCENARIOS:
        for t in s.get("turns", []):
            if "kind" in t:
                payload = {k: v for k, v in t.items() if k not in ("expect", "optional_if_screen_not")}
            elif "control" in t:
                payload = {"kind": "control", "control": t["control"]}
            elif "say" in t:
                payload = {"kind": "speech", "text": t["say"], "confidence": t.get("confidence", 0.92)}
            elif "status" in t:
                payload = {"kind": "status_text", "text": t["status"]}
            elif "type" in t:
                payload = {"kind": "text", "text": t["type"]}
            else:
                continue
            TurnRequest(session_id="x", turn_id="x", seq=1, **payload)
        SessionCreateRequest(**s.get("session", {}))


def test_placeholders_have_no_long_digit_runs_in_yaml():
    text = SCENARIOS_PATH.read_text(encoding="utf-8")
    assert not re.search(r"\d(?:[\s-]?\d){8,}", text), "long digit run in scenarios.yaml; use a placeholder"


# ───────────────────────────── the scenario suite ─────────────────────────────

@pytest.fixture(scope="module")
def kn():
    return load_knowledge()


_missing = pytest.mark.usefixtures()   # the engine exists: an import error must FAIL, never skip silently


def test_engine_and_knowledge_import():
    assert ENGINE_IMPORT_ERROR is None, f"engine/knowledge failed to import: {ENGINE_IMPORT_ERROR}"


@_missing
@pytest.mark.parametrize("sc", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_scenario(sc, kn):
    res = run_scenario(sc, kn)
    detail = "\n  ".join(res.failures + [f"note: {n}" for n in res.notes])
    assert res.ok, f"{sc['id']} ({sc.get('title', '')}) failed [owner: dialogue-engineer unless noted]:\n  {detail}"
