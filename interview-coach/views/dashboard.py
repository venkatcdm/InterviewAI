import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from views import ui
from views.ui import esc

user = ui.require_user()
store = st.session_state.store

LAYOUT = dict(template="plotly_white", font=dict(family="Inter", color="#334155"),
              margin=dict(l=10, r=10, t=10, b=10), height=300, paper_bgcolor="rgba(0,0,0,0)",
              plot_bgcolor="rgba(0,0,0,0)")

ui.page_header("Insights", "Your progress", "Track your scores, find weak spots, and see how far you've come.")

sessions = store.list_sessions(user["id"])
if not sessions:
    st.markdown("<div class='card' style='text-align:center;padding:3rem'><div style='font-size:2.5rem'>📭</div>"
                "<div class='feature-title' style='font-size:1.2rem'>No interviews yet</div>"
                "<div class='feature-text'>Finish your first mock interview and your insights will appear here."
                "</div></div>", unsafe_allow_html=True)
    st.write("")
    if st.button("Start your first interview →", type="primary"):
        st.switch_page(st.session_state.pages["setup"])
    st.stop()

answers = store.list_answers([s["id"] for s in sessions])
sdf = pd.DataFrame(sessions)
sdf["created_at"] = pd.to_datetime(sdf["created_at"])
sdf["session"] = range(1, len(sdf) + 1)
adf = pd.DataFrame(answers)

avg, latest = sdf["overall_score"].mean(), sdf["overall_score"].iloc[-1]
delta = latest - sdf["overall_score"].iloc[0] if len(sdf) > 1 else None
c1, c2, c3, c4 = st.columns(4)
with c1:
    ui.stat_card("🎤 Interviews", str(len(sdf)), note="completed")
with c2:
    ui.stat_card("💬 Questions", str(len(adf)), note="answered")
with c3:
    ui.stat_card("⭐ Average score", f"{avg:.1f}", ui.score_color(avg), ui.score_label(avg))
with c4:
    ui.stat_card("🚀 Latest score", f"{latest:.1f}", ui.score_color(latest),
                 f"{delta:+.1f} since your first interview" if delta is not None else "Keep practising!")

st.write("")
left, right = st.columns([1.4, 1], gap="medium")
with left:
    with st.container(border=True):
        st.markdown("**Score trend**")
        fig = go.Figure(go.Scatter(x=sdf["session"], y=sdf["overall_score"], mode="lines+markers",
                                   line=dict(color="#6366F1", width=3, shape="spline"),
                                   marker=dict(size=9, color="#6366F1", line=dict(color="white", width=2)),
                                   fill="tozeroy", fillcolor="rgba(99,102,241,.12)",
                                   customdata=sdf["role"], hovertemplate="Interview %{x}<br>%{customdata}"
                                                                         "<br>Score %{y}<extra></extra>"))
        fig.update_layout(**LAYOUT, yaxis=dict(range=[0, 10.5], gridcolor="#F1F5F9"),
                          xaxis=dict(dtick=1, title="Interview #", showgrid=False))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
with right:
    with st.container(border=True):
        st.markdown("**Skill profile**")
        crit = ["clarity", "accuracy", "structure", "depth"]
        means = [round(adf[c].mean(), 1) for c in crit]
        radar = go.Figure(go.Scatterpolar(r=means + means[:1], theta=[c.title() for c in crit + crit[:1]],
                                          fill="toself", line=dict(color="#8B5CF6", width=2),
                                          fillcolor="rgba(139,92,246,.25)"))
        radar.update_layout(**{**LAYOUT, "margin": dict(l=60, r=60, t=30, b=30)}, showlegend=False,
                            polar=dict(radialaxis=dict(range=[0, 10], gridcolor="#E2E8F0", showticklabels=False),
                                       angularaxis=dict(gridcolor="#E2E8F0"), bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(radar, use_container_width=True, config={"displayModeBar": False})

topics = adf.groupby("topic")["overall"].agg(["mean", "count"]).reset_index().sort_values("mean")
weak = topics[topics["mean"] < 6]["topic"].tolist()
t_left, t_right = st.columns([1.4, 1], gap="medium")
with t_left:
    with st.container(border=True):
        st.markdown("**Score by topic** · weakest first")
        fig = px.bar(topics, x="mean", y="topic", orientation="h", color="mean",
                     color_continuous_scale=["#EF4444", "#F59E0B", "#10B981"], range_color=[1, 10],
                     hover_data={"count": True, "mean": ":.1f"})
        fig.update_traces(marker_line_width=0)
        fig.update_layout(**{**LAYOUT, "height": max(260, 38 * len(topics))}, coloraxis_showscale=False,
                          xaxis=dict(range=[0, 10], title="", gridcolor="#F1F5F9"), yaxis_title="", bargap=.35)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
with t_right:
    if weak:
        ui.list_card("🎯 Practise these next", weak[:5], "")
    else:
        ui.list_card("🏆 No weak topics", ["Every topic is at 6/10 or higher."], "")
    st.write("")
    strongest = topics.sort_values("mean", ascending=False)["topic"].head(3).tolist()
    ui.list_card("💪 Your strongest topics", strongest, "")

st.markdown("##### Interview history")
for s in reversed(sessions):
    rows = [a for a in answers if a["session_id"] == s["id"]]
    when = pd.to_datetime(s["created_at"]).strftime("%d %b %Y, %H:%M")
    with st.expander(f"{s['overall_score']}/10 · {s['role']} ({s['level']}) · {when}"):
        for a in rows:
            st.markdown(
                f"<div style='display:flex;justify-content:space-between;gap:1rem;margin-top:.6rem'>"
                f"<b style='color:#0F172A'>{esc(a['question'])}</b><span style='color:{ui.score_color(a['overall'])};"
                f"font-weight:800;white-space:nowrap'>{a['overall']}/10</span></div>"
                f"<span class='chip gray'>{esc(a['topic'])}</span>"
                f"<div class='answer-box' style='font-size:.85rem'>{esc(a['answer_text'])}</div>",
                unsafe_allow_html=True)

st.write("")
with st.expander("⚙️ Privacy & data"):
    st.write("Delete all your interview sessions, answers, and uploaded resumes.")
    if st.checkbox("I understand this cannot be undone"):
        if st.button("Delete my data", icon=":material/delete:"):
            store.delete_user_data(user["id"])
            st.session_state.pop("interview", None)
            st.success("All your data was deleted.")
            st.rerun()
