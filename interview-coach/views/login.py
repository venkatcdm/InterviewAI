import streamlit as st

from services.store import AuthError
from views import ui

store = st.session_state.store

st.html("<div style='height:8px'></div>")
left, right = st.columns([1.1, 1], gap="large")
with left:
    ui.html_block(
        "<div class='hero'>"
        "<div class='brand'><div class='brand-mark'>" + ui.icon("mic", 18, "white") + "</div>"
        "<span>Interview<span style='color:#4F46E5'>AI</span></span></div>"
        "<h1>Walk into your next interview already prepared.</h1>"
        "<p class='lead'>A personal AI interviewer that reads your resume, asks the questions real interviewers "
        "ask, and shows you exactly how to answer better.</p>"
        + ui.features([
            ("file", "Resume-aware questions", "Tailored to your projects, role and experience level."),
            ("mic", "Answer out loud", "Record your answer and get an instant transcript you can edit."),
            ("chart", "Honest scores, clear growth", "Rubric feedback, ideal answers and progress tracking."),
        ]) + "</div>")

with right:
    with st.container(border=True):
        ui.html_block("<div class='auth-title'>Welcome</div>"
                      "<div class='auth-sub'>Log in or create a free account to start practising.</div>")
        login_tab, signup_tab = st.tabs(["Log in", "Create account"])

        with login_tab:
            with st.form("login", border=False):
                email = st.text_input("Email", placeholder="you@example.com")
                password = st.text_input("Password", type="password", placeholder="Your password")
                if st.form_submit_button("Log in", type="primary", use_container_width=True):
                    try:
                        st.session_state.user = store.sign_in(email, password)
                        st.rerun()
                    except AuthError as e:
                        st.error(str(e))

        with signup_tab:
            with st.form("signup", border=False):
                name = st.text_input("Full name", placeholder="Priya Sharma")
                email = st.text_input("Email ", placeholder="you@example.com")
                password = st.text_input("Password (min 6 characters)", type="password",
                                         placeholder="At least 6 characters")
                if st.form_submit_button("Create free account", type="primary", use_container_width=True):
                    if "@" not in email:
                        st.error("Enter a valid email.")
                    else:
                        try:
                            st.session_state.user = store.sign_up(email, password, name)
                            st.rerun()
                        except AuthError as e:
                            st.error(str(e))

        st.caption(f":material/lock: Passwords are hashed · Data stored in {store.backend}")
