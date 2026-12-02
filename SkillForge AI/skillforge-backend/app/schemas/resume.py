"""Resume schemas (types.ts: AtsResult, AtsCriteriaScores, AtsSuggestion; uploadResume/analyzeResume responses)."""

from typing import Literal

from pydantic import BaseModel

from app.schemas.common import OrmModel, UtcDatetime
from app.schemas.skill import ProfileSkillOut

Criterion = Literal[
    "section_availability", "contact_information", "structure_formatting", "readability", "skills_experience"
]


class AtsCriteriaScores(BaseModel):
    section_availability: int
    contact_information: int
    structure_formatting: int
    readability: int
    skills_experience: int


class AtsSuggestion(BaseModel):
    criterion: Criterion
    severity: Literal["high", "medium", "low"]
    title: str
    message: str


class AtsResultOut(OrmModel):
    ats_id: str
    resume_id: str
    total_score: int
    criteria_scores: AtsCriteriaScores
    suggestions: list[AtsSuggestion]
    config_version: str
    created_at: UtcDatetime


class UploadResult(BaseModel):
    resume_id: str
    message: str
    file_name: str


class AnalysisStage(BaseModel):
    """One real step of the analysis with its real numbers (the Resume page plays these back)."""
    key: Literal["read", "sections", "extract", "match", "score", "save"]
    label: str
    ms: int
    detail: str


class AnalysisResult(BaseModel):
    ats_result: AtsResultOut
    # The profile's full skill list after merging (the frontend replaces its list with this).
    extracted_skills: list[ProfileSkillOut]
    stages: list[AnalysisStage]
