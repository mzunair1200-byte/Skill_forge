"""/profiles/{id}/recommendations: rank career roles for the user (UC-06, FR-32..42, Algorithm 5.3)."""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile, RoleMarketStat
from app.schemas.recommendation import CareerRecommendationOut
from app.security import get_owned_profile
from app.services.recommendation_service import NoSkillsYet, RecommendationService

router = APIRouter(prefix="/profiles/{profile_id}/recommendations", tags=["recommendations"])


def get_recommendation_service(request: Request) -> RecommendationService:
    service = getattr(request.app.state, "recommendation_service", None)
    if service is None:
        raise HTTPException(
            status_code=503, detail="Career recommendations are still starting up. Please try again in a minute."
        )
    return service


@router.post("", response_model=list[CareerRecommendationOut])
def recommend_careers(
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
    service: RecommendationService = Depends(get_recommendation_service),
) -> list[CareerRecommendationOut]:
    try:
        run = service.recommend(db, profile)
    except NoSkillsYet as exc:
        raise HTTPException(
            status_code=400,
            detail="Add your skills first: upload your resume or add skills on the Skills page, then try again.",
        ) from exc
    market = {s.role_id: (s.post_count, bool(s.synthetic_only)) for s in db.scalars(select(RoleMarketStat))}
    return [CareerRecommendationOut.from_row(r, market) for r in run.recommendations]
