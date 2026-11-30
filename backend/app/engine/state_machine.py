"""The conversation state machine (docs/08 — authoritative; docs/03 §3.3, §4.6). Pure.

    start(req, kn, now, session_id)                      -> (Session, TurnResponse)
    step(session, req, kn, now, new_ref, llm_slots=None) -> (Session, TurnResponse)

`step` never mutates its input, does no I/O and reads no clock or randomness: `now` and
`new_ref` are injected, so the same input always gives the same output.

Per turn: redact → (control?) → extract (lexicon ⊕ LLM slots, docs/03 §4.3) → state handler
→ response. Every user-facing text comes from `kn.prompts` or cause fields.

Step context lives in `Session.asked` (the current question is `asked[-1]`); markers that
are not diagnostic questions start with "x:" (`x:fix:since`, `x:contra:<slot>:<old>:<new>`,
`x:contra_done:<slot>`, `x:status`) and never count toward the 3-question limit.
"""

from __future__ import annotations

from datetime import datetime
from typing import Callable

from app.contracts import (
    ConfirmSummary, Control, Decision, Progress, Prompt, Screen, Session, SessionCreateRequest, Slots,
    State, Tile, TurnRequest, TurnResponse,
)

from . import audio
from .decide import (
    FALLBACK, OVERRIDE_SLOTS, STATE_SIDE, STATUS_MATCH, STATUS_READBACK, decide, decode_status, override_sure,
)
from .explain import build_explanation, form_cause_id, kn_text
from .extract_llm import merge as merge_llm
from .extract_rules import LPG_SYMPTOMS, SCHEME_FAMILY, Extraction, extract
from .lang_detect import OFFER_AFTER, detect_lang, next_streak
from .questions import BY_ID, SINCE_TILES, Question, diagnostic_asked, next_question
from .redact import redact_detail

MARK = "x:"
FIX_SINCE = "x:fix:since"
FIX_SCHEME = "x:fix:scheme"
STATUS_OFFERED = "x:status"
CHECK = "x:check:"           # read-back of an unsure hard-override fact: x:check:<slot> | x:check:status:<CAUSE_ID>
MAX_UNDO = 10
MAX_CONFIRM_LOOPS = 2
LOW_ASR = 0.6
CONTRA_CONF = 0.8
TILE_CONF = 1.0

STORY_TILES = ("scheme.pension", "scheme.lpg", "scheme.pm_kisan", "scheme.scholarship", "scheme.other")
SCHEME_TILES = ("scheme.pension_oldage", "scheme.pension_widow", "scheme.pension_disability", "scheme.lpg",
                "scheme.pm_kisan", "scheme.scholarship", "scheme.other")
SYMPTOM_TILES = {
    "pension": ("symptom.stopped", "symptom.never_started", "symptom.credited_cant_withdraw"),
    "lpg": ("symptom.lpg_full_price", "symptom.lpg_subsidy_missing", "symptom.lpg_booking_blocked"),
    "pm_kisan": ("symptom.stopped", "symptom.never_started", "symptom.credited_cant_withdraw"),
    "scholarship": ("symptom.stopped", "symptom.never_started", "symptom.credited_cant_withdraw"),
}
ICONS = {
    "yes": "check", "no": "x", "unknown": "circle-help", "scheme.pension": "old", "scheme.pension_oldage": "old",
    "scheme.pension_widow": "user", "scheme.pension_disability": "user", "scheme.lpg": "flame",
    "scheme.pm_kisan": "wheat", "scheme.scholarship": "book-open", "scheme.other": "circle-help",
    "symptom.stopped": "x", "symptom.never_started": "circle-help", "symptom.credited_cant_withdraw": "book-open",
    "symptom.lpg_full_price": "flame", "symptom.lpg_subsidy_missing": "landmark", "symptom.lpg_booking_blocked": "phone",
    "fix.scheme": "clipboard-list", "fix.since": "clipboard-list", "fix.all": "x",
    "others_affected.yes": "users", "others_affected.no": "user", "biometric_failed.finger": "id-card",
    "biometric_failed.face": "camera", "biometric_failed.no": "x", "bank_said.aadhaar": "id-card",
    "bank_said.kyc": "file-text", "bank_said.closed": "x", "bank_said.name": "user",
    "lpg_auth_done.yes": "check", "lpg_auth_done.no": "x", "lpg_auth_done.tried_failed": "smartphone",
    "status.no": "x", "make_slip": "printer", "replay": "mic", "another.yes": "check", "another.no": "x",
    "oos.tell": "old", "oos.done": "check", "restart": "check",
}
STATE_ICON = "map"
PRE_DECISION = {State.CONSENT, State.LISTEN_STORY, State.ASK_SCHEME, State.CONFIRM, State.CONFIRM_FIX,
                State.ASK_Q, State.CONTRADICTION, State.STATUS_TEXT, State.OUT_OF_SCOPE}
SHOW_DECISION = {State.EXPLAIN, State.SLIP, State.ANOTHER}
LANGS = ("hi", "en", "kn")
CONTROL_WORDS = {"repeat": Control.repeat, "back": Control.back, "restart": Control.restart, "skip": Control.skip}


# ───────────────────────────── small helpers ─────────────────────────────

def _family(scheme: str) -> str:
    return SCHEME_FAMILY.get(scheme, scheme)


def _p(kn, key: str, helper: bool = False):
    if helper and f"helper.{key}" in kn.prompts:
        return f"helper.{key}", kn.prompts[f"helper.{key}"]
    return key, kn.prompts[key]


def _prompt(kn, key: str, s: Session, helper_variant: bool = True) -> Prompt:
    k, t = _p(kn, key, helper_variant and s.helper_mode)
    return Prompt(key=key, text_hi=t.hi, text_en=t.en, text_kn=kn_text(t), audio_sequence=audio.sequence([k], kn, s.lang))


def _tile_label(kn, tile_id: str):
    for key in (f"tile.{tile_id}", f"tile.{tile_id.split('.')[-1]}"):
        if key in kn.prompts:
            return kn.prompts[key]
    raise KeyError(f"no tile label for {tile_id}")


def _tile(kn, tile_id: str, label_key: str | None = None) -> Tile:
    lt = kn.prompts[label_key] if label_key else _tile_label(kn, tile_id)
    icon = ICONS.get(tile_id) or (STATE_ICON if tile_id.startswith("state.") else
                                  ICONS.get(tile_id.split(".")[-1], "circle-help"))
    return Tile(id=tile_id, label_hi=lt.hi, label_en=lt.en, label_kn=kn_text(lt), icon=icon,
                audio_url=audio.tile_audio(tile_id, kn))


