"""Profile schemas (types.ts: Profile, ProfileEducation, ProfileExperience, ProfileProject)."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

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
    source: Literal["resume", "user"] = "resume"


class ExperienceOut(OrmModel):
    experience_id: str
    profile_id: str
    title: str
    organization: str
    type: Literal["job", "internship", "freelance", "research"]
    start_date: str
    end_date: str | None = None
    description: str
    source: Literal["resume", "user"] = "resume"


class ProjectOut(OrmModel):
    project_id: str
    profile_id: str
    title: str
    description: str
    link: str | None = None
    source: Literal["resume", "user"]
    skills: list[str] = []


# ---------- Phase F4a: entries the user adds or edits ----------

def _text(max_length: int, required: bool = False):
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=1 if required else 0, max_length=max_length)]


Year = Annotated[int, Field(ge=1950, le=2100)]


class EducationIn(BaseModel):
    model_config = ConfigDict(extra="ignore")

    institution: _text(200, required=True)
    degree: _text(200) = ""
    field: _text(200) = ""
    start_year: Year | None = None
    end_year: Year | None = None  # empty = still studying

    @model_validator(mode="after")
    def years_in_order(self) -> "EducationIn":
        if self.start_year and self.end_year and self.end_year < self.start_year:
            raise ValueError("The end year can't be before the start year.")
        return self


class ExperienceIn(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: _text(200, required=True)
    organization: _text(200) = ""
    type: Literal["job", "internship", "freelance", "research"] = "job"
    start_date: _text(20) = ""  # as written, e.g. "Jun 2024"
    end_date: _text(20) | None = None  # empty = still there
    description: _text(3000) = ""

    @model_validator(mode="after")
    def empty_end_is_none(self) -> "ExperienceIn":
        if self.end_date == "":
            self.end_date = None
        return self


class ProjectIn(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: _text(200, required=True)
    description: _text(3000) = ""
    link: _text(500) | None = None
    skills: list[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]] = Field(
        default_factory=list, max_length=30)

    @model_validator(mode="after")
    def empty_link_is_none(self) -> "ProjectIn":
        if self.link == "":
            self.link = None
        return self


class ProfileBundle(BaseModel):
    profile: ProfileOut
    education: list[EducationOut]
    experience: list[ExperienceOut]
    projects: list[ProjectOut]
    skills: list[ProfileSkillOut]


class DeleteResult(BaseModel):
    success: bool
    message: str
