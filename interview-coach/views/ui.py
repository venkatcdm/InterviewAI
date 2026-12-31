import html
import json

import streamlit as st
import streamlit.components.v1 as components

from services import config, speech_service

ACCENT = "#4F46E5"
INK = "#0F172A"
MUTED = "#64748B"
LINE = "#E5E7EB"
GOOD, WARN, BAD = "#059669", "#D97706", "#DC2626"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stMarkdown, button, input, textarea, select, label {
  font-family:'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif !important;
}
:root {
  --ink:#0F172A; --body:#334155; --muted:#64748B; --faint:#94A3B8; --line:#E5E7EB; --soft:#F8FAFC;
  --accent:#4F46E5; --accent-soft:#EEF2FF; --accent-line:#C7D2FE;
  --good:#059669; --warn:#D97706; --bad:#DC2626;
}
[data-testid="stDecoration"], [data-testid="stToolbarActions"], [data-testid="stMainMenu"],
[data-testid="stStatusWidget"], [data-testid="stAppDeployButton"], footer {display:none !important;}
[data-testid="stHeader"] {background:transparent;}
.block-container, [data-testid="stMainBlockContainer"] {padding-top:2.5rem !important; padding-bottom:4rem !important;
  max-width:1080px;}
h1, h2, h3, h4, h5 {color:var(--ink); letter-spacing:-.015em;}
h5 {font-size:1rem !important; font-weight:600 !important; margin:0 0 .25rem !important;}

