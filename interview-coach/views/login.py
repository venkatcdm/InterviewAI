import streamlit as st

from services.store import AuthError
from views import ui

store = st.session_state.store

left, gap, right = st.columns([1.15, 0.1, 1])
with left:
    st.markdown("""
    <div class='auth-hero'>
      <div class='brand'><div class='brand-logo'>🎤</div><div class='brand-name'>InterviewAI</div></div>
      <h1>Walk into your next interview already prepared.</h1>
      <p>Your personal AI interviewer. It reads your resume, asks the questions real interviewers ask,
         and tells you exactly how to answer better.</p>
      <div class='auth-point'><div class='auth-icon'>📄</div><div><b>Resume-aware questions</b><br>
        Tailored to your projects, role, and experience.</div></div>
      <div class='auth-point'><div class='auth-icon'>🎙️</div><div><b>Speak like the real thing</b><br>
        Answer out loud; your voice is transcribed instantly.</div></div>
      <div class='auth-point'><div class='auth-icon'>📈</div><div><b>Honest scores, clear growth</b><br>
        Rubric feedback, ideal answers, and progress tracking.</div></div>
      <div class='mock'><div style='font-size:.8rem;color:#C7D2FE'>Last answer</div>
        <div class='mock-score'>8.4<span style='font-size:1rem;color:#C7D2FE'> /10</span></div>
        <div style='font-size:.8rem;color:#E0E7FF'>Clear structure · strong example</div></div>
    </div>""", unsafe_allow_html=True)

with right:
    st.markdown("<div style='height:2.4rem'></div>", unsafe_allow_html=True)
    ui.page_header("Welcome", "Get started for free", "Create an account or log in to continue.")
    login_tab, signup_tab = st.tabs(["Log in", "Create account"])

    with login_tab:
        with st.form("login", border=False):
            email = st.text_input("Email", placeholder="you@example.com")
            password = st.text_input("Password", type="password", placeholder="••••••••")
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
            password = st.text_input("Password (min 6 characters)", type="password", placeholder="••••••••")
            if st.form_submit_button("Create free account", type="primary", use_container_width=True):
                if "@" not in email:
                    st.error("Enter a valid email.")
                else:
                    try:
                        st.session_state.user = store.sign_up(email, password, name)
                        st.rerun()
                    except AuthError as e:
                        st.error(str(e))

    st.caption(f"🔒 Passwords are securely hashed · Data stored in {store.backend}")