def _yes_no(kn) -> list[Tile]:
    return [_tile(kn, "yes", "tile.confirm_yes"), _tile(kn, "no", "tile.confirm_no")]


def _current_question(s: Session) -> str | None:
    for a in reversed(s.asked):
        if not a.startswith(MARK) or a.startswith("x:fix:") or a.startswith("x:contra:") or a.startswith(CHECK):
            return a
    return None


def _push(s: Session, snap) -> None:
    s.undo_stack.append(snap)
    del s.undo_stack[:-MAX_UNDO]


def _snapshot(s: Session):
    return (s.state, s.slots.model_copy(deep=True), list(s.asked))


def _set(slots: Slots, slot: str, value, conf: float) -> Slots:
    upd = {slot: value, "confidence": {**slots.confidence, slot: round(conf, 3)}}
    return slots.model_copy(update=upd)


def _is_default(value) -> bool:
    return value is None or value == "unknown" or value == []


# ───────────────────────────── confirm sentence ─────────────────────────────

def _since_key(n: int | None) -> str | None:
    if n is None:
        return None
    return f"frag.since.{n}" if 1 <= n <= 24 else "frag.since.many"


def _confirm_prompt(kn, s: Session, prefix: str | None = None) -> Prompt:
    sl = s.slots
    keys, his, ens, kns = [], [], [], []
    if prefix:
        k, t = _p(kn, prefix, s.helper_mode)
        keys.append(k)
        his.append(t.hi)
        ens.append(t.en)
        kns.append(kn_text(t))
    sk, st = _p(kn, f"frag.scheme.{sl.scheme}", s.helper_mode)
    tail = kn.prompts[f"frag.tail.{sl.symptom}"]
    since_key = _since_key(sl.since_months)
    since = kn.prompts[since_key] if since_key else None
    q = kn.prompts["confirm_q"]
    keys += [sk] + ([since_key] if since_key else []) + [f"frag.tail.{sl.symptom}", "confirm_q"]
    his.append(" ".join(x for x in (st.hi, since.hi if since else None, tail.hi, q.hi) if x))
    # Kannada keeps the Hindi order: [scheme] [since] [tail] [question]
    kns.append(" ".join(x for x in (kn_text(st), kn_text(since) if since else None, kn_text(tail), kn_text(q)) if x))
    en_core = " ".join(x for x in (st.en, tail.en, since.en if since else None) if x)
    ens.append(f"{en_core}. {q.en}")
    return Prompt(key="confirm", text_hi=" ".join(his), text_en=" ".join(ens), text_kn=" ".join(kns),
                  audio_sequence=audio.sequence(keys, kn, s.lang))


def _confirm_summary(s: Session) -> ConfirmSummary:
    low = [k for k in ("scheme", "symptom", "since_months")
           if not _is_default(getattr(s.slots, k)) and s.slots.confidence.get(k, 1.0) < CONTRA_CONF]
    return ConfirmSummary(scheme=s.slots.scheme, symptom=s.slots.symptom, since_months=s.slots.since_months,
                          low_confidence_slots=low)


# ───────────────────────────── rendering ─────────────────────────────

def _controls(s: Session) -> list[Control]:
    if s.state == State.CONSENT:
        return [Control.switch_lang]
    if s.state in (State.DONE, State.EXIT):
        return [Control.restart]
    out = [Control.repeat, Control.back, Control.restart, Control.switch_lang,
           Control.helper_off if s.helper_mode else Control.helper_on]
    if s.state in (State.ASK_Q, State.STATUS_TEXT, State.CONTRADICTION, State.EXPLAIN):
        out.append(Control.skip)
    return out


def _question_tiles(kn, q: Question) -> list[Tile]:
    return [_tile(kn, tid) for tid, _v in q.tiles]


def _contra_ctx(s: Session):
    for a in reversed(s.asked):
        if a.startswith("x:contra:"):
            _, _, slot, old, new = a.split(":", 4)
            return slot, old, new
    return None


def _default_view(s: Session, kn) -> tuple[Screen, Prompt, list[Tile], Progress]:
    st = s.state
    prog = Progress()
    if st == State.CONSENT:
        return Screen.consent, _prompt(kn, "consent", s, False), [
            _tile(kn, "yes", "consent_yes"), _tile(kn, "no", "consent_no")], prog
    if st == State.LISTEN_STORY:
        fam = _family(s.slots.scheme)
        if fam in SYMPTOM_TILES:
            key = "tell_queued" if s.slots.symptom == "unknown" and s.decision is None and s.ref is None and \
                s.undo_stack and s.undo_stack[-1][0] in (State.SLIP, State.ANOTHER) else "ask_symptom"
            return Screen.tell, _prompt(kn, key, s), [_tile(kn, t) for t in SYMPTOM_TILES[fam]], prog
        tiles = [_tile(kn, t) for t in STORY_TILES]
        if s.helper_mode:                       # state picker (DECISIONS #55): states with a known outage entry
            tiles += [_tile(kn, f"state.{code}") for code in _picker_states(kn)
                      if f"tile.state.{code}" in kn.prompts and s.slots.state_code != code]
        return Screen.tell, _prompt(kn, "greet" if not s.undo_stack else "tell", s), tiles, prog
    if st == State.ASK_SCHEME:
        return Screen.choose, _prompt(kn, "ask_scheme", s), [_tile(kn, t) for t in SCHEME_TILES], prog
    if st == State.CONFIRM:
        return Screen.confirm, _confirm_prompt(kn, s), _yes_no(kn), prog
    if st == State.CONFIRM_FIX:
        return Screen.choose, _prompt(kn, "confirm_what_wrong", s), \
            [_tile(kn, t) for t in ("fix.scheme", "fix.since", "fix.all")], prog
    if st == State.ASK_Q:
        cur = _current_question(s)
        if cur == FIX_SINCE:
            return Screen.question, _prompt(kn, "ask_since", s), [_tile(kn, t) for t, _ in SINCE_TILES], prog
        if cur.startswith(CHECK):
            return Screen.question, _check_prompt(kn, s, cur), _yes_no(kn), prog
        q = BY_ID[cur]
        prog = Progress(question_index=len(diagnostic_asked(_diag(s.asked))), question_max=3)
        return Screen.question, _prompt(kn, q.prompt_key, s), _question_tiles(kn, q), prog
    if st == State.CONTRADICTION:
        slot, old, new = _contra_ctx(s)
        return Screen.question, _prompt(kn, "contradiction", s), \
            [_tile(kn, f"{slot}.{old}"), _tile(kn, f"{slot}.{new}")], prog
    if st == State.STATUS_TEXT:
        return Screen.status_text, _prompt(kn, "status_ask", s), [_tile(kn, "status.no")], prog
    if st == State.EXPLAIN:
        return Screen.explanation, _prompt(kn, "explain_ready", s), \
            [_tile(kn, "make_slip"), _tile(kn, "replay")], prog
    if st == State.SLIP:
        return Screen.slip, _prompt(kn, "slip_ready", s), [_tile(kn, "another.yes"), _tile(kn, "another.no")], prog
    if st == State.ANOTHER:
        return Screen.info, _prompt(kn, "another_queued", s), [_tile(kn, "another.yes"), _tile(kn, "another.no")], prog
    if st == State.OUT_OF_SCOPE:
        return Screen.info, _prompt(kn, "out_of_scope", s), [_tile(kn, "oos.tell"), _tile(kn, "oos.done")], prog
    if st == State.DONE:
        return Screen.done, _prompt(kn, "done_followup", s), [_tile(kn, "restart")], prog
    return Screen.done, _prompt(kn, "exit", s), [_tile(kn, "restart")], prog   # EXIT


