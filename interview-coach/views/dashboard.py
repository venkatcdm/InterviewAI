import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from views import ui
from views.ui import esc

user = ui.require_user()
store = st.session_state.store
CHART = {"displayModeBar": False}

ui.page_header("Insights", "Your progress", "Track your scores, find weak spots and see how far you've come.")

sessions = store.list_sessions(user["id"])
if not sessions:
    with st.container(border=True):
        ui.html_block("<div style='text-align:center;padding:32px 0'>"
                      f"<div class='ficon' style='margin:0 auto 12px'>{ui.icon('chart')}</div>"
                      "<div class='ftitle' style='font-size:1.05rem'>No interviews yet</div>"
                      "<div class='ftext'>Finish your first mock interview and your insights will appear here."
                      "</div></div>")
    if st.button("Start your first interview", icon=":material/arrow_forward:", type="primary"):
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
    ui.stat_card("Interviews", str(len(sdf)), note="completed")
with c2:
    ui.stat_card("Questions", str(len(adf)), note="answered")
with c3:
    ui.stat_card("Average score", f"{avg:.1f}", ui.score_color(avg), ui.score_label(avg))
with c4:
    ui.stat_card("Latest score", f"{latest:.1f}", ui.score_color(latest),
                 f"{delta:+.1f} since your first interview" if delta is not None else "Keep practising")

st.write("")
left, right = st.columns([1.4, 1], gap="medium")
with left:
    with st.container(border=True):
        ui.html_block("<h5>Score trend</h5>")
        fig = go.Figure(go.Scatter(x=sdf["session"], y=sdf["overall_score"], mode="lines+markers",
                                   line=dict(color=ui.ACCENT, width=2.5, shape="spline"),
                                   marker=dict(size=8, color=ui.ACCENT, line=dict(color="white", width=2)),
                                   fill="tozeroy", fillcolor="rgba(79,70,229,.08)",
                                   customdata=sdf["role"], hovertemplate="Interview %{x}<br>%{customdata}"
                                                                         "<br>Score %{y}<extra></extra>"))
        ui.style_fig(fig, 260)
        fig.update_yaxes(range=[0, 10.5])
        fig.update_xaxes(dtick=1, title="Interview #", showgrid=False)
        st.plotly_chart(fig, use_container_width=True, config=CHART)
with right:
    with st.container(border=True):
        ui.html_block("<h5>Skill profile</h5>")
        crit = ["clarity", "accuracy", "structure", "depth"]
        means = [round(adf[c].mean(), 1) for c in crit]
        radar = go.Figure(go.Scatterpolar(r=means + means[:1], theta=[c.title() for c in crit + crit[:1]],
                                          fill="toself", line=dict(color=ui.ACCENT, width=2),
                                          fillcolor="rgba(79,70,229,.12)"))
        ui.style_fig(radar, 260, showlegend=False, margin=dict(l=72, r=72, t=28, b=28),
                     polar=dict(radialaxis=dict(range=[0, 10], gridcolor="#E5E7EB", showticklabels=False,
                                                linecolor="#E5E7EB"),
                                angularaxis=dict(gridcolor="#E5E7EB", linecolor="#E5E7EB"),
                                bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(radar, use_container_width=True, config=CHART)

topics = adf.groupby("topic")["overall"].agg(["mean", "count"]).reset_index().sort_values("mean")
weak = topics[topics["mean"] < 6]["topic"].tolist()
t_left, t_right = st.columns([1.4, 1], gap="medium")
with t_left:
    with st.container(border=True):
        ui.html_block("<h5>Score by topic</h5><div class='muted'>Weakest first</div>")
        bars = go.Figure(go.Bar(x=topics["mean"], y=topics["topic"], orientation="h",
                                marker=dict(color=[ui.score_color(v) for v in topics["mean"]],
                                            line_width=0, cornerradius=4),
                                customdata=topics["count"],
                                hovertemplate="%{y}<br>Avg %{x:.1f} · %{customdata} answers<extra></extra>"))
        ui.style_fig(bars, max(220, 34 * len(topics)), bargap=.4)
        bars.update_xaxes(range=[0, 10])
        bars.update_yaxes(showgrid=False)
        st.plotly_chart(bars, use_container_width=True, config=CHART)
with t_right:
    if weak:
        ui.list_card("Practise these next", weak[:5], "", "target", ui.WARN)
    else:
        ui.list_card("No weak topics", ["Every topic is at 6/10 or higher."], "", "trophy", ui.GOOD)
    st.write("")
    strongest = topics.sort_values("mean", ascending=False)["topic"].head(3).tolist()
    ui.list_card("Your strongest topics", strongest, "", "check", ui.GOOD)

ui.section("Interview history")
for s in reversed(sessions):
    rows = [a for a in answers if a["session_id"] == s["id"]]
    when = pd.to_datetime(s["created_at"]).strftime("%d %b %Y, %H:%M")
    with st.expander(f"{s['overall_score']}/10 · {s['role']} ({s['level']}) · {when}"):
        for a in rows:
            ui.html_block(
                f"<div style='display:flex;justify-content:space-between;gap:16px;margin-top:8px'>"
                f"<span style='color:#0F172A;font-weight:600'>{esc(a['question'])}</span>"
                f"<span style='color:{ui.score_color(a['overall'])};font-weight:700;white-space:nowrap'>"
                f"{a['overall']}/10</span></div><span class='chip'>{esc(a['topic'])}</span>"
                f"<div class='answer-box' style='font-size:.85rem'>{esc(a['answer_text'])}</div>")

st.write("")
with st.expander("Privacy & data", icon=":material/settings:"):
    st.write("Delete all your interview sessions, answers and uploaded resumes.")
    if st.checkbox("I understand this cannot be undone"):
        if st.button("Delete my data", icon=":material/delete:"):
            store.delete_user_data(user["id"])
            st.session_state.pop("interview", None)
            st.success("All your data was deleted.")
            st.rerun()
