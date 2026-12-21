import io
import re
from dataclasses import dataclass, field

from pypdf import PdfReader

SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "kotlin", "swift",
    "sql", "postgresql", "mysql", "mongodb", "redis", "django", "flask", "fastapi", "spring",
    "react", "angular", "vue", "next.js", "node.js", "html", "css", "tailwind",
    "docker", "kubernetes", "aws", "azure", "gcp", "git", "linux", "ci/cd", "terraform",
    "machine learning", "deep learning", "pandas", "numpy", "scikit-learn", "tensorflow",
    "pytorch", "nlp", "llm", "power bi", "tableau", "excel", "rest api", "graphql",
    "microservices", "kafka", "spark", "streamlit", "selenium", "testing", "agile",
]


@dataclass
class Resume:
    text: str = ""
    skills: list[str] = field(default_factory=list)

    @property
    def summary(self) -> str:
        return self.text[:6000]


def extract_text(pdf_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(pdf_bytes))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", text)).strip()


def find_skills(text: str) -> list[str]:
    lower = text.lower()
    return [s for s in SKILLS if re.search(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", lower)]


def parse(pdf_bytes: bytes) -> Resume:
    text = extract_text(pdf_bytes)
    return Resume(text=text, skills=find_skills(text))
