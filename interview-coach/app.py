import streamlit as st

from services import config, llm_client
from services.store import create_store
from views import ui

st.set_page_config(page_title="InterviewAI - AI Interview Coach", page_icon="🎤", layout="wide")
ui.inject_css()

if "store" not in st.session_state:
    st.session_state.store = create_store()

login = st.Page("views/login.py", title="Login", icon=":material/lock:")
setup = st.Page("views/setup.py", title="New Interview", icon=":material/add_circle:", default=True)
interview = st.Page("views/interview.py", title="Interview Room", icon=":material/mic:")
dashboard = st.Page("views/dashboard.py", title="Dashboard", icon=":material/insights:")

user = st.session_state.get("user")
if not user:
    st.navigation([login], position="hidden").run()
    st.stop()

st.logo(str(config.ROOT / "assets" / "logo.svg"), size="large")
with st.sidebar:
    ai = "Hugging Face" if llm_client.providers() else "Demo mode"
    ui.sidebar_profile(user, st.session_state.store.backend, ai, config.has_llm())
    st.write("")
    if not config.has_llm():
        st.caption("💡 Add your free Hugging Face HF_TOKEN in .streamlit/secrets.toml to unlock real AI.")
    if st.button("Log out", icon=":material/logout:", use_container_width=True):
        st.session_state.store.sign_out()
        for k in list(st.session_state.keys()):
            if k != "store":
                del st.session_state[k]
        st.rerun()

st.session_state.pages = {"setup": setup, "interview": interview, "dashboard": dashboard}
st.navigation({"Practice": [setup, interview], "Insights": [dashboard]}).run()
