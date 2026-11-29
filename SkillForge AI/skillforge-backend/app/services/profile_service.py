"""Profile and skill-profile operations (FR-01, FR-03..08, FR-15, FR-21, UC-01, UC-04)."""

import re
import shutil
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.ids import new_id
from app.models import Profile, ProfileSkill
from app.nlp.skill_normalizer import custom_skill_id, find_skill_exact, normalize_text
from app.schemas.profile import ProfileBundle, ProfileIn
from app.schemas.skill import SKILL_CATEGORIES, ProfileSkillIn, ProfileSkillOut
from app.security import hash_token

_CLIENT_PS_ID = re.compile(r"^ps_[A-Za-z0-9_]{3,36}$")
_SAFE_ID = re.compile(r"^[A-Za-z0-9_]+$")


# ---------- profiles ----------

def create_profile(db: Session, token: str, data: ProfileIn | None) -> Profile:
    profile = Profile(profile_id=new_id("prof"), session_token_hash=hash_token(token))
    if data is not None:
        _apply_profile_fields(profile, data)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def update_profile(db: Session, profile: Profile, data: ProfileIn) -> Profile:
    _apply_profile_fields(profile, data)
    db.commit()
    db.refresh(profile)
    return profile


def _apply_profile_fields(profile: Profile, data: ProfileIn) -> None:
    for field_name, value in data.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(profile, field_name, value)


def get_bundle(profile: Profile) -> ProfileBundle:
    return ProfileBundle.model_validate(
        {
            "profile": profile,
            "education": profile.education,
            "experience": profile.experience,
            "projects": profile.projects,
            "skills": [skill_out(s) for s in active_skills(profile)],
        }
    )


def delete_profile(db: Session, profile: Profile) -> None:
    """FR-08 / NFR-S04: remove every row and any stored resume files for this profile."""
    _delete_profile_files(profile.profile_id)
    db.delete(profile)
    db.commit()


def _delete_profile_files(profile_id: str) -> None:
    if not _SAFE_ID.match(profile_id):
        return
    base = Path(get_settings().upload_dir).resolve()
    target = (base / profile_id).resolve()
    if target.parent == base and target.exists():
        shutil.rmtree(target, ignore_errors=True)


# ---------- skills ----------

def active_skills(profile: Profile) -> list[ProfileSkill]:
    return [s for s in profile.skills if not s.removed_by_user]


def skill_out(row: ProfileSkill) -> ProfileSkillOut:
    return ProfileSkillOut(
        profile_skill_id=row.profile_skill_id,
        profile_id=row.profile_id,
        skill_id=row.skill_id or custom_skill_id(row.skill_name),
        skill_name=row.skill_name,
        category=row.category,
        source=row.source,
        section_found=row.section_found,
        confidence=row.confidence,
        confirmed_by_user=row.confirmed_by_user,
        flagged_reason=row.flagged_reason,
    )


def replace_skills(db: Session, profile: Profile, incoming: list[ProfileSkillIn]) -> list[ProfileSkill]:
    """Full replace of the user's skill list (PUT /profiles/{id}/skills).

    - Rows matched by profile_skill_id are updated; a changed name re-resolves the dictionary skill
      and marks the row `user_edited`, while `original_name` (resume evidence, FR-06) is kept.
    - New entries are added with source "user".
    - Active rows missing from the list are soft-deleted (`removed_by_user`) so resume
      re-analysis won't bring them back.
    - Duplicate names (case-insensitive) are dropped, keeping the first.
    """
    existing = {row.profile_skill_id: row for row in profile.skills}
    kept_ids: set[str] = set()
    seen_names: set[str] = set()

    for position, item in enumerate(incoming):
        name_key = normalize_text(item.skill_name)
        if name_key in seen_names:
            continue
        seen_names.add(name_key)

        row = existing.get(item.profile_skill_id or "")
        if row is not None and row.removed_by_user:
            row = None  # a removed row is never revived by id; treat as a new skill
        if row is None:
            row = ProfileSkill(
                profile_skill_id=_new_profile_skill_id(db, item.profile_skill_id, existing),
                profile_id=profile.profile_id,
                skill_name=item.skill_name,
                source="user",
            )
            _resolve_dictionary_skill(db, row, item)
            profile.skills.append(row)
        elif normalize_text(row.skill_name) != name_key:
            row.skill_name = item.skill_name
            row.user_edited = True
            _resolve_dictionary_skill(db, row, item)

        if item.category in SKILL_CATEGORIES:
            row.category = item.category
        elif row.category is None:
            row.category = "other"
        row.confirmed_by_user = item.confirmed_by_user
        row.confidence = 1.0 if item.confirmed_by_user and row.flagged_reason else item.confidence
        row.flagged_reason = None if item.confirmed_by_user else item.flagged_reason
        if row.section_found is None and item.section_found is not None:
            row.section_found = item.section_found
        row.sort_order = position
        kept_ids.add(row.profile_skill_id)

    for row in profile.skills:
        if row.profile_skill_id not in kept_ids and not row.removed_by_user:
            row.removed_by_user = True

    db.commit()
    db.refresh(profile)
    return active_skills(profile)


def _resolve_dictionary_skill(db: Session, row: ProfileSkill, item: ProfileSkillIn) -> None:
    skill = find_skill_exact(db, item.skill_name)
    row.skill_id = skill.skill_id if skill is not None else None
    if skill is not None and item.category not in SKILL_CATEGORIES:
        row.category = skill.category


def _new_profile_skill_id(db: Session, client_id: str | None, existing: dict[str, ProfileSkill]) -> str:
    """Keep the browser's id when it is well-formed and unused anywhere, so later edits still match."""
    if client_id and _CLIENT_PS_ID.match(client_id) and client_id not in existing:
        taken = db.scalar(select(ProfileSkill.profile_skill_id).where(ProfileSkill.profile_skill_id == client_id))
        if taken is None:
            return client_id
    return new_id("ps")
