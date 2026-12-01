"""/profiles routes: create, read, update, delete a profile and its skill list (UC-01, UC-04, FR-08)."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile, UserAccount
from app.schemas.profile import DeleteResult, ProfileBundle, ProfileIn, ProfileOut
from app.schemas.skill import ProfileSkillOut, SkillsUpdate
from app.security import get_current_account, get_owned_profile
from app.services import profile_service

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.post("", response_model=ProfileOut, status_code=status.HTTP_201_CREATED)
def create_profile(
    data: ProfileIn | None = None,
    account: UserAccount = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> Profile:
    """Normally not needed: sign-up creates the profile. Kept for a user who deleted their data (one per account)."""
    if account.profile is not None:
        raise HTTPException(status_code=409, detail="You already have a profile.")
    return profile_service.create_profile(db, account, data)


@router.get("/{profile_id}", response_model=ProfileBundle)
def get_profile(profile: Profile = Depends(get_owned_profile)) -> ProfileBundle:
    return profile_service.get_bundle(profile)


@router.put("/{profile_id}", response_model=ProfileOut)
def update_profile(
    data: ProfileIn,
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
) -> Profile:
    return profile_service.update_profile(db, profile, data)


@router.delete("/{profile_id}", response_model=DeleteResult)
def delete_profile(
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
) -> DeleteResult:
    profile_service.delete_profile(db, profile)
    return DeleteResult(success=True, message="Your profile and all of its data have been deleted.")


@router.get("/{profile_id}/skills", response_model=list[ProfileSkillOut])
def get_skills(profile: Profile = Depends(get_owned_profile)) -> list[ProfileSkillOut]:
    return [profile_service.skill_out(s) for s in profile_service.active_skills(profile)]


@router.put("/{profile_id}/skills", response_model=list[ProfileSkillOut])
def replace_skills(
    body: SkillsUpdate,
    profile: Profile = Depends(get_owned_profile),
    db: Session = Depends(get_db),
) -> list[ProfileSkillOut]:
    rows = profile_service.replace_skills(db, profile, body.skills)
    return [profile_service.skill_out(s) for s in rows]
