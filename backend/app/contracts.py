"""API contracts for the voice-first DBT payment assistant.

FROZEN in Phase 0 (docs/09 §5). Owned by the main session. Source: docs/03 §3.
Any change goes through the main session and is logged in docs/DECISIONS.md;
then run `scripts/gen_api_types.sh` so frontend/src/api/types.gen.ts stays in sync.

Privacy (CLAUDE.md §4): no field here may ever hold a full Aadhaar number,
bank account number, OTP, PIN or password. Text fields carry redacted text only.
"""

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# ───────────────────────────── shared literals ─────────────────────────────

Tri = Literal["yes", "no", "unknown"]
Lang = Literal["hi", "en", "kn"]  # kn added for F19 (DECISIONS #65, #66)
Channel = Literal["web", "phone"]

SchemeValue = Literal[
    "pension_oldage", "pension_widow", "pension_disability", "pension_unknown",
    "lpg", "pm_kisan", "scholarship", "unknown",
]
SymptomValue = Literal[
    "stopped", "never_started", "credited_cant_withdraw", "partial",
    "lpg_full_price", "lpg_subsidy_missing", "lpg_booking_blocked", "unknown",
]


class State(str, Enum):
    """Engine states (docs/08 §2, docs/03 §3.3)."""

    CONSENT = "consent"
    LISTEN_STORY = "listen_story"
    ASK_SCHEME = "ask_scheme"
    CONFIRM = "confirm"
    CONFIRM_FIX = "confirm_fix"
    ASK_Q = "ask_q"
    CONTRADICTION = "contradiction"
    STATUS_TEXT = "status_text"
    EXPLAIN = "explain"
    SLIP = "slip"
    ANOTHER = "another"
    OUT_OF_SCOPE = "out_of_scope"
    DONE = "done"
    EXIT = "exit"


class Screen(str, Enum):
    """What the frontend renders. The frontend chooses screens only from this."""

    consent = "consent"
    tell = "tell"
    choose = "choose"
    confirm = "confirm"
    question = "question"
    status_text = "status_text"
    explanation = "explanation"
    slip = "slip"
    info = "info"
    done = "done"


class Control(str, Enum):
    """Global controls (docs/08 §1.5). Also reachable by voice commands."""

    repeat = "repeat"
    back = "back"
    restart = "restart"
    switch_lang = "switch_lang"
    helper_on = "helper_on"
    helper_off = "helper_off"
    skip = "skip"


# ───────────────────────────── building blocks ─────────────────────────────

class Prompt(BaseModel):
    """A line the app speaks and shows. Text always comes from prompts.yaml or causes.yaml."""

    key: str = Field(description='prompts.yaml key, or a cause field key such as "cause.BANK_KYC_FROZEN.explain"')
    text_hi: str
    text_en: str
    text_kn: str | None = Field(default=None, description="Kannada (F19); filled for kn sessions, else may be empty")
    audio_sequence: list[str] = Field(
        default_factory=list,
        description="Pre-rendered clip URLs played in order (docs/03 §11). Empty → TTS fallback chain.",
    )
    speak: bool = True


class Tile(BaseModel):
    """A picture-button answer. Every question can be answered by tiles alone (F30)."""

    id: str = Field(description='Stable answer id, e.g. "symptom.never_started", "yes", "no", "unknown"')
    label_hi: str
    label_en: str
    label_kn: str | None = None
    icon: str
    audio_url: str | None = Field(default=None, description="Tile label clip, read aloud on long-press")


class Progress(BaseModel):
    question_index: int = Field(default=0, description="1-based while asking; 0 otherwise")
    question_max: int = 3


class ConfirmSummary(BaseModel):
    scheme: SchemeValue
    symptom: SymptomValue
    since_months: int | None = None
    low_confidence_slots: list[str] = Field(default_factory=list)


class RuleHit(BaseModel):
    """One line of the decision trace shown in "Why this answer?" (docs/03 §4.7)."""

    kind: Literal["requires", "supports", "contradicts", "override", "status", "outage"]
    cause_id: str
    slot: str | None = None
    value: str | None = None
    detail_en: str = Field(description="e.g. \"symptom = never_started (you said 'ek baar bhi nahi aaya')\"")
    source_id: str | None = None


