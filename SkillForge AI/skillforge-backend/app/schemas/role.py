"""Career role schemas (types.ts: CareerRole)."""

from app.schemas.common import OrmModel


class CareerRoleOut(OrmModel):
    role_id: str
    title: str
    category: str
    description: str
    required_skills_count: int = 0
