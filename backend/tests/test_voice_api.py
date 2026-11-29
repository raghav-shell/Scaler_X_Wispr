"""Voice API: /api/stt, /api/tts, /api/case/{id}/practice.mp3 and the Sarvam adapters.

Sarvam is never called: every HTTP call goes through httpx.MockTransport, ffmpeg is
either mocked out or run locally on a synthetic tone (skipped if ffmpeg is absent).
"""

from __future__ import annotations

import asyncio
import base64
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient

from app.api import stt as stt_api
from app.api import tts as tts_api
from app.config import Settings
from app.contracts import Decision, Session
from app.errors import install_error_handlers
from app.providers.base import BreakerRegistry
from app.providers.stt_base import STTError, build_stt
from app.providers.stt_none import NoSTT
from app.providers.stt_sarvam import SARVAM_STT_MODEL, SarvamSTT, convert_to_wav
from app.providers.tts_base import PACE_NORMAL, PACE_SLOW, TTSError, build_tts
from app.providers.tts_none import NoTTS
from app.providers.tts_sarvam import SARVAM_TTS_MODEL, SARVAM_TTS_SPEAKER, SarvamTTS, tts_payload
from app.store.sessions import make_store

FAKE_KEY = "test-key-not-real"
MP3 = b"ID3\x03\x00fake-mp3-bytes"
NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)


def make_app(settings: Settings, stt=None, tts=None, knowledge=None) -> FastAPI:
    app = FastAPI()
    app.state.settings = settings
    app.state.store = make_store(24, None)
    app.state.breakers = BreakerRegistry()
    app.state.knowledge = knowledge
    if stt is not None:
        app.state.stt = stt
    if tts is not None:
        app.state.tts = tts
    install_error_handlers(app)
    api = APIRouter(prefix="/api")
    api.include_router(stt_api.router)
    api.include_router(tts_api.router)
    app.include_router(api)
    return app


def no_key() -> Settings:
    return Settings()


def with_key() -> Settings:
    return Settings(sarvam_api_key=FAKE_KEY)


class Recorder:
    """httpx MockTransport handler that records requests."""

    def __init__(self, reply):
        self.reply = reply
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self.reply(request)


def stt_ok(text: str):
    return lambda r: httpx.Response(200, json={"request_id": "r1", "transcript": text, "language_code": "hi-IN"})


def tts_ok(_: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"request_id": "r2", "audios": [base64.b64encode(MP3).decode()]})


# ───────────────────────── provider selection ─────────────────────────

def test_build_from_env_only():
    assert isinstance(build_stt(no_key()), NoSTT)
    assert isinstance(build_tts(no_key()), NoTTS)
    assert isinstance(build_stt(with_key()), SarvamSTT)
    assert isinstance(build_tts(with_key()), SarvamTTS)


# ───────────────────────── no key: never a crash ─────────────────────────

def test_stt_without_key_is_error_shape():
    c = TestClient(make_app(no_key()))
    r = c.post("/api/stt", files={"file": ("a.webm", b"\x1a\x45\xdf\xa3abc", "audio/webm")})
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "invalid_request"
    assert r.headers["x-provider-note"] == "SARVAM_API_KEY not set"


def test_tts_without_key_is_error_shape():
    c = TestClient(make_app(no_key()))
    r = c.post("/api/tts", json={"text": "Namaste", "lang": "hi"})
    assert r.status_code == 404
    assert set(r.json()["error"]) == {"code", "prompt_key", "retryable"}
    assert r.headers["x-provider-note"] == "SARVAM_API_KEY not set"


def test_tts_rejects_unknown_fields():
    c = TestClient(make_app(no_key()))
    r = c.post("/api/tts", json={"text": "x", "voice": "other"})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "invalid_request"


# ───────────────────────── STT with a (mock) key ─────────────────────────

