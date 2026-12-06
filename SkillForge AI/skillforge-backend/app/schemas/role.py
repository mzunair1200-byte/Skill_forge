"""Career role schemas (types.ts: CareerRole)."""

from pydantic import BaseModel

from app.schemas.common import OrmModel


class EscoOccupationOut(BaseModel):
    title: str
    match: str  # "same" job or the "closest" ESCO occupation
    description: str
    alternative_titles: list[str]
    essential_skills: list[str]  # the first few essential ESCO skills: what the job involves
    essential_count: int
    optional_count: int
    url: str


class EscoOut(BaseModel):
    """ESCO data for a career (Phase F5); always shown with its source."""
    source: str
    source_url: str
    occupations: list[EscoOccupationOut]


class CareerRoleOut(OrmModel):
    role_id: str
    title: str
    category: str
    description: str
    required_skills_count: int = 0
    # Phase F3b career facts
    first_job_titles: list[str] = []
    months_min: int | None = None  # typical months to job-ready, as a range
    months_max: int | None = None
    related_roles: list[str] = []  # role ids
    leads_to: list[str] = []
    esco: EscoOut | None = None  # Phase F5
