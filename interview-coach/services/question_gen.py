import random

from services import llm_client
from services.models import Question, QuestionSet

ROLES = ["Backend Developer", "Frontend Developer", "Full Stack Developer", "Data Analyst",
         "Data Scientist / ML Engineer", "DevOps Engineer", "Software Tester (QA)", "HR / Behavioural Round"]
LEVELS = ["Fresher", "Junior (1-3 yrs)", "Senior (4+ yrs)"]

SYSTEM = ("You are a senior technical interviewer at a top product company. "
          "You write realistic, specific interview questions and always reply with valid JSON only.")

PROMPT = """Create {n} interview questions for a {level} candidate applying for: {role}.

Candidate resume (may be empty):
\"\"\"
{resume}
\"\"\"

Rules:
- About half the questions must be about the candidate's own projects/skills from the resume (if a resume is given).
- Mix concept questions, practical/scenario questions, and one behavioural question.
- Match difficulty to the level.
- For each question list 3-5 key points a strong answer must cover.

Return JSON exactly in this shape:
{{"questions": [{{"question": "...", "topic": "short topic name", "difficulty": "easy|medium|hard", "key_points": ["...", "..."]}}]}}
"""

BANK = {
    "Backend Developer": [
        ("Explain the difference between SQL and NoSQL databases. When would you choose each?", "Databases",
         ["structured schema vs flexible schema", "ACID transactions", "horizontal scaling", "use-case examples"]),
        ("What is a REST API? Explain HTTP methods and status codes.", "APIs",
         ["stateless", "resources and URLs", "GET POST PUT DELETE", "status codes 200 404 500"]),
        ("How would you design a URL shortener?", "System Design",
         ["unique id or hash generation", "database storage", "redirect", "caching", "scaling"]),
        ("What is database indexing and what are its trade-offs?", "Databases",
         ["faster reads", "b-tree", "slower writes", "extra storage"]),
        ("How do you handle authentication in a web API?", "Security",
         ["password hashing", "tokens or jwt", "sessions", "https", "expiry"]),
    ],
    "Frontend Developer": [
        ("Explain the virtual DOM and why frameworks like React use it.", "React",
         ["in-memory representation", "diffing", "batch updates", "performance"]),
        ("What is the difference between let, const and var?", "JavaScript",
         ["scope", "hoisting", "reassignment", "block scope"]),
        ("How do you make a website responsive?", "CSS",
         ["media queries", "flexbox or grid", "relative units", "mobile first"]),
        ("How would you improve the loading performance of a slow web page?", "Performance",
         ["lazy loading", "minify and bundle", "caching", "image optimization", "cdn"]),
        ("Explain event bubbling and event delegation.", "JavaScript",
         ["propagation up the dom", "stopPropagation", "single listener on parent", "performance"]),
    ],
    "Data Analyst": [
        ("What is the difference between INNER JOIN and LEFT JOIN?", "SQL",
         ["matching rows only", "all rows from left table", "null for missing", "example"]),
        ("How do you handle missing values in a dataset?", "Data Cleaning",
         ["identify missing", "drop rows", "impute mean or median", "impact on analysis"]),
        ("Explain mean, median and mode. When is median better than mean?", "Statistics",
         ["average", "middle value", "most frequent", "outliers skew mean"]),
        ("How would you present findings to a non-technical manager?", "Communication",
         ["key insight first", "simple charts", "business impact", "recommendation"]),
    ],
    "HR / Behavioural Round": [
        ("Tell me about yourself.", "Introduction",
         ["background", "key skills", "achievements", "why this role"]),
        ("Describe a time you faced a conflict in a team and how you resolved it.", "Teamwork",
         ["situation", "task", "action", "result", "learning"]),
        ("What is your biggest weakness?", "Self-awareness",
         ["honest weakness", "impact", "steps to improve", "progress"]),
        ("Why should we hire you?", "Motivation",
         ["relevant skills", "evidence", "fit with company", "enthusiasm"]),
    ],
}
GENERIC = [
    ("Walk me through the most challenging project on your resume.", "Projects",
     ["problem", "your role", "technical decisions", "result", "learning"]),
    ("Explain object-oriented programming and its four pillars.", "Fundamentals",
     ["encapsulation", "inheritance", "polymorphism", "abstraction", "example"]),
    ("How do you debug a problem you have never seen before?", "Problem Solving",
     ["reproduce", "read logs or errors", "isolate", "hypothesis", "verify fix"]),
    ("What is Git and how do you use branches in a team?", "Tools",
     ["version control", "branches", "pull request", "merge conflicts"]),
    ("Describe a time you learned a new technology quickly.", "Behavioural",
     ["situation", "approach to learning", "result", "learning"]),
]


def build_prompt(role: str, level: str, resume_text: str, n: int) -> str:
    return PROMPT.format(n=n, role=role, level=level, resume=resume_text[:6000] or "(no resume)")


def offline_questions(role: str, skills: list[str], n: int) -> list[Question]:
    pool = list(BANK.get(role, [])) + GENERIC
    picked = [Question(question=q, topic=t, key_points=k) for q, t, k in pool]
    for s in reversed(skills[:3]):
        picked.insert(0, Question(
            question=f"Your resume mentions {s}. Explain a real problem you solved using {s}.",
            topic=s.title(), key_points=["context of the problem", f"how {s} was used",
                                         "challenges faced", "result or impact"]))
    head, tail = picked[:3], picked[3:]
    random.shuffle(tail)
    return (head + tail)[:n]


def generate(role: str, level: str, resume_text: str, skills: list[str], n: int = 5) -> tuple[list[Question], str]:
    try:
        result, provider = llm_client.generate(build_prompt(role, level, resume_text, n), SYSTEM, QuestionSet)
        if result.questions:
            return result.questions[:n], provider
    except llm_client.LLMUnavailable:
        pass
    return offline_questions(role, skills, n), "Demo mode"
