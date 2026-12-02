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
Job-post data (plan Phase E2): F comes from role_skill.posting_frequency, which `rebuild_market_stats` only sets
when the role has >= MIN_ROLE_POSTS posts (FR-71); then market_data_used is true. Market insights stay separate
from the priority score (FR-29): one line per gap skill seen in the role's posts, plus up to MAX_EXTRA_INSIGHTS
skills common in the posts but not in the role profile (FR-28), labelled as observations. Without enough data
the report says market data was not used and lists none (FR-30). Sample data is always called sample data.
"""

import logging
import time
from dataclasses import dataclass

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig, get_settings
from app.ids import new_id
from app.models import (
    CareerRole, Profile, RoleMarketStat, RoleSkill, SkillGapItem, SkillGapReport, SkillMarketStat,
)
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


@dataclass
class MarketInsight:
    skill_name: str
    demand_level: str  # high | rising | moderate | low
    growth_trend: str
    note: str
    frequency_percent: float
    in_role_profile: bool


@dataclass
class MarketData:
    """What the report's market numbers are based on (shown as a source line in the app)."""
    role_post_count: int
    sample_data: bool  # every post came from synthetic sample data
    period_start: str | None
    period_end: str | None


def demand_level(frequency: float, change: float | None, config: ScoringConfig = SCORING) -> str:
    if frequency >= config.DEMAND_HIGH:
        return "high"
    if change is not None and change >= config.TREND_RISING:
        return "rising"
    return "moderate" if frequency >= config.DEMAND_MODERATE else "low"


def trend_text(change: float | None) -> str:
    if change is None:
        return "Not enough posts for a trend"
    points = round(change * 100)
    if abs(points) < 3:
        return "Steady over 6 months"
    return f"{'Up' if points > 0 else 'Down'} {abs(points)} points in 6 months"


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
        stat = db.get(RoleMarketStat, role_id)
        report = SkillGapReport(
            report_id=new_id("rep"),
            profile_id=profile.profile_id,
            role_id=role_id,
            # FR-30 / FR-71: job-post data counts only when the role has enough posts
            market_data_used=stat is not None and stat.post_count >= self.config.MIN_ROLE_POSTS,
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

    def market_context(
        self, db: Session, report: SkillGapReport, profile: Profile
    ) -> tuple[list[MarketInsight], MarketData | None]:
        """Insights (FR-27..30) and the data behind them, from the current statistics. Empty without enough data."""
        stat = db.get(RoleMarketStat, report.role_id)
        if not report.market_data_used or stat is None:
            return [], None
        stats = {s.skill_id: s for s in db.scalars(select(SkillMarketStat).where(SkillMarketStat.role_id == report.role_id))}
        sample = "sample " if stat.synthetic_only else ""
        role_title = report.role.title
        user_has = {u.skill_id for u in self.user_skills(profile)}

        def insight(s: SkillMarketStat, name: str, in_profile: bool) -> MarketInsight:
            change = (
                s.recent_frequency - s.previous_frequency
                if s.recent_frequency is not None and s.previous_frequency is not None else None
            )
            if in_profile:
                note = f"Asked for in {s.post_count} of {stat.post_count} {sample}job posts for {role_title}."
            else:
                note = (f"Not on the {role_title} skill list, but asked for in {s.post_count} of "
                        f"{stat.post_count} {sample}job posts. An observation, not a requirement.")
            return MarketInsight(
                skill_name=name,
                demand_level=demand_level(s.frequency, change, self.config),
                growth_trend=trend_text(change),
                note=note,
                frequency_percent=round(s.frequency * 100),
                in_role_profile=in_profile,
            )

        insights = [
            insight(stats[i.skill_id], i.skill_name, True)
            for i in report.items
            if i.status != "matched" and i.skill_id in stats
        ]
        extras = sorted(
            (s for s in stats.values()
             if not s.in_role_profile and s.skill_id not in user_has and s.frequency >= self.config.EXTRA_INSIGHT_MIN_FREQ),
            key=lambda s: -s.frequency,
        )[: self.config.MAX_EXTRA_INSIGHTS]
        for s in extras:
            skill = self.dictionary.get(s.skill_id)
            insights.append(insight(s, skill.name if skill else s.skill_id, False))
        info = MarketData(
            role_post_count=stat.post_count,
            sample_data=stat.synthetic_only,
            period_start=stat.period_start.isoformat() if stat.period_start else None,
            period_end=stat.period_end.isoformat() if stat.period_end else None,
        )
        return insights, info

    @staticmethod
    def latest_report(db: Session, profile_id: str, role_id: str) -> SkillGapReport | None:
        return db.scalars(
            select(SkillGapReport)
            .where(SkillGapReport.profile_id == profile_id, SkillGapReport.role_id == role_id)
            .order_by(SkillGapReport.created_at.desc())
        ).first()
