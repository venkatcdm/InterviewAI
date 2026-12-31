import json

import pytest

from services import evaluator, llm_client, question_gen, resume_parser
from services.models import Evaluation, Question
from services.store import AuthError, LocalStore


@pytest.fixture(autouse=True)
def no_keys(monkeypatch):
    for k in ("HF_TOKEN", "SUPABASE_URL", "SUPABASE_ANON_KEY", "HF_MODEL", "HF_FALLBACK_MODEL", "HF_STT_MODEL",
              "HF_WHISPER_MODEL", "HF_STT_FALLBACK_MODEL", "HF_TTS_MODEL", "HF_TTS_VOICE"):
        monkeypatch.setenv(k, "")


def test_placeholder_token_counts_as_missing(monkeypatch):
    from services import config
    monkeypatch.setenv("HF_TOKEN", config.PLACEHOLDER)
    assert not config.has_llm()
    monkeypatch.setenv("HF_TOKEN", "hf_real")
    assert config.has_llm() and len(llm_client.providers()) == 2


def test_extract_json_handles_code_fences():
    assert llm_client.extract_json('```json\n{"a": 1}\n```') == {"a": 1}
    assert llm_client.extract_json('Sure! {"a": [1, 2]}') == {"a": [1, 2]}


def test_evaluation_clamps_scores():
    ev = Evaluation(clarity=15, accuracy=-2, structure="7.6", depth=5)
    assert (ev.clarity, ev.accuracy, ev.structure) == (10, 1, 8)
    assert ev.overall == 6.0


def test_generate_falls_back_to_second_provider(monkeypatch):
    good = json.dumps({"clarity": 8, "accuracy": 8, "structure": 8, "depth": 8})
    monkeypatch.setattr(llm_client, "providers", lambda: [
        ("DeepSeek", lambda p, s: "not json"), ("Kimi", lambda p, s: good)])
    ev, provider = llm_client.generate("p", "s", Evaluation)
    assert provider == "Kimi" and ev.overall == 8


class FakeResponse:
    def __init__(self, payload=None, url="https://router.huggingface.co/v1/chat/completions",
                 ctype="application/json", status=200):
        self.payload, self.url, self.status_code = payload, url, status
        self.headers = {"content-type": ctype}
        self.ok = status < 400

    def json(self):
        return self.payload

    def raise_for_status(self):
        if not self.ok:
            raise llm_client.requests.HTTPError(str(self.status_code))


def chat(content):
    return FakeResponse({"choices": [{"message": {"content": content}}]})


def test_real_hf_path_questions_and_scoring(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    replies = iter([
        chat('Here you go:\n```json\n{"questions": [{"question": "Explain your FastAPI project.", '
             '"topic": "FastAPI", "difficulty": "medium", "key_points": ["async", "pydantic"]}]}\n```'),
        chat('{"clarity": 8, "accuracy": 7, "structure": 9, "depth": 6, "strengths": ["clear"], '
             '"missed_points": ["pydantic"], "feedback": "Good.", "ideal_answer": "..."}'),
    ])
    sent = []
    monkeypatch.setattr(llm_client.requests, "post", lambda url, **kw: sent.append(kw) or next(replies))
    qs, provider = question_gen.generate("Backend Developer", "Fresher", "FastAPI", ["fastapi"], 1)
    assert provider == "DeepSeek-V4.1-Flash" and qs[0].topic == "FastAPI"
    ev, provider = evaluator.evaluate(qs[0], "I used async endpoints.", "Backend Developer", "Fresher")
    assert ev.overall == 7.5 and provider == "DeepSeek-V4.1-Flash"
    assert sent[0]["headers"]["Authorization"] == "Bearer hf_test"
    assert sent[0]["json"]["model"] == "deepseek-ai/DeepSeek-V4.1-Flash"


def test_firewall_block_is_reported(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    monkeypatch.setattr(llm_client.requests, "post", lambda url, **kw: FakeResponse(
        url="https://copilot.cloud.microsoft/?reason=CATEGORY_DENIED", ctype="text/html"))
    qs, provider = question_gen.generate("Backend Developer", "Fresher", "", [], 3)
    assert provider == "Demo mode" and len(qs) == 3
    assert "blocked" in llm_client.last_error


def test_generate_without_keys_raises():
    with pytest.raises(llm_client.LLMUnavailable):
        llm_client.generate("p", "s", Evaluation)


def test_find_skills():
    skills = resume_parser.find_skills("Built REST API with Python, FastAPI and Docker. Learning Go.")
    assert {"python", "fastapi", "docker", "rest api", "go"} <= set(skills)
    assert "java" not in skills


def test_offline_questions_use_resume_skills():
    qs, provider = question_gen.generate("Backend Developer", "Fresher", "", ["python", "docker"], 5)
    assert provider == "Demo mode" and len(qs) == 5
    assert "python" in qs[0].question


def test_offline_evaluation_rewards_coverage():
    q = Question(question="SQL vs NoSQL?", key_points=["structured schema", "horizontal scaling"])
    weak, _ = evaluator.evaluate(q, "They are databases.", "Backend", "Fresher")
    strong, _ = evaluator.evaluate(q, "SQL uses a structured schema with tables and ACID. NoSQL offers "
                                      "flexible documents and easy horizontal scaling across servers. For "
                                      "example, banking uses SQL because consistency matters.", "Backend", "Fresher")
    assert strong.overall > weak.overall
    empty, _ = evaluator.evaluate(q, "  ", "Backend", "Fresher")
    assert empty.overall == 1


def test_local_store_roundtrip(tmp_path):
    store = LocalStore(tmp_path / "t.db")
    user = store.sign_up("A@b.com", "secret1", "Asha")
    with pytest.raises(AuthError):
        store.sign_up("a@b.com", "secret1", "x")
    with pytest.raises(AuthError):
        store.sign_in("a@b.com", "wrong")
    assert store.sign_in("a@b.com", "secret1")["id"] == user["id"]

    sid = store.create_session(user["id"], "Backend Developer", "Fresher", None)
    store.add_answer(sid, {"question": "Q", "topic": "T", "answer_text": "A", "clarity": 7, "accuracy": 7,
                           "structure": 7, "depth": 7, "overall": 7.0, "strengths": ["s"], "missed_points": []})
    assert store.list_sessions(user["id"]) == []
    store.finish_session(sid, 7.0)
    assert len(store.list_sessions(user["id"])) == 1
    assert store.list_answers([sid])[0]["strengths"] == ["s"]
    store.delete_user_data(user["id"])
    assert store.list_sessions(user["id"]) == []
