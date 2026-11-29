"""Skill Gap Analyzer (SRDS 2.3.2, FR-22..31, 5.4.3, Algorithm 5.2 / 5.6.4, Table 5.17).

Classification, for every skill in the role profile:
  exact match with a confirmed user skill          -> matched  (similarity 1.0)
  else best embedding similarity to the user skills
      >= T_PARTIAL                                  -> partial  (matched_with_skill = closest user skill)
      otherwise                                     -> missing
Priority (only partial and missing skills):
  Importance = ALPHA * I_role + (1 - ALPHA) * F     (F = share of job postings; without postings Importance = I_role)
  Severity   = 1 for missing, 1 - sim for partial
  Priority score = Importance * Severity, banded high / medium / low by PRIORITY_HIGH / PRIORITY_MEDIUM.
Market insights stay separate from the priority score (FR-29); until the Job Market module exists the report
says market data was not used and lists none (FR-30).
"""

import logging
import time
from dataclasses import dataclass

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig, get_settings
from app.ids import new_id
from app.models import CareerRole, Profile, RoleSkill, SkillGapItem, SkillGapReport
from app.nlp.skill_dictionary import SkillDictionary

logger = logging.getLogger("skillforge")


class RoleNotFound(Exception):
    pass


@dataclass
class UserSkill:
    skill_id: str
    name: str  # as shown on the user's profile


@dataclass
class GapItem:
    skill_id: str
    skill_name: str
    category: str | None
    status: str
    similarity: float
    matched_with_skill: str | None
    importance: str
    priority_score: float
    priority: str
    posting_frequency: float | None


def priority_band(score: float, config: ScoringConfig) -> str:
    if score >= config.PRIORITY_HIGH:
        return "high"
    if score >= config.PRIORITY_MEDIUM:
        return "medium"
    return "low"


def classify(
    role_skills: list[RoleSkill],
    user_skills: list[UserSkill],
    dictionary: SkillDictionary,
    config: ScoringConfig = SCORING,
) -> list[GapItem]:
    """Algorithm 5.2 on plain data (no database), so it can be tested directly."""
    by_id = {u.skill_id: u for u in user_skills}
    user_vectors = [(u, dictionary.vector(u.skill_id)) for u in user_skills]
    user_vectors = [(u, v) for u, v in user_vectors if v is not None]
    matrix = np.stack([v for _, v in user_vectors]) if user_vectors else None

    items: list[GapItem] = []
    for rs in role_skills:
        skill = dictionary.get(rs.skill_id)
        name = skill.name if skill else rs.skill_id
        category = skill.category if skill else None
        i_role = config.IMPORTANCE_SCALE.get(rs.importance_level, 0.6)
        freq = rs.posting_frequency
        importance = config.ALPHA * i_role + (1 - config.ALPHA) * freq if freq is not None else i_role

        if rs.skill_id in by_id:
            status, sim, closest = "matched", 1.0, by_id[rs.skill_id].name
        else:
            sim, closest = 0.0, None
            role_vec = dictionary.vector(rs.skill_id)
            if matrix is not None and role_vec is not None:
                scores = matrix @ role_vec
                best = int(np.argmax(scores))
                sim = float(np.clip(scores[best], 0.0, 1.0))
                closest = user_vectors[best][0].name
            status = "partial" if sim >= config.T_PARTIAL else "missing"
            if status == "missing":
                closest = None

        severity = {"matched": 0.0, "partial": 1.0 - sim, "missing": 1.0}[status]
        score = round(importance * severity, 4)
        items.append(GapItem(
            skill_id=rs.skill_id,
            skill_name=name,
            category=category,
            status=status,
            similarity=round(sim, 3),
            matched_with_skill=closest,
            importance=rs.importance_level,
            priority_score=score,
            priority=priority_band(score, config) if status != "matched" else "low",
            posting_frequency=freq,
        ))

    # Gaps first, highest priority first; then matched skills. Ties: more important skill first, then name.
    def sort_key(item: GapItem):
        importance = config.IMPORTANCE_SCALE.get(item.importance, 0.6)
        return (item.status == "matched", -item.priority_score, -importance, item.skill_name.lower())

    return sorted(items, key=sort_key)


class SkillGapService:
    def __init__(self, dictionary: SkillDictionary, config: ScoringConfig = SCORING) -> None:
        self.dictionary = dictionary
        self.config = config

    def user_skills(self, profile: Profile) -> list[UserSkill]:
        """Confirmed, active profile skills that are in the dictionary (flagged ones count only once confirmed)."""
        return [
            UserSkill(s.skill_id, s.skill_name)
            for s in profile.skills
            if s.skill_id and s.confirmed_by_user and not s.removed_by_user
        ]

    def create_report(self, db: Session, profile: Profile, role_id: str) -> SkillGapReport:
        started = time.perf_counter()
        role = db.get(CareerRole, role_id)
        if role is None:
            raise RoleNotFound(role_id)
        role_skills = list(db.scalars(select(RoleSkill).where(RoleSkill.role_id == role_id)))
        items = classify(role_skills, self.user_skills(profile), self.dictionary, self.config)

        matched = sum(i.status == "matched" for i in items)
        partial = sum(i.status == "partial" for i in items)
        total = len(items)
        report = SkillGapReport(
            report_id=new_id("rep"),
            profile_id=profile.profile_id,
            role_id=role_id,
            market_data_used=False,  # FR-30: no job-posting data until the Job Market module exists
            config_version=get_settings().config_version,
            total_required=total,
            matched_count=matched,
            partial_count=partial,
            missing_count=total - matched - partial,
            match_percentage=round((matched + 0.5 * partial) / total * 100, 1) if total else 0.0,
        )
        report.items = [
            SkillGapItem(item_id=new_id("item"), sort_order=n, **vars(item)) for n, item in enumerate(items)
        ]
        db.add(report)
        db.commit()
        db.refresh(report)
        logger.info("Skill gap %s for %s: %.0f%% match in %.2fs", report.report_id, role_id,
                    report.match_percentage, time.perf_counter() - started)
        return report

    @staticmethod
    def latest_report(db: Session, profile_id: str, role_id: str) -> SkillGapReport | None:
        return db.scalars(
            select(SkillGapReport)
            .where(SkillGapReport.profile_id == profile_id, SkillGapReport.role_id == role_id)
            .order_by(SkillGapReport.created_at.desc())
        ).first()
