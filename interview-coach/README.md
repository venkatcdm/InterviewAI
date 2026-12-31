# InterviewAI - AI Interview Coach

Practise real interviews with an AI that **reads your resume, asks personalised questions, reads them aloud,
listens to your spoken answers, scores them against a rubric and tracks your progress**. Pure Python +
Streamlit, with every AI model hosted on **Hugging Face Inference Providers** (no local models, no GPUs, no Docker).

## Features

- **Resume-aware questions:** upload a PDF; questions target your own projects and skills.
- **8 roles x 3 levels:** Backend, Frontend, Full Stack, Data, ML, DevOps, QA, HR round.
- **Voice interview:** each question can be read aloud (Kokoro TTS); record your answer and it is transcribed
  (Nemotron Transcribe, Whisper fallback). You can edit the transcript before submitting.
- **Rubric scoring:** clarity, accuracy, structure and depth (1-10), plus strengths, missed points and an ideal answer.
- **Session report:** overall score, strongest topic, focus area and the top 3 things to improve.
- **Dashboard:** score trend, skill radar, score by topic and full history.
- **Robust AI layer:** primary + fallback LLM, JSON mode with automatic retry when a provider doesn't support it,
  Pydantic validation, and clear messages when a firewall blocks Hugging Face.
- **Works with zero setup:** without a token it runs in *demo mode* (question bank + heuristic scoring) on local SQLite.
- **Privacy:** passwords hashed (PBKDF2), Supabase Row Level Security and one-click "delete my data".

## Models

All models run on Hugging Face Inference Providers through the router `https://router.huggingface.co/v1`
using one `HF_TOKEN`. Each can be overridden in `secrets.toml` or as an environment variable.

| Task | Default model | Why it was chosen | Setting |
|---|---|---|---|
| Questions + rubric scoring (primary LLM) | `deepseek-ai/DeepSeek-V4.1-Flash` | #2 open model on leaderboards (Dec 2026); cheap, fast and reliable with structured JSON output | `HF_MODEL` |
| Fallback LLM | `moonshotai/Kimi-K3.1-Pro` | #1 open model; used automatically if the primary fails or returns invalid JSON | `HF_FALLBACK_MODEL` |
| Speech-to-text (answers) | `nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B` | Most accurate speech-to-text model on HF Inference Providers | `HF_STT_MODEL` (legacy alias: `HF_WHISPER_MODEL`) |
| Speech-to-text fallback | `openai/whisper-large-v3-turbo` | Fast, widely available, robust to accents | `HF_STT_FALLBACK_MODEL` |
| Text-to-speech (questions) | `hexgrad/Kokoro-82M` | Small, fast and natural-sounding | `HF_TTS_MODEL` |
| TTS voice | `am_michael` | Natural male interviewer voice (`af_heart` also works) | `HF_TTS_VOICE` |

Endpoints used: `POST /v1/chat/completions` (OpenAI-compatible, `response_format: json_object`),
`POST /v1/audio/transcriptions` (multipart `file`, `model`, `language=en`) and `POST /v1/audio/speech`
(`model`, `input`, `voice`, `response_format=mp3`).

If text-to-speech fails or no token is set, the "Listen" button falls back to the browser's built-in voice.
Generated audio is cached per question.

> **Billing:** Inference Providers usage is billed against your Hugging Face credits. Free accounts get a small
> monthly credit allowance; a PRO subscription includes more. A practice interview uses a handful of LLM calls
> plus one transcription per spoken answer and one TTS call per question you listen to.

## Architecture

```mermaid
flowchart LR
    U[Candidate in browser] --> UI[Streamlit app<br/>views/*]
    UI --> RP[resume_parser<br/>pypdf + skills]
    UI --> QG[question_gen]
    UI --> EV[evaluator]
    UI --> SP[speech_service]
    QG --> LLM[llm_client]
    EV --> LLM
    LLM -->|chat/completions| HF[(Hugging Face router<br/>Inference Providers)]
    SP -->|audio/transcriptions<br/>audio/speech| HF
    QG -. no token / blocked .-> DQ[Demo question bank]
    EV -. no token / blocked .-> DS[Heuristic scorer]
    UI --> ST[store]
    ST --> SB[(Supabase<br/>auth + Postgres + storage)]
    ST --> SQ[(Local SQLite<br/>data/app.db)]
```

## Setup

```powershell
cd interview-coach
python -m venv .venv
.venv\Scripts\activate                     # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .streamlit\secrets.toml.example .streamlit\secrets.toml   # macOS/Linux: cp
# edit .streamlit/secrets.toml - see "What to replace" below
streamlit run app.py
```

Open http://localhost:8501, create an account and start an interview. Use `samples/sample_resume.pdf` if you
don't have a resume handy.

## What to replace

