"""Validated, read-only knowledge models (docs/PHASE1_INTERFACES.md §1, docs/03 §13).

OWNER: knowledge-curator. Other agents import these; change the shape only via the main session.

The YAML files use flat language keys (``title_hi``/``title_en``/``title_kn``, ``summary_hi``/...);
the ``before`` validators fold them into ``LocalText``. Kannada (``kn``, F19, DECISIONS #65/#66) is
optional everywhere: a missing value is ``None`` (consumers fall back to Hindi) and is reported by the
validator as a warning, never an error. Conditions are written in YAML as
one-key mappings (``{symptom: never_started}``); ``{status: X}`` refers to a tag from the
status-text decoder and becomes ``Condition(slot="status", value=X)``.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

_FROZEN = ConfigDict(frozen=True, extra="forbid")


def _fold_local(data: Any, *names: str) -> Any:
    """Turn ``{name}_hi`` / ``{name}_en`` / ``{name}_kn`` keys into ``{name: {hi, en, kn}}`` (on a copy).

    If ``{name}`` is already a mapping (e.g. ``office: {hi, en}``), a separate ``{name}_kn`` key is
    merged into it, so ``office: {hi, en}`` + ``office_kn: "..."`` works.
    """
    if not isinstance(data, dict):
        return data
    data = dict(data)
    for name in names:
        hi_key, en_key, kn_key = f"{name}_hi", f"{name}_en", f"{name}_kn"
        if hi_key in data or en_key in data:
            if name in data:
                raise ValueError(f"both '{name}' and '{hi_key}'/'{en_key}' given")
            data[name] = {"hi": data.pop(hi_key, None), "en": data.pop(en_key, None),
                          "kn": data.pop(kn_key, None)}
        elif kn_key in data:
            if not isinstance(data.get(name), dict):
                raise ValueError(f"'{kn_key}' given without '{name}' ({hi_key}/{en_key})")
            if data[name].get("kn") is not None:
                raise ValueError(f"both '{name}.kn' and '{kn_key}' given")
            data[name] = {**data[name], "kn": data.pop(kn_key)}
    return data


def _blank_to_none(v: Any) -> Any:
    """An empty/whitespace kn value counts as missing (falls back to Hindi; validator warns)."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    return v


def _yaml_scalar(value: Any) -> str:
    """YAML 1.1 reads bare yes/no as booleans; map them back to the slot strings."""
    if value is True:
        return "yes"
    if value is False:
        return "no"
    if value is None:
        raise ValueError("condition value is null")
    return str(value)


class LocalText(BaseModel):
    model_config = _FROZEN
    hi: str = Field(min_length=1)
    en: str = Field(min_length=1)
    kn: str | None = None  # Kannada (F19); None → show/speak Hindi instead

    _kn_blank = field_validator("kn", mode="before")(lambda cls, v: _blank_to_none(v))


class DocItem(BaseModel):
    model_config = _FROZEN
    id: str
    hi: str = Field(min_length=1)
    en: str = Field(min_length=1)
    kn: str | None = None  # Kannada label (F19); None → Hindi
    icon: str = Field(min_length=1)

    _kn_blank = field_validator("kn", mode="before")(lambda cls, v: _blank_to_none(v))


class Helpline(BaseModel):
    model_config = _FROZEN
    id: str
    hi: str = Field(min_length=1)
    en: str = Field(min_length=1)
    kn: str | None = None  # Kannada label (F19); None → Hindi
    verified: bool

    _kn_blank = field_validator("kn", mode="before")(lambda cls, v: _blank_to_none(v))


class Source(BaseModel):
    model_config = _FROZEN
    id: str
    title: str = Field(min_length=1)
    url: str | None = None