class Alternative(BaseModel):
    cause_id: str
    confidence: float
    check_hi: str = Field(description="The question to ask at the counter (Hindi)")
    check_en: str
    check_kn: str | None = None


class Decision(BaseModel):
    """Chosen by the deterministic rule engine. No LLM ever sets cause_id."""

    cause_id: str
    confidence: float = Field(ge=0.0, le=1.0)
    low_confidence: bool
    alternatives: list[Alternative] = Field(default_factory=list)
    verified: bool
    hits: list[RuleHit] = Field(default_factory=list, description="The decision trace")
    questions_asked: list[str] = Field(default_factory=list)


class HelplineRef(BaseModel):
    id: str
    label_hi: str
    label_en: str
    label_kn: str | None = None
    verified: bool


class SourceRef(BaseModel):
    id: str
    title: str
    url: str | None = None


class Explanation(BaseModel):
    """Assembled from causes.yaml; nothing generated."""

    title_hi: str
    title_en: str
    title_kn: str | None = None
    explain: Prompt
    office_hi: str
    office_en: str
    office_kn: str | None = None
    no_bank_visit: bool = False
    ask: Prompt = Field(description="The counter sentence (Hindi)")
    ask_en: str = Field(description="The counter sentence for the clerk (English)")
    practice_audio_url: str | None = None
    documents: list[Tile] = Field(description="Icon + label per document to carry")
    helplines: list[HelplineRef] = Field(default_factory=list)
    sources: list[SourceRef] = Field(default_factory=list)
    last_verified: str
    warnings: list[str] = Field(default_factory=list, description='"unverified", "outage:<id>", "low_confidence"')
    form_id: str | None = None


# ───────────────────────────── slots and session (internal) ─────────────────────────────

class Slots(BaseModel):
    """Structured facts extracted from what the person said or tapped (docs/03 §3.6)."""

    scheme: SchemeValue = "unknown"
    symptom: SymptomValue = "unknown"
    since_months: int | None = None
    bank_said: list[str] = Field(
        default_factory=list,
        description="Normalised lexicon tags: aadhaar, kyc, npci, closed, name, dead, biometric…",
    )
    status_text_tags: list[str] = Field(default_factory=list, description="Tags decoded from portal/SMS text (tier 2)")
    life_cert_done: Tri = "unknown"
    biometric_failed: Literal["finger", "face", "both", "no", "unknown"] = "unknown"
    marked_dead_or_moved: Tri = "unknown"
    others_affected: Tri = "unknown"
    name_mismatch: Tri = "unknown"
    account_changed: Tri = "unknown"
    account_closed: Tri = "unknown"
    lpg_auth_done: Literal["yes", "no", "tried_failed", "unknown"] = "unknown"
    mobile_linked: Tri = "unknown"
    ekyc_done: Tri = "unknown"
    land_seeded: Tri = "unknown"
    confidence: dict[str, float] = Field(default_factory=dict, description="Per-slot confidence for confirm-back")
    helper_mode: bool = False
    # optional context, only from what the person said or the helper picked (docs/08)
    state_code: str | None = Field(default=None, description='Lowercase state name, e.g. "odisha"; used by outages.yaml (F26)')
    bank_name: str | None = Field(default=None, description="Consent-form pre-fill (F24), only if said")
    previous_bank: str | None = Field(default=None, description="Mapped-elsewhere case (F24), only if said")
    queued_schemes: list[str] = Field(default_factory=list, description="Second problem mentioned")
    out_of_scope_tag: str | None = Field(default=None, description='e.g. "ration" → OUT_OF_SCOPE')


# ───────────────────────────── requests ─────────────────────────────

class SessionCreateRequest(BaseModel):
    """POST /api/session"""

    model_config = ConfigDict(extra="forbid")

    lang: Lang = "hi"
    helper_mode: bool = False
    channel: Channel = "web"
    demo_script_id: str | None = None
    tester_tag: str | None = Field(default=None, max_length=32, description="From ?tester=T3; never a name")


