"""/roles: the career roles a user can target (SRDS Table 3.27)."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import CareerRole, RoleSkill
from app.schemas.role import CareerRoleOut
from app.services.esco import esco_for

router = APIRouter(prefix="/roles", tags=["roles"])


@router.get("", response_model=list[CareerRoleOut])
def list_roles(db: Session = Depends(get_db)) -> list[CareerRoleOut]:
    counts: dict[str, int] = {
        role_id: count
        for role_id, count in db.execute(select(RoleSkill.role_id, func.count()).group_by(RoleSkill.role_id))
    }
    roles = db.scalars(select(CareerRole).order_by(CareerRole.title)).all()
    return [
        CareerRoleOut(
            role_id=r.role_id,
            title=r.title,
            category=r.category,
            description=r.description,
            required_skills_count=counts.get(r.role_id, 0),
            first_job_titles=r.first_job_titles or [],
            months_min=r.months_min,
            months_max=r.months_max,
            related_roles=r.related_roles or [],
            leads_to=r.leads_to or [],
            esco=esco_for(r.role_id),
        )
        for r in roles
    ]