def test_stt_sarvam_request_and_redaction():
    rec = Recorder(stt_ok("mera khata 1234 5678 9012 hai aur pension nahi aayi"))
    prov = SarvamSTT(FAKE_KEY, transport=httpx.MockTransport(rec), convert=False)
    c = TestClient(make_app(with_key(), stt=prov))
    r = c.post("/api/stt", files={"file": ("a.webm", b"\x1a\x45\xdf\xa3voice", "audio/webm;codecs=opus")},
               data={"lang": "hi"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["source"] == "sarvam"
    assert body["confidence"] is None           # Saaras gives no ASR confidence (DECISIONS #36)
    assert body["sensitive_found"] is True
    assert "1234" not in body["text"] and "5678" not in body["text"]
    assert "pension" in body["text"]
    req = rec.requests[0]
    assert req.headers["api-subscription-key"] == FAKE_KEY
    raw = req.content.decode("latin-1")
    for field, value in (("model", SARVAM_STT_MODEL), ("mode", "codemix"), ("language_code", "hi-IN")):
        assert f'name="{field}"' in raw and value in raw
    assert 'filename="speech.webm"' in raw


def test_stt_otp_redacted():
    prov = SarvamSTT(FAKE_KEY, transport=httpx.MockTransport(stt_ok("OTP 482913 aaya")), convert=False)
    c = TestClient(make_app(with_key(), stt=prov))
    r = c.post("/api/stt", files={"file": ("a.webm", b"x" * 10, "audio/webm")})
    assert r.status_code == 200
    assert "482913" not in r.json()["text"] and r.json()["sensitive_found"] is True


def test_stt_rejects_empty_and_too_big():
    prov = SarvamSTT(FAKE_KEY, transport=httpx.MockTransport(stt_ok("x")), convert=False)
    c = TestClient(make_app(with_key(), stt=prov))
    assert c.post("/api/stt", files={"file": ("a.webm", b"", "audio/webm")}).status_code == 422
    big = b"\x00" * (2 * 1024 * 1024 + 10)
    assert c.post("/api/stt", files={"file": ("a.webm", big, "audio/webm")}).status_code == 422


@pytest.mark.parametrize("reply", [
    lambda r: httpx.Response(500, json={"error": "x"}),
    lambda r: httpx.Response(402, json={"error": {"code": "insufficient_quota_error"}}),
    lambda r: httpx.Response(200, text="not json"),
    lambda r: (_ for _ in ()).throw(httpx.ReadTimeout("slow")),
])
def test_stt_provider_failure_is_503_and_trips_breaker(reply):
    prov = SarvamSTT(FAKE_KEY, transport=httpx.MockTransport(reply), convert=False)
    app = make_app(with_key(), stt=prov)
    c = TestClient(app)
    for _ in range(3):
        r = c.post("/api/stt", files={"file": ("a.webm", b"abc", "audio/webm")})
        assert r.status_code == 503
        assert r.json()["error"] == {"code": "internal", "prompt_key": "network_lost", "retryable": True}
    assert "sarvam_stt" in app.state.breakers.degraded()


def test_stt_uses_converted_wav_when_ffmpeg_works(monkeypatch):
    rec = Recorder(stt_ok("pension band"))

    async def fake_convert(audio, content_type, ffmpeg=None, timeout_s=3.0):
        return b"RIFF" + b"\x00" * 100

    monkeypatch.setattr("app.providers.stt_sarvam.convert_to_wav", fake_convert)
    prov = SarvamSTT(FAKE_KEY, transport=httpx.MockTransport(rec))
    raw = asyncio.run(prov.transcribe(b"webmbytes", "audio/webm", "hi"))
    assert raw.text == "pension band"
    body = rec.requests[0].content.decode("latin-1")
    assert 'filename="speech.wav"' in body and "audio/wav" in body


def test_stt_falls_back_to_original_bytes_without_ffmpeg(monkeypatch):
    rec = Recorder(stt_ok("gas subsidy"))
    monkeypatch.setattr("app.providers.stt_sarvam.shutil.which", lambda _: None)
    prov = SarvamSTT(FAKE_KEY, transport=httpx.MockTransport(rec))
    raw = asyncio.run(prov.transcribe(b"mp4bytes", "audio/mp4", "hi"))
    assert raw.text == "gas subsidy"
    assert 'filename="speech.m4a"' in rec.requests[0].content.decode("latin-1")


def test_stt_empty_audio_raises():
    with pytest.raises(STTError):
        asyncio.run(SarvamSTT(FAKE_KEY, convert=False).transcribe(b"", "audio/webm"))


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_ffmpeg_webm_to_wav_and_temp_cleanup(tmp_path, monkeypatch):
    src = tmp_path / "tone.webm"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                    "-c:a", "libopus", str(src)], check=True)
    monkeypatch.setattr("tempfile.tempdir", str(tmp_path / "tmp"))
    (tmp_path / "tmp").mkdir()
    wav = asyncio.run(convert_to_wav(src.read_bytes(), "audio/webm;codecs=opus"))
    assert wav is not None and wav[:4] == b"RIFF"
    assert 25000 < len(wav) < 40000                 # ~1 s of 16 kHz mono 16-bit
    assert list((tmp_path / "tmp").iterdir()) == []  # temp files deleted


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_ffmpeg_garbage_returns_none():
    assert asyncio.run(convert_to_wav(b"not audio at all", "audio/webm")) is None