def _check_prompt(kn, s: Session, marker: str) -> Prompt:
    what = marker[len(CHECK):]
    if what.startswith("status:"):
        cid = what.split(":", 1)[1]
        string = _status_string(kn, cid, s)
        k, t = _p(kn, "check.status", s.helper_mode)
        return Prompt(key="check.status", text_hi=f"{t.hi} “{string}”?", text_en=f"{t.en} “{string}”?",
                      text_kn=f"{kn_text(t)} “{string}”?", audio_sequence=[])
    return _prompt(kn, f"check.{what}", s)


def _status_string(kn, cause_id: str, s: Session) -> str:
    """The cause's own status string that matched (a cause field, shown verbatim)."""
    for a in s.asked:
        if a.startswith(f"x:status_str:{cause_id}:"):
            return a.split(":", 3)[3]
    return kn.cause(cause_id).match.status_strings[0]


def _picker_states(kn) -> list[str]:
    return sorted({o.state for o in kn.outages})


def _diag(asked: list[str]) -> list[str]:
    return [a for a in asked if not a.startswith(MARK)]


def _combine(kn, s: Session, first_key: str, base: Prompt) -> Prompt:
    k, t = _p(kn, first_key, s.helper_mode)
    seq = audio.sequence([k], kn, s.lang)
    return Prompt(key=first_key, text_hi=f"{t.hi} {base.text_hi}", text_en=f"{t.en} {base.text_en}",
                  text_kn=f"{kn_text(t)} {base.text_kn or base.text_hi}",
                  audio_sequence=(seq + base.audio_sequence) if seq and base.audio_sequence else [])


def render(s: Session, kn, req: TurnRequest | None = None, prompt_key: str | None = None,
           prefix_key: str | None = None, sensitive: bool = False, transcript: str | None = None) -> TurnResponse:
    screen, prompt, options, prog = _default_view(s, kn)
    if s.lang == "kn":                      # Kannada tile clips (tiles/kn/<id>.mp3) when rendered
        options = [o.model_copy(update={"audio_url": audio.tile_audio(o.id, kn, "kn")}) for o in options]
    if prompt_key is not None:
        prompt = _prompt(kn, prompt_key, s)
    if prefix_key is not None:
        prompt = _combine(kn, s, prefix_key, prompt)
    show = s.state in SHOW_DECISION and s.decision is not None
    explanation = slip_url = form_url = esc_url = None
    if show:
        explanation = build_explanation(s.decision, s.slots, kn, s.id, s.lang)
        slip_url = f"/api/case/{s.id}/slip.pdf"
        if form_cause_id(s.decision, kn):
            form_url = f"/api/case/{s.id}/consent_form.pdf"
        if s.decision.cause_id == STATE_SIDE or s.decision.low_confidence:
            esc_url = f"/api/case/{s.id}/escalation.txt"
    return TurnResponse(
        session_id=s.id,
        turn_id=req.turn_id if req else None,
        seq=req.seq if req else s.last_seq,
        state=s.state,
        screen=screen,
        prompt=prompt,
        options=options,
        allow_voice=True,
        allow_typing=s.helper_mode,
        controls=_controls(s),
        progress=prog,
        transcript_redacted=transcript,
        sensitive_interrupt=sensitive,
        confirm=_confirm_summary(s) if s.state == State.CONFIRM else None,
        decision=s.decision if show else None,
        explanation=explanation,
        slip_url=slip_url,
        form_url=form_url,
        escalation_url=esc_url,
        queued_problem=s.slots.queued_schemes[0] if s.slots.queued_schemes else None,
        ref=s.ref if s.decision is not None else None,
        lang=s.lang,
    )


# ───────────────────────────── public API ─────────────────────────────

def start(req: SessionCreateRequest, kn, now: datetime, session_id: str) -> tuple[Session, TurnResponse]:
    s = Session(id=session_id, created_at=now, updated_at=now, lang=req.lang, helper_mode=req.helper_mode,
                channel=req.channel, state=State.CONSENT, slots=Slots(helper_mode=req.helper_mode),
                tester_tag=req.tester_tag, demo_script_id=req.demo_script_id)
    resp = render(s, kn)
    s.last_response = resp
    return s, resp


