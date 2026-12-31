import streamlit as st

from services import config, llm_client
from services.store import create_store
from views import ui

st.set_page_config(page_title="InterviewAI - AI Interview Coach", page_icon=":material/mic:", layout="wide")
ui.inject_css()

if "store" not in st.session_state:
    st.session_state.store = create_store()

login = st.Page("views/login.py", title="Login", icon=":material/lock:")
setup = st.Page("views/setup.py", title="New interview", icon=":material/add_circle:", default=True)
interview = st.Page("views/interview.py", title="Interview room", icon=":material/mic:")
dashboard = st.Page("views/dashboard.py", title="Dashboard", icon=":material/insights:")

user = st.session_state.get("user")
if not user:
    st.navigation([login], position="hidden").run()
    st.stop()

st.logo(str(config.ROOT / "assets" / "logo.svg"), size="large")
with st.sidebar:
    live = config.has_llm()
    blocked = "blocked" in llm_client.last_error
    ai = "Demo mode" if not live else "Network blocked" if blocked else llm_client.short_name(config.hf_model())
    voice = llm_client.short_name(config.hf_stt_model()) if live and not blocked else "Type answers"
    ui.sidebar_profile(user, [("AI model", ai, live and not blocked),
                              ("Voice", voice, live and not blocked),
                              ("Storage", st.session_state.store.backend, True)])
    if not live:
        st.caption("Add your Hugging Face `HF_TOKEN` to `.streamlit/secrets.toml` to switch on real AI.")
    st.write("")
    if st.button("Log out", icon=":material/logout:", use_container_width=True):
        st.session_state.store.sign_out()
        for k in list(st.session_state.keys()):
            if k != "store":
                del st.session_state[k]
        st.rerun()

st.session_state.pages = {"setup": setup, "interview": interview, "dashboard": dashboard}
st.navigation({"Practice": [setup, interview], "Insights": [dashboard]}).run()
