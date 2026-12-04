"""Skill normalization (SRDS Table 5.4: SkillNormalizer, 5.6.2).

For each extracted term:
  1. clean it (lower-case, strip edge punctuation and version numbers: "Python 3.11" -> "python")
  2. exact name/alias match                         -> mapped, confidence 1.0, confirmed
  3. else embedding similarity to every name/alias:
       >= T_SKILL_MATCH                              -> mapped, confidence = similarity, confirmed
       T_FLAG_MIN .. T_SKILL_MATCH                   -> flagged for the user to review (FR-15, UC-04),
                                                        stored as the suggested skill with the resume wording kept
       below T_FLAG_MIN                              -> dropped
     (Phase E7) a term one typo away from a name/alias ("Pyhton") is flagged as that skill ("Did you mean
     Python?") unless the embedding already confirms the same skill.
  (2026-12-04) a skill implied by a phrase ("built dashboards" -> Data Visualization, see app/nlp/implied_skills.py)
     is always flagged for review, never confirmed on its own.
  4. one result per skill: highest confidence wins (confirmed before flagged, Skills section first).
"""

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Skill, SkillAlias

if TYPE_CHECKING:
    from app.config import ScoringConfig
    from app.nlp.embedding_service import EmbeddingService
    from app.nlp.skill_dictionary import SkillDictionary
    from app.nlp.skill_extractor import Candidate

# Confidence given to a skill implied by a phrase: below every confirmed match, so a real mention always wins.
IMPLIED_CONFIDENCE = 0.6
_SPACES = re.compile(r"\s+")
_VERSION = re.compile(r"(\s+v?\d+(\.\d+)*\+?|\s+v\d+)$", re.IGNORECASE)
_EDGE_PUNCT = " .,:;()[]{}'\"*-–•"
# Resume sections that the frontend can show (types.ts ProfileSkill.section_found).
_SECTION_FOUND = {"skills", "experience", "projects", "education", "summary"}
_SECTION_RANK = {"skills": 0, "experience": 1, "projects": 2, "summary": 3, "education": 4}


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


def clean_term(text: str) -> str:
    """'  Python 3.11 ' -> 'python'; 'Vue 3' -> 'vue'; '(Docker)' -> 'docker'. Keeps 'C++', 'Node.js', 'CI/CD'."""
    term = normalize_text(text).strip(_EDGE_PUNCT)
    previous = None
    while previous != term:
        previous = term
        term = _VERSION.sub("", term).strip(_EDGE_PUNCT)
    return term


@dataclass
class NormalizedSkill:
    skill_id: str
    skill_name: str  # dictionary name
    category: str
    original_name: str  # what the resume said (FR-06 evidence)
    section_found: str  # one of _SECTION_FOUND or "other"
    confidence: float
    confirmed: bool
    flagged_reason: str | None = None


def normalize_candidates(
    candidates: "list[Candidate]",
    dictionary: "SkillDictionary",
    embeddings: "EmbeddingService",
    config: "ScoringConfig",
) -> list[NormalizedSkill]:
    results: list[NormalizedSkill] = []
    unknown: list[tuple["Candidate", str]] = []

    for cand in candidates:
        skill = dictionary.get(cand.skill_id) if cand.skill_id else dictionary.lookup(clean_term(cand.text))
        if skill is not None and cand.implied:
            reason = f'Your resume mentions "{cand.text}". That usually means {skill.name}.'
            results.append(_result(skill, cand, IMPLIED_CONFIDENCE, False, reason))
        elif skill is not None:
            results.append(_result(skill, cand, 1.0, True, None))
        elif clean_term(cand.text):
            unknown.append((cand, clean_term(cand.text)))

    if unknown:
        vectors = embeddings.encode([term for _, term in unknown])
        for (cand, term), vector in zip(unknown, vectors, strict=True):
            match = dictionary.best_term_match(vector)
            # Phase E7: a typo ("Pyhton", "Javascipt") can sit closer in meaning to another skill (Java). If the term
            # is one typo away from a skill's name or alias, suggest that skill for review instead.
            typo = dictionary.closest_spelling(term)
            if typo is not None and not (match and match[0].skill_id == typo.skill_id and match[1] >= config.T_SKILL_MATCH):
                reason = f'Your resume says "{cand.text}". Did you mean {typo.name}?'
                results.append(_result(typo, cand, round((config.T_FLAG_MIN + config.T_SKILL_MATCH) / 2, 3), False, reason))
                continue
            if match is None:
                continue
            skill, sim = match
            sim = round(max(0.0, min(1.0, sim)), 3)
            if sim >= config.T_SKILL_MATCH:
                results.append(_result(skill, cand, sim, True, None))
            elif sim >= config.T_FLAG_MIN:
                reason = f'Your resume says "{cand.text}". We think this might be {skill.name}.'
                results.append(_result(skill, cand, sim, False, reason))

    return _deduplicate(results)


def _result(skill, cand: "Candidate", confidence: float, confirmed: bool, reason: str | None) -> NormalizedSkill:
    return NormalizedSkill(
        skill_id=skill.skill_id,
        skill_name=skill.name,
        category=skill.category,
        original_name=cand.text[:100],
        section_found=cand.section if cand.section in _SECTION_FOUND else "other",
        confidence=confidence,
        confirmed=confirmed,
        flagged_reason=reason,
    )


def _deduplicate(results: list[NormalizedSkill]) -> list[NormalizedSkill]:
    best: dict[str, NormalizedSkill] = {}
    for r in results:
        key = (r.confirmed, r.confidence, -_SECTION_RANK.get(r.section_found, 9))
        current = best.get(r.skill_id)
        if current is None or key > (current.confirmed, current.confidence, -_SECTION_RANK.get(current.section_found, 9)):
            best[r.skill_id] = r
    return list(best.values())