class _Turn:
    """One step's mutable working state (the input session is never touched)."""

    def __init__(self, session: Session, req: TurnRequest, kn, now: datetime, new_ref: Callable[[], str],
                 llm_slots: dict | None):
        self.s = session.model_copy(deep=True)
        self.s.updated_at = now
        self.req, self.kn, self.now, self.new_ref, self.llm = req, kn, now, new_ref, llm_slots
        self.prompt_key: str | None = None
        self.prefix_key: str | None = None
        self.sensitive = False
        self.transcript: str | None = None
        self.answered = False          # an answer was accepted (resets retries)
        self.lang_text: str | None = None   # redacted speech/text answer to feed the F16 language streak

    # ── outcome helpers ──
    def goto(self, state: State) -> None:
        if state != self.s.state:
            self.s.retries = 0
        self.s.state = state

    def respond(self) -> TurnResponse:
        return render(self.s, self.kn, self.req, self.prompt_key, self.prefix_key, self.sensitive, self.transcript)

    def retry(self) -> None:
        if self.sensitive:
            self.prompt_key = "sensitive"
            return
        self.s.retries += 1
        self.prompt_key = "retry_1" if self.s.retries == 1 else "retry_tiles"

    def conf(self, phrase_conf: float) -> float:
        c = self.req.confidence
        # 0.0 counts as "no confidence": Chrome on Android reports 0 for every result, which would
        # otherwise force a read-back on every answer
        if self.req.kind in ("text", "status_text") or self.req.stt_source == "typed" or not c:
            return phrase_conf
        return min(phrase_conf, c)

    # ── decision flow ──
    def decide_and_explain(self, d: Decision) -> None:
        d = d.model_copy(update={"questions_asked": _diag(self.s.asked)})
        self.s.decision = d
        if self.s.ref is None:
            self.s.ref = self.new_ref()
        self.goto(State.EXPLAIN)

    def proceed(self) -> None:
        """After confirm / an answer / status text: decide, ask, offer status text, or decide finally."""
        s, kn = self.s, self.kn
        for slot in OVERRIDE_SLOTS:
            if getattr(s.slots, slot) == "yes" and not override_sure(s.slots, slot) and f"{CHECK}{slot}" not in s.asked:
                s.asked.append(f"{CHECK}{slot}")
                s.state = State.ASK_Q
                s.retries = 0
                return
        d = decide(s.slots, kn, self.now, final=False)
        if d is not None:
            return self.decide_and_explain(d)
        if s.helper_mode and STATUS_OFFERED not in s.asked:
            s.asked.append(STATUS_OFFERED)
            return self.goto(State.STATUS_TEXT)
        q = next_question(s.slots, _diag(s.asked), kn, self.now)
        if q is not None:
            s.asked.append(q.id)
            s.state = State.ASK_Q
            s.retries = 0
            return
        d = decide(s.slots, kn, self.now, final=True)
        if d.low_confidence and STATUS_OFFERED not in s.asked:
            s.asked.append(STATUS_OFFERED)
            return self.goto(State.STATUS_TEXT)
        self.decide_and_explain(d)

    # ── slot application ──
    def apply_facts(self, ex: Extraction, story: bool, correction: bool = False) -> bool:
        """Merge extracted facts. Returns True if anything changed. In questions, a differing
        high-confidence value triggers CONTRADICTION (once per slot)."""
        s = self.s
        sl = s.slots
        changed = False
        delta = _delta(ex)
        if story and self.llm:
            delta = merge_llm(delta, self.llm)
        # scheme(s)
        for i, (scheme, pc) in enumerate(delta.get("_schemes", [])):
            fam = _family(scheme)
            if sl.scheme == "unknown":
                sl = _set(sl, "scheme", scheme, self.conf(pc))
                changed = True
            elif _family(sl.scheme) == fam:
                if (correction or sl.scheme.endswith("_unknown")) and not scheme.endswith("_unknown") and story:
                    sl = _set(sl, "scheme", scheme, self.conf(pc))
                    changed = True
            elif fam not in [_family(q) for q in sl.queued_schemes]:
                sl = sl.model_copy(update={"queued_schemes": [*sl.queued_schemes, scheme]})
                changed = True
                if story or i > 0:
                    self.prefix_key = self.prefix_key or "multi_problem"
        contra: tuple[str, str, str] | None = None
        for slot, item in delta.items():
            if slot.startswith("_"):
                continue
            value, pc = item
            if slot == "symptom" and sl.scheme != "unknown":
                if (value in LPG_SYMPTOMS) != (_family(sl.scheme) == "lpg"):
                    continue                     # symptom belongs to the queued problem
            if slot == "bank_said":
                new = [t for t in value if t not in sl.bank_said]
                if new:
                    sl = sl.model_copy(update={"bank_said": [*sl.bank_said, *new]})
                    changed = True
                continue
            cur = getattr(sl, slot)
            if cur == value:
                continue
            if (not story and not _is_default(cur) and sl.confidence.get(slot, 1.0) >= CONTRA_CONF
                    and f"x:contra_done:{slot}" not in s.asked and contra is None and slot != "since_months"):
                contra = (slot, str(cur), str(value))
                continue
            sl = _set(sl, slot, value, self.conf(pc))
            changed = True
        for k in ("state_code", "bank_name", "previous_bank"):
            v = delta.get(f"_{k}")
            if v and getattr(sl, k) != v:
                sl = sl.model_copy(update={k: v})
                changed = True
        s.slots = sl
        if contra is not None:
            slot, old, new = contra
            s.asked.append(f"x:contra:{slot}:{old}:{new}")
            self.goto(State.CONTRADICTION)
            changed = True
        return changed


def _slot_values(slot: str) -> tuple[str, ...]:
    from typing import get_args
    ann = Slots.model_fields[slot].annotation
    return tuple(a for a in get_args(ann) if isinstance(a, str))


def _llm_has_facts(llm: dict | None) -> bool:
    if not llm:
        return False
    from .extract_llm import parse_llm_reply
    return any(k != "confidence" for k in parse_llm_reply(llm))


def _delta(ex: Extraction) -> dict:
    d: dict = {"_schemes": [(sch, c) for sch, c, _ in ex.schemes]}
    if ex.symptom:
        d["symptom"] = (ex.symptom[0], ex.symptom[1])
    for slot, (v, c, _p) in ex.slots.items():
        d[slot] = (v, c)
    if ex.since_months is not None:
        d["since_months"] = (ex.since_months, 0.9)
    if ex.bank_said:
        d["bank_said"] = ([t for t, _ in ex.bank_said], 0.9)
    if ex.state_code:
        d["_state_code"] = ex.state_code
    if ex.banks:
        d["_bank_name"] = ex.banks[-1]
    if ex.previous_bank:
        d["_previous_bank"] = ex.previous_bank
    return d


# ───────────────────────────── controls ─────────────────────────────

def _restart(t: _Turn) -> None:
    s = t.s
    s.slots = Slots(helper_mode=s.helper_mode)
    s.asked, s.undo_stack, s.decision, s.ref = [], [], None, None
    s.prev_decision = s.prev_ref = None
    s.retries = s.confirm_loops = 0
    s.state = State.LISTEN_STORY
    t.prompt_key = "restart_confirm"


