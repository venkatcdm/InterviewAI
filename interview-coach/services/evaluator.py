import re

from services import llm_client
from services.models import Evaluation, Question

SYSTEM = ("You are a strict but encouraging interview coach. You grade interview answers fairly "
          "against a rubric and always reply with valid JSON only.")

PROMPT = """Role: {role} ({level})
Question: {question}
Key points a strong answer should cover: {key_points}

Candidate's answer:
\"\"\"
{answer}
\"\"\"

Score each criterion from 1 to 10:
- clarity: is it easy to follow and well worded?
- accuracy: are the technical facts correct?
- structure: logical order (use STAR for behavioural questions)?
- depth: does it cover the key points with examples?

Be honest: an empty, off-topic or one-line answer must score 1-3.
Write the ideal_answer as a strong spoken answer of 80-150 words.

Return JSON exactly in this shape:
{{"clarity": 0, "accuracy": 0, "structure": 0, "depth": 0,
  "strengths": ["..."], "missed_points": ["..."],
  "feedback": "2-3 sentences of specific advice", "ideal_answer": "..."}}
"""


def build_prompt(q: Question, answer: str, role: str, level: str) -> str:
    return PROMPT.format(role=role, level=level, question=q.question,
                         key_points="; ".join(q.key_points) or "(use your judgement)",
                         answer=answer.strip() or "(no answer)")


def _covered(point: str, answer: str) -> bool:
    words = [w for w in re.findall(r"[a-z0-9+#]+", point.lower()) if len(w) > 3]
    return bool(words) and sum(w in answer for w in words) >= max(1, len(words) // 2)


def offline_evaluate(q: Question, answer: str) -> Evaluation:
    text = answer.lower()
    words = len(text.split())
    covered = [p for p in q.key_points if _covered(p, text)]
    missed = [p for p in q.key_points if p not in covered]
    coverage = len(covered) / len(q.key_points) if q.key_points else 0.5
    length = min(words / 120, 1.0)
    sentences = max(1, len(re.findall(r"[.!?]", answer)))
    avg_sentence = words / sentences
    clarity = 3 + 6 * length - (2 if avg_sentence > 35 else 0)
    structure = 2 + 4 * length + (2 if sentences >= 3 else 0) + (
        2 if re.search(r"\b(first|then|finally|for example|because|result)\b", text) else 0)
    return Evaluation(
        clarity=clarity, accuracy=2 + 8 * coverage, structure=structure, depth=1 + 6 * coverage + 3 * length,
        strengths=[f"Covered: {p}" for p in covered] or (["Attempted the question"] if words else []),
        missed_points=missed,
        feedback=("Demo-mode feedback (no AI key configured): scored by key-point coverage and answer length. "
                  + ("Add more detail and a concrete example." if words < 60 else
                     "Good length - make sure every key point is covered explicitly.")),
        ideal_answer="A strong answer would cover: " + "; ".join(q.key_points) + ".",
    )


def evaluate(q: Question, answer: str, role: str, level: str) -> tuple[Evaluation, str]:
    if not answer.strip():
        return Evaluation(clarity=1, accuracy=1, structure=1, depth=1,
                          missed_points=q.key_points, feedback="No answer was given.",
                          ideal_answer="Cover: " + "; ".join(q.key_points)), "-"
    try:
        return llm_client.generate(build_prompt(q, answer, role, level), SYSTEM, Evaluation)
    except llm_client.LLMUnavailable:
        return offline_evaluate(q, answer), "Demo mode"
