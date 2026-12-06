"""/profiles/{id}/education, /experience, /projects: the user adds, edits and removes entries (Phase F4a, FR-03/04).

An added or edited entry becomes the user's own (`source: user`); a new resume never deletes or duplicates it.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Profile
from app.schemas.profile import (
    DeleteResult, EducationIn, EducationOut, ExperienceIn, ExperienceOut, ProjectIn, ProjectOut,
)
from app.security import get_owned_profile
from app.services import entry_service

router = APIRouter(prefix="/profiles/{profile_id}", tags=["profile entries"])

NOT_FOUND = {"education": "Education entry not found.", "experience": "Experience entry not found.",
             "projects": "Project not found."}


def _row(profile: Profile, kind: str, entry_id: str):
    row = entry_service.find(profile, kind, entry_id)
    if row is None:
        raise HTTPException(status_code=404, detail=NOT_FOUND[kind])
    return row


# education
@router.post("/education", response_model=EducationOut, status_code=status.HTTP_201_CREATED)
def add_education(body: EducationIn, profile: Profile = Depends(get_owned_profile), db: Session = Depends(get_db)):
    return entry_service.add(db, profile, "education", body)


@router.put("/education/{entry_id}", response_model=EducationOut)
def edit_education(entry_id: str, body: EducationIn, profile: Profile = Depends(get_owned_profile),
                   db: Session = Depends(get_db)):
    return entry_service.edit(db, _row(profile, "education", entry_id), body)


@router.delete("/education/{entry_id}", response_model=DeleteResult)
def remove_education(entry_id: str, profile: Profile = Depends(get_owned_profile), db: Session = Depends(get_db)):
    entry_service.remove(db, _row(profile, "education", entry_id))
    return DeleteResult(success=True, message="Removed.")


# experience
@router.post("/experience", response_model=ExperienceOut, status_code=status.HTTP_201_CREATED)
def add_experience(body: ExperienceIn, profile: Profile = Depends(get_owned_profile), db: Session = Depends(get_db)):
    return entry_service.add(db, profile, "experience", body)


@router.put("/experience/{entry_id}", response_model=ExperienceOut)
def edit_experience(entry_id: str, body: ExperienceIn, profile: Profile = Depends(get_owned_profile),
                    db: Session = Depends(get_db)):
    return entry_service.edit(db, _row(profile, "experience", entry_id), body)


@router.delete("/experience/{entry_id}", response_model=DeleteResult)
def remove_experience(entry_id: str, profile: Profile = Depends(get_owned_profile), db: Session = Depends(get_db)):
    entry_service.remove(db, _row(profile, "experience", entry_id))
    return DeleteResult(success=True, message="Removed.")


# projects
@router.post("/projects", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def add_project(body: ProjectIn, profile: Profile = Depends(get_owned_profile), db: Session = Depends(get_db)):
    return entry_service.add(db, profile, "projects", body)


@router.put("/projects/{entry_id}", response_model=ProjectOut)
def edit_project(entry_id: str, body: ProjectIn, profile: Profile = Depends(get_owned_profile),
                 db: Session = Depends(get_db)):
    return entry_service.edit(db, _row(profile, "projects", entry_id), body)


@router.delete("/projects/{entry_id}", response_model=DeleteResult)
def remove_project(entry_id: str, profile: Profile = Depends(get_owned_profile), db: Session = Depends(get_db)):
    entry_service.remove(db, _row(profile, "projects", entry_id))
    return DeleteResult(success=True, message="Removed.")