# ───────────────────────── TTS with a (mock) key ─────────────────────────

def test_tts_payload_matches_sarvam_reference():
    p = tts_payload("Namaste", "hi", slow=False)
    assert p["model"] == SARVAM_TTS_MODEL == "bulbul:v4-flash"
    assert p["speaker"] == SARVAM_TTS_SPEAKER
    assert p["output_audio_codec"] == "mp3"
    assert p["language_code"] == "hi-IN"
    assert p["pace"] == PACE_NORMAL
    assert tts_payload("x", "en", slow=True)["pace"] == PACE_SLOW
    assert tts_payload("x", "en")["language_code"] == "en-IN"


def test_tts_returns_mp3():
    rec = Recorder(tts_ok)
    c = TestClient(make_app(with_key(), tts=SarvamTTS(FAKE_KEY, transport=httpx.MockTransport(rec))))
    r = c.post("/api/tts", json={"text": "Aapki pension", "lang": "hi", "slow": True})
    assert r.status_code == 200
    assert r.headers["content-type"] == "audio/mpeg"
    assert r.content == MP3
    sent = json.loads(rec.requests[0].content)
    assert sent["pace"] == PACE_SLOW and sent["model"] == "bulbul:v4-flash"


def test_tts_redacts_before_sending():
    rec = Recorder(tts_ok)
    c = TestClient(make_app(with_key(), tts=SarvamTTS(FAKE_KEY, transport=httpx.MockTransport(rec))))
    c.post("/api/tts", json={"text": "number 9876 5432 1098 hai", "lang": "hi"})
    assert "9876" not in json.loads(rec.requests[0].content)["text"]


@pytest.mark.parametrize("reply", [
    lambda r: httpx.Response(400, json={"error": "bad speaker"}),
    lambda r: httpx.Response(200, json={"audios": []}),
    lambda r: httpx.Response(200, json={"audios": ["%%%not-base64"]}),
    lambda r: (_ for _ in ()).throw(httpx.ConnectError("down")),
])
def test_tts_failures_are_503(reply):
    c = TestClient(make_app(with_key(), tts=SarvamTTS(FAKE_KEY, transport=httpx.MockTransport(reply))))
    r = c.post("/api/tts", json={"text": "Namaste"})
    assert r.status_code == 503 and r.json()["error"]["code"] == "internal"


def test_tts_errors_carry_no_text():
    with pytest.raises(TTSError) as e:
        asyncio.run(SarvamTTS(FAKE_KEY, transport=httpx.MockTransport(
            lambda r: httpx.Response(500))).synthesize("secret words"))
    assert "secret" not in str(e.value)


