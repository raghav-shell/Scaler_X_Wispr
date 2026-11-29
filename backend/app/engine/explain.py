"""Explanation assembled from causes.yaml (docs/08 S6, docs/03 §4.7). Nothing generated:
every text is a cause field or a prompt. Pure."""

from __future__ import annotations

from app.contracts import Decision, Explanation, HelplineRef, Prompt, Slots, SourceRef, Tile

from .audio import sequence, tile_audio

STATE_SIDE = "STATE_SIDE_BLOCK"

# causes.yaml DOCS icon names → icon keys the frontend maps (interface-engineer list)
ICON_MAP = {"book": "book-open", "file": "file-text", "phone": "smartphone", "form": "clipboard-list"}


def kn_text(lt) -> str:
    """The Kannada text of a LocalText-like object (``.kn``), falling back to Hindi (DECISIONS #66)."""
    return getattr(lt, "kn", None) or lt.hi


def icon(name: str) -> str:
    return ICON_MAP.get(name, name)


def form_cause_id(decision: Decision, kn) -> str | None:
    """The cause whose form to print: the decided cause, or (low confidence) a form cause in the top 2."""
    cause = kn.cause(decision.cause_id)
    if cause.form:
        return cause.id
    if decision.low_confidence:
        # same rule as app.slip.render.form_for (DECISIONS #51): top 2 overall; for the fallback
        # cause the main cause is not a candidate, so the top 2 are the first two alternatives
        n = 2 if cause.match.fallback else 1
        for alt in decision.alternatives[:n]:
            try:
                if kn.cause(alt.cause_id).form:
                    return alt.cause_id
            except KeyError:
                continue
    return None


def build_explanation(decision: Decision, slots: Slots, kn, session_id: str, lang: str = "hi") -> Explanation:
    cause = kn.cause(decision.cause_id)
    cid = cause.id
    docs: list[Tile] = []
    for d in cause.documents:
        item = kn.docs.get(d)
        if item is None:
            continue
        docs.append(Tile(id=f"doc.{d}", label_hi=item.hi, label_en=item.en, label_kn=kn_text(item),
                         icon=icon(item.icon), audio_url=tile_audio(f"doc.{d}", kn, lang)))
    helplines = []
    for h in cause.helplines:
        item = kn.helplines.get(h)
        if item is not None:
            helplines.append(HelplineRef(id=item.id, label_hi=item.hi, label_en=item.en, label_kn=kn_text(item),
                                         verified=item.verified))
    helplines.sort(key=lambda h: not h.verified)          # verified first (docs/04 §2)
    sources = []
    for s in cause.sources:
        item = kn.sources.get(s)
        if item is not None:
            sources.append(SourceRef(id=item.id, title=item.title, url=item.url))
    warnings: list[str] = []
    if not cause.verified:
        warnings.append("unverified")
    if decision.low_confidence:
        warnings.append("low_confidence")
    for hit in decision.hits:
        if hit.kind == "outage" and hit.value:
            stale = hit.detail_en.startswith("Stale")
            warnings.append(f"{'outage_stale' if stale else 'outage'}:{hit.value}")
            if not stale and hit.source_id and hit.source_id in kn.sources and all(x.id != hit.source_id for x in sources):
                src = kn.sources[hit.source_id]
                sources.append(SourceRef(id=src.id, title=src.title, url=src.url))
    fcid = form_cause_id(decision, kn)
    return Explanation(
        title_hi=cause.title.hi,
        title_en=cause.title.en,
        title_kn=kn_text(cause.title),
        explain=Prompt(key=f"cause.{cid}.explain", text_hi=cause.explain.hi, text_en=cause.explain.en,
                       text_kn=kn_text(cause.explain), audio_sequence=sequence([f"cause.{cid}.explain"], kn, lang)),
        office_hi=cause.office.hi,
        office_en=cause.office.en,
        office_kn=kn_text(cause.office),
        no_bank_visit=cid == STATE_SIDE,
        # counter sentence: spoken in Hindi for hi/en sessions, in Kannada for kn sessions
        ask=Prompt(key=f"cause.{cid}.ask", text_hi=cause.ask.hi, text_en=cause.ask.en, text_kn=kn_text(cause.ask),
                   audio_sequence=sequence([f"cause.{cid}.ask"], kn, "kn" if lang == "kn" else "hi")),
        ask_en=cause.ask.en,
        practice_audio_url=f"/api/case/{session_id}/practice.mp3",
        documents=docs,
        helplines=helplines,
        sources=sources,
        last_verified=cause.last_verified,
        warnings=warnings,
        form_id=kn.cause(fcid).form if fcid else None,
    )
