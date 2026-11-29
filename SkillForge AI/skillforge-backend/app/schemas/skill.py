"""ProfileSkill schemas (types.ts: ProfileSkill)."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas.common import OrmModel

SkillSource = Literal["resume", "user", "both"]
SectionFound = Literal["skills", "experience", "projects", "education", "summary", "other"]
SKILL_CATEGORIES = (
    "frontend", "backend", "data", "ai_ml", "devops", "soft_skills", "cloud", "mobile", "security", "other",
)


class ProfileSkillOut(OrmModel):
    profile_skill_id: str
    profile_id: str
    skill_id: str  # dictionary id, or "custom_<name>" for terms not in the dictionary
    skill_name: str
    category: str | None = None
    source: SkillSource
    section_found: SectionFound | None = None
    confidence: float
    confirmed_by_user: bool
    flagged_reason: str | None = None


class ProfileSkillIn(BaseModel):
    """One skill as the frontend sends it. Server-owned fields (source, original_name) are not trusted."""

    model_config = ConfigDict(extra="ignore")

    profile_skill_id: str | None = Field(default=None, max_length=40)
    skill_id: str | None = Field(default=None, max_length=100)
    skill_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    category: str | None = Field(default=None, max_length=30)
    section_found: SectionFound | None = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    confirmed_by_user: bool = True
    flagged_reason: str | None = Field(default=None, max_length=300)


class SkillsUpdate(BaseModel):
    skills: list[ProfileSkillIn] = Field(max_length=500)