class Condition(BaseModel):
    """One ``{slot: value}`` test. ``slot == "status"`` means a decoded status-text tag."""

    model_config = _FROZEN
    slot: str
    value: str

    @model_validator(mode="before")
    @classmethod
    def _from_mapping(cls, data: Any) -> Any:
        if isinstance(data, dict) and set(data) != {"slot", "value"}:
            if len(data) != 1:
                raise ValueError(f"a condition must have exactly one key, got {data!r}")
            ((slot, value),) = data.items()
            return {"slot": str(slot), "value": _yaml_scalar(value)}
        return data


class Match(BaseModel):
    model_config = _FROZEN
    requires_any: list[Condition] = []
    supports: list[Condition] = []
    contradicts: list[Condition] = []
    status_strings: list[str] = []
    bank_said_tags: list[str] = []
    fallback: bool = False


class Cause(BaseModel):
    model_config = _FROZEN
    id: str
    schemes: list[str] = Field(min_length=1)  # globs: "pension_*", "*"
    title: LocalText
    explain: LocalText
    office: LocalText
    ask: LocalText
    check: LocalText | None = None  # counter question when shown as a low-confidence alternative
    documents: list[str]
    helplines: list[str] = []
    form: str | None = None
    match: Match
    expects: dict[str, str] = {}
    priority: int
    prior: float = Field(ge=0.0, le=1.0)
    sources: list[str] = Field(min_length=1)
    verified: bool
    last_verified: str

    @model_validator(mode="before")
    @classmethod
    def _fold(cls, data: Any) -> Any:
        data = _fold_local(data, "title", "explain", "office", "ask", "check")
        if isinstance(data, dict) and isinstance(data.get("expects"), dict):
            data["expects"] = {str(k): _yaml_scalar(v) for k, v in data["expects"].items()}
        return data


class Form(BaseModel):
    model_config = _FROZEN
    id: str
    title: LocalText
    template: str
    fields_blank_always: list[str]
    fields_prefill_if_said: list[str] = []
    fields_prefill: list[str] = []
    optional_lines: list[str] = []
    footer_en: str
    sources: list[str] = Field(min_length=1)
    verified: bool
    last_verified: str

    @model_validator(mode="before")
    @classmethod
    def _fold(cls, data: Any) -> Any:
        return _fold_local(data, "title")


class Outage(BaseModel):
    model_config = _FROZEN
    id: str
    state: str  # lowercase state name, e.g. "odisha" (same as Slots.state_code)
    schemes: list[str] = Field(min_length=1)
    since: str | None  # "YYYY-MM" (start month) when known
    summary: LocalText
    source: str
    status: Literal["active", "resolved"]
    last_verified: str

    @model_validator(mode="before")
    @classmethod
    def _fold(cls, data: Any) -> Any:
        return _fold_local(data, "summary")

    @field_validator("state")
    @classmethod
    def _lower(cls, v: str) -> str:
        if v != v.lower():
            raise ValueError("outage state must be a lowercase state name, e.g. 'odisha'")
        return v


class Knowledge(BaseModel):
    model_config = ConfigDict(frozen=True)

    version: str  # short sha256 of all data/*.yaml (same algorithm as /api/health)
    causes: list[Cause]  # sorted by priority ascending
    docs: dict[str, DocItem]
    helplines: dict[str, Helpline]
    sources: dict[str, Source]
    forms: dict[str, Form]
    outages: list[Outage]
    prompts: dict[str, LocalText]  # prompts.yaml, {productName}/{productNameHi} filled from brand.json
    lexicon: dict  # lexicon.yaml raw (schema owned by dialogue-engineer)
    demo_scripts: list[dict]  # demo_scripts.yaml raw (schema owned by dialogue-engineer)
    audio_clips: frozenset[str] = frozenset()  # e.g. "prompts/greet.mp3"; empty if no manifest

    def cause(self, cause_id: str) -> Cause:
        for c in self.causes:
            if c.id == cause_id:
                return c
        raise KeyError(f"unknown cause_id: {cause_id}")


__all__ = [
    "Cause", "Condition", "DocItem", "Form", "Helpline", "Knowledge", "LocalText",
    "Match", "Outage", "Source",
]