# ───────────────────────── practice.mp3 ─────────────────────────

def _decided_session(app: FastAPI, cause_id: str = "BANK_KYC_FROZEN") -> str:
    s = Session(id="s-test-1", created_at=NOW, updated_at=NOW,
                decision=Decision(cause_id=cause_id, confidence=0.9, low_confidence=False, verified=True))
    app.state.store.put(s)
    return s.id


def _knowledge(ask_hi: str = "Mera KYC update kijiye"):
    cause = SimpleNamespace(ask=SimpleNamespace(hi=ask_hi, en="Please update my KYC"))
    return SimpleNamespace(cause=lambda cid: cause if cid == "BANK_KYC_FROZEN" else (_ for _ in ()).throw(KeyError(cid)))


def test_practice_unknown_session_404():
    c = TestClient(make_app(no_key()))
    r = c.get("/api/case/nope/practice.mp3")
    assert r.status_code == 404 and r.json()["error"]["code"] == "session_not_found"


def test_practice_prerendered_clip_wins(tmp_path, monkeypatch):
    d = tmp_path / "audio" / "causes" / "BANK_KYC_FROZEN"
    d.mkdir(parents=True)
    (d / "ask_slow.mp3").write_bytes(MP3)
    monkeypatch.setattr(tts_api, "AUDIO_DIRS", (tmp_path / "audio",))
    app = make_app(no_key())
    sid = _decided_session(app)
    r = TestClient(app).get(f"/api/case/{sid}/practice.mp3")
    assert r.status_code == 200 and r.content == MP3 and r.headers["content-type"] == "audio/mpeg"


def test_practice_falls_back_to_sarvam_slow_tts(tmp_path, monkeypatch):
    monkeypatch.setattr(tts_api, "AUDIO_DIRS", (tmp_path / "none",))
    rec = Recorder(tts_ok)
    app = make_app(with_key(), tts=SarvamTTS(FAKE_KEY, transport=httpx.MockTransport(rec)), knowledge=_knowledge())
    sid = _decided_session(app)
    c = TestClient(app)
    r = c.get(f"/api/case/{sid}/practice.mp3")
    assert r.status_code == 200 and r.content == MP3
    sent = json.loads(rec.requests[0].content)
    assert sent["pace"] == PACE_SLOW and sent["text"] == "Mera KYC update kijiye"
    c.get(f"/api/case/{sid}/practice.mp3")
    assert len(rec.requests) == 1                    # cached per cause


def test_practice_no_clip_no_key_is_404(tmp_path, monkeypatch):
    monkeypatch.setattr(tts_api, "AUDIO_DIRS", (tmp_path / "none",))
    app = make_app(no_key(), knowledge=_knowledge())
    sid = _decided_session(app)
    r = TestClient(app).get(f"/api/case/{sid}/practice.mp3")
    assert r.status_code == 404 and r.headers["x-provider-note"] == "SARVAM_API_KEY not set"


def test_practice_rejects_path_tricks(tmp_path, monkeypatch):
    monkeypatch.setattr(tts_api, "AUDIO_DIRS", (tmp_path,))
    app = make_app(no_key())
    sid = _decided_session(app, cause_id="../../etc")
    assert TestClient(app).get(f"/api/case/{sid}/practice.mp3").status_code == 404


def test_find_clip_stays_inside_root(tmp_path):
    (tmp_path / "secret.mp3").write_bytes(b"x")
    root = tmp_path / "audio"
    root.mkdir()
    assert tts_api.find_clip("../secret.mp3", (root,)) is None


def test_fallback_redaction():
    clean, found = stt_api._fallback_redact("aadhaar 2345-6789-0123 aur pin 4321")
    assert found and "2345" not in clean and "4321" not in clean and clean.endswith("XXXX")
    assert stt_api._fallback_redact("teen mahine se, 2024 mein") == ("teen mahine se, 2024 mein", False)