def _control(t: _Turn, ctrl: Control, lang: str | None = None) -> TurnResponse:
    s = t.s
    if ctrl == Control.repeat or (s.state == State.CONSENT and ctrl not in (Control.switch_lang,)) or \
            (s.state in (State.DONE, State.EXIT) and ctrl != Control.restart and ctrl != Control.switch_lang):
        last = s.last_response
        if last is None:
            return t.respond()
        return last.model_copy(update={"turn_id": t.req.turn_id, "seq": t.req.seq, "sensitive_interrupt": False,
                                       "transcript_redacted": t.transcript})
    if ctrl == Control.back:
        if not s.undo_stack:
            t.prompt_key = "nothing_to_undo"
            return t.respond()
        if s.undo_stack[-1][0] in (State.EXPLAIN, State.SLIP, State.ANOTHER) and s.decision is None:
            if s.prev_decision is None:
                # nothing to restore the old slip from: stay rather than show an empty slip
                t.prompt_key = "nothing_to_undo"
                return t.respond()
            # back from a new problem to the finished one: restore its decision and slip ref (#79)
            s.decision, s.ref, s.prev_decision, s.prev_ref = s.prev_decision, s.prev_ref, None, None
        state, slots, asked = s.undo_stack.pop()
        s.state, s.slots, s.asked = state, slots, asked
        s.retries = 0
        if state in PRE_DECISION:
            s.decision = None
            if state != State.OUT_OF_SCOPE:
                s.ref = None
        return t.respond()
    if ctrl == Control.restart:
        _restart(t)
        return t.respond()
    if ctrl == Control.switch_lang:
        # explicit target (TurnRequest.lang_target / spoken "Kannada"); else toggle: hi|kn → en, en → hi
        s.lang = lang or ("hi" if s.lang == "en" else "en")
        return t.respond()
    if ctrl in (Control.helper_on, Control.helper_off):
        s.helper_mode = ctrl == Control.helper_on
        s.slots = s.slots.model_copy(update={"helper_mode": s.helper_mode})
        return t.respond()
    if ctrl == Control.skip:
        snap = _snapshot(s)
        cur = _current_question(s) if s.state == State.ASK_Q else None
        if cur == FIX_SINCE:            # "skip" the date fix = keep it unknown, back to confirm
            _handle_since(t, None, Extraction(tokens=[], answer=("unknown", 1.0, "")))
        elif cur is not None and cur.startswith(CHECK):   # skipping a read-back = not confirmed
            _handle_check(t, cur, "no", None)
        elif cur is not None and cur in BY_ID:
            _answer_question(t, "unknown", 1.0)
        elif s.state == State.ASK_Q:
            return _control(t, Control.repeat)
        elif s.state == State.STATUS_TEXT:
            t.proceed()
        elif s.state == State.CONTRADICTION:
            _resolve_contradiction(t, None)
        elif s.state == State.EXPLAIN:
            t.goto(State.SLIP)
        else:
            return _control(t, Control.repeat)
        _push(s, snap)
        return t.respond()
    return t.respond()


# ───────────────────────────── per-state input handling ─────────────────────────────

def _tile_value(tile_id: str) -> tuple[str, str]:
    """"scheme.lpg" → ("scheme", "lpg"); "yes" → ("answer", "yes")."""
    if tile_id in ("yes", "no", "unknown"):
        return "answer", tile_id
    head, _, rest = tile_id.partition(".")
    return head, rest


def _new_problem(t: _Turn) -> None:
    s = t.s
    queued = list(s.slots.queued_schemes)
    keep = {k: getattr(s.slots, k) for k in ("helper_mode", "state_code", "bank_name", "previous_bank")}
    slots = Slots(**keep)
    if queued:
        slots = _set(slots, "scheme", queued.pop(0), 1.0).model_copy(update={"queued_schemes": queued})
    s.prev_decision, s.prev_ref = s.decision, s.ref   # Back returns to this slip (#79)
    s.slots, s.asked, s.decision, s.ref = slots, [], None, None
    s.confirm_loops = 0
    t.goto(State.LISTEN_STORY)
    if queued is not None and slots.scheme != "unknown":
        t.prompt_key = "tell_queued"


def _story_done(t: _Turn) -> None:
    """After a usable story: ask the scheme if missing, else confirm."""
    if t.s.slots.scheme == "unknown":
        t.goto(State.ASK_SCHEME)
    else:
        t.goto(State.CONFIRM)


def _handle_story(t: _Turn, ex: Extraction | None, tile: str | None) -> None:
    s = t.s
    if tile is not None:
        head, val = _tile_value(tile)
        if head == "scheme":
            if val == "other":
                s.slots = s.slots.model_copy(update={"out_of_scope_tag": "other"})
                return t.goto(State.OUT_OF_SCOPE)
            scheme = "pension_unknown" if val == "pension" else val
            s.slots = _set(s.slots, "scheme", scheme, TILE_CONF)
            t.answered = True
            if s.state == State.ASK_SCHEME:
                _after_scheme(t)
            return
        if head == "state" and val:
            s.slots = s.slots.model_copy(update={"state_code": val})
            t.answered = True
            return
        if head == "symptom" and s.state == State.LISTEN_STORY:
            if s.slots.scheme == "unknown" and val in LPG_SYMPTOMS:
                s.slots = _set(s.slots, "scheme", "lpg", TILE_CONF)
            s.slots = _set(s.slots, "symptom", val, TILE_CONF)
            t.answered = True
            return _story_done(t)
        return t.retry()
    assert ex is not None
    if ex.has_facts or _llm_has_facts(t.llm):
        t.apply_facts(ex, story=True)
        t.answered = True
        if s.state == State.ASK_SCHEME and s.slots.scheme != "unknown":
            return _after_scheme(t)
        if s.state == State.LISTEN_STORY and s.slots.scheme != "unknown" and s.slots.symptom == "unknown" \
                and not ex.symptom and not ex.slots and not ex.bank_said and ex.scheme:
            # only the scheme was said ("pension ki baat hai"): confirm anyway, the symptom question follows
            pass
        return _story_done(t)
    if ex.out_of_scope:
        s.slots = s.slots.model_copy(update={"out_of_scope_tag": ex.out_of_scope})
        return t.goto(State.OUT_OF_SCOPE)
    if ex.off_topic and not t.sensitive:
        t.prefix_key = "off_topic"
        return
    t.retry()


def _after_scheme(t: _Turn) -> None:
    s = t.s
    if FIX_SCHEME in s.asked:
        s.asked.remove(FIX_SCHEME)
    t.goto(State.CONFIRM)


def _handle_confirm(t: _Turn, answer: str | None, ex: Extraction | None) -> None:
    s = t.s
    if answer == "yes" or (answer is None and ex is not None and ex.make_slip):
        t.answered = True
        return t.proceed()
    if answer == "no":
        t.answered = True
        if ex is not None and ex.has_facts:          # "nahi, vidhwa pension hai" → fix just that, re-confirm
            t.apply_facts(ex, story=True, correction=True)
            s.confirm_loops += 1
            return t.goto(State.CONFIRM) if s.confirm_loops <= MAX_CONFIRM_LOOPS else t.proceed()
        s.confirm_loops += 1
        if s.confirm_loops > MAX_CONFIRM_LOOPS:
            return t.proceed()
        return t.goto(State.CONFIRM_FIX)
    if ex is not None and ex.has_facts:
        t.apply_facts(ex, story=True)
        t.answered = True
        return _story_done(t)
    if ex is not None and ex.off_topic:
        t.prefix_key = "off_topic"
        return
    t.retry()


