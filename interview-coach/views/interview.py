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
    if st.button("Start a new interview", icon=":material/arrow_forward:", type="primary"):
        st.switch_page(st.session_state.pages["setup"])
    st.stop()

questions = [Question(**q) for q in iv["questions"]]
total = len(questions)
CRITERIA = [("Clarity", "clarity"), ("Technical accuracy", "accuracy"), ("Structure", "structure"),
            ("Depth", "depth")]


def show_feedback(ev: Evaluation, subtitle: str = ""):
    ring_col, bars_col = st.columns([1, 1.3], gap="medium")
    with ring_col:
        ui.score_ring(ev.overall, "Answer score", subtitle)
    with bars_col:
        ui.score_bars([(label, getattr(ev, key)) for label, key in CRITERIA])
    if ev.feedback:
        st.write("")
        ui.callout(f"<b>Coach's note.</b> {esc(ev.feedback)}", "good", "bulb")
    st.write("")
    a, b = st.columns(2, gap="medium")
    with a:
        ui.list_card("What you did well", ev.strengths, "Keep going - add more detail next time.", "check",
                     ui.GOOD)
    with b:
        ui.list_card("What you missed", ev.missed_points, "Nothing major - great job!", "alert", ui.WARN)
    ui.section("Ideal answer")
    ui.html_block(f"<div class='ideal'>{esc(ev.ideal_answer)}</div>")


if iv["done"]:
    results = iv["results"]
    overall = round(sum(r["overall"] for r in results) / len(results), 1)
    ui.page_header("Interview complete", "Your performance report",
                   f"{iv['role']} · {iv['level']} · {total} questions")
    best = max(results, key=lambda r: r["overall"])
    worst = min(results, key=lambda r: r["overall"])
    c1, c2, c3 = st.columns([1.3, 1, 1], gap="medium")
    with c1:
        ui.score_ring(overall, "Session score", f"Across {total} questions")
    with c2:
        ui.stat_card("Strongest topic", best["topic"], ui.GOOD, f"Scored {best['overall']}/10")
    with c3:
        ui.stat_card("Focus area", worst["topic"], ui.BAD, f"Scored {worst['overall']}/10")

    left, right = st.columns(2, gap="medium")
    with left:
        ui.section("Skill breakdown")
        avg = lambda k: round(sum(r[k] for r in results) / len(results), 1)
        ui.score_bars([(label, avg(key)) for label, key in CRITERIA])
    with right:
        ui.section("Top 3 things to improve")
        missed = [m for r in sorted(results, key=lambda r: r["overall"]) for m in r["missed_points"]]
        ui.list_card("", missed[:3], "You covered the key points well. Keep practising!")

    ui.section("Question by question")
    for i, r in enumerate(results, 1):
        with st.expander(f"Q{i} · {r['overall']}/10 · {r['question']}"):
            ui.html_block(f"<div class='answer-box'><b>Your answer:</b> {esc(r['answer_text'])}</div>")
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

ui.html_block(f"<span class='chip accent'>{esc(iv['role'])}</span><span class='chip'>{esc(iv['level'])}</span>"
              f"<span class='chip'>{esc(iv['provider'])}</span>")
ui.stepper(idx, total)
if iv.get("ai_warning"):
    ui.callout(f"<b>AI unavailable - using demo mode.</b> {esc(iv['ai_warning'])}", "warn", "wifi-off")
    st.write("")

ui.html_block(f"<div class='qcard'><div class='qmeta'>{esc(q.topic)} · {esc(q.difficulty)}</div>"
              f"<div class='qtext'>{esc(q.question)}</div></div>")
ui.listen(q.question, key=f"q{iv['session_id']}_{idx}")

current = iv.get("current")
if current is None:
    ans_key = f"ans_{idx}"
    with st.container(border=True):
        if speech_service.available():
            audio = st.audio_input("Record your answer", key=f"aud_{idx}")
            if audio:
                digest = hashlib.md5(audio.getvalue()).hexdigest()
                if st.session_state.get(f"aud_done_{idx}") != digest:
                    with st.spinner("Transcribing your answer..."):
                        try:
                            st.session_state[ans_key] = speech_service.transcribe(audio.getvalue())
                        except speech_service.TranscriptionError as e:
                            ui.callout(esc(str(e)), "warn", "wifi-off")
                    st.session_state[f"aud_done_{idx}"] = digest
        else:
            st.caption(":material/mic_off: Voice answers unlock with a Hugging Face `HF_TOKEN`. Type your answer "
                       "for now.")

        answer = st.text_area("Your answer", key=ans_key, height=200,
                              placeholder="Take a breath, then answer as you would in the real interview...")
        words = len((answer or "").split())
        tone = "green" if 80 <= words <= 200 else "orange" if words else "gray"
        st.caption(f":{tone}[**{words} words**] · aim for 80-200 words with one concrete example")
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
        ui.html_block(f"<div class='answer-box'>{esc(current['answer_text'])}</div>")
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
