# InterviewAI - AI Interview Coach

Practise real interviews with an AI that **reads your resume, asks personalised questions, reads them aloud,
transcribes your spoken answers, scores them against a rubric and tracks your progress**. Built with Python and
Streamlit; every AI model is hosted on **Hugging Face Inference Providers** (no local models).

The app lives in [`interview-coach/`](interview-coach/) - see its [README](interview-coach/README.md) for the
full guide (architecture, setup, tests, deployment).

![Interview room](interview-coach/samples/shot_question.png)

## Models (Hugging Face Inference Providers)

| Task | Default model | Setting |
|---|---|---|
| Questions + scoring | `deepseek-ai/DeepSeek-V4.1-Flash` | `HF_MODEL` |
| Fallback LLM | `moonshotai/Kimi-K3.1-Pro` | `HF_FALLBACK_MODEL` |
| Speech-to-text | `nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B` | `HF_STT_MODEL` |
| Speech-to-text fallback | `openai/whisper-large-v3-turbo` | `HF_STT_FALLBACK_MODEL` |
| Text-to-speech | `hexgrad/Kokoro-82M` (voice `am_michael`) | `HF_TTS_MODEL`, `HF_TTS_VOICE` |

Usage is billed against your Hugging Face credits (small free monthly allowance; PRO includes more). Without a
token the app runs in demo mode.

## Quick start

```powershell
cd interview-coach
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml
streamlit run app.py
```

## What to replace

In `interview-coach/.streamlit/secrets.toml`:

| Placeholder | Replace with |
|---|---|
| `YOUR_HF_TOKEN_HERE` | Hugging Face fine-grained token with **"Make calls to Inference Providers"** (https://huggingface.co/settings/tokens) |
| `YOUR_SUPABASE_URL_HERE` | Optional - Supabase project URL (otherwise local SQLite) |
| `YOUR_SUPABASE_ANON_KEY_HERE` | Optional - Supabase anon key |

## Repository layout

```
interview-coach/   the Streamlit app, tests, samples and screenshots
```

## Author

Venkat Chidambaram - [GitHub](https://github.com/venkatcdm) · [LinkedIn](https://www.linkedin.com/in/venkat-chidambaram-95685a257/)
