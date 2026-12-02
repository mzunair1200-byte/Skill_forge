"""Profile schemas (types.ts: Profile, ProfileEducation, ProfileExperience, ProfileProject)."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas.common import OrmModel, UtcDatetime
from app.schemas.skill import ProfileSkillOut

Interest = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class ProfileOut(OrmModel):
    profile_id: str
    account_id: str
    academic_background: str
    career_goal: str
    interests: list[str]
    experience_level: str = ""
    preferred_industry: str = ""
    created_at: UtcDatetime
    updated_at: UtcDatetime


class ProfileIn(BaseModel):
    """Fields a user may set on POST/PUT /profiles. Anything else in the body is ignored."""

    model_config = ConfigDict(extra="ignore")

    academic_background: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] | None = None
    career_goal: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] | None = None
    interests: list[Interest] | None = Field(default=None, max_length=20)
    # Phase E4: career recommendation inputs ("" clears them)
    experience_level: Literal["", "student", "fresh_graduate", "1_3_years", "3_plus_years"] | None = None
    preferred_industry: Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)] | None = None


class EducationOut(OrmModel):
    education_id: str
    profile_id: str
    institution: str
    degree: str
    field: str
    start_year: int | None = None
    end_year: int | None = None


class ExperienceOut(OrmModel):
    experience_id: str
    profile_id: str
    title: str
    organization: str
    type: Literal["job", "internship", "freelance", "research"]
    start_date: str
    end_date: str | None = None
    description: str


class ProjectOut(OrmModel):
    project_id: str
    profile_id: str
    title: str
    description: str
    link: str | None = None
    source: Literal["resume", "user"]
    skills: list[str] = []


class ProfileBundle(BaseModel):
    profile: ProfileOut
    education: list[EducationOut]
    experience: list[ExperienceOut]
    projects: list[ProjectOut]
    skills: list[ProfileSkillOut]


class DeleteResult(BaseModel):
    success: bool
    message: str