# ───────────────────────── scripts/render_prompts.py (no key, fake TTS) ─────────────────────────

def _render_module():
    import importlib.util
    path = Path(__file__).resolve().parents[2] / "scripts" / "render_prompts.py"
    spec = importlib.util.spec_from_file_location("render_prompts", path)
    mod = importlib.util.module_from_spec(spec)
    import sys
    sys.modules["render_prompts"] = mod   # dataclasses need the module registered
    spec.loader.exec_module(mod)
    return mod


def _data_dir(tmp_path: Path) -> Path:
    d = tmp_path / "data"
    d.mkdir()
    (d / "prompts.yaml").write_text(
        "greet: {hi: 'Namaste {productNameHi}', en: 'Hello {productName}'}\n"
        "confirm_dynamic: {hi: 'Aapki {scheme_hi} pension', en: 'Your {scheme_en}'}\n"
        "tile:\n  'yes': {hi: 'Haan', en: 'Yes'}\n  no: {hi: 'Nahi', en: 'No'}\n"
        "frag:\n  since:\n    '3': {hi: 'teen mahine', en: 'three months'}\n", encoding="utf-8")
    (d / "causes.yaml").write_text(
        "causes:\n- id: TEST_CAUSE\n  explain_hi: 'samjhaana'\n  office: {hi: 'bank', en: 'bank'}\n"
        "  ask_hi: 'kripya theek kijiye'\n", encoding="utf-8")
    return d


class FakeTTS:
    def __init__(self):
        self.calls = []

    async def synthesize(self, text, lang="hi", slow=False):
        self.calls.append((text, lang, slow))
        return MP3


def test_render_jobs_paths_and_skips(tmp_path):
    rp = _render_module()
    jobs, skipped = rp.build_jobs(_data_dir(tmp_path), None)
    rels = {j.rel: j for j in jobs}
    assert set(rels) == {"prompts/greet.mp3", "tiles/yes.mp3", "frag/since/3.mp3",
                         "causes/TEST_CAUSE/explain.mp3", "causes/TEST_CAUSE/office.mp3",
                         "causes/TEST_CAUSE/ask.mp3", "causes/TEST_CAUSE/ask_slow.mp3"}
    assert "{productNameHi}" not in rels["prompts/greet.mp3"].text       # brand filled
    assert rels["causes/TEST_CAUSE/ask_slow.mp3"].slow is True
    assert rels["causes/TEST_CAUSE/ask.mp3"].text_hash() != rels["causes/TEST_CAUSE/ask_slow.mp3"].text_hash()
    assert ("confirm_dynamic", "dynamic placeholder") in skipped


def test_render_dry_run_writes_nothing(tmp_path, monkeypatch, capsys):
    rp = _render_module()
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    out = tmp_path / "audio"
    assert rp.main(["--dry-run", "--no-client-lines", "--data", str(_data_dir(tmp_path)), "--out", str(out)]) == 0
    assert not out.exists()
    assert "7 new" in capsys.readouterr().out
    assert rp.main(["--no-client-lines", "--data", str(tmp_path / "data"), "--out", str(out)]) == 2   # no key → nothing rendered
    assert not out.exists()


