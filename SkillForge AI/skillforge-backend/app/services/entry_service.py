"""Education, experience and projects the user adds, edits or removes (Phase F4a; SRDS FR-03/04).

Rules:
- An entry the user adds or edits gets `source = "user"`. A new resume analysis replaces only `source = "resume"`
  entries, so the user's own entries and corrections are never deleted by a new upload.
- Re-analysis skips a resume entry that matches one of the user's entries (same school / job / project), so the
  same thing never shows twice (`entry_key`).
- Removing an entry deletes it. A resume that still lists it brings it back on the next analysis (the resume is
  read again); the user's own entries are not affected by that.
"""

import re

from sqlalchemy.orm import Session

from app.ids import new_id
from app.models import Profile, ProfileEducation, ProfileExperience, ProfileProject
from app.schemas.profile import EducationIn, ExperienceIn, ProjectIn

MODELS = {"education": ProfileEducation, "experience": ProfileExperience, "projects": ProfileProject}
ID_FIELDS = {"education": "education_id", "experience": "experience_id", "projects": "project_id"}
ID_PREFIXES = {"education": "edu", "experience": "exp", "projects": "proj"}


def _norm(text: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def entry_key(kind: str, row) -> str:
    """What makes two entries 'the same thing' for duplicate checks."""
    if kind == "education":
        return f"{_norm(row.institution)}|{_norm(row.degree)}"
    if kind == "experience":
        return f"{_norm(row.title)}|{_norm(row.organization)}"
    return _norm(row.title)


def user_keys(profile: Profile) -> dict[str, set[str]]:
    """Keys of the user's own entries, per kind (used by resume analysis to skip duplicates)."""
    return {kind: {entry_key(kind, r) for r in getattr(profile, kind) if r.source == "user"} for kind in MODELS}


def find(profile: Profile, kind: str, entry_id: str):
    id_field = ID_FIELDS[kind]
    return next((r for r in getattr(profile, kind) if getattr(r, id_field) == entry_id), None)


def add(db: Session, profile: Profile, kind: str, data: EducationIn | ExperienceIn | ProjectIn):
    row = MODELS[kind](**{ID_FIELDS[kind]: new_id(ID_PREFIXES[kind])}, profile_id=profile.profile_id, source="user",
                       **data.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def edit(db: Session, row, data: EducationIn | ExperienceIn | ProjectIn):
    for name, value in data.model_dump().items():
        setattr(row, name, value)
    row.source = "user"  # the user's version now; a new resume won't replace it
    db.commit()
    db.refresh(row)
    return row


def remove(db: Session, row) -> None:
    db.delete(row)
    db.commit()


def background_from_education(education) -> str:
    """'BS Computer Science, Northfield University' from the most recent education entry ('' if none)."""
    if not education:
        return ""
    latest = max(education, key=lambda e: (e.end_year or 9999, e.start_year or 0))
    degree = " ".join(x for x in (latest.degree, latest.field) if x).strip()
    return ", ".join(x for x in (degree, latest.institution) if x)[:500]