def _handle_fix(t: _Turn, choice: str | None, ex: Extraction | None) -> None:
    s = t.s
    if choice == "scheme":
        s.slots = s.slots.model_copy(update={"scheme": "unknown", "confidence": {
            k: v for k, v in s.slots.confidence.items() if k != "scheme"}})
        s.asked.append(FIX_SCHEME)
        return t.goto(State.ASK_SCHEME)
    if choice == "since":
        s.slots = s.slots.model_copy(update={"since_months": None, "confidence": {
            k: v for k, v in s.slots.confidence.items() if k != "since_months"}})
        s.asked.append(FIX_SINCE)
        return t.goto(State.ASK_Q)
    if choice == "all":
        s.slots = Slots(helper_mode=s.helper_mode)
        s.asked = []
        t.prompt_key = "tell"
        return t.goto(State.LISTEN_STORY)
    if ex is not None and ex.has_facts:
        t.apply_facts(ex, story=True)
        return _story_done(t)
    t.retry()


def _handle_since(t: _Turn, tile: str | None, ex: Extraction | None) -> None:
    s = t.s
    months: int | None
    if tile is not None:
        vals = dict(SINCE_TILES)
        if tile not in vals:
            return t.retry()
        months = vals[tile]
    elif ex is not None and ex.since_months is not None:
        months = ex.since_months
    elif ex is not None and ex.answer and ex.answer[0] == "unknown":
        months = None
    else:
        return t.retry()
    if months is not None:
        s.slots = _set(s.slots, "since_months", months, TILE_CONF if tile else t.conf(0.9))
    if FIX_SINCE in s.asked:
        s.asked.remove(FIX_SINCE)
    t.answered = True
    t.goto(State.CONFIRM)


def _question_value(q: Question, ex: Extraction) -> tuple[str, float] | None:
    if ex.qslot is not None:
        return ex.qslot[0], ex.qslot[1]
    if q.slot == "symptom":
        if ex.symptom:
            v = ex.symptom[0]
            if q.id == "credited_cant_withdraw":
                return ("yes" if v == "credited_cant_withdraw" else "no"), ex.symptom[1]
            if v in q.values:
                return v, ex.symptom[1]
    elif q.slot == "bank_said":
        if ex.bank_said:
            return ex.bank_said[0][0], 0.9
    elif q.slot in ex.slots:
        v, c, _ = ex.slots[q.slot]
        return v, c
    if ex.answer:
        a, c = ex.answer[0], ex.answer[1]
        if a == "unknown":
            return "unknown", c
        if q.slot == "biometric_failed":
            return ("finger", 0.6) if a == "yes" else ("no", c)
        if q.slot in ("bank_said",) or q.id in ("symptom", "lpg_symptom"):
            return "unknown", c
        if a in q.values:
            return a, c
    return None


def _answer_question(t: _Turn, value: str, conf: float) -> None:
    s = t.s
    q = BY_ID[_current_question(s)]
    v = q.value_for(value)
    if q.slot == "bank_said":
        if v != "unknown" and v not in s.slots.bank_said:
            s.slots = s.slots.model_copy(update={"bank_said": [*s.slots.bank_said, v]})
    elif v != "unknown" or q.id != "credited_cant_withdraw":
        s.slots = _set(s.slots, q.slot, v, conf)
    t.answered = True
    t.proceed()


def _handle_question(t: _Turn, tile: str | None, ex: Extraction | None) -> None:
    s = t.s
    cur = _current_question(s)
    if cur == FIX_SINCE:
        return _handle_since(t, tile, ex)
    if cur.startswith(CHECK):
        return _handle_check(t, cur, tile, ex)
    q = BY_ID[cur]
    if tile is not None:
        vals = dict(q.tiles)
        for alias in (tile, f"{q.slot}.{tile}", f"{q.id}.{tile}"):   # short aliases: "finger", "tried_failed"
            if alias in vals:
                return _answer_question(t, vals[alias], TILE_CONF)
        raw = tile.split(".", 1)[1] if tile.startswith(f"{q.slot}.") else tile
        if q.slot not in ("symptom", "bank_said") and raw in _slot_values(q.slot):   # e.g. "both"
            return _answer_question(t, raw, TILE_CONF)
        return t.retry()
    assert ex is not None
    val = _question_value(q, ex)
    # other facts in the answer: second scheme → queue; differing facts → contradiction
    other = Extraction(tokens=ex.tokens, schemes=ex.schemes,
                       symptom=None if q.slot == "symptom" else ex.symptom,
                       slots={k: v for k, v in ex.slots.items() if k != q.slot},
                       bank_said=[] if q.slot == "bank_said" else ex.bank_said,
                       state_code=ex.state_code, banks=ex.banks, previous_bank=ex.previous_bank)
    if val is not None and q.slot == "symptom" and other.symptom is None:
        pass
    t.apply_facts(other, story=False)
    if s.state == State.CONTRADICTION:
        if val is not None:          # keep the answer; the contradiction is asked first
            _store_answer(s, q, val[0], t.conf(val[1]))
        return
    if val is not None:
        return _answer_question(t, val[0], t.conf(val[1]))
    if other.has_facts and (other.schemes or other.slots or other.bank_said or other.symptom):
        t.answered = True
        t.proceed() if not _question_still_open(s, q) else None
        return
    if ex.off_topic:
        t.prefix_key = "off_topic"
        return
    t.retry()


def _handle_check(t: _Turn, marker: str, tile: str | None, ex: Extraction | None) -> None:
    """Yes/no read-back of an unsure override fact or a 70–85 status match (DECISIONS #62)."""
    s = t.s
    ans = tile if tile in ("yes", "no") else (ex.answer[0] if ex is not None and ex.answer else None)
    if ans not in ("yes", "no"):
        return t.retry()
    what = marker[len(CHECK):]
    s.asked = [a for a in s.asked if a != marker and not a.startswith("x:status_str:")]
    s.asked.append(f"x:checked:{what}")
    if what.startswith("status:"):
        cid = what.split(":", 1)[1]
        if ans == "yes" and cid not in s.slots.status_text_tags:
            s.slots = s.slots.model_copy(update={"status_text_tags": [*s.slots.status_text_tags, cid]})
    else:
        s.slots = _set(s.slots, what, "yes" if ans == "yes" else "unknown", TILE_CONF)
    t.answered = True
    t.proceed()


