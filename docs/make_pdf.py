from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.platypus import (
    PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

PRIMARY = colors.HexColor("#4F46E5")
DARK = colors.HexColor("#1E1B4B")
LIGHT = colors.HexColor("#EEF2FF")
ACCENT = colors.HexColor("#10B981")
WARN = colors.HexColor("#F59E0B")
GREY = colors.HexColor("#6B7280")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], textColor=PRIMARY, fontSize=20, spaceAfter=10)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], textColor=DARK, fontSize=14, spaceBefore=10, spaceAfter=6)
BODY = ParagraphStyle("Body", parent=ss["BodyText"], fontSize=10.5, leading=15)
BUL = ParagraphStyle("Bul", parent=BODY, leftIndent=14, bulletIndent=4)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=9.5, leading=12.5)
CELLB = ParagraphStyle("CellB", parent=CELL, textColor=colors.white, fontName="Helvetica-Bold")
CAP = ParagraphStyle("Cap", parent=BODY, alignment=TA_CENTER, textColor=GREY, fontSize=9)

W = A4[0] - 4 * cm


def p(t):
    return Paragraph(t, BODY)


def bullets(items):
    return [Paragraph(i, BUL, bulletText="\u2022") for i in items]


def table(rows, widths):
    data = [[Paragraph(c, CELLB) for c in rows[0]]]
    data += [[Paragraph(c, CELL) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C7D2FE")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def box(d, x, y, w, h, title, sub=None, fill=LIGHT, stroke=PRIMARY, tc=DARK):
    d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=fill, strokeColor=stroke, strokeWidth=1.2))
    ty = y + h / 2 + (4 if sub else -3)
    d.add(String(x + w / 2, ty, title, textAnchor="middle", fontName="Helvetica-Bold", fontSize=9, fillColor=tc))
    if sub:
        for i, s in enumerate(sub.split("\n")):
            d.add(String(x + w / 2, ty - 11 - i * 9, s, textAnchor="middle", fontName="Helvetica", fontSize=7, fillColor=GREY))


def arrow(d, x1, y1, x2, y2, label=None, color=DARK):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=1.2))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    s = 6
    d.add(Polygon([x2, y2,
                   x2 - s * math.cos(a - 0.4), y2 - s * math.sin(a - 0.4),
                   x2 - s * math.cos(a + 0.4), y2 - s * math.sin(a + 0.4)],
                  fillColor=color, strokeColor=color))
    if label:
        d.add(String((x1 + x2) / 2 + 3, (y1 + y2) / 2 + 3, label, fontName="Helvetica-Oblique", fontSize=7, fillColor=PRIMARY))


def layer_band(d, y, h, label, color):
    d.add(Rect(0, y, W, h, fillColor=color, strokeColor=None))
    d.add(String(6, y + h - 12, label, fontName="Helvetica-Bold", fontSize=8, fillColor=GREY))


