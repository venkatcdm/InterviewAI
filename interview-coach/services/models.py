from pydantic import BaseModel, Field, field_validator


class Question(BaseModel):
    question: str
    topic: str = "General"
    difficulty: str = "medium"
    key_points: list[str] = Field(default_factory=list)


class QuestionSet(BaseModel):
    questions: list[Question]


class Evaluation(BaseModel):
    clarity: int
    accuracy: int
    structure: int
    depth: int
    strengths: list[str] = Field(default_factory=list)
    missed_points: list[str] = Field(default_factory=list)
    feedback: str = ""
    ideal_answer: str = ""

    @field_validator("clarity", "accuracy", "structure", "depth", mode="before")
    @classmethod
    def clamp(cls, v):
        return max(1, min(10, round(float(v))))

    @property
    def overall(self) -> float:
        return round((self.clarity + self.accuracy + self.structure + self.depth) / 4, 1)
