import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

PLACEHOLDER = "YOUR_HUGGINGFACE_TOKEN_HERE"


def get(name: str, default: str = "") -> str:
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
    return get("HF_MODEL", "meta-llama/Llama-3.3-70B-Instruct")


def hf_fallback_model() -> str:
    return get("HF_FALLBACK_MODEL", "Qwen/Qwen2.5-72B-Instruct")


def hf_whisper_model() -> str:
    return get("HF_WHISPER_MODEL", "openai/whisper-large-v3")


def supabase_url() -> str:
    return get("SUPABASE_URL")


def supabase_key() -> str:
    return get("SUPABASE_ANON_KEY")


def use_supabase() -> bool:
    return bool(supabase_url() and supabase_key())


def has_llm() -> bool:
    return bool(hf_token())