def _store_answer(s: Session, q: Question, value: str, conf: float) -> None:
    v = q.value_for(value)
    if q.slot == "bank_said":
        if v != "unknown" and v not in s.slots.bank_said:
            s.slots = s.slots.model_copy(update={"bank_said": [*s.slots.bank_said, v]})
    elif v != "unknown":
        s.slots = _set(s.slots, q.slot, v, conf)


def _question_still_open(s: Session, q: Question) -> bool:
    v = getattr(s.slots, q.slot)
    return _is_default(v)


def _resolve_contradiction(t: _Turn, value: str | None) -> None:
    s = t.s
    ctx = _contra_ctx(s)
    if ctx is None:
        return t.proceed()
    slot, old, new = ctx
    s.asked = [a for a in s.asked if not a.startswith("x:contra:")]
    s.asked.append(f"x:contra_done:{slot}")
    chosen = value if value is not None else old
    s.slots = _set(s.slots, slot, chosen, TILE_CONF)
    t.answered = True
    cur = _current_question(s)
    if cur in BY_ID and _question_still_open(s, BY_ID[cur]) and BY_ID[cur].slot != slot:
        s.state = State.ASK_Q            # the pending question is asked again
        s.retries = 0
        return
    t.proceed()


def _handle_contradiction(t: _Turn, tile: str | None, ex: Extraction | None) -> None:
    slot, old, new = _contra_ctx(t.s)
    if tile is not None:
        head, val = tile.rsplit(".", 1) if "." in tile else ("", tile)
        if head == slot and val in (old, new):
            return _resolve_contradiction(t, val)
        return t.retry()
    assert ex is not None
    got = None
    if slot == "symptom" and ex.symptom:
        got = ex.symptom[0]
    elif slot in ex.slots:
        got = ex.slots[slot][0]
    if got in (old, new):
        return _resolve_contradiction(t, got)
    t.retry()


def _handle_status(t: _Turn, text: str | None, tile: str | None, ex: Extraction | None) -> None:
    s = t.s
    if STATUS_OFFERED not in s.asked:
        s.asked.append(STATUS_OFFERED)
    if tile is not None:
        if tile == "status.no":
            t.answered = True
            return t.proceed()
        return t.retry()
    matches = decode_status(text or "", t.kn, STATUS_READBACK) if text else []
    sure = [m for m in matches if m.score >= STATUS_MATCH]
    if matches and not sure:                     # 70–85: read the best one back first
        m = matches[0]
        s.asked.append(f"x:status_str:{m.cause_id}:{m.string}")
        s.asked.append(f"{CHECK}status:{m.cause_id}")
        t.answered = True
        s.state = State.ASK_Q
        s.retries = 0
        return
    matches = sure
    if matches:
        tags = list(s.slots.status_text_tags)
        for m in matches:
            if m.tag not in tags:
                tags.append(m.tag)
        s.slots = s.slots.model_copy(update={"status_text_tags": tags,
                                             "confidence": {**s.slots.confidence, "status_text_tags": 0.9}})
        t.answered = True
        return t.proceed()
    if ex is not None and (ex.bank_said or ex.slots):
        t.apply_facts(ex, story=True)
        t.answered = True
        return t.proceed()
    if t.sensitive:
        t.prompt_key = "sensitive"
        return
    if ex is not None and (ex.answer is not None and ex.answer[0] in ("no", "unknown")):
        t.answered = True
        return t.proceed()
    # unrecognised text: continue without it (docs/08 S4b)
    t.answered = True
    t.proceed()


def _handle_after(t: _Turn, answer: str | None, tile: str | None, ex: Extraction | None) -> None:
    s = t.s
    st = s.state
    if st == State.EXPLAIN:
        if tile == "make_slip" or answer == "yes" or (ex is not None and ex.make_slip):
            return t.goto(State.SLIP)
        if tile == "replay" or answer == "no":
            return
        return t.retry()
    yes = tile in ("another.yes", "oos.tell") or answer == "yes"
    no = tile in ("another.no", "oos.done") or answer == "no"
    if st in (State.SLIP, State.ANOTHER, State.OUT_OF_SCOPE):
        if yes:
            if st == State.OUT_OF_SCOPE:
                s.slots = Slots(helper_mode=s.helper_mode, state_code=s.slots.state_code)
                s.asked = []
                t.prompt_key = "tell"
                return t.goto(State.LISTEN_STORY)
            return _new_problem(t)
        if no:
            if st == State.SLIP and s.slots.queued_schemes:
                return t.goto(State.ANOTHER)
            return t.goto(State.DONE)
        if ex is not None and ex.has_facts and ex.schemes:
            if st == State.OUT_OF_SCOPE:
                s.slots = Slots(helper_mode=s.helper_mode, state_code=s.slots.state_code)
                s.asked = []
            else:
                _new_problem(t)
            t.prompt_key = None
            t.apply_facts(ex, story=True)
            return _story_done(t)
        return t.retry()
    if st in (State.DONE, State.EXIT):
        if tile == "restart":
            return _restart(t)
        return


def _answer_of(ex: Extraction | None) -> str | None:
    return ex.answer[0] if ex is not None and ex.answer else None


# ───────────────────────────── F16 language-switch offer (DECISIONS #72) ─────────────────────────────
# Not a question: it never enters `asked`, never counts toward the 3 questions and is not an undo
# step. State lives in Session.lang_* so the same input still gives the same output.

def _clear_offer(s: Session) -> None:
    """Drop a pending offer and the streak (an explicit control, restart or back ends the pattern)."""
    s.lang_offer = None
    s.lang_streak, s.lang_streak_lang = 0, None


def _offer_response(t: _Turn) -> TurnResponse:
    """The current screen's response with the offer prompt and yes/no tiles swapped in."""
    s, kn = t.s, t.kn
    base = render(s, kn, t.req, transcript=t.transcript)
    key = f"offer_lang.{s.lang_offer}"
    lt = kn.prompts[key]
    prompt = Prompt(key=key, text_hi=lt.hi, text_en=lt.en, text_kn=kn_text(lt),
                    audio_sequence=audio.sequence([key], kn, s.lang_offer))
    options = [_tile(kn, "yes"), _tile(kn, "no")]
    if s.lang == "kn":
        options = [o.model_copy(update={"audio_url": audio.tile_audio(o.id, kn, "kn")}) for o in options]
    return base.model_copy(update={"screen": Screen.info, "prompt": prompt, "options": options,
                                   "confirm": None, "progress": Progress()})