def test_render_manifest_and_staleness(tmp_path):
    rp = _render_module()
    data, out = _data_dir(tmp_path), tmp_path / "audio"
    jobs, _ = rp.build_jobs(data, None)
    fake = FakeTTS()
    done, failed = asyncio.run(rp.render(jobs, out, rp.load_manifest(out), fake, gap_s=0))
    assert done == 7 and not failed
    assert ("kripya theek kijiye", "hi", True) in fake.calls
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert (out / "causes/TEST_CAUSE/ask_slow.mp3").read_bytes() == MP3
    # the knowledge loader reads exactly these clip paths
    from app.knowledge.loader import _audio_clips
    assert _audio_clips(out / "manifest.json") == frozenset(manifest["clips"])
    assert rp.main(["--check", "--no-client-lines", "--data", str(data), "--out", str(out)]) == 0
    # change a text → that one clip is stale
    (data / "prompts.yaml").write_text((data / "prompts.yaml").read_text(encoding="utf-8").replace(
        "'Haan'", "'Haan ji'"), encoding="utf-8")
    groups = rp.classify(rp.build_jobs(data, None)[0], out, rp.load_manifest(out))
    assert [j.rel for j in groups["stale"]] == ["tiles/yes.mp3"]
    assert rp.main(["--check", "--no-client-lines", "--data", str(data), "--out", str(out)]) == 1
    # a deleted file disappears from the manifest on the next write
    (out / "tiles/yes.mp3").unlink()
    rp.write_manifest(out, rp.load_manifest(out)["clips"])
    assert "tiles/yes.mp3" not in json.loads((out / "manifest.json").read_text(encoding="utf-8"))["clips"]


def test_render_survives_one_failure(tmp_path):
    rp = _render_module()
    jobs, _ = rp.build_jobs(_data_dir(tmp_path), None)

    class Flaky(FakeTTS):
        async def synthesize(self, text, lang="hi", slow=False):
            if text == "Haan":
                raise TTSError("boom")
            return MP3

    done, failed = asyncio.run(rp.render(jobs, tmp_path / "audio", {"clips": {}}, Flaky(), gap_s=0))
    assert done == 6 and len(failed) == 1 and failed[0].startswith("tiles/yes.mp3")


def test_render_real_data_dry_run_lists_every_cause():
    rp = _render_module()
    jobs, _ = rp.build_jobs()
    rels = {j.rel for j in jobs}
    for c in rp.read_causes(rp.DATA_DIR):
        assert f"causes/{c['id']}/ask_slow.mp3" in rels


def test_render_includes_client_lines(tmp_path):
    rp = _render_module()
    hi = tmp_path / "hi.json"
    hi.write_text(json.dumps({"say_mic_explain": "mic ki ijazat", "say_greet": "client copy", "title": "x"}),
                  encoding="utf-8")
    jobs, _ = rp.build_jobs(_data_dir(tmp_path), hi)
    by = {j.rel: j for j in jobs}
    assert by["prompts/mic_explain.mp3"].text == "mic ki ijazat"
    assert by["prompts/greet.mp3"].text != "client copy"          # prompts.yaml wins
    assert not any(j.rel.endswith("title.mp3") for j in jobs)


# ───────────────────────── total timeouts (docs/03 §12) ─────────────────────────

class _SlowTransport(httpx.AsyncBaseTransport):
    async def handle_async_request(self, request):
        await asyncio.sleep(5)
        return httpx.Response(200, json={})


def test_stt_total_timeout():
    prov = SarvamSTT(FAKE_KEY, transport=_SlowTransport(), timeout_s=0.2, convert=False)
    with pytest.raises(STTError):
        asyncio.run(prov.transcribe(b"abc", "audio/webm"))


def test_tts_total_timeout():
    with pytest.raises(TTSError):
        asyncio.run(SarvamTTS(FAKE_KEY, transport=_SlowTransport(), timeout_s=0.2).synthesize("Namaste"))


def test_default_timeouts_match_spec():
    from app.providers.stt_base import STT_TIMEOUT_S
    from app.providers.tts_base import TTS_TIMEOUT_S
    assert STT_TIMEOUT_S == 6.0 and TTS_TIMEOUT_S == 4.0


def test_render_path_rule_matches_engine():
    rp = _render_module()
    from app.engine.audio import clip_path_for_key
    for key in ("greet", "q.others_affected", "tile.yes", "frag.since.3", "helper.frag.scheme.lpg",
                "cause.BANK_KYC_FROZEN.ask_slow"):
        assert rp.clip_path_for_prompt(key) == clip_path_for_key(key) == rp._clip_path_fallback(key)
    assert rp.clip_path_for_prompt("../etc") is None