def architecture():
    d = Drawing(W, 470)
    layer_band(d, 395, 70, "1. USER LAYER", colors.HexColor("#F5F3FF"))
    layer_band(d, 285, 100, "2. PRESENTATION + APP LAYER (Python / Streamlit)", colors.HexColor("#ECFDF5"))
    layer_band(d, 150, 125, "3. SERVICE LAYER (Python modules)", colors.HexColor("#EFF6FF"))
    layer_band(d, 0, 140, "4. EXTERNAL FREE SERVICES", colors.HexColor("#FFFBEB"))

    cx = W / 2
    box(d, cx - 70, 405, 140, 40, "Candidate (Browser)", "Chrome / Edge, mic + resume")

    box(d, 20, 300, 110, 55, "Login / Signup", "st.form + Supabase Auth")
    box(d, 145, 300, 110, 55, "Setup Page", "role, level,\nresume upload")
    box(d, 270, 300, 110, 55, "Interview Room", "question, voice /\ntext answer")
    box(d, 395, 300, W - 415, 55, "Dashboard", "scores, charts,\nhistory")

    box(d, 10, 170, 85, 60, "Auth Service", "session handling")
    box(d, 103, 170, 85, 60, "Resume Parser", "pypdf: text +\nskills extract")
    box(d, 196, 170, 85, 60, "Question Gen", "prompt builder\n+ JSON output")
    box(d, 289, 170, 85, 60, "Speech Service", "audio -> text")
    box(d, 382, 170, W - 392, 60, "Evaluator", "rubric scoring\n+ ideal answer")

    box(d, 10, 25, 120, 75, "Supabase", "Postgres DB (users,\nsessions, answers)\n+ Storage (resumes)", fill=colors.white, stroke=WARN)
    box(d, 145, 25, 120, 75, "Gemini API", "primary LLM\n(questions + scoring)", fill=colors.white, stroke=WARN)
    box(d, 280, 25, 100, 75, "Groq API", "Llama fallback LLM\n+ Whisper STT", fill=colors.white, stroke=WARN)
    box(d, 395, 25, W - 405, 75, "Streamlit Cloud", "free hosting\n+ secrets", fill=colors.white, stroke=WARN)

    arrow(d, cx, 405, cx, 357, "HTTPS")
    for x in (75, 200, 325):
        arrow(d, x + 55, 327, x + 70, 327)
    arrow(d, 75, 300, 52, 232)
    arrow(d, 200, 300, 145, 232)
    arrow(d, 200, 300, 238, 232)
    arrow(d, 325, 300, 331, 232)
    arrow(d, 325, 300, 420, 232)
    arrow(d, 52, 170, 60, 102)
    arrow(d, 145, 170, 90, 102)
    arrow(d, 238, 170, 205, 102)
    arrow(d, 238, 170, 300, 102, "fallback", color=GREY)
    arrow(d, 331, 170, 340, 102)
    arrow(d, 425, 170, 215, 102)
    arrow(d, 440, 230, 450, 298)
    return d