Every placeholder looks like `YOUR_..._HERE`. Any value that is empty or starts with `YOUR_` is treated as not set.

| Placeholder in `.streamlit/secrets.toml` | Replace with | Required? |
|---|---|---|
| `HF_TOKEN = "YOUR_HF_TOKEN_HERE"` | A Hugging Face access token (starts with `hf_`). Create it at https://huggingface.co/settings/tokens as a **Fine-grained** token with the permission **"Make calls to Inference Providers"**. | Yes, for real AI (otherwise demo mode) |
| `SUPABASE_URL = "YOUR_SUPABASE_URL_HERE"` | Your Supabase project URL (Project Settings -> API). | Optional (otherwise local SQLite) |
| `SUPABASE_ANON_KEY = "YOUR_SUPABASE_ANON_KEY_HERE"` | Your Supabase `anon` public key (Project Settings -> API). | Optional, together with `SUPABASE_URL` |
| `HF_MODEL`, `HF_FALLBACK_MODEL`, `HF_STT_MODEL`, `HF_STT_FALLBACK_MODEL`, `HF_TTS_MODEL`, `HF_TTS_VOICE` | Already set to the defaults in the table above. Change only if you want a different hosted model or voice. | Optional |

Restart the app after editing. The sidebar shows the active model, voice status and storage backend.

## Demo mode

With no `HF_TOKEN` (or a placeholder), questions come from a built-in bank tailored to the resume skills and
answers are scored by key-point coverage and length. If a token is set but Hugging Face is unreachable (for
example a corporate proxy returns an HTML page), the app detects it, shows *"Hugging Face is blocked on this
network"* and falls back to demo mode. Voice answers then degrade to typing, and "Listen" uses the browser voice.

## Use Supabase instead of local SQLite (optional)

1. Create a project at https://supabase.com.
2. Open **SQL Editor** and run `supabase/schema.sql` (tables, Row Level Security, private `resumes` bucket).
3. For instant sign-up during demos, turn off **Authentication -> Providers -> Email -> Confirm email**.
4. Put `SUPABASE_URL` and `SUPABASE_ANON_KEY` in `secrets.toml`.

## Tests

```powershell
python -m pytest -q                                  # unit tests (mocked HTTP; no network needed)
streamlit run app.py --server.port 8599 --secrets.files .streamlit/secrets.toml.example   # demo-mode server
python samples/qa_flow.py http://localhost:8599/     # end-to-end browser run + screenshots (needs playwright)
```

The unit tests cover config defaults and placeholders, the legacy `HF_WHISPER_MODEL` alias, LLM fallback and the
`response_format` retry, transcription request shape and fallback model, TTS success/failure and the UI fallback
to the browser voice, network-block detection, scoring, resume parsing and storage.

## Deploy to Streamlit Community Cloud

1. Push the repo to GitHub. `secrets.toml` and `data/` are git-ignored.
2. Go to https://share.streamlit.io, choose **New app** and select `interview-coach/app.py`.
3. Open **Advanced settings -> Secrets** (or **App settings -> Secrets** later) and paste the contents of your
   `secrets.toml` with real values.
4. Deploy. On Streamlit Cloud the local SQLite file is wiped on restart, so use Supabase for a permanent deployment.

## Project structure

```
app.py                 Streamlit entry: auth gate, sidebar status, navigation
views/
  ui.py                design system: CSS, cards, score ring, stepper, TTS player, Plotly styling
  login.py setup.py interview.py dashboard.py
services/
  config.py            settings from env vars / st.secrets, model defaults, router URL
  llm_client.py        HF chat completions: primary -> fallback, JSON mode retry, extraction + validation
  speech_service.py    HF speech-to-text (with fallback) and text-to-speech
  question_gen.py      prompt + offline question bank
  evaluator.py         rubric prompt + offline scorer
  resume_parser.py     PDF text + skill extraction
  store.py             LocalStore (SQLite) / SupabaseStore: auth, sessions, answers, resumes
  models.py            Question / Evaluation schemas
supabase/schema.sql    tables, RLS policies, storage bucket
tests/                 pytest unit tests
samples/               sample resume, end-to-end browser script, screenshots
```

## Screenshots

| Login | New interview |
|---|---|
| ![Login](samples/shot_login.png) | ![Setup](samples/shot_setup.png) |

| Interview room | Feedback |
|---|---|
| ![Question](samples/shot_question.png) | ![Feedback](samples/shot_feedback.png) |

| Report | Dashboard |
|---|---|
| ![Report](samples/shot_report.png) | ![Dashboard](samples/shot_dashboard.png) |

## Author

Venkat Chidambaram - [GitHub](https://github.com/venkatcdm) · [LinkedIn](https://www.linkedin.com/in/venkat-chidambaram-95685a257/)
