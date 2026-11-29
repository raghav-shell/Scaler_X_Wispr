"""Keyless lexicon extractor (docs/03 §4.2, DECISIONS #12, #36, #39). Pure.

`extract(text, lexicon, now, question=None)` → `Extraction`: every phrase hit (longest
phrase first, a consumed span is never re-used by a shorter phrase), plus the facts the
state machine needs (scheme(s), symptom, single-value slots, bank_said tags, a generic
yes/no/unknown answer, a whole-utterance control, out-of-scope / off-topic tags, state,
bank names, since_months). Confidence: exact phrase 0.9, fuzzy 0.7 (DECISIONS #36).

The caller passes already-redacted text; markers are stripped here so the kept last-4
digits can never be read as a number.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from rapidfuzz import fuzz, process

from .normalize import normalize
from .numbers import parse_since_months
from .redact import strip_markers

EXACT = 0.9
FUZZY = 0.7
FUZZY_MIN_CHARS = 6
FUZZY_CUTOFF = 88

SCHEME_FAMILY = {
    "pension_oldage": "pension", "pension_widow": "pension", "pension_disability": "pension",
    "pension_unknown": "pension", "lpg": "lpg", "pm_kisan": "pm_kisan", "scholarship": "scholarship",
}
LPG_SYMPTOMS = {"lpg_full_price", "lpg_subsidy_missing", "lpg_booking_blocked"}
FUZZY_KINDS = {"scheme", "symptom", "slot", "bank_said", "state", "bank"}


@dataclass(frozen=True)
class Target:
    kind: str           # scheme | symptom | slot | qslot | bank_said | answer | hedge | control | oos | off_topic | state | bank | prev_cue
    key: str            # slot name / tag group ("" when not needed)
    value: str


@dataclass(frozen=True)
class Hit:
    target: Target
    phrase: str         # the normalised words that matched
    start: int          # token index
    end: int            # token index (exclusive)
    conf: float


@dataclass
class Extraction:
    tokens: list[str]
    hits: list[Hit] = field(default_factory=list)
    schemes: list[tuple[str, float, str]] = field(default_factory=list)     # (scheme, conf, phrase), text order, one per family
    symptom: tuple[str, float, str] | None = None
    slots: dict[str, tuple[str, float, str]] = field(default_factory=dict)
    qslot: tuple[str, float, str] | None = None                              # question-only phrase for the asked slot
    bank_said: list[tuple[str, str]] = field(default_factory=list)           # (tag, phrase)
    answer: tuple[str, float, str] | None = None
    hedged: bool = False
    control: str | None = None
    out_of_scope: str | None = None
    off_topic: bool = False
    state_code: str | None = None
    banks: list[str] = field(default_factory=list)
    previous_bank: str | None = None
    since_months: int | None = None
    fix: str | None = None
    make_slip: bool = False

    @property
    def scheme(self) -> tuple[str, float, str] | None:
        return self.schemes[0] if self.schemes else None

    @property
    def has_facts(self) -> bool:
        return bool(self.schemes or self.symptom or self.slots or self.bank_said or self.since_months)


# ───────────────────────────── lexicon compilation ─────────────────────────────

@dataclass
class Compiled:
    variants: dict[str, str]
    index: dict[str, list[tuple[tuple[str, ...], tuple[Target, ...]]]]      # first token → phrases
    fuzzy: dict[int, list[tuple[str, tuple[Target, ...]]]]                  # token count → (phrase, targets)
    fillers: frozenset[str]


_CACHE: list[tuple[Any, Compiled]] = []


def _phrases(val: Any) -> list[str]:
    if val is None:
        return []
    if isinstance(val, str):
        return [p.strip() for p in val.split("|") if p.strip()]
    if isinstance(val, list):
        return [str(p).strip() for p in val if str(p).strip()]
    raise ValueError(f"lexicon: expected phrases, got {type(val).__name__}")


def _yn(key: Any) -> str:
    if key is True:
        return "yes"
    if key is False:
        return "no"
    return str(key)


def _norm_toks(text: str, variants: dict[str, str]) -> tuple[str, ...]:
    return tuple(variants.get(t, t) for t in normalize(text).split())


def compile_lexicon(lex: dict) -> Compiled:
    for src, comp in _CACHE:
        if src is lex:
            return comp
    raw_var = lex.get("token_variants") or {}
    variants: dict[str, str] = {}
    for k, v in raw_var.items():
        nk, nv = normalize(str(k)), normalize(str(v))
        if nk and nv and nk != nv:
            variants[nk] = nv
    table: dict[tuple[str, ...], list[Target]] = {}

    def add(phrases: list[str], target: Target) -> None:
        for p in phrases:
            toks = _norm_toks(p, variants)
            if toks:
                lst = table.setdefault(toks, [])
                if target not in lst:
                    lst.append(target)

    for value, ph in (lex.get("scheme") or {}).items():
        add(_phrases(ph), Target("scheme", "scheme", str(value)))
    for value, ph in (lex.get("symptom") or {}).items():
        add(_phrases(ph), Target("symptom", "symptom", str(value)))
    for slot, values in (lex.get("slots") or {}).items():
        for value, ph in (values or {}).items():
            add(_phrases(ph), Target("slot", str(slot), _yn(value)))
    for slot, values in (lex.get("question_phrases") or {}).items():
        for value, ph in (values or {}).items():
            add(_phrases(ph), Target("qslot", str(slot), _yn(value)))
    for tag, ph in (lex.get("bank_said") or {}).items():
        add(_phrases(ph), Target("bank_said", "bank_said", str(tag)))
    for value, ph in (lex.get("answers") or {}).items():
        add(_phrases(ph), Target("answer", "answer", _yn(value)))
    add(_phrases(lex.get("hedges")), Target("hedge", "", "hedge"))
    for value, ph in (lex.get("controls") or {}).items():
        add(_phrases(ph), Target("control", "", str(value)))
    for tag, ph in (lex.get("out_of_scope") or {}).items():
        add(_phrases(ph), Target("oos", "", str(tag)))
    add(_phrases(lex.get("off_topic")), Target("off_topic", "", "off_topic"))
    for code, ph in (lex.get("states") or {}).items():
        add(_phrases(ph), Target("state", "", str(code)))
    for name, ph in (lex.get("banks") or {}).items():
        add(_phrases(ph), Target("bank", "", str(name)))
    add(_phrases(lex.get("previous_cues")), Target("prev_cue", "", "prev"))
    for value, ph in (lex.get("confirm_fix") or {}).items():
        add(_phrases(ph), Target("fix", "", str(value)))
    add(_phrases(lex.get("make_slip")), Target("make_slip", "", "make_slip"))

    index: dict[str, list[tuple[tuple[str, ...], tuple[Target, ...]]]] = {}
    fuzzy: dict[int, list[tuple[str, tuple[Target, ...]]]] = {}
    for toks, targets in table.items():
        index.setdefault(toks[0], []).append((toks, tuple(targets)))
        joined = " ".join(toks)
        fz = tuple(t for t in targets if t.kind in FUZZY_KINDS)
        if fz and len(joined.replace(" ", "")) >= FUZZY_MIN_CHARS and len(toks) <= 4:
            fuzzy.setdefault(len(toks), []).append((joined, fz))
    for lst in index.values():
        lst.sort(key=lambda e: -len(e[0]))
    fillers = frozenset(_norm_toks(" ".join(_phrases(lex.get("control_fillers"))), variants))
    comp = Compiled(variants, index, fuzzy, fillers)
    _CACHE.append((lex, comp))
    del _CACHE[:-4]
    return comp


# ───────────────────────────── matching ─────────────────────────────

def _match(toks: list[str], comp: Compiled, question: str | None) -> list[Hit]:
    cands: list[tuple[int, int, int, tuple[Target, ...], str]] = []     # (-chars, start, end, targets, phrase)
    for i, tok in enumerate(toks):
        for ptoks, targets in comp.index.get(tok, ()):
            n = len(ptoks)
            if tuple(toks[i:i + n]) == ptoks:
                if question is not None:
                    targets = tuple(t for t in targets if t.kind != "qslot" or t.key == question)
                else:
                    targets = tuple(t for t in targets if t.kind != "qslot")
                if targets:
                    phrase = " ".join(ptoks)
                    cands.append((-len(phrase), i, i + n, targets, phrase))
    cands.sort(key=lambda c: (c[0], c[1]))
    used = [False] * len(toks)
    hits: list[Hit] = []
    for _neg, s, e, targets, phrase in cands:
        if any(used[s:e]):
            continue
        for k in range(s, e):
            used[k] = True
        hits.extend(Hit(t, phrase, s, e, EXACT) for t in targets)
    # fuzzy pass over the words nothing matched (ASR misspellings)
    for n in sorted(comp.fuzzy, reverse=True):
        choices = comp.fuzzy[n]
        names = [c[0] for c in choices]
        for i in range(0, len(toks) - n + 1):
            if any(used[i:i + n]):
                continue
            window = " ".join(toks[i:i + n])
            if len(window.replace(" ", "")) < FUZZY_MIN_CHARS - 1 or any(t.isdigit() for t in toks[i:i + n]):
                continue
            best = process.extractOne(window, names, scorer=fuzz.ratio, score_cutoff=FUZZY_CUTOFF)
            if best is None:
                continue
            for k in range(i, i + n):
                used[k] = True
            hits.extend(Hit(t, best[0], i, i + n, FUZZY) for t in choices[best[2]][1])
    hits.sort(key=lambda h: (h.start, h.end))
    return hits


def _pick(cands: list[Hit]) -> Hit | None:
    """One value for a single-value slot: longest phrase, then the earliest."""
    if not cands:
        return None
    return sorted(cands, key=lambda h: (-len(h.phrase), h.start))[0]


def extract(text: str, lexicon: dict, now: datetime | None = None, question: str | None = None) -> Extraction:
    comp = compile_lexicon(lexicon)
    toks = [comp.variants.get(t, t) for t in normalize(strip_markers(text or "")).split()]
    ex = Extraction(tokens=toks)
    if not toks:
        return ex
    hits = _match(toks, comp, question)
    ex.hits = hits

    # schemes in text order; within one family keep the most specific (non-"unknown") one
    fam_best: dict[str, Hit] = {}
    fam_order: list[str] = []
    for h in hits:
        if h.target.kind != "scheme":
            continue
        fam = SCHEME_FAMILY.get(h.target.value, h.target.value)
        if fam not in fam_best:
            fam_order.append(fam)
            fam_best[fam] = h
        elif fam_best[fam].target.value.endswith("_unknown") and not h.target.value.endswith("_unknown"):
            fam_best[fam] = h
    ex.schemes = [(fam_best[f].target.value, fam_best[f].conf, fam_best[f].phrase) for f in fam_order]

    # symptom: only the part of the story before a second scheme belongs to the first problem
    cut = len(toks)
    if len(fam_order) > 1:
        second = fam_best[fam_order[1]]
        first_end = max(h.end for h in hits if h.target.kind == "scheme"
                        and SCHEME_FAMILY.get(h.target.value) == fam_order[0])
        cut = second.start if second.start >= first_end else len(toks)
    first_fam = fam_order[0] if fam_order else None
    sym_cands = [h for h in hits if h.target.kind == "symptom" and h.start < cut]
    if first_fam == "lpg":
        lpg = [h for h in sym_cands if h.target.value in LPG_SYMPTOMS]
        sym_cands = lpg or sym_cands
    elif first_fam is not None:
        sym_cands = [h for h in sym_cands if h.target.value not in LPG_SYMPTOMS]
    sym = _pick(sym_cands)
    if sym is not None:
        ex.symptom = (sym.target.value, sym.conf, sym.phrase)
        if first_fam is None and sym.target.value in LPG_SYMPTOMS:   # "poore daam" implies gas
            ex.schemes = [("lpg", FUZZY, sym.phrase)]

    by_slot: dict[str, list[Hit]] = {}
    for h in hits:
        if h.target.kind == "slot":
            by_slot.setdefault(h.target.key, []).append(h)
    for slot, lst in by_slot.items():
        best = _pick(lst)
        ex.slots[slot] = (best.target.value, best.conf, best.phrase)
    if any(h.target.kind == "hedge" for h in hits):      # "shayad sabki" → unsure (read back, DECISIONS #62)
        ex.slots = {k: (v, min(c, 0.6), p) for k, (v, c, p) in ex.slots.items()}
    q = _pick([h for h in hits if h.target.kind == "qslot"])
    if q is not None:
        ex.qslot = (q.target.value, 0.6 if any(h.target.kind == "hedge" for h in hits) else q.conf, q.phrase)

    seen: set[str] = set()
    for h in hits:
        if h.target.kind == "bank_said" and h.target.value not in seen:
            seen.add(h.target.value)
            ex.bank_said.append((h.target.value, h.phrase))

    ex.hedged = any(h.target.kind == "hedge" for h in hits)
    answers = [h for h in hits if h.target.kind == "answer"]
    unknown = [h for h in answers if h.target.value == "unknown"]
    if unknown:                                  # "nahi pata, shayad nahi" → unknown
        ex.answer = ("unknown", unknown[0].conf, unknown[0].phrase)
    elif answers:
        vals = {h.target.value for h in answers}
        if len(vals) == 1:
            a = answers[0]
            ex.answer = (a.target.value, 0.6 if ex.hedged else a.conf, a.phrase)
        else:                                    # "haan… nahi" → the last one said
            a = answers[-1]
            ex.answer = (a.target.value, 0.6, a.phrase)

    # a control only when the whole utterance is the command (+ fillers)
    ctrl = [h for h in hits if h.target.kind == "control"]
    if ctrl:
        covered = set()
        for h in ctrl:
            covered.update(range(h.start, h.end))
        rest = [t for i, t in enumerate(toks) if i not in covered and t not in comp.fillers]
        if not rest:
            ex.control = ctrl[0].target.value

    oos = [h for h in hits if h.target.kind == "oos"]
    if oos:
        ex.out_of_scope = oos[0].target.value
    ex.off_topic = any(h.target.kind == "off_topic" for h in hits)
    st = [h for h in hits if h.target.kind == "state"]
    if st:
        ex.state_code = st[0].target.value
    banks: list[str] = []
    for h in hits:
        if h.target.kind == "bank" and h.target.value not in banks:
            banks.append(h.target.value)
    ex.banks = banks
    if len(banks) >= 2:
        cue = [h for h in hits if h.target.kind == "prev_cue"]
        first_bank = next(h for h in hits if h.target.kind == "bank")
        if cue and cue[0].start <= first_bank.start + 3:
            ex.previous_bank = banks[0]
    ex.since_months = parse_since_months(toks, now)
    fx = [h for h in hits if h.target.kind == "fix"]
    if fx:
        ex.fix = sorted(fx, key=lambda h: (-len(h.phrase), h.start))[0].target.value
    ex.make_slip = any(h.target.kind == "make_slip" for h in hits)
    return ex
