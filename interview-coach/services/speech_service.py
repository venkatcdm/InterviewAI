import requests

from services import config, llm_client


class TranscriptionError(Exception):
    pass


def available() -> bool:
    return bool(config.hf_token())


def transcribe(audio_bytes: bytes) -> str:
    if not available():
        raise TranscriptionError("Voice transcription needs a free HF_TOKEN. Type your answer instead.")
    try:
        r = requests.post(
            f"https://router.huggingface.co/hf-inference/models/{config.hf_whisper_model()}",
            headers={"Authorization": f"Bearer {config.hf_token()}", "Content-Type": "audio/wav"},
            data=audio_bytes,
            timeout=120,
        )
        llm_client.check_response(r)
        return r.json().get("text", "").strip()
    except requests.RequestException as e:
        raise TranscriptionError(f"Transcription failed: {e}") from e
