# 🎤 AI Interview Coach

Practise real interviews with an AI that **reads your resume, asks personalised questions, listens to your
spoken answers, scores them, and tracks your progress**. 100% Python, 100% free tools.

## Features

- **Resume-aware questions:** upload a PDF; questions target your own projects and skills.
- **8 roles × 3 levels:** Backend, Frontend, Full Stack, Data, ML, DevOps, QA, HR round.
- **Voice interview:** questions are read aloud; record your answer and Whisper transcribes it.
- **Rubric scoring:** clarity, accuracy, structure, and depth (1–10), plus strengths, missed points, and an ideal answer.
- **Session report:** overall score, strongest and weakest topic, and the top 3 things to improve.
- **Dashboard:** score trend, skill radar, weakest topics, and full history.
- **Free open-source AI:** Hugging Face models (Llama 3.3 70B, automatic fallback to Qwen 2.5 72B), strict JSON validated with Pydantic.
- **Works with zero setup:** without keys it runs in *demo mode* (question bank + heuristic scoring) on local SQLite.
- **Privacy:** passwords hashed (PBKDF2), Supabase Row Level Security, and one-click "delete my data".

## Tech stack (all free)

| Layer | Tool |
|---|---|
| UI + backend | Streamlit |
| AI (primary / fallback) | Hugging Face Inference Providers: Llama 3.3 70B / Qwen 2.5 72B |
| Speech-to-text | Hugging Face Whisper large-v3 |
| Text-to-speech | Browser Speech Synthesis |
| Database + auth + files | Supabase (or local SQLite) |
| PDF parsing / charts | pypdf / Plotly |
| Hosting | Streamlit Community Cloud |

## Run locally

```bash
cd interview-coach
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501, create an account, and start an interview. Use `samples/sample_resume.pdf` if you
don't have a resume handy.

## Turn on real AI (free Hugging Face token)

1. Sign up at https://huggingface.co, then open https://huggingface.co/settings/tokens.
2. Create a **Fine-grained** token and tick **Make calls to Inference Providers**.
3. In `.streamlit/secrets.toml`, replace `YOUR_HUGGINGFACE_TOKEN_HERE` with your token (starts with `hf_`).
4. Restart the app. The sidebar dot turns green and shows the active models.

Free accounts get a monthly allowance of inference credits, which is plenty for practice and demos.
To use other models, change `HF_MODEL`, `HF_FALLBACK_MODEL`, or `HF_WHISPER_MODEL` in `secrets.toml`.

## Use Supabase instead of local SQLite (optional)

1. Create a free project at https://supabase.com.
2. Open **SQL Editor** and run `supabase/schema.sql` (tables, Row Level Security, private `resumes` bucket).
3. For instant sign-up during demos, turn off **Authentication → Providers → Email → Confirm email**.
4. Put `SUPABASE_URL` and `SUPABASE_ANON_KEY` (Project Settings → API) in `secrets.toml`.

## Deploy for free

1. Push this folder to a GitHub repo. `secrets.toml` and `data/` are git-ignored.
2. Go to https://share.streamlit.io, choose **New app**, and pick the repo with `app.py`.
3. Under **Advanced settings → Secrets**, paste the contents of your `secrets.toml`.
4. Deploy. You get a public URL to put on your resume.

> On Streamlit Cloud the local SQLite file is wiped on restart, so use Supabase for a permanent deployment.

## Tests

```bash
pytest                                     # unit tests (LLM fallback, scoring, parsing, storage)
python samples/qa_flow.py http://localhost:8501/   # end-to-end browser test (needs playwright)
```

## Project structure

```
docs/                  project PDF + its generator script
interview-coach/       the app; every path below is inside this folder
app.py                 Streamlit entry: auth gate + navigation
views/                 login, setup, interview room, dashboard, shared UI helpers
services/
  config.py            reads keys from env vars or st.secrets
  llm_client.py        Hugging Face primary -> fallback model, JSON extraction + Pydantic validation
  question_gen.py      prompt + offline question bank
  evaluator.py         rubric prompt + offline scorer
  speech_service.py    Hugging Face Whisper transcription
  resume_parser.py     PDF text + skill extraction
  store.py             LocalStore (SQLite) / SupabaseStore: auth, sessions, answers, resumes
  models.py            Question / Evaluation schemas
supabase/schema.sql    tables, RLS policies, storage bucket
tests/                 pytest unit tests
samples/               sample resume + end-to-end browser test
```

## How it works

1. **Setup:** the resume is parsed with pypdf and skills are detected; the role, level, and resume go into a prompt.
2. **Questions:** the LLM returns strict JSON (question, topic, difficulty, key points), validated by Pydantic.
3. **Answer:** the candidate speaks (`st.audio_input` → Hugging Face Whisper) or types.
4. **Evaluate:** the question, key points, answer, and rubric go to the LLM, which returns scores and feedback as JSON.
5. **Save:** every answer and session score is stored; the dashboard aggregates them with pandas and Plotly.

If an LLM call fails or returns invalid JSON, it is retried and then sent to the next provider. If none are
configured, the offline demo logic keeps the app usable.
