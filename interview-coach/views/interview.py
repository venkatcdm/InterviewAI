import hashlib

import streamlit as st

from services import evaluator, speech_service
from services.models import Evaluation, Question
from views import ui
from views.ui import esc

ui.require_user()
store = st.session_state.store
iv = st.session_state.get("interview")

if not iv:
    ui.page_header("Interview room", "No interview running", "Set one up in under a minute.")
    if st.button("Start a new interview →", type="primary"):
        st.switch_page(st.session_state.pages["setup"])
    st.stop()

questions = [Question(**q) for q in iv["questions"]]
total = len(questions)


def show_feedback(ev: Evaluation, subtitle: str = ""):
    ring_col, bars_col = st.columns([1, 1.3], gap="medium")
    with ring_col:
        ui.score_ring(ev.overall, "Answer score", subtitle)
    with bars_col:
        ui.score_bars([("Clarity", ev.clarity), ("Technical accuracy", ev.accuracy),
                       ("Structure", ev.structure), ("Depth", ev.depth)])
    if ev.feedback:
        st.markdown(f"<div class='tip' style='margin-top:1rem'>🧠 <b>Coach says:</b> {esc(ev.feedback)}</div>",
                    unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        ui.list_card("✅ What you did well", ev.strengths, "Keep going - add more detail next time.")
    with b:
        ui.list_card("⚠️ What you missed", ev.missed_points, "Nothing major - great job!")
    st.markdown("<div style='margin-top:1rem;font-weight:700;color:#0F172A'>💡 Ideal answer</div>",
                unsafe_allow_html=True)
    st.markdown(f"<div class='ideal'>{esc(ev.ideal_answer)}</div>", unsafe_allow_html=True)


if iv["done"]:
    results = iv["results"]
    overall = round(sum(r["overall"] for r in results) / len(results), 1)
    ui.page_header("Interview complete 🎉", "Your performance report", f"{iv['role']} · {iv['level']} · "
                   f"{total} questions")
    best = max(results, key=lambda r: r["overall"])
    worst = min(results, key=lambda r: r["overall"])
    c1, c2, c3 = st.columns([1.3, 1, 1], gap="medium")
    with c1:
        ui.score_ring(overall, "Session score", f"Across {total} questions", size=130)
    with c2:
        ui.stat_card("💪 Strongest topic", esc(best["topic"]), "#10B981", f"Scored {best['overall']}/10")
    with c3:
        ui.stat_card("🎯 Focus area", esc(worst["topic"]), "#EF4444", f"Scored {worst['overall']}/10")

    st.write("")
    left, right = st.columns([1, 1], gap="medium")
    with left:
        avg = lambda k: round(sum(r[k] for r in results) / len(results), 1)
        st.markdown("##### Skill breakdown")
        ui.score_bars([("Clarity", avg("clarity")), ("Technical accuracy", avg("accuracy")),
                       ("Structure", avg("structure")), ("Depth", avg("depth"))])
    with right:
        st.markdown("##### Top 3 things to improve")
        missed = [m for r in sorted(results, key=lambda r: r["overall"]) for m in r["missed_points"]]
        ui.list_card("", missed[:3], "You covered the key points well. Keep practising!")

    st.markdown("##### Question by question")
    for i, r in enumerate(results, 1):
        with st.expander(f"Q{i} · {r['overall']}/10 · {r['question']}"):
            st.markdown(f"<div class='answer-box'><b>Your answer:</b> {esc(r['answer_text'])}</div>",
                        unsafe_allow_html=True)
            st.write("")
            show_feedback(Evaluation(**r))

    st.write("")
    a, b = st.columns(2)
    if a.button("View dashboard", icon=":material/insights:", use_container_width=True):
        st.switch_page(st.session_state.pages["dashboard"])
    if b.button("Start another interview", icon=":material/replay:", type="primary", use_container_width=True):
        del st.session_state.interview
        st.switch_page(st.session_state.pages["setup"])
    st.stop()

idx = iv["idx"]
q = questions[idx]

top_l, top_r = st.columns([3, 1])
with top_l:
    st.markdown(f"<span class='chip'>💼 {esc(iv['role'])}</span><span class='chip gray'>{esc(iv['level'])}</span>"
                f"<span class='chip gray'>⚡ {esc(iv['provider'])}</span>", unsafe_allow_html=True)
with top_r:
    st.markdown(f"<div style='text-align:right;font-weight:700;color:#0F172A'>{idx + 1}"
                f"<span style='color:#94A3B8'> / {total}</span></div>", unsafe_allow_html=True)
ui.steps(idx, total)
if iv.get("ai_warning"):
    st.warning(f"AI unavailable, using demo mode. {iv['ai_warning']}", icon="📡")

st.markdown(f"<div class='qcard'><div class='qnum'>Question {idx + 1} · {esc(q.topic)} · {esc(q.difficulty)}"
            f"</div><div class='qtext'>{esc(q.question)}</div></div>", unsafe_allow_html=True)
ui.speak_button(q.question, key=f"tts_{idx}")

current = iv.get("current")
if current is None:
    ans_key = f"ans_{idx}"
    if speech_service.available():
        audio = st.audio_input("🎙️ Record your answer", key=f"aud_{idx}")
        if audio:
            digest = hashlib.md5(audio.getvalue()).hexdigest()
            if st.session_state.get(f"aud_done_{idx}") != digest:
                with st.spinner("Transcribing your answer..."):
                    try:
                        st.session_state[ans_key] = speech_service.transcribe(audio.getvalue())
                    except speech_service.TranscriptionError as e:
                        st.error(str(e))
                st.session_state[f"aud_done_{idx}"] = digest
    else:
        st.caption("🎙️ Voice answers unlock with a free Hugging Face HF_TOKEN. Type your answer for now.")

    answer = st.text_area("Your answer", key=ans_key, height=200,
                          placeholder="Take a breath, then answer as you would in the real interview...")
    words = len((answer or "").split())
    st.caption(f"{words} words · aim for 80-200 words with one concrete example")
    c1, c2 = st.columns([4, 1])
    submit = c1.button("Submit answer", icon=":material/send:", type="primary", use_container_width=True)
    skip = c2.button("Skip", use_container_width=True)

    if submit or skip:
        text = "" if skip else answer
        with st.spinner("Your AI coach is reviewing the answer..."):
            ev, provider = evaluator.evaluate(q, text, iv["role"], iv["level"])
        result = {"question": q.question, "topic": q.topic, "answer_text": text or "(skipped)",
                  **ev.model_dump(), "overall": ev.overall, "provider": provider}
        store.add_answer(iv["session_id"], result)
        iv["results"].append(result)
        iv["current"] = result
        st.rerun()
else:
    with st.expander("Your answer", expanded=False):
        st.markdown(f"<div class='answer-box'>{esc(current['answer_text'])}</div>", unsafe_allow_html=True)
    show_feedback(Evaluation(**current), f"Reviewed by {current['provider']}")
    st.write("")
    last = idx + 1 == total
    if st.button("Finish & see report" if last else "Next question", type="primary",
                 icon=":material/flag:" if last else ":material/arrow_forward:", use_container_width=True):
        iv["current"] = None
        if last:
            iv["done"] = True
            overall = round(sum(r["overall"] for r in iv["results"]) / len(iv["results"]), 1)
            store.finish_session(iv["session_id"], overall)
        else:
            iv["idx"] += 1
        st.rerun()
