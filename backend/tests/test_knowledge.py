"""Knowledge loading + validation (owner: knowledge-curator)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from app.api.health import knowledge_version as health_version
from app.knowledge import Condition, Knowledge, KnowledgeError, load_knowledge
from app.knowledge.loader import DATA_DIR
from app.knowledge.validate import validate

SCENARIOS = Path(__file__).resolve().parent / "scenarios.yaml"


@pytest.fixture(scope="module")
def kn() -> Knowledge:
    return load_knowledge()


def test_loads_and_validates_without_errors(kn: Knowledge) -> None:
    issues = validate(kn, scenarios_path=SCENARIOS)
    errors = [str(i) for i in issues if i.level == "error"]
    assert errors == []


def test_version_matches_health(kn: Knowledge) -> None:
    assert kn.version == health_version.__wrapped__(DATA_DIR)


def test_causes_sorted_and_lookup(kn: Knowledge) -> None:
    prios = [c.priority for c in kn.causes]
    assert prios == sorted(prios)
    assert kn.causes[0].id == "STATE_SIDE_BLOCK"
    assert kn.cause("UNKNOWN_GENERAL_CHECK").match.fallback
    with pytest.raises(KeyError):
        kn.cause("NOPE")


def test_conditions_parsed(kn: Knowledge) -> None:
    c = kn.cause("AADHAAR_NOT_SEEDED_NPCI")
    assert Condition(slot="symptom", value="never_started") in c.match.requires_any
    assert Condition(slot="status", value="aadhaar_not_seeded") in c.match.requires_any
    assert c.form == "npci_seeding_consent" and c.form in kn.forms
    assert c.expects["others_affected"] == "no"


def test_brand_filled_in_prompts(kn: Knowledge) -> None:
    for lt in kn.prompts.values():
        assert "{productName" not in lt.hi and "{productName" not in lt.en


def test_no_jargon_or_placeholders_in_cause_text(kn: Knowledge) -> None:
    for c in kn.causes:
        for t in (c.title.hi, c.explain.hi, c.office.hi, c.ask.hi):
            assert "सीड" not in t and "मैपर" not in t and "seed" not in t.lower()
        assert "{" not in c.ask.en


def test_outages_have_sources(kn: Knowledge) -> None:
    for o in kn.outages:
        assert o.source in kn.sources
        assert o.last_verified


def test_models_are_frozen(kn: Knowledge) -> None:
    with pytest.raises(Exception):
        kn.causes[0].priority = 99  # type: ignore[misc]


def _copy_data(tmp_path: Path) -> Path:
    d = tmp_path / "data"
    shutil.copytree(DATA_DIR, d)
    return d


def test_unknown_document_id_fails(tmp_path: Path) -> None:
    d = _copy_data(tmp_path)
    p = d / "causes.yaml"
    p.write_text(p.read_text(encoding="utf-8").replace("documents: [pension_id]", "documents: [no_such_doc]"), encoding="utf-8")
    with pytest.raises(KnowledgeError, match="no_such_doc"):
        load_knowledge(d, audio_manifest=None)


def test_bad_slot_value_fails(tmp_path: Path) -> None:
    d = _copy_data(tmp_path)
    p = d / "causes.yaml"
    p.write_text(p.read_text(encoding="utf-8").replace("{life_cert_done: \"no\"}]", "{life_cert_done: maybe}]", 1), encoding="utf-8")
    with pytest.raises(KnowledgeError, match="life_cert_done"):
        load_knowledge(d, audio_manifest=None)


def test_lone_generic_status_string_fails(tmp_path: Path) -> None:
    d = _copy_data(tmp_path)
    p = d / "causes.yaml"
    p.write_text(p.read_text(encoding="utf-8").replace('"Land Seeding: No"]', '"Land Seeding: No", "dormant"]'), encoding="utf-8")
    with pytest.raises(KnowledgeError, match="lone generic"):
        load_knowledge(d, audio_manifest=None)


def test_audio_manifest_formats(tmp_path: Path) -> None:
    m = tmp_path / "manifest.json"
    m.write_text('{"clips": ["/audio/prompts/greet.mp3", {"path": "causes/X/explain.mp3"}]}', encoding="utf-8")
    kn = load_knowledge(audio_manifest=m)
    assert kn.audio_clips == frozenset({"prompts/greet.mp3", "causes/X/explain.mp3"})
    assert load_knowledge(audio_manifest=None).audio_clips == frozenset()


def test_every_non_fallback_cause_has_plain_check(kn: Knowledge) -> None:
    for c in kn.causes:
        if c.match.fallback:
            continue
        assert c.check is not None, c.id
        assert "NPCI" not in c.check.hi and "मैपर" not in c.check.hi and "सीड" not in c.check.hi


def test_question_prompts_exist(kn: Knowledge) -> None:
    from app.knowledge.validate import validate as _v

    missing = [str(i) for i in _v(kn) if "has no prompt 'q." in i.msg]
    assert missing == []
