"""Skill text normalization (SRDS 5.6.2).

Phase 1 only needs `normalize_text` and an exact lookup against the dictionary tables.
Phase 3 adds version-number stripping and embedding similarity for unknown terms.
"""

import re

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Skill, SkillAlias

_SPACES = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    """Lower-case and collapse whitespace. Punctuation is kept: 'C++', 'C#', '.NET', 'Node.js' must stay distinct."""
    return _SPACES.sub(" ", text).strip().lower()


def custom_skill_id(name: str) -> str:
    """Stable placeholder id for a term that isn't in the dictionary."""
    slug = re.sub(r"[^a-z0-9+#]+", "_", normalize_text(name)).strip("_")
    slug = slug.replace("+", "plus").replace("#", "sharp") or "skill"
    return f"custom_{slug[:60]}"


def find_skill_exact(db: Session, name: str) -> Skill | None:
    """Dictionary skill whose name or alias equals `name` after normalization, else None."""
    norm = normalize_text(name)
    if not norm:
        return None
    skill = db.scalar(select(Skill).where(func.lower(Skill.name) == norm))
    if skill is not None:
        return skill
    alias = db.scalar(select(SkillAlias).where(SkillAlias.alias_text == norm))
    return alias.skill if alias is not None else None