def _handle_offer(t: _Turn, tile: str | None, ex: Extraction | None) -> TurnResponse | None:
    """Answer to a pending offer. Returns the response, or None when the input is not an answer
    (the offer is dismissed without being declined and the input is processed normally)."""
    s, req = t.s, t.req
    ans = tile if tile in ("yes", "no") else (_answer_of(ex) if tile is None else None)
    low = req.kind == "speech" and bool(req.confidence) and 0 < req.confidence < LOW_ASR
    if ans in ("yes", "no") and not low:
        if ans == "yes":
            s.lang = s.lang_offer
        else:
            s.lang_offer_declined = True
        _clear_offer(s)
        return t.respond()                   # the current question again, in the (new) language
    if low:
        return _offer_response(t)            # could not hear the answer: ask the offer again
    _clear_offer(s)
    return None


def _offer_eligible(s: Session) -> bool:
    return (not s.helper_mode and not s.lang_offer_declined and s.lang_offer is None
            and s.state in PRE_DECISION and s.state != State.CONSENT)


def _maybe_offer(t: _Turn, resp: TurnResponse) -> TurnResponse:
    """Fold this answer into the language streak; offer to switch after OFFER_AFTER in a row."""
    s = t.s
    if t.lang_text is None or s.helper_mode or s.lang_offer_declined or s.lang_offer is not None:
        return resp
    s.lang_streak_lang, s.lang_streak = next_streak(s.lang_streak_lang, s.lang_streak, s.lang,
                                                    detect_lang(t.lang_text))
    if s.lang_streak >= OFFER_AFTER and s.lang_streak_lang in LANGS and _offer_eligible(s) and not t.sensitive:
        s.lang_offer = s.lang_streak_lang
        s.lang_streak, s.lang_streak_lang = 0, None
        return _offer_response(t)
    return resp


def step(session: Session, req: TurnRequest, kn, now: datetime, new_ref: Callable[[], str],
         llm_slots: dict | None = None) -> tuple[Session, TurnResponse]:
    t = _Turn(session, req, kn, now, new_ref, llm_slots)
    s = t.s
    resp = _maybe_offer(t, _step(t))
    s.last_response = resp
    return s, resp


def _step(t: _Turn) -> TurnResponse:
    s, req, kn = t.s, t.req, t.kn

    # 1. explicit controls
    if req.kind == "control":
        if req.control is None:
            return _control(t, Control.repeat)
        if req.control != Control.repeat:
            _clear_offer(s)
        return _control(t, req.control, req.lang_target if req.control == Control.switch_lang else None)

    # 2. keypad (phone channel): 1..n = n-th option, 0 = repeat, * = back, # = restart
    tile: str | None = None
    if req.kind == "dtmf":
        d = req.dtmf or ""
        if d == "0":
            return _control(t, Control.repeat)
        if d == "*":
            _clear_offer(s)
            return _control(t, Control.back)
        if d == "#":
            _clear_offer(s)
            return _control(t, Control.restart)
        opts = s.last_response.options if s.last_response else []
        if d.isdigit() and 1 <= int(d) <= len(opts):
            tile = opts[int(d) - 1].id
        else:
            return _control(t, Control.repeat)
    elif req.kind == "tile":
        tile = req.tile_id or ""

    # 3. text: redact first, always
    ex: Extraction | None = None
    text: str | None = None
    if tile is None:
        clean, kinds = redact_detail(req.text or "")
        t.sensitive = bool(kinds)
        t.transcript = clean
        text = clean
        q = _current_question(s) if s.state == State.ASK_Q else None
        ex = extract(clean, kn.lexicon, t.now, question=q if q in BY_ID else None)
        if ex.control is not None:
            c = ex.control
            if c.startswith("lang_") and c[5:] in LANGS:
                _clear_offer(s)
                return _control(t, Control.switch_lang, c[5:])
            if c not in CONTROL_WORDS:
                return _control(t, Control.repeat)
            if CONTROL_WORDS[c] != Control.repeat:
                _clear_offer(s)
            return _control(t, CONTROL_WORDS[c])
    if s.lang_offer is not None:                      # F16: yes/no to the language-switch offer
        offered = _handle_offer(t, tile, ex)
        if offered is not None:
            return offered
    if tile is None:
        if req.kind == "speech" and req.confidence and 0 < req.confidence < LOW_ASR and s.state != State.CONSENT:
            t.retry()
            return t.respond()
        if req.kind in ("speech", "text"):            # tiles, controls, keypad and status text are ignored
            t.lang_text = t.transcript

    snap = _snapshot(s)
    st = s.state
    answer = _answer_of(ex)
    if tile is not None and tile in ("yes", "no", "unknown"):
        answer = tile

    if st == State.CONSENT:
        if answer == "yes":
            t.goto(State.LISTEN_STORY)
            t.prompt_key = None
        elif answer == "no":
            t.goto(State.EXIT)
        else:
            t.retry()
        resp = t.respond()
        return resp                                   # consent is not undoable
    if st in (State.LISTEN_STORY, State.ASK_SCHEME):
        _handle_story(t, ex, tile)
    elif st == State.CONFIRM:
        _handle_confirm(t, answer, ex)
    elif st == State.CONFIRM_FIX:
        choice = tile.split(".", 1)[1] if tile and tile.startswith("fix.") else (ex.fix if ex else None)
        _handle_fix(t, choice, ex)
    elif st == State.ASK_Q:
        _handle_question(t, tile, ex)
    elif st == State.CONTRADICTION:
        _handle_contradiction(t, tile, ex)
    elif st == State.STATUS_TEXT:
        if tile is None and answer in ("no", "unknown") and not decode_status(text or "", kn, STATUS_READBACK) and \
                not (ex and (ex.bank_said or ex.slots)):
            _handle_status(t, None, "status.no", ex)
        else:
            _handle_status(t, text, tile, ex)
    else:
        _handle_after(t, answer, tile, ex)

    if t.sensitive and t.prompt_key is None and t.prefix_key is None and _snapshot_equal(snap, s):
        t.prompt_key = "sensitive"
    elif t.sensitive and t.prefix_key is None and t.prompt_key != "sensitive":
        # facts were also understood this turn: still SAY the warning first (CLAUDE.md §4),
        # then the next prompt ("पूरा नंबर मत बोलिए… आपकी पेंशन… सही है?")
        t.prefix_key = "sensitive"
    if not _snapshot_equal(snap, s):
        _push(s, snap)
    return t.respond()


def _snapshot_equal(snap, s: Session) -> bool:
    state, slots, asked = snap
    return state == s.state and slots == s.slots and asked == s.asked


__all__ = ["render", "start", "step"]