def flow():
    steps = [
        ("1. Sign in", "Supabase Auth"),
        ("2. Pick role + level", "e.g. Backend, Junior"),
        ("3. Upload resume", "PDF -> Storage"),
        ("4. Parse resume", "pypdf -> skills, projects"),
        ("5. Generate questions", "Gemini -> 5-10 Qs (JSON)"),
        ("6. Ask question", "shown + read aloud"),
        ("7. Candidate answers", "voice or text"),
        ("8. Transcribe", "Groq Whisper"),
        ("9. Evaluate", "score 1-10 x 4 criteria"),
        ("10. Feedback", "tips + ideal answer"),
        ("11. Save results", "Supabase Postgres"),
        ("12. Dashboard", "trends + weak topics"),
    ]
    bw, bh, gx, gy = 120, 42, 30, 34
    cols = 3
    rows = (len(steps) + cols - 1) // cols
    d = Drawing(W, rows * (bh + gy))
    x0 = (W - (cols * bw + (cols - 1) * gx)) / 2
    pos = []
    for i, (t, s) in enumerate(steps):
        r, c = divmod(i, cols)
        if r % 2:
            c = cols - 1 - c
        x = x0 + c * (bw + gx)
        y = d.height - (r + 1) * (bh + gy) + gy / 2
        fill = colors.HexColor("#ECFDF5") if i in (6, 7, 8, 9) else LIGHT
        box(d, x, y, bw, bh, t, s, fill=fill)
        pos.append((x, y))
    for i in range(len(pos) - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if abs(y1 - y2) < 1:
            if x2 > x1:
                arrow(d, x1 + bw, y1 + bh / 2, x2, y2 + bh / 2)
            else:
                arrow(d, x1, y1 + bh / 2, x2 + bw, y2 + bh / 2)
        else:
            arrow(d, x1 + bw / 2, y1, x2 + bw / 2, y2 + bh)
    lx, ly = pos[9]
    fx, fy = pos[5]
    d.add(String(x0, 4, "Green steps (7-10) repeat for every question in the session.",
                 fontName="Helvetica-Oblique", fontSize=8, fillColor=ACCENT))
    return d


def sequence():
    actors = ["Candidate", "Streamlit App", "Groq Whisper", "Gemini", "Supabase"]
    d = Drawing(W, 300)
    gap = W / len(actors)
    xs = [gap * i + gap / 2 for i in range(len(actors))]
    for x, a in zip(xs, actors):
        box(d, x - 45, 270, 90, 24, a)
        d.add(Line(x, 270, x, 10, strokeColor=GREY, strokeDashArray=[3, 3]))
    msgs = [
        (0, 1, "records voice answer"),
        (1, 2, "audio file"),
        (2, 1, "transcript text"),
        (1, 3, "question + answer + rubric"),
        (3, 1, "JSON scores + feedback"),
        (1, 4, "insert answer row"),
        (1, 0, "show scores + ideal answer"),
    ]
    y = 250
    for a, b, m in msgs:
        col = PRIMARY if b > a else ACCENT
        arrow(d, xs[a], y, xs[b] + (-3 if b > a else 3), y, color=col)
        d.add(String((xs[a] + xs[b]) / 2, y + 4, m, textAnchor="middle", fontName="Helvetica", fontSize=7.5, fillColor=DARK))
        y -= 34
    return d


def erd():
    d = Drawing(W, 190)

    def entity(x, y, name, fields):
        h = 30 + 13 * len(fields)
        d.add(Rect(x, y, 135, h, fillColor=colors.white, strokeColor=PRIMARY, strokeWidth=1.2))
        d.add(Rect(x, y + h - 20, 135, 20, fillColor=PRIMARY, strokeColor=PRIMARY))
        d.add(String(x + 67, y + h - 14, name, textAnchor="middle", fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white))
        for i, f in enumerate(fields):
            d.add(String(x + 6, y + h - 33 - i * 13, f, fontName="Helvetica", fontSize=7.5, fillColor=DARK))

    entity(0, 60, "users", ["id (PK)", "email", "name", "created_at"])
    entity(165, 20, "sessions", ["id (PK)", "user_id (FK)", "role, level", "resume_path", "overall_score", "created_at"])
    entity(W - 135, 0, "answers", ["id (PK)", "session_id (FK)", "question, topic", "answer_text", "clarity / accuracy", "structure / depth", "feedback, ideal_answer"])
    arrow(d, 135, 110, 165, 100)
    d.add(String(140, 118, "1 : N", fontName="Helvetica-Oblique", fontSize=7, fillColor=PRIMARY))
    arrow(d, 300, 90, W - 135, 80)
    d.add(String(320, 95, "1 : N", fontName="Helvetica-Oblique", fontSize=7, fillColor=PRIMARY))
    return d


def on_page(c, doc):
    c.saveState()
    c.setFillColor(PRIMARY)
    c.rect(0, A4[1] - 0.5 * cm, A4[0], 0.5 * cm, fill=1, stroke=0)
    c.setFont("Helvetica", 8)
    c.setFillColor(GREY)
    c.drawString(2 * cm, 1.2 * cm, "AI Interview Coach - Project Document")
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    c.restoreState()


def cover(c, doc):
    c.saveState()
    c.setFillColor(DARK)
    c.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
    c.setFillColor(PRIMARY)
    c.rect(0, A4[1] * 0.42, A4[0], 6, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 34)
    c.drawCentredString(A4[0] / 2, A4[1] * 0.62, "AI Interview Coach")
    c.setFont("Helvetica", 14)
    c.drawCentredString(A4[0] / 2, A4[1] * 0.56, "Practice interviews with an AI that listens, scores, and coaches you")
    c.setFont("Helvetica", 11)
    c.setFillColor(colors.HexColor("#A5B4FC"))
    c.drawCentredString(A4[0] / 2, A4[1] * 0.50, "Project Overview  |  Flow  |  Architecture  |  Roadmap")
    c.setFillColor(colors.white)
    c.setFont("Helvetica", 10)
    c.drawCentredString(A4[0] / 2, A4[1] * 0.36, "100% Python  \u2022  100% Free Tools  \u2022  Voice + AI + Analytics")
    c.drawCentredString(A4[0] / 2, 2.5 * cm, "December 2026")
    c.restoreState()


def build(path):
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=2 * cm,
                            title="AI Interview Coach", author="Venkat Chidambaram")
    s = [PageBreak()]

    s += [Paragraph("1. Executive Summary", H1),
          p("<b>AI Interview Coach</b> is a web application that helps job seekers practise technical and HR "
            "interviews. The candidate uploads a resume and picks a target role. The AI then generates "
            "personalised questions, listens to spoken (or typed) answers, scores every answer on a clear "
            "rubric, explains what was missing, shows an ideal answer, and tracks improvement over time."),
          Spacer(1, 6),
          p("The whole system is written in <b>Python only</b> and runs on <b>free tools</b> "
            "(Streamlit, Supabase, Gemini, Groq), so it costs nothing to build, host, or demo."),
          Paragraph("2. The Problem", H2)]
    s += bullets([
        "<b>No realistic practice:</b> most candidates rehearse alone, reading questions from a list, with nobody to judge the answer.",
        "<b>Generic questions:</b> question banks ignore the candidate's own resume, yet interviewers mostly ask about it.",
        "<b>No honest feedback:</b> friends are polite; real interviewers rarely explain why you were rejected.",
        "<b>Mock interviews are expensive:</b> paid coaching costs a lot per session, which many students cannot afford.",
        "<b>No progress tracking:</b> candidates cannot see which topics they are weak in or whether they are improving.",
    ])
    s += [Paragraph("3. Objective", H2),
          p("Build an always-available, free, personalised interviewer that:")]
    s += bullets([
        "Asks questions <b>based on the candidate's resume and target role</b>.",
        "Lets the candidate <b>answer by voice</b>, just like a real interview.",
        "Gives <b>instant, structured, honest feedback</b> with a score and an ideal answer.",
        "Shows <b>progress analytics</b> so the candidate knows what to study next.",
    ])
    s += [Paragraph("4. What It Solves", H2),
          table([
              ["Problem", "How AI Interview Coach solves it"],
              ["Generic practice", "Questions generated from the uploaded resume, role, and experience level"],
              ["No feedback", "Every answer scored on clarity, technical accuracy, structure, and depth"],
              ["Don't know the right answer", "AI shows an ideal model answer and lists missed points"],
              ["Nervous speaking", "Voice-answer mode builds real spoken confidence"],
              ["Costly coaching", "Runs entirely on free tiers: zero cost to the user"],
              ["No improvement visibility", "Dashboard with score trends and weak-topic breakdown"],
          ], [5 * cm, W - 5 * cm]),
          PageBreak()]

    s += [Paragraph("5. Key Features", H1),
          table([
              ["Feature", "Description"],
              ["Secure accounts", "Email sign-up and login through Supabase Auth; each user sees only their own data."],
              ["Resume-aware questions", "The PDF resume is parsed; skills and projects are fed to the LLM to create tailored questions."],
              ["Role + difficulty", "Choose role (Backend, Frontend, Data, HR round...) and level (Fresher / Junior / Senior)."],
              ["Voice interview", "Question is read aloud; the candidate records an answer which is transcribed by Whisper."],
              ["Text fallback", "Candidates can type answers when a microphone is unavailable."],
              ["Rubric scoring", "Four criteria scored 1-10 with a short justification for each score."],
              ["Ideal answer", "A model answer and the key points the candidate missed."],
              ["Session report", "Summary at the end: overall score, strengths, top 3 things to improve."],
              ["Progress dashboard", "Line chart of scores over time, bar chart by topic, history of all sessions."],
              ["LLM fallback", "If Gemini hits its free rate limit, the app automatically switches to Groq (Llama)."],
          ], [4.2 * cm, W - 4.2 * cm]),
          Paragraph("6. Technology Stack (all free)", H2),
          table([
              ["Layer", "Tool", "Why it was chosen", "Free limit"],
              ["UI + backend", "Streamlit (Python)", "Full web UI in pure Python; built-in upload, audio, charts", "Open source"],
              ["Auth + database", "Supabase", "Managed Postgres + auth + storage with a Python client", "500 MB DB, 1 GB files"],
              ["Primary LLM", "Google Gemini Flash", "Fast, strong reasoning, JSON output", "Free daily quota"],
              ["Fallback LLM", "Groq (Llama)", "Very fast inference; used when Gemini is rate-limited", "Free tier"],
              ["Speech-to-text", "Groq Whisper", "Accurate transcription of answers", "Free tier"],
              ["PDF parsing", "pypdf", "Extracts text from resumes", "Open source"],
              ["Charts", "Plotly", "Interactive charts in Streamlit", "Open source"],
              ["Hosting", "Streamlit Community Cloud", "One-click deploy from GitHub, public URL", "Free"],
          ], [2.6 * cm, 3.3 * cm, W - 9.4 * cm, 3.5 * cm]),
          PageBreak()]

    s += [Paragraph("7. System Architecture", H1),
          p("The system is organised into four layers. The user only talks to the Streamlit app; the app "
            "calls small Python service modules, and those modules are the only code that talks to external services."),
          Spacer(1, 8), architecture(),
          Paragraph("Figure 1 - Layered architecture of AI Interview Coach", CAP),
          PageBreak(),
          Paragraph("8. Architecture Explained Layer by Layer", H1),
          Paragraph("Layer 1 - User", H2),
          p("The candidate uses any modern browser (Chrome or Edge recommended for microphone support). "
            "Nothing needs to be installed."),
          Paragraph("Layer 2 - Presentation + App (Streamlit)", H2)]
    s += bullets([
        "<b>Login / Signup page:</b> collects email and password and hands them to the Auth Service.",
        "<b>Setup page:</b> role, level, number of questions, and resume upload.",
        "<b>Interview Room:</b> shows one question at a time, reads it aloud, records or accepts the answer, and displays feedback.",
        "<b>Dashboard:</b> shows past sessions, score trends, and weak topics.",
        "Streamlit's <i>session_state</i> keeps the current interview (questions, index, answers) in memory between clicks.",
    ])
    s += [Paragraph("Layer 3 - Service Layer (Python modules)", H2),
          table([
              ["Module", "Responsibility"],
              ["auth_service.py", "Sign-up, login, logout, and current-user lookup via Supabase Auth."],
              ["resume_parser.py", "Reads the PDF with pypdf, cleans text, extracts skills, projects, and experience."],
              ["question_gen.py", "Builds a prompt from role + level + resume, asks the LLM for questions as strict JSON."],
              ["speech_service.py", "Sends recorded audio to Groq Whisper and returns the transcript."],
              ["evaluator.py", "Sends question + answer + rubric to the LLM; validates the JSON scores and feedback."],
              ["llm_client.py", "One function call_llm(): tries Gemini first, falls back to Groq on error or rate limit."],
              ["db.py", "Saves and reads sessions and answers from Supabase Postgres."],
          ], [4 * cm, W - 4 * cm]),
          Paragraph("Layer 4 - External Free Services", H2)]
    s += bullets([
        "<b>Supabase:</b> Postgres database for users, sessions, and answers; Storage bucket for resume PDFs; Row Level Security so users only read their own rows.",
        "<b>Gemini API:</b> main brain for generating questions and evaluating answers.",
        "<b>Groq API:</b> Llama models as a backup LLM, plus Whisper for speech-to-text.",
        "<b>Streamlit Community Cloud:</b> hosts the app and stores API keys securely as secrets.",
    ])
    s.append(PageBreak())

    s += [Paragraph("9. End-to-End User Flow", H1),
          p("The diagram below shows the complete journey of one interview session, from login to dashboard."),
          Spacer(1, 8), flow(),
          Paragraph("Figure 2 - Complete user flow", CAP),
          Paragraph("10. Each Step Explained", H2),
          table([
              ["Step", "What happens", "Behind the scenes"],
              ["1. Sign in", "User creates an account or logs in.", "Supabase Auth returns a session token kept in session_state."],
              ["2. Pick role + level", "User selects target job and experience.", "Saved as session settings; shapes the difficulty of the prompt."],
              ["3. Upload resume", "User uploads a PDF (optional).", "File stored in Supabase Storage under the user's folder."],
              ["4. Parse resume", "App reads the resume.", "pypdf extracts text; key skills and projects are summarised."],
              ["5. Generate questions", "5-10 questions are prepared.", "LLM returns JSON: question, topic, difficulty, expected key points."],
              ["6. Ask question", "Question shown on screen and spoken.", "Browser text-to-speech reads it; a timer can start."],
              ["7. Candidate answers", "User speaks or types.", "st.audio_input captures audio; st.text_area for typed answers."],
              ["8. Transcribe", "Voice becomes text.", "Audio sent to Groq Whisper; transcript shown for confirmation."],
              ["9. Evaluate", "Answer is graded.", "LLM compares answer with expected points using the rubric; returns scores."],
              ["10. Feedback", "User sees scores and tips.", "Strengths, missed points, ideal answer displayed instantly."],
              ["11. Save results", "Everything is stored.", "Session and answer rows inserted into Supabase Postgres."],
              ["12. Dashboard", "User reviews progress.", "Plotly charts built from all past sessions of this user."],
          ], [3.2 * cm, 5 * cm, W - 8.2 * cm]),
          Spacer(1, 14)]

    s += [Paragraph("11. Answer Evaluation - Sequence", H1),
          p("This is the heart of the product: what happens in the few seconds after the candidate finishes speaking."),
          Spacer(1, 6), sequence(),
          Paragraph("Figure 3 - Sequence of one answer evaluation", CAP),
          Paragraph("12. Scoring Rubric", H2),
          table([
              ["Criterion", "What it measures", "Score 1-3", "Score 8-10"],
              ["Clarity", "Is the answer easy to follow?", "Rambling, unclear", "Crisp and well-worded"],
              ["Technical accuracy", "Are the facts correct?", "Wrong concepts", "Correct and precise"],
              ["Structure", "Logical order (e.g. STAR for HR questions)", "No structure", "Clear intro, body, conclusion"],
              ["Depth", "Covers the expected key points + examples", "Surface level", "Covers all points with examples"],
          ], [3.2 * cm, 5 * cm, 3.5 * cm, W - 11.7 * cm]),
          Spacer(1, 6),
          p("The LLM is forced to answer in strict JSON. The app validates it with Pydantic; if the JSON is invalid, "
            "it retries once and then falls back to the second LLM. This keeps scoring reliable."),
          PageBreak()]

    s += [Paragraph("13. Data Model", H1),
          p("Three simple tables in Supabase Postgres. Row Level Security ensures each user can only access their own sessions and answers."),
          Spacer(1, 8), erd(),
          Paragraph("Figure 4 - Database entities and relationships", CAP),
          Paragraph("14. Project Folder Structure", H2),
          Paragraph(
              "<font face='Courier' size='9'>"
              "interview-coach/<br/>"
              "&nbsp;&nbsp;app.py &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# Streamlit entry + navigation<br/>"
              "&nbsp;&nbsp;pages/<br/>"
              "&nbsp;&nbsp;&nbsp;&nbsp;1_Setup.py<br/>"
              "&nbsp;&nbsp;&nbsp;&nbsp;2_Interview.py<br/>"
              "&nbsp;&nbsp;&nbsp;&nbsp;3_Dashboard.py<br/>"
              "&nbsp;&nbsp;services/<br/>"
              "&nbsp;&nbsp;&nbsp;&nbsp;auth_service.py, resume_parser.py, question_gen.py<br/>"
              "&nbsp;&nbsp;&nbsp;&nbsp;speech_service.py, evaluator.py, llm_client.py, db.py<br/>"
              "&nbsp;&nbsp;prompts/ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# question + evaluation prompt templates<br/>"
              "&nbsp;&nbsp;tests/ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# pytest unit tests<br/>"
              "&nbsp;&nbsp;requirements.txt<br/>"
              "&nbsp;&nbsp;.streamlit/secrets.toml &nbsp;# API keys (never committed)"
              "</font>", BODY),
          Paragraph("15. Non-Functional Goals", H2)]
    s += bullets([
        "<b>Cost:</b> Rs. 0 per month by staying inside free tiers.",
        "<b>Speed:</b> feedback within about 3-5 seconds after an answer.",
        "<b>Reliability:</b> automatic LLM fallback and JSON validation with retry.",
        "<b>Security:</b> keys stored in Streamlit secrets; Supabase Row Level Security; resumes in private storage.",
        "<b>Privacy:</b> users can delete their sessions and resume at any time.",
    ])
    s.append(PageBreak())

    s += [Paragraph("16. Development Roadmap (3 Weeks)", H1),
          table([
              ["Week", "Goals", "Deliverable"],
              ["Week 1", "Project setup, Supabase auth, setup page, resume upload + parsing, question generation", "User logs in and sees AI questions from their resume"],
              ["Week 2", "Interview room, voice recording, Whisper transcription, evaluator with rubric, LLM fallback", "Full interview with instant scored feedback"],
              ["Week 3", "Save results, dashboard charts, session report, tests, UI polish, deploy", "Live public URL + demo video + README"],
          ], [2 * cm, W - 7 * cm, 5 * cm]),
          Paragraph("17. Why This Impresses Interviewers", H2)]
    s += bullets([
        "<b>Trending tech used properly:</b> LLMs, prompt engineering, structured JSON output, speech-to-text.",
        "<b>Real product thinking:</b> it solves a problem every interviewer personally understands.",
        "<b>Engineering maturity:</b> layered architecture, LLM fallback, validation, security, and tests.",
        "<b>Cost awareness:</b> designed to run at zero cost on free tiers.",
        "<b>Live demo:</b> the interviewer can try it on the spot and ask it a question.",
    ])
    s += [Paragraph("Talking points to use in your interview", H2)]
    s += bullets([
        "\"I designed an LLM client with automatic fallback from Gemini to Groq, so the app keeps working when one free tier is rate-limited.\"",
        "\"I force the model to return strict JSON and validate it with Pydantic, which made scoring reliable.\"",
        "\"I separated UI from services, so I could swap Streamlit for another frontend without touching the AI logic.\"",
        "\"Questions are personalised from the resume, because real interviewers mostly ask about your own projects.\"",
    ])
    s += [Paragraph("18. Future Enhancements", H2)]
    s += bullets([
        "Live coding round with an in-browser editor and AI code review.",
        "Company-specific modes (e.g. product-company vs service-company style questions).",
        "Body-language and eye-contact feedback using the webcam.",
        "Multi-language interviews (Hindi, Tamil, and more).",
        "Shareable report card PDF for each session.",
    ])
    s += [Spacer(1, 14),
          Paragraph("<b>In one line:</b> AI Interview Coach turns a resume into a realistic, voice-based mock interview "
                    "with honest, instant feedback, built entirely in Python on free tools.", BODY)]

    doc.build(s, onFirstPage=cover, onLaterPages=on_page)


if __name__ == "__main__":
    build("AI_Interview_Coach_Project.pdf")
