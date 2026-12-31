import streamlit as st

from services import config, llm_client, question_gen, resume_parser
from views import ui

user = ui.require_user()
store = st.session_state.store

first = user["name"].split()[0]
ui.page_header("New interview", f"Ready when you are, {first}",
               "Pick your target role and upload your resume. We'll build a personalised interview in seconds.")

if st.session_state.get("interview") and not st.session_state.interview.get("done"):
    with st.container(border=True):
        c1, c2 = st.columns([4, 1], vertical_alignment="center")
        c1.markdown(":material/pending: **You have an interview in progress.**")
        if c2.button("Resume", icon=":material/arrow_forward:", use_container_width=True):
            st.switch_page(st.session_state.pages["interview"])

if not config.has_llm():
    ui.callout("<b>Demo mode.</b> No Hugging Face token is configured, so questions come from a built-in bank and "
               "answers get heuristic scores. Add <code>HF_TOKEN</code> to switch on real AI.", "warn", "alert")
    st.write("")

form_col, side_col = st.columns([1.6, 1], gap="large")
with form_col:
    with st.form("setup"):
        ui.html_block("<h5>Interview details</h5><div class='muted'>Step 1 of 2</div>")
        c1, c2 = st.columns(2)
        role = c1.selectbox("Target role", question_gen.ROLES)
        level = c2.selectbox("Experience level", question_gen.LEVELS)
        n = st.select_slider("Number of questions", options=[3, 4, 5, 6, 7, 8, 10], value=5)
        st.divider()
        ui.html_block("<h5>Your resume</h5><div class='muted'>Step 2 of 2 · optional, but makes questions "
                      "personal</div>")
        resume_file = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")
        start = st.form_submit_button("Generate my interview", icon=":material/arrow_forward:", type="primary",
                                      use_container_width=True)

with side_col:
    ui.html_block("<h5>What to expect</h5>" + ui.features([
        ("spark", "Personalised questions", "Built from your resume, role and level."),
        ("mic", "Answer by voice or text", "Speak naturally, then edit the transcript before submitting."),
        ("chart", "Instant scored feedback", "Clarity, accuracy, structure and depth, plus an ideal answer."),
    ]))

if start:
    resume = resume_parser.Resume()
    resume_path = None
    if resume_file:
        data = resume_file.getvalue()
        try:
            resume = resume_parser.parse(data)
        except Exception:
            st.error("Could not read that PDF. Try another file or continue without a resume.")
            st.stop()
        try:
            resume_path = store.save_resume(user["id"], resume_file.name, data)
        except Exception as e:
            st.warning(f"Resume was read but could not be stored: {e}")

    with st.status("Preparing your interview...", expanded=True) as status:
        st.write("Reading your resume" + (f" · found {len(resume.skills)} skills" if resume.skills else ""))
        st.write(f"Writing {n} questions for {role} ({level})")
        questions, provider = question_gen.generate(role, level, resume.summary, resume.skills, n)
        status.update(label="Interview ready", state="complete")

    session_id = store.create_session(user["id"], role, level, resume_path)
    st.session_state.interview = {
        "session_id": session_id, "role": role, "level": level, "provider": provider,
        "skills": resume.skills, "questions": [q.model_dump() for q in questions],
        "idx": 0, "results": [], "done": False,
        "ai_warning": llm_client.last_error if provider == "Demo mode" and config.has_llm() else "",
    }
    st.switch_page(st.session_state.pages["interview"])
