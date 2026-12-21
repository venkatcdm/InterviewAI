import html
import json

import streamlit as st
import streamlit.components.v1 as components

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stMarkdown, button, input, textarea, select {
  font-family: 'Inter', system-ui, sans-serif !important;
}
:root {
  --ink:#0F172A; --muted:#64748B; --line:#E2E8F0; --soft:#F8FAFC;
  --brand:#6366F1; --brand2:#8B5CF6; --good:#10B981; --warn:#F59E0B; --bad:#EF4444;
}
[data-testid="stHeader"], [data-testid="stToolbar"], footer, #MainMenu,
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {display:none !important;}
[data-testid="stAppViewContainer"] {background: linear-gradient(180deg,#F8FAFF 0%,#FFFFFF 280px);}
.block-container, [data-testid="stMainBlockContainer"] {padding-top:1.8rem !important; max-width:1120px;}
h1,h2,h3,h4 {color:var(--ink); letter-spacing:-.02em;}

/* Sidebar */
[data-testid="stSidebar"] {background:#0F172A;}
[data-testid="stSidebar"] * {color:#CBD5E1;}
[data-testid="stSidebarNav"] a {border-radius:10px; margin:2px 0;}
[data-testid="stSidebarNav"] a:hover {background:#1E293B;}
[data-testid="stSidebarNav"] a[aria-current="page"] {background:linear-gradient(90deg,#6366F1,#8B5CF6);}
[data-testid="stSidebarNav"] a[aria-current="page"] span {color:white !important; font-weight:600;}
[data-testid="stSidebar"] .stButton button {background:#1E293B; border:1px solid #334155; color:#E2E8F0;}
[data-testid="stSidebar"] .stButton button:hover {border-color:#6366F1; color:white;}
.brand {display:flex; align-items:center; gap:.6rem; padding:.2rem 0 1rem;}
.brand-logo {width:36px; height:36px; border-radius:10px; display:grid; place-items:center; font-size:1.1rem;
  background:linear-gradient(135deg,#6366F1,#8B5CF6); box-shadow:0 6px 18px rgba(99,102,241,.45);}
.brand-name {font-weight:800; font-size:1.15rem; color:white !important; letter-spacing:-.02em;}
.profile {background:#1E293B; border:1px solid #334155; border-radius:14px; padding:.8rem; margin:.4rem 0 .8rem;
  display:flex; gap:.7rem; align-items:center;}
.avatar {width:38px; height:38px; border-radius:50%; display:grid; place-items:center; font-weight:700;
  background:linear-gradient(135deg,#22D3EE,#6366F1); color:white !important; flex-shrink:0;}
.profile-name {font-weight:600; color:white !important; font-size:.92rem;}
.profile-mail {font-size:.75rem; color:#94A3B8 !important; overflow:hidden; text-overflow:ellipsis;}
.status {font-size:.78rem; display:flex; justify-content:space-between; padding:.3rem .1rem;
  border-bottom:1px dashed #334155;}
.dot {display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px;}

/* Buttons + inputs */
.stButton button, .stFormSubmitButton button, .stDownloadButton button {
  border-radius:12px; font-weight:600; padding:.6rem 1.1rem; transition:all .15s ease;}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primaryFormSubmit"],
.stFormSubmitButton button[kind="primary"] {
  background:linear-gradient(135deg,#6366F1,#8B5CF6); border:none; box-shadow:0 8px 20px rgba(99,102,241,.3);}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {
  transform:translateY(-1px); box-shadow:0 12px 26px rgba(99,102,241,.4);}
.stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div {
  border-radius:12px !important; border-color:var(--line) !important;}
.stTextArea textarea {font-size:1rem; line-height:1.6;}
[data-testid="stForm"] {border:1px solid var(--line); border-radius:20px; padding:1.6rem; background:white;
  box-shadow:0 10px 40px rgba(15,23,42,.06);}
[data-testid="stExpander"] {border:1px solid var(--line) !important; border-radius:14px !important; background:white;}
[data-testid="stFileUploaderDropzone"] {border-radius:14px; border:2px dashed #C7D2FE; background:#F5F7FF;}
.stTabs [data-baseweb="tab-list"] {gap:.3rem; background:#F1F5F9; padding:.3rem; border-radius:12px;}
.stTabs [data-baseweb="tab"] {border-radius:9px; padding:.4rem 1rem; height:auto;}
.stTabs [aria-selected="true"] {background:white; box-shadow:0 2px 8px rgba(15,23,42,.08);}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display:none;}
[data-testid="stProgress"] > div > div > div > div {background:linear-gradient(90deg,#6366F1,#8B5CF6);}

/* Components */
.page-head {margin-bottom:1.4rem;}
.eyebrow {color:var(--brand); font-weight:700; font-size:.78rem; text-transform:uppercase; letter-spacing:.12em;}
.page-title {font-size:2.1rem; font-weight:800; color:var(--ink); letter-spacing:-.03em; margin:.2rem 0;}
.page-sub {color:var(--muted); font-size:1.02rem;}
.card {background:white; border:1px solid var(--line); border-radius:16px; padding:1rem 1.1rem; height:100%;
  box-shadow:0 4px 18px rgba(15,23,42,.04);}
.card-label {color:var(--muted); font-size:.8rem; font-weight:500;}
.card-value {font-size:1.8rem; font-weight:800; line-height:1.25; letter-spacing:-.02em;}
.card-note {color:var(--muted); font-size:.78rem; min-height:1rem;}
.feature {background:white; border:1px solid var(--line); border-radius:18px; padding:1.2rem; height:100%;
  transition:all .2s ease;}
.feature:hover {transform:translateY(-3px); box-shadow:0 14px 30px rgba(99,102,241,.12); border-color:#C7D2FE;}
.feature-icon {width:42px; height:42px; border-radius:12px; display:grid; place-items:center; font-size:1.2rem;
  background:#EEF2FF; margin-bottom:.7rem;}
.feature-title {font-weight:700; color:var(--ink);}
.feature-text {color:var(--muted); font-size:.88rem; margin-top:.2rem;}
.chip {display:inline-flex; align-items:center; gap:4px; background:#EEF2FF; color:#4338CA; padding:4px 12px;
  border-radius:999px; font-size:.78rem; font-weight:600; margin:0 6px 6px 0;}
.chip.gray {background:#F1F5F9; color:#475569;}
.qcard {position:relative; background:white; border:1px solid var(--line); border-radius:22px;
  padding:1.8rem 2rem; margin:.4rem 0 1rem; box-shadow:0 18px 50px rgba(99,102,241,.10); overflow:hidden;}
.qcard:before {content:""; position:absolute; inset:0 0 auto 0; height:5px;
  background:linear-gradient(90deg,#6366F1,#8B5CF6,#EC4899);}
.qnum {color:var(--brand); font-weight:700; font-size:.8rem; letter-spacing:.1em; text-transform:uppercase;}
.qtext {font-size:1.45rem; font-weight:700; color:var(--ink); line-height:1.4; margin-top:.4rem;
  letter-spacing:-.01em;}
.steps {display:flex; gap:6px; margin:.2rem 0 1rem;}
.step {flex:1; height:6px; border-radius:99px; background:#E2E8F0;}
.step.done {background:linear-gradient(90deg,#6366F1,#8B5CF6);}
.step.now {background:#A5B4FC;}
.ring-wrap {display:flex; align-items:center; gap:1.2rem;}
.ring-label {font-weight:700; color:var(--ink); font-size:1.05rem;}
.ring-sub {color:var(--muted); font-size:.85rem;}
.bar-row {margin:.45rem 0;}
.bar-top {display:flex; justify-content:space-between; font-size:.85rem; font-weight:600; color:#334155;}
.bar {height:8px; background:#F1F5F9; border-radius:99px; overflow:hidden; margin-top:4px;}
.bar > div {height:100%; border-radius:99px;}
.list-card {background:white; border:1px solid var(--line); border-radius:16px; padding:1rem 1.2rem; height:100%;}
.list-card h5 {margin:0 0 .5rem; font-size:.95rem;}
.list-card li {color:#334155; font-size:.9rem; margin:.25rem 0;}
.answer-box {background:#F8FAFC; border:1px solid var(--line); border-radius:14px; padding:1rem 1.2rem;
  color:#334155; font-size:.95rem; line-height:1.6;}
.ideal {background:linear-gradient(135deg,#EEF2FF,#FAF5FF); border:1px solid #DDD6FE; border-radius:16px;
  padding:1.1rem 1.3rem; color:#312E81; line-height:1.65;}
.tip {background:#F0FDF4; border:1px solid #BBF7D0; color:#166534; border-radius:14px; padding:.9rem 1.1rem;
  font-size:.92rem;}

/* Login */
.auth-hero {background:radial-gradient(circle at 20% 20%,#8B5CF6 0%,transparent 45%),
  radial-gradient(circle at 80% 80%,#EC4899 0%,transparent 40%), linear-gradient(135deg,#312E81,#1E1B4B);
  border-radius:28px; padding:2.6rem 2.6rem 8.5rem; color:white; position:relative; overflow:hidden;}
.auth-hero h1 {color:white; font-size:2.5rem; font-weight:800; line-height:1.1; letter-spacing:-.035em; margin:1.6rem 0 .8rem;}
.auth-hero p {color:#C7D2FE; font-size:1.05rem;}
.auth-point {display:flex; gap:.8rem; align-items:flex-start; margin:1rem 0; color:#E0E7FF;}
.auth-point b {color:white;}
.auth-icon {width:34px; height:34px; border-radius:10px; background:rgba(255,255,255,.12); display:grid;
  place-items:center; flex-shrink:0;}
[data-testid="stSidebarHeader"] img {height:2.4rem !important; max-width:100%;}
.mock {position:absolute; right:28px; bottom:26px; background:rgba(255,255,255,.1); backdrop-filter:blur(10px);
  border:1px solid rgba(255,255,255,.2); border-radius:18px; padding:1rem 1.2rem; width:260px;}
.mock-score {font-size:2rem; font-weight:800; color:#6EE7B7;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def esc(text) -> str:
    return html.escape(str(text))


def page_header(eyebrow: str, title: str, subtitle: str = ""):
    st.markdown(f"<div class='page-head'><div class='eyebrow'>{esc(eyebrow)}</div>"
                f"<div class='page-title'>{esc(title)}</div><div class='page-sub'>{esc(subtitle)}</div></div>",
                unsafe_allow_html=True)


def score_color(score: float) -> str:
    return "#10B981" if score >= 7.5 else "#F59E0B" if score >= 5 else "#EF4444"


def score_label(score: float) -> str:
    return "Excellent" if score >= 8.5 else "Strong" if score >= 7.5 else "Good" if score >= 6 else \
        "Needs practice" if score >= 4 else "Weak"


def ring_svg(score: float, size: int = 120) -> str:
    r = size / 2 - 9
    circ = 2 * 3.14159 * r
    color = score_color(score)
    return (f"<svg width='{size}' height='{size}' viewBox='0 0 {size} {size}'>"
            f"<circle cx='{size/2}' cy='{size/2}' r='{r}' fill='none' stroke='#EEF2FF' stroke-width='10'/>"
            f"<circle cx='{size/2}' cy='{size/2}' r='{r}' fill='none' stroke='{color}' stroke-width='10' "
            f"stroke-linecap='round' stroke-dasharray='{circ * score / 10:.1f} {circ:.1f}' "
            f"transform='rotate(-90 {size/2} {size/2})'/>"
            f"<text x='50%' y='48%' text-anchor='middle' dominant-baseline='middle' font-size='{size/4.2:.0f}' "
            f"font-weight='800' fill='#0F172A' font-family='Inter'>{score:.1f}</text>"
            f"<text x='50%' y='68%' text-anchor='middle' font-size='{size/11:.0f}' fill='#64748B' "
            f"font-family='Inter'>out of 10</text></svg>")


def score_ring(score: float, title: str, subtitle: str = "", size: int = 120):
    st.markdown(f"<div class='card ring-wrap'>{ring_svg(score, size)}<div>"
                f"<div class='ring-label' style='color:{score_color(score)}'>{esc(score_label(score))}</div>"
                f"<div class='ring-label'>{esc(title)}</div><div class='ring-sub'>{esc(subtitle)}</div></div></div>",
                unsafe_allow_html=True)


def score_bars(items: list[tuple[str, float]]):
    rows = "".join(
        f"<div class='bar-row'><div class='bar-top'><span>{esc(n)}</span><span style='color:{score_color(v)}'>"
        f"{v:g}/10</span></div><div class='bar'><div style='width:{v * 10}%;background:{score_color(v)}'></div>"
        f"</div></div>" for n, v in items)
    st.markdown(f"<div class='card'>{rows}</div>", unsafe_allow_html=True)


def stat_card(label: str, value: str, color: str = "#0F172A", note: str = ""):
    st.markdown(f"<div class='card'><div class='card-label'>{esc(label)}</div>"
                f"<div class='card-value' style='color:{color}'>{value}</div>"
                f"<div class='card-note'>{esc(note)}</div></div>", unsafe_allow_html=True)


def feature(icon: str, title: str, text: str):
    st.markdown(f"<div class='feature'><div class='feature-icon'>{icon}</div><div class='feature-title'>"
                f"{esc(title)}</div><div class='feature-text'>{esc(text)}</div></div>", unsafe_allow_html=True)


def list_card(title: str, items: list[str], empty: str):
    lis = "".join(f"<li>{esc(i)}</li>" for i in items) or f"<li>{esc(empty)}</li>"
    head = f"<h5>{title}</h5>" if title else ""
    st.markdown(f"<div class='list-card'>{head}<ul style='margin-bottom:0'>{lis}</ul></div>",
                unsafe_allow_html=True)


def steps(current: int, total: int):
    bars = "".join(f"<div class='step {'done' if i < current else 'now' if i == current else ''}'></div>"
                   for i in range(total))
    st.markdown(f"<div class='steps'>{bars}</div>", unsafe_allow_html=True)


def sidebar_profile(user: dict, storage: str, ai: str, live: bool):
    initials = "".join(w[0] for w in user["name"].split()[:2]).upper() or "U"
    st.markdown(
        f"<div class='profile'><div class='avatar'>{esc(initials)}</div><div style='min-width:0'>"
        f"<div class='profile-name'>{esc(user['name'])}</div><div class='profile-mail'>{esc(user['email'])}</div>"
        f"</div></div>"
        f"<div class='status'><span>AI engine</span><span><span class='dot' style='background:"
        f"{'#10B981' if live else '#F59E0B'}'></span>{esc(ai)}</span></div>"
        f"<div class='status'><span>Storage</span><span>{esc(storage)}</span></div>", unsafe_allow_html=True)


def speak_button(text: str, key: str):
    """Read text aloud with the browser's free Speech Synthesis API."""
    components.html(f"""
    <style>body{{margin:0;font-family:Inter,system-ui,sans-serif}}
    button{{background:white;color:#4338CA;border:1px solid #C7D2FE;padding:8px 16px;border-radius:999px;
    cursor:pointer;font-size:13px;font-weight:600}} button:hover{{background:#EEF2FF}}</style>
    <button id="b">🔊 Listen to question</button>
    <script>
      document.getElementById('b').onclick = () => {{
        speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance({json.dumps(text)});
        u.rate = 0.95; speechSynthesis.speak(u);
      }};
    </script>""", height=44)


def require_user() -> dict:
    user = st.session_state.get("user")
    if not user:
        st.stop()
    return user
