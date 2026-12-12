"""Request models. FastAPI rejects invalid input automatically (HTTP 422)."""
from typing import Literal

from pydantic import BaseModel, Field


class StudentInput(BaseModel):
    """Mid-semester information used by the early-warning model."""
    age: int = Field(ge=15, le=60)
    attendance: float = Field(ge=0, le=100)
    midterm_score: float = Field(ge=0, le=100)
    assignments_avg: float = Field(ge=0, le=100)
    quizzes_avg: float = Field(ge=0, le=100)
    participation_score: float = Field(ge=0, le=100)
    study_hours_per_week: float = Field(ge=0, le=100)
    stress_level: int = Field(ge=1, le=10)
    sleep_hours: float = Field(ge=0, le=24)
    gender: Literal["Female", "Male"]
    department: Literal["Business", "CS", "Engineering", "Mathematics"]
    extracurricular: Literal["Yes", "No"]
    internet_access: Literal["Yes", "No"]
    parent_education: Literal["None", "High School", "Bachelor's", "Master's", "PhD"]
    family_income: Literal["Low", "Medium", "High"]