/* Sidebar */
[data-testid="stSidebar"] {background:#FAFAFB; border-right:1px solid var(--line);}
[data-testid="stSidebarNav"] a {border-radius:8px; margin:1px 0;}
[data-testid="stSidebarNav"] a:hover {background:#F1F5F9;}
[data-testid="stSidebarNav"] a[aria-current="page"] {background:var(--accent-soft);}
[data-testid="stSidebarNav"] a[aria-current="page"] span {color:var(--accent) !important; font-weight:600;}
[data-testid="stSidebarHeader"] img {height:2rem !important; max-width:100%;}

/* Buttons + inputs */
.stButton button, .stFormSubmitButton button, .stDownloadButton button {
  border-radius:8px; font-weight:500; min-height:2.5rem; transition:background .15s ease, border-color .15s ease;}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primaryFormSubmit"],
.stFormSubmitButton button[kind="primary"] {background:var(--accent); border:1px solid var(--accent); color:white;}
.stButton button[kind="primary"]:hover, .stFormSubmitButton button:hover {background:#4338CA; border-color:#4338CA;}
.stButton button[kind="secondary"]:hover {border-color:var(--accent); color:var(--accent);}
.stTextArea textarea {font-size:.98rem; line-height:1.6;}
[data-testid="stFileUploaderDropzone"] {border:1px dashed var(--accent-line); background:#FAFAFF;}
.stTabs [data-baseweb="tab-list"] {gap:4px; background:#F1F5F9; padding:4px; border-radius:10px;}
.stTabs [data-baseweb="tab"] {border-radius:7px; padding:6px 16px; height:auto; flex:1; justify-content:center;}
.stTabs [aria-selected="true"] {background:white; box-shadow:0 1px 2px rgba(15,23,42,.08);}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display:none;}
[data-testid="stExpander"] details {border-radius:10px; background:white;}

/* Typography */
.page-head {margin-bottom:24px;}
.eyebrow {color:var(--accent); font-weight:600; font-size:.75rem; text-transform:uppercase; letter-spacing:.08em;}
.page-title {font-size:1.85rem; font-weight:700; color:var(--ink); letter-spacing:-.025em; margin:4px 0; line-height:1.2;}
.page-sub {color:var(--muted); font-size:1rem; max-width:640px;}
.section {font-weight:600; color:var(--ink); font-size:1rem; margin:24px 0 8px;}
.muted {color:var(--muted); font-size:.85rem;}

/* Cards */
.card {background:white; border:1px solid var(--line); border-radius:12px; padding:16px 20px; height:100%;}
.card-label {color:var(--muted); font-size:.8rem; font-weight:500; display:flex; align-items:center; gap:6px;}
.card-value {font-size:1.6rem; font-weight:700; line-height:1.3; letter-spacing:-.02em; color:var(--ink);
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}
.card-note {color:var(--muted); font-size:.78rem; min-height:1rem;}
.feature {display:flex; gap:12px; padding:14px 0; border-bottom:1px solid var(--line);}
.feature:last-child {border-bottom:none;}
.ficon {width:32px; height:32px; border-radius:8px; display:grid; place-items:center; flex-shrink:0;
  background:var(--accent-soft); color:var(--accent);}
.ftitle {font-weight:600; color:var(--ink); font-size:.92rem;}
.ftext {color:var(--muted); font-size:.85rem; margin-top:2px;}
.chip {display:inline-flex; align-items:center; gap:4px; background:#F1F5F9; color:#475569; padding:3px 10px;
  border-radius:999px; font-size:.75rem; font-weight:500; margin:0 6px 6px 0; border:1px solid var(--line);}
.chip.accent {background:var(--accent-soft); color:var(--accent); border-color:var(--accent-line);}

/* Interview */
.stepper {display:flex; align-items:center; gap:12px; margin:4px 0 16px;}
.stepper .track {flex:1; display:flex; gap:4px;}
.stepper .seg {flex:1; height:4px; border-radius:99px; background:var(--line);}
.stepper .seg.done {background:var(--accent);}
.stepper .seg.now {background:#A5B4FC;}
.stepper .count {font-size:.8rem; color:var(--muted); font-weight:500; white-space:nowrap;}
.qcard {background:white; border:1px solid var(--line); border-left:3px solid var(--accent); border-radius:12px;
  padding:24px 28px; margin:0 0 12px;}
.qmeta {color:var(--muted); font-weight:500; font-size:.78rem; text-transform:uppercase; letter-spacing:.06em;}
.qtext {font-size:1.3rem; font-weight:600; color:var(--ink); line-height:1.45; margin-top:8px; letter-spacing:-.01em;}

/* Scores */
.ring-wrap {display:flex; align-items:center; gap:20px;}
.ring-label {font-weight:600; color:var(--ink); font-size:1rem;}
.ring-sub {color:var(--muted); font-size:.85rem;}
.pill {display:inline-block; font-size:.75rem; font-weight:600; padding:2px 10px; border-radius:999px; margin-bottom:6px;}
.bar-row {margin:10px 0;}
.bar-row:first-child {margin-top:0;}
.bar-top {display:flex; justify-content:space-between; font-size:.85rem; font-weight:500; color:var(--body);}
.bar {height:6px; background:#F1F5F9; border-radius:99px; overflow:hidden; margin-top:6px;}
.bar > div {height:100%; border-radius:99px;}
.list-card {background:white; border:1px solid var(--line); border-radius:12px; padding:16px 20px; height:100%;}
.list-card .lc-title {font-weight:600; color:var(--ink); font-size:.92rem; margin-bottom:8px; display:flex;
  align-items:center; gap:8px;}
.list-card ul {margin:0; padding-left:18px;}
.list-card li {color:var(--body); font-size:.88rem; margin:4px 0;}
.answer-box {background:var(--soft); border:1px solid var(--line); border-radius:10px; padding:12px 16px;
  color:var(--body); font-size:.92rem; line-height:1.6;}
.ideal {background:#FAFAFF; border:1px solid var(--accent-line); border-radius:12px; padding:16px 20px;
  color:#312E81; line-height:1.65; font-size:.92rem;}
.callout {border-radius:10px; padding:12px 16px; font-size:.9rem; display:flex; gap:10px; align-items:flex-start;
  border:1px solid var(--line); background:var(--soft); color:var(--body);}
.callout.good {background:#ECFDF5; border-color:#A7F3D0; color:#065F46;}
.callout.warn {background:#FFFBEB; border-color:#FDE68A; color:#92400E;}
.callout svg {flex-shrink:0; margin-top:2px;}

/* Sidebar profile */
.profile {display:flex; gap:10px; align-items:center; padding:10px; border:1px solid var(--line);
  border-radius:10px; background:white; margin:4px 0 12px;}
.avatar {width:32px; height:32px; border-radius:50%; display:grid; place-items:center; font-weight:600;
  font-size:.8rem; background:var(--accent-soft); color:var(--accent); flex-shrink:0;}
.profile-name {font-weight:600; color:var(--ink); font-size:.86rem; line-height:1.2;}
.profile-mail {font-size:.74rem; color:var(--muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}
.status-row {display:flex; justify-content:space-between; align-items:center; font-size:.78rem; color:var(--muted);
  padding:5px 2px;}
.spill {display:inline-flex; align-items:center; gap:6px; font-weight:500; color:var(--body); max-width:150px;
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}
.dot {display:inline-block; width:7px; height:7px; border-radius:50%; flex-shrink:0;}

/* Login */
.hero {background:linear-gradient(160deg,#EEF2FF 0%,#F8FAFF 60%,#FFFFFF 100%); border:1px solid var(--line);
  border-radius:16px; padding:40px; height:100%;}
.brand {display:flex; align-items:center; gap:10px; font-weight:700; color:var(--ink); font-size:1.05rem;}
.brand-mark {width:32px; height:32px; border-radius:8px; background:var(--accent); display:grid; place-items:center;}
.hero h1 {font-size:2.1rem; font-weight:700; line-height:1.15; letter-spacing:-.03em; margin:40px 0 12px; padding:0;}
.hero p.lead {color:var(--muted); font-size:1rem; line-height:1.6; margin-bottom:24px;}
.hero .feature {border-color:rgba(79,70,229,.12);}
.hero .ficon {background:white; border:1px solid var(--accent-line);}
.auth-title {font-size:1.4rem; font-weight:700; color:var(--ink); letter-spacing:-.02em; margin-top:8px;}
.auth-sub {color:var(--muted); font-size:.9rem; margin:4px 0 16px;}
</style>
"""

ICONS = {
    "spark": "<path d='M12 3l1.9 5.6L19.5 10l-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.4z'/>",
    "file": "<path d='M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z'/><path d='M14 3v6h6'/>",
    "mic": "<rect x='9' y='3' width='6' height='11' rx='3'/><path d='M5 11a7 7 0 0 0 14 0M12 18v3'/>",
    "volume": "<path d='M11 5L6 9H2v6h4l5 4zM15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14'/>",
    "chart": "<path d='M4 20V10M10 20V4M16 20v-7M22 20H2'/>",
    "check": "<path d='M20 6L9 17l-5-5'/>",
    "alert": "<circle cx='12' cy='12' r='9'/><path d='M12 8v4M12 16h.01'/>",
    "target": "<circle cx='12' cy='12' r='9'/><circle cx='12' cy='12' r='5'/><circle cx='12' cy='12' r='1'/>",
    "bulb": "<path d='M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z'/>",
    "trophy": "<path d='M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM17 5h3a3 3 0 0 1-3 4M7 5H4a3 3 0 0 0 3 4'/>",
    "wifi-off": "<path d='M2 2l20 20M8.5 16.5a5 5 0 0 1 7 0M5 13a10 10 0 0 1 5.2-2.8M19 13a10 10 0 0 0-2.4-1.7"
                "M12 20h.01'/>",
}


def icon(name: str, size: int = 16, color: str = "currentColor") -> str:
    return (f"<svg width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='{color}' "
            f"stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true'>{ICONS[name]}</svg>")


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def esc(text) -> str:
    return html.escape(str(text))


def html_block(markup: str):
    st.markdown(markup, unsafe_allow_html=True)


def page_header(eyebrow: str, title: str, subtitle: str = ""):
    html_block(f"<div class='page-head'><div class='eyebrow'>{esc(eyebrow)}</div>"
               f"<div class='page-title'>{esc(title)}</div><div class='page-sub'>{esc(subtitle)}</div></div>")


def section(title: str):
    html_block(f"<div class='section'>{esc(title)}</div>")


def callout(text_html: str, kind: str = "", icon_name: str = "bulb"):
    html_block(f"<div class='callout {kind}'>{icon(icon_name)}<div>{text_html}</div></div>")


def score_color(score: float) -> str:
    return GOOD if score >= 7.5 else WARN if score >= 5 else BAD


def score_label(score: float) -> str:
    return "Excellent" if score >= 8.5 else "Strong" if score >= 7.5 else "Good" if score >= 6 else \
        "Needs practice" if score >= 4 else "Weak"


def ring_svg(score: float, size: int = 112) -> str:
    r = size / 2 - 7
    circ = 2 * 3.14159 * r
    c = size / 2
    return (f"<svg width='{size}' height='{size}' viewBox='0 0 {size} {size}' role='img' "
            f"aria-label='Score {score:.1f} out of 10'>"
            f"<circle cx='{c}' cy='{c}' r='{r}' fill='none' stroke='#EEF2FF' stroke-width='8'/>"
            f"<circle cx='{c}' cy='{c}' r='{r}' fill='none' stroke='{score_color(score)}' stroke-width='8' "
            f"stroke-linecap='round' stroke-dasharray='{circ * score / 10:.1f} {circ:.1f}' "
            f"transform='rotate(-90 {c} {c})'/>"
            f"<text x='50%' y='47%' text-anchor='middle' dominant-baseline='middle' font-size='{size / 4.4:.0f}' "
            f"font-weight='700' fill='{INK}' font-family='Inter, sans-serif'>{score:.1f}</text>"
            f"<text x='50%' y='67%' text-anchor='middle' font-size='{size / 10:.0f}' fill='{MUTED}' "
            f"font-family='Inter, sans-serif'>out of 10</text></svg>")


def score_ring(score: float, title: str, subtitle: str = "", size: int = 112):
    color = score_color(score)
    html_block(f"<div class='card ring-wrap'>{ring_svg(score, size)}<div>"
               f"<span class='pill' style='color:{color};background:{color}14;border:1px solid {color}40'>"
               f"{esc(score_label(score))}</span>"
               f"<div class='ring-label'>{esc(title)}</div><div class='ring-sub'>{esc(subtitle)}</div></div></div>")


def score_bars(items: list[tuple[str, float]]):
    rows = "".join(
        f"<div class='bar-row'><div class='bar-top'><span>{esc(n)}</span><span style='color:{score_color(v)};"
        f"font-weight:600'>{v:g}/10</span></div><div class='bar'><div style='width:{v * 10}%;"
        f"background:{score_color(v)}'></div></div></div>" for n, v in items)
    html_block(f"<div class='card'>{rows}</div>")


def stat_card(label: str, value: str, color: str = INK, note: str = ""):
    html_block(f"<div class='card'><div class='card-label'>{esc(label)}</div>"
               f"<div class='card-value' style='color:{color}' title='{esc(value)}'>{esc(value)}</div>"
               f"<div class='card-note'>{esc(note)}</div></div>")


def features(items: list[tuple[str, str, str]]) -> str:
    return "".join(f"<div class='feature'><div class='ficon'>{icon(i)}</div><div><div class='ftitle'>{esc(t)}"
                   f"</div><div class='ftext'>{esc(d)}</div></div></div>" for i, t, d in items)


def list_card(title: str, items: list[str], empty: str, icon_name: str = "", color: str = ACCENT):
    lis = "".join(f"<li>{esc(i)}</li>" for i in items) or f"<li>{esc(empty)}</li>"
    head = (f"<div class='lc-title'>{icon(icon_name, color=color) if icon_name else ''}{esc(title)}</div>"
            if title else "")
    html_block(f"<div class='list-card'>{head}<ul>{lis}</ul></div>")


def stepper(current: int, total: int):
    segs = "".join(f"<div class='seg {'done' if i < current else 'now' if i == current else ''}'></div>"
                   for i in range(total))
    html_block(f"<div class='stepper'><div class='track'>{segs}</div>"
               f"<div class='count'>Question {current + 1} of {total}</div></div>")


def sidebar_profile(user: dict, statuses: list[tuple[str, str, bool]]):
    initials = "".join(w[0] for w in user["name"].split()[:2]).upper() or "U"
    rows = "".join(
        f"<div class='status-row'><span>{esc(label)}</span><span class='spill' title='{esc(value)}'>"
        f"<span class='dot' style='background:{GOOD if ok else WARN}'></span>{esc(value)}</span></div>"
        for label, value, ok in statuses)
    html_block(f"<div class='profile'><div class='avatar'>{esc(initials)}</div><div style='min-width:0'>"
               f"<div class='profile-name'>{esc(user['name'])}</div>"
               f"<div class='profile-mail'>{esc(user['email'])}</div></div></div>{rows}")


def browser_speak_button(text: str):
    """Read text aloud with the browser's built-in Speech Synthesis API (no network needed)."""
    components.html(f"""
    <style>body{{margin:0;font-family:Inter,system-ui,sans-serif}}
    button{{display:inline-flex;align-items:center;gap:6px;background:white;color:#334155;border:1px solid #E5E7EB;
    padding:8px 14px;border-radius:8px;cursor:pointer;font-size:14px;font-weight:500;font-family:inherit}}
    button:hover{{border-color:#4F46E5;color:#4F46E5}}</style>
    <button id="b" aria-label="Listen to question">{icon("volume", 15)} Listen to question</button>
    <script>
      document.getElementById('b').onclick = () => {{
        speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance({json.dumps(text)});
        u.rate = 0.95; speechSynthesis.speak(u);
      }};
    </script>""", height=42)


@st.cache_data(show_spinner=False, max_entries=64)
def tts_audio(text: str, model: str, voice: str) -> bytes:
    return speech_service.synthesize(text, model, voice)


def listen(text: str, key: str):
    """Hugging Face TTS (cached per question) with a silent fallback to the browser voice."""
    failed = st.session_state.setdefault("tts_failed", False)
    if not speech_service.available() or failed:
        browser_speak_button(text)
        return
    model, voice = config.hf_tts_model(), config.hf_tts_voice()
    audio_key = f"tts_audio_{key}"
    if audio_key not in st.session_state:
        if st.button("Listen to question", icon=":material/volume_up:", key=f"btn_{key}"):
            with st.spinner("Generating voice..."):
                try:
                    st.session_state[audio_key] = tts_audio(text, model, voice)
                except Exception:
                    st.session_state.tts_failed = True
                    st.rerun()
    if audio_key in st.session_state:
        st.audio(st.session_state[audio_key], format="audio/mp3", autoplay=False)


def style_fig(fig, height: int = 280, **extra):
    layout = dict(template="plotly_white", font=dict(family="Inter, sans-serif", color="#334155", size=12),
                  margin=dict(l=8, r=8, t=8, b=8), height=height, paper_bgcolor="rgba(0,0,0,0)",
                  plot_bgcolor="rgba(0,0,0,0)", hoverlabel=dict(font_family="Inter", bgcolor="white"))
    fig.update_layout(**{**layout, **extra})
    fig.update_xaxes(gridcolor="#F1F5F9", zeroline=False, linecolor=LINE)
    fig.update_yaxes(gridcolor="#F1F5F9", zeroline=False, linecolor=LINE)
    return fig


def require_user() -> dict:
    user = st.session_state.get("user")
    if not user:
        st.stop()
    return user
