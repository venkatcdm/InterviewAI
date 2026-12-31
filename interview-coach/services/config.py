import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

PLACEHOLDER = "YOUR_HF_TOKEN_HERE"
HF_ROUTER = "https://router.huggingface.co/v1"

DEFAULT_MODEL = "deepseek-ai/DeepSeek-V4.1-Flash"
DEFAULT_FALLBACK_MODEL = "moonshotai/Kimi-K3.1-Pro"
DEFAULT_STT_MODEL = "nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B"
DEFAULT_STT_FALLBACK_MODEL = "openai/whisper-large-v3-turbo"
DEFAULT_TTS_MODEL = "hexgrad/Kokoro-82M"
DEFAULT_TTS_VOICE = "am_michael"


def get(name: str, default: str = "") -> str:
    """Read a setting from env vars, then st.secrets. Empty or YOUR_* placeholder values count as unset."""
    value = os.environ.get(name)
    if value is None:
        try:
            import streamlit as st
            if name in st.secrets:
                value = str(st.secrets[name])
        except Exception:
            pass
    value = (value or "").strip()
    return default if not value or value.startswith("YOUR_") else value


def hf_token() -> str:
    return get("HF_TOKEN")


def hf_model() -> str:
    return get("HF_MODEL", DEFAULT_MODEL)


def hf_fallback_model() -> str:
    return get("HF_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL)


def hf_stt_model() -> str:
    return get("HF_STT_MODEL") or get("HF_WHISPER_MODEL", DEFAULT_STT_MODEL)


def hf_stt_fallback_model() -> str:
    return get("HF_STT_FALLBACK_MODEL", DEFAULT_STT_FALLBACK_MODEL)


def hf_tts_model() -> str:
    return get("HF_TTS_MODEL", DEFAULT_TTS_MODEL)


def hf_tts_voice() -> str:
    return get("HF_TTS_VOICE", DEFAULT_TTS_VOICE)


def supabase_url() -> str:
    return get("SUPABASE_URL")


def supabase_key() -> str:
    return get("SUPABASE_ANON_KEY")


def use_supabase() -> bool:
    return bool(supabase_url() and supabase_key())


def has_llm() -> bool:
    return bool(hf_token())
