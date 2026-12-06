"""Career role schemas (types.ts: CareerRole)."""

from app.schemas.common import OrmModel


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
