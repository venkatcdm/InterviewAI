import pytest

from services import config, llm_client, speech_service
from services.models import Evaluation

MODEL_KEYS = ("HF_TOKEN", "HF_MODEL", "HF_FALLBACK_MODEL", "HF_STT_MODEL", "HF_WHISPER_MODEL",
              "HF_STT_FALLBACK_MODEL", "HF_TTS_MODEL", "HF_TTS_VOICE")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for k in MODEL_KEYS:
        monkeypatch.setenv(k, "")


class Resp:
    def __init__(self, payload=None, status=200, ctype="application/json", content=b"",
                 url="https://router.huggingface.co/v1/x"):
        self.payload, self.status_code, self.content, self.url = payload, status, content, url
        self.headers = {"content-type": ctype}
        self.ok = status < 400

    def json(self):
        return self.payload

    def raise_for_status(self):
        if not self.ok:
            raise llm_client.requests.HTTPError(str(self.status_code))


def test_defaults():
    assert config.hf_model() == "deepseek-ai/DeepSeek-V4.1-Flash"
    assert config.hf_fallback_model() == "moonshotai/Kimi-K3.1-Pro"
    assert config.hf_stt_model() == "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B"
    assert config.hf_stt_fallback_model() == "openai/whisper-large-v3-turbo"
    assert config.hf_tts_model() == "hexgrad/Kokoro-82M"
    assert config.hf_tts_voice() == "am_michael"
    assert llm_client.HF_CHAT_URL == config.HF_ROUTER + "/chat/completions"


def test_legacy_whisper_alias(monkeypatch):
    monkeypatch.setenv("HF_WHISPER_MODEL", "openai/whisper-large-v3")
    assert config.hf_stt_model() == "openai/whisper-large-v3"
    monkeypatch.setenv("HF_STT_MODEL", "custom/stt")
    assert config.hf_stt_model() == "custom/stt"


@pytest.mark.parametrize("value", ["", "   ", "YOUR_HF_TOKEN_HERE", "YOUR_HUGGINGFACE_TOKEN_HERE"])
def test_placeholders_are_unset(monkeypatch, value):
    monkeypatch.setenv("HF_TOKEN", value)
    monkeypatch.setenv("HF_MODEL", value or "YOUR_MODEL_HERE")
    assert not config.has_llm() and not speech_service.available()
    assert config.hf_model() == config.DEFAULT_MODEL
    assert llm_client.providers() == []


def test_response_format_rejected_retries_without_it(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    sent = []
    replies = iter([Resp({"error": "response_format unsupported"}, status=400),
                    Resp({"choices": [{"message": {"content": '{"clarity": 9, "accuracy": 9, "structure": 9, '
                                                              '"depth": 9}'}}]})])
    monkeypatch.setattr(llm_client.requests, "post", lambda url, **kw: sent.append(kw["json"].copy()) or next(replies))
    ev, name = llm_client.generate("p", "s", Evaluation)
    assert ev.overall == 9 and name == "DeepSeek-V4.1-Flash"
    assert sent[0]["response_format"] == {"type": "json_object"}
    assert "response_format" not in sent[1]


def test_transcription_request_shape(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    calls = []

    def post(url, **kw):
        calls.append((url, kw))
        return Resp({"text": "  hello world "})
    monkeypatch.setattr(speech_service.requests, "post", post)
    assert speech_service.transcribe(b"RIFF") == "hello world"
    url, kw = calls[0]
    assert url == "https://router.huggingface.co/v1/audio/transcriptions"
    assert kw["files"]["file"][0] == "answer.wav" and kw["files"]["file"][1] == b"RIFF"
    assert kw["data"] == {"model": "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B", "language": "en",
                          "response_format": "json"}
    assert kw["headers"]["Authorization"] == "Bearer hf_test"


def test_transcription_falls_back_to_second_model(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    models = []
    replies = iter([Resp(status=503), Resp({"text": "ok"})])
    monkeypatch.setattr(speech_service.requests, "post",
                        lambda url, **kw: models.append(kw["data"]["model"]) or next(replies))
    assert speech_service.transcribe(b"x") == "ok"
    assert models == ["nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B", "openai/whisper-large-v3-turbo"]


def test_transcription_blocked_network(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    monkeypatch.setattr(speech_service.requests, "post",
                        lambda url, **kw: Resp(ctype="text/html", url="https://proxy.corp/blocked"))
    with pytest.raises(speech_service.TranscriptionError, match="blocked"):
        speech_service.transcribe(b"x")


def test_tts_success(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    calls = []
    monkeypatch.setattr(speech_service.requests, "post",
                        lambda url, **kw: calls.append((url, kw)) or Resp(ctype="audio/mpeg", content=b"ID3mp3"))
    audio = speech_service.synthesize("Tell me about yourself.", config.hf_tts_model(), config.hf_tts_voice())
    assert audio == b"ID3mp3"
    url, kw = calls[0]
    assert url == "https://router.huggingface.co/v1/audio/speech"
    assert kw["json"] == {"model": "hexgrad/Kokoro-82M", "input": "Tell me about yourself.",
                          "voice": "am_michael", "response_format": "mp3"}


@pytest.mark.parametrize("resp", [Resp(status=500), Resp(ctype="text/html", url="https://proxy.corp/"),
                                  Resp(ctype="audio/mpeg", content=b"")])
def test_tts_failures_raise_speech_error(monkeypatch, resp):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    monkeypatch.setattr(speech_service.requests, "post", lambda url, **kw: resp)
    with pytest.raises(speech_service.SpeechError):
        speech_service.synthesize("hi", "m", "v")


def test_tts_without_token_raises():
    with pytest.raises(speech_service.SpeechError):
        speech_service.synthesize("hi", "m", "v")
