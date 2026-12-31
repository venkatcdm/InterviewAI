from streamlit.testing.v1 import AppTest


def listen_page():
    import streamlit as st

    from services import speech_service
    from views import ui

    def fake(text, model, voice):
        if st.session_state.get("tts_should_fail"):
            raise speech_service.SpeechError("boom")
        return b"ID3audio"
    speech_service.synthesize = fake
    ui.tts_audio.clear()
    ui.listen("Tell me about yourself.", key="q1")


def run(monkeypatch, fail: bool):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    at = AppTest.from_function(listen_page)
    at.session_state["tts_should_fail"] = fail
    at.run()
    at.button(key="btn_q1").click().run()
    assert not at.exception
    return at


def test_tts_success_shows_audio(monkeypatch):
    at = run(monkeypatch, fail=False)
    assert at.session_state["tts_audio_q1"] == b"ID3audio"
    assert not at.session_state["tts_failed"]


def test_tts_failure_falls_back_to_browser_voice(monkeypatch):
    at = run(monkeypatch, fail=True)
    assert at.session_state["tts_failed"]
    assert "tts_audio_q1" not in at.session_state
    assert len(at.button) == 0


def test_no_token_uses_browser_voice(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "YOUR_HF_TOKEN_HERE")
    at = AppTest.from_function(listen_page)
    at.run()
    assert not at.exception and len(at.button) == 0
