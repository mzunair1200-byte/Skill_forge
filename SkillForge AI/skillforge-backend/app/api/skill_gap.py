"""/profiles/{id}/skill-gap: compare the user's skills with a career role, a job-board post or a pasted job post
(UC-05, FR-22..31; plan Phases E3, F2)."""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile
from app.schemas.skill_gap import SkillGapReportOut, SkillGapRequest
from app.security import get_owned_profile
from app.services.market.job_board import get_post
from app.services.skill_gap_service import JobPostTooVague, RoleNotFound, SkillGapService

router = APIRouter(prefix="/profiles/{profile_id}/skill-gap", tags=["skill gap"])


def get_skill_gap_service(request: Request) -> SkillGapService:
    service = getattr(request.app.state, "skill_gap_service", None)
    if service is None:
        raise HTTPException(
            status_code=503, detail="The skill gap analyzer is still starting up. Please try again in a minute."
        )
    return service


@router.post("", response_model=SkillGapReportOut, response_model_exclude_none=True)
def create_skill_gap_report(
    body: SkillGapRequest,
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
    service: SkillGapService = Depends(get_skill_gap_service),
) -> SkillGapReportOut:
    post = None
    if body.job_post_id is not None:
        post = get_post(db, profile, body.job_post_id)
        if post is None:
            raise HTTPException(status_code=404, detail="Job post not found. It may have been removed; please pick another.")
    try:
        if post is not None:
            report = service.create_job_report(db, profile, post.description, post.title, source="job_post")
        elif body.job_description is not None:
            report = service.create_job_report(db, profile, body.job_description, body.job_title)
        else:
            report = service.create_report(db, profile, body.role_id or "")
    except RoleNotFound as exc:
        raise HTTPException(status_code=404, detail="Career not found. Please choose a career from the list.") from exc
    except JobPostTooVague as exc:
        if post is not None:
            raise HTTPException(
                status_code=400,
                detail="This job post names too few skills we know to compare with yours. Please pick another one.",
            ) from exc
        found = "no skills" if exc.found == 0 else f"only {exc.found} skill{'s' if exc.found > 1 else ''}"
        raise HTTPException(
            status_code=400,
            detail=f"We found {found} we know in this job post. Paste the full post with its requirements, "
                   "or choose a career instead.",
        ) from exc
    insights, market_data = service.market_context(db, report, profile)
    return SkillGapReportOut.from_report(report, insights, market_data, job_post=post)
