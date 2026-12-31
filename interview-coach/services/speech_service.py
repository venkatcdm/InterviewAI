"""Speech-to-text and text-to-speech via Hugging Face Inference Providers (hosted only)."""
import requests

from services import config, llm_client

STT_URL = f"{config.HF_ROUTER}/audio/transcriptions"
TTS_URL = f"{config.HF_ROUTER}/audio/speech"


class TranscriptionError(Exception):
    pass


class SpeechError(Exception):
    pass


def available() -> bool:
    return bool(config.hf_token())


def _transcribe_with(model: str, audio_bytes: bytes) -> str:
    r = requests.post(
        STT_URL,
        headers=llm_client.auth_headers(),
        files={"file": ("answer.wav", audio_bytes, "audio/wav")},
        data={"model": model, "language": "en", "response_format": "json"},
        timeout=120,
    )
    llm_client.check_response(r)
    return r.json().get("text", "").strip()


def transcribe(audio_bytes: bytes) -> str:
    if not available():
        raise TranscriptionError("Voice transcription needs an HF_TOKEN. Type your answer instead.")
    errors = []
    for model in dict.fromkeys([config.hf_stt_model(), config.hf_stt_fallback_model()]):
        try:
            return _transcribe_with(model, audio_bytes)
        except llm_client.NetworkBlocked as e:
            raise TranscriptionError(f"{e} Type your answer instead.") from e
        except (requests.RequestException, ValueError) as e:
            errors.append(f"{llm_client.short_name(model)}: {e}")
    raise TranscriptionError("Transcription failed (" + "; ".join(errors) + "). Type your answer instead.")


def synthesize(text: str, model: str, voice: str) -> bytes:
    """Return MP3 bytes for text. Raises SpeechError on any failure."""
    if not available():
        raise SpeechError("No HF_TOKEN configured")
    try:
        r = requests.post(
            TTS_URL,
            headers=llm_client.auth_headers(),
            json={"model": model, "input": text, "voice": voice, "response_format": "mp3"},
            timeout=60,
        )
        ctype = r.headers.get("content-type", "")
        if r.ok and ("huggingface.co" not in r.url or "html" in ctype or "json" in ctype):
            raise SpeechError("Hugging Face returned no audio (network blocked or unexpected reply).")
        r.raise_for_status()
        if not r.content:
            raise SpeechError("Empty audio response")
        return r.content
    except requests.RequestException as e:
        raise SpeechError(str(e)) from e
