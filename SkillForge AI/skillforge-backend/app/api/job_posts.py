"""/profiles/{id}/job-posts: the job board on the Skill gaps page (plan Phase F2).

Per profile because each post says which of its skills this user already has, and "best match" sorting uses that.
Reads the database only, so it works while the AI models are still loading.
"""

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile
from app.schemas.job_board import JobPostListOut, JobPostOut
from app.security import get_owned_profile
from app.services.market.job_board import MAX_PAGE_SIZE, list_posts

router = APIRouter(prefix="/profiles/{profile_id}/job-posts", tags=["job board"])


@router.get("", response_model=JobPostListOut)
def list_job_posts(
    q: str = Query(default="", max_length=100),
    role_id: str | None = Query(default=None, max_length=60),
    city: str | None = Query(default=None, max_length=120),
    sort: Literal["match", "newest"] = "match",
    page: int = Query(default=1, ge=1, le=1000),
    page_size: int = Query(default=20, ge=1, le=MAX_PAGE_SIZE),
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
) -> JobPostListOut:
    result = list_posts(db, profile, q=q.strip(), role_id=role_id or None, city=city or None, sort=sort,
                        page=page, page_size=page_size)
    return JobPostListOut(
        items=[JobPostOut.from_post(p) for p in result.items],
        total=result.total,
        page=result.page,
        page_size=result.page_size,
        cities=result.cities,
        sample_data=result.sample_data,
    )