class TurnRequest(BaseModel):
    """POST /api/turn — one user turn, from any input channel."""

    model_config = ConfigDict(extra="forbid")

    session_id: str
    turn_id: str = Field(description="Client UUID; the same id means the same turn (idempotent retry)")
    seq: int = Field(ge=0, description="Client counter; older than the session's → 409 stale_turn")
    kind: Literal["speech", "tile", "text", "status_text", "control", "dtmf"]
    text: str | None = Field(default=None, max_length=2000, description="Speech transcript or typed text (helpers only)")
    confidence: float | None = Field(default=None, ge=0.0, le=1.0, description="ASR confidence if available")
    stt_source: Literal["webspeech", "sarvam", "demo", "typed"] | None = None
    tile_id: str | None = None
    control: Control | None = None
    dtmf: str | None = Field(default=None, pattern=r"^[0-9*#]$", description="One keypad digit (phone channel, docs/07)")
    lang_target: Lang | None = Field(default=None, description="With control=switch_lang: the language to switch to (else hi↔en toggle)")


class TtsRequest(BaseModel):
    """POST /api/tts (only when SARVAM_API_KEY is set)."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(max_length=2500)
    lang: Lang = "hi"
    slow: bool = False


class OutcomeRequest(BaseModel):
    """POST /api/outcome — anonymous "Did it work?" (docs/08 S9)."""

    model_config = ConfigDict(extra="forbid")

    ref: str
    cause_id: str
    outcome: Literal["resolved", "not_resolved", "not_visited"]


# ───────────────────────────── responses ─────────────────────────────

class TurnResponse(BaseModel):
    """What every turn returns. The frontend renders `screen`; it holds no business rules."""

    session_id: str
    turn_id: str | None = None
    seq: int
    state: State
    screen: Screen
    prompt: Prompt
    options: list[Tile] = Field(default_factory=list, description="Tiles for this screen")
    allow_voice: bool = True
    allow_typing: bool = Field(default=False, description="True only in helper mode")
    controls: list[Control] = Field(default_factory=list, description="Which global controls are active")
    progress: Progress = Field(default_factory=Progress)
    transcript_redacted: str | None = None
    sensitive_interrupt: bool = False
    confirm: ConfirmSummary | None = None
    decision: Decision | None = None
    explanation: Explanation | None = None
    slip_url: str | None = None
    form_url: str | None = None
    escalation_url: str | None = None
    lang: Lang = Field(default="hi", description="Session language; the client shows text_<lang> first, English second")
    queued_problem: str | None = Field(default=None, description='Second scheme mentioned, offered at "another problem?"')
    ref: str | None = Field(default=None, description='Slip reference "HS-XXXXX", set once a decision is made')


class SttResult(BaseModel):
    """POST /api/stt response."""

    text: str = Field(description="Already redacted")
    confidence: float | None = None
    source: Literal["sarvam"] = "sarvam"
    sensitive_found: bool = False


class Providers(BaseModel):
    """GET /api/providers"""

    stt: Literal["browser", "sarvam", "demo"]
    tts: Literal["prerendered", "sarvam", "browser"]
    llm: Literal["lexicon", "sarvam", "gemini"]
    ocr: Literal["off", "sarvam", "gemini"]
    degraded: list[str] = Field(default_factory=list, description="Providers tripped by the circuit breaker")
    notes: list[str] = Field(default_factory=list, description='e.g. "SARVAM_API_KEY not set — using browser speech"')


class StatsBucket(BaseModel):
    """Aggregate counters only. Never transcripts, digits or personal data (docs/03 §14)."""

    sessions_started: int = 0
    sessions_completed: int = 0
    completion_rate: float = 0.0
    median_seconds_to_slip: float | None = None
    median_turns: float | None = None
    input_mode_share: dict[str, float] = Field(default_factory=dict, description="voice / tiles / typed")
    fallback_counts: dict[str, int] = Field(default_factory=dict)
    cause_distribution: dict[str, int] = Field(default_factory=dict)
    outcomes: dict[str, int] = Field(default_factory=dict)


class Stats(StatsBucket):
    """GET /api/stats"""

    by_tester_tag: dict[str, StatsBucket] = Field(default_factory=dict)
    scenario_results: dict[str, float | int | str] = Field(
        default_factory=dict,
        description="Last automated scenario run (scripts/run_scenarios.py): passed, total, cause_accuracy, golden_accuracy, run_at",
    )


class DemoTurn(BaseModel):
    """One scripted user turn; the client fills session_id, turn_id and seq and sends it to /api/turn."""

    kind: Literal["speech", "tile", "text", "status_text", "control", "dtmf"]
    text: str | None = None
    confidence: float | None = None
    stt_source: Literal["webspeech", "sarvam", "demo", "typed"] | None = "demo"
    tile_id: str | None = None
    control: Control | None = None
    dtmf: str | None = None
    caption_en: str | None = Field(default=None, description="Optional English caption shown while it plays")


class DemoScriptInfo(BaseModel):
    """GET /api/demo-scripts item (judge demo picker)."""

    id: str = Field(description='e.g. "G1"')
    title_hi: str
    title_en: str
    title_kn: str | None = None
    lang: Lang = Field(default="hi", description="Session language the demo starts in")
    description_en: str = ""
    expected_cause_id: str
    turns: list[DemoTurn] = Field(default_factory=list)
    turns_misheard: list[DemoTurn] = Field(
        default_factory=list, description='Variant for the "Simulate mishearing" toggle; empty if none'
    )


class Health(BaseModel):
    """GET /api/health"""

    ok: bool = True
    version: str
    knowledge_version: str


ErrorCode = Literal["session_not_found", "stale_turn", "rate_limited", "invalid_request", "internal"]


class ErrorDetail(BaseModel):
    code: ErrorCode
    prompt_key: str = Field(description="prompts.yaml key of the spoken message, e.g. network_lost")
    retryable: bool


class ErrorResponse(BaseModel):
    """The single error shape for every endpoint (docs/03 §3.1)."""

    error: ErrorDetail


# ───────────────────────────── internal session (not in the API) ─────────────────────────────

class Session(BaseModel):
    """Server-side session. Stored in memory (TTL) or SQLite; never sent to the client."""

    id: str
    created_at: datetime
    updated_at: datetime
    lang: Lang = "hi"
    helper_mode: bool = False
    channel: Channel = "web"
    state: State = State.CONSENT
    slots: Slots = Field(default_factory=Slots)
    asked: list[str] = Field(default_factory=list, description="Question slots already asked")
    retries: int = 0
    confirm_loops: int = 0
    undo_stack: list[tuple[State, Slots, list[str]]] = Field(
        default_factory=list, description='For the "back" control (max 10)'
    )
    decision: Decision | None = None
    ref: str | None = None
    last_turn_id: str | None = None
    last_seq: int = 0
    last_response: TurnResponse | None = None
    tester_tag: str | None = None
    demo_script_id: str | None = None
    # F16 language-switch offer (DECISIONS #72); engine-private, not part of any response
    lang_streak: int = 0
    lang_streak_lang: Lang | None = None
    lang_offer: Lang | None = Field(default=None, description="Target language of the pending switch offer")
    lang_offer_declined: bool = False
    # "Another problem → yes" keeps the finished problem's decision/ref so Back can return to its
    # slip (DECISIONS #79); engine-private, not part of any response
    prev_decision: Decision | None = None
    prev_ref: str | None = None


__all__ = [
    "Alternative", "Channel", "ConfirmSummary", "Control", "Decision", "DemoScriptInfo", "DemoTurn",
    "ErrorCode", "ErrorDetail", "ErrorResponse", "Explanation", "Health", "HelplineRef",
    "Lang", "OutcomeRequest", "Progress", "Prompt", "Providers", "RuleHit", "SchemeValue",
    "Screen", "Session", "SessionCreateRequest", "Slots", "SourceRef", "State", "Stats",
    "StatsBucket", "SttResult", "SymptomValue", "Tile", "Tri", "TtsRequest", "TurnRequest",
    "TurnResponse",
]
