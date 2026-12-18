from pydantic import BaseModel, Field
from typing import Optional

class Candidate(BaseModel):
    name: str = "Candidate"
    target_role: str = "Cloud Architect"
    years_experience: float = Field(default=0, ge=0, le=60)
    skills: list[str] = []
    resume_text: str = ""

class JobRequest(BaseModel):
    candidate: Candidate
    job_title: str = "Target role"
    job_description: str = Field(min_length=20)

class QuestionRequest(BaseModel):
    target_role: str
    focus_skill: str
    difficulty: str = "intermediate"

class EvaluateRequest(BaseModel):
    target_role: str
    question: str
    answer: str = Field(min_length=10)
    focus_skill: str = ""

class CTCRequest(BaseModel):
    currency: str = "INR"
    current_ctc_lpa: float = Field(gt=0)
    offered_ctc_lpa: float = Field(gt=0)
    offered_fixed_lpa: Optional[float] = Field(default=None, gt=0)
    offered_variable_lpa: float = Field(default=0, ge=0)
    target_ctc_lpa: Optional[float] = Field(default=None, gt=0)

class ReportRequest(BaseModel):
    candidate: Candidate
    job_title: str
    job_description: str = Field(min_length=20)
    interview_question: str = ""
    interview_answer: str = ""
    current_ctc_lpa: Optional[float] = Field(default=None, gt=0)
    offered_ctc_lpa: Optional[float] = Field(default=None, gt=0)


class QuestionBatchRequest(BaseModel):
    target_role: str
    job_description: str = Field(min_length=20)
    count: int = Field(default=5, ge=1, le=15)
    difficulty: str = "intermediate"
