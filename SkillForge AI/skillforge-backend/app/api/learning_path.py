"""/profiles/{id}/learning-path: ordered roadmap with resources for a career (UC-07, FR-43..52)."""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile
from app.schemas.learning import LearningPathOut, LearningPathRequest
from app.security import get_owned_profile
from app.services.learning_path.service import LearningPathService
from app.services.skill_gap_service import RoleNotFound

router = APIRouter(prefix="/profiles/{profile_id}/learning-path", tags=["learning path"])


def get_learning_path_service(request: Request) -> LearningPathService:
    service = getattr(request.app.state, "learning_path_service", None)
    if service is None:
        raise HTTPException(
            status_code=503, detail="The learning plan generator is still starting up. Please try again in a minute."
        )
    return service


@router.post("", response_model=LearningPathOut, response_model_exclude_none=True)
def create_learning_path(
    body: LearningPathRequest,
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
    service: LearningPathService = Depends(get_learning_path_service),
) -> LearningPathOut:
    try:
        path = service.create_path(db, profile, body.role_id)
    except RoleNotFound as exc:
        raise HTTPException(status_code=404, detail="Career not found. Please choose a career from the list.") from exc
    return LearningPathOut.from_path(path)
