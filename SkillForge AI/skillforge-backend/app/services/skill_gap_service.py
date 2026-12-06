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
import re
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig, get_settings
from app.ids import new_id
from app.models import (
    CareerRole, Profile, RoleMarketStat, RoleSkill, SkillGapItem, SkillGapReport, SkillMarketStat,
)
from app.nlp.skill_dictionary import SkillDictionary

if TYPE_CHECKING:
    from app.nlp.embedding_service import EmbeddingService
    from app.nlp.skill_extractor import SkillExtractor

logger = logging.getLogger("skillforge")


class RoleNotFound(Exception):
    pass


class JobPostTooVague(Exception):
    """A pasted job post named fewer than MIN_JOB_POST_SKILLS skills we know."""

    def __init__(self, found: int) -> None:
        super().__init__(found)
        self.found = found


# ---------- pasted job posts (plan Phase E3) ----------
# "Nice to have" parts: under such a heading, or a line that says so itself ("Docker is a plus").
_NICE = re.compile(
    r"nice[- ]to[- ]have|good[- ]to[- ]have|\bpreferred\b|\bbonus\b|\ba plus\b|\bplus\s*(?:points?)?\s*:|"
    r"is an advantage|\bdesirable\b|\boptional\b",
    re.I,
)
_HEADING_WORDS = re.compile(
    r"^(?:requirements?|qualifications?|preferred qualifications?|nice to have|good to have|bonus(?: points)?|"
    r"skills?|must[- ]haves?|responsibilities|what you(?:'ll| will) do|about (?:us|the role|you)|benefits|"
    r"what we offer|who you are|you have|you bring|tech stack|requirements and skills)\b",
    re.I,
)
_SKILLS_HEADING = re.compile(r"require|qualif|nice|good to have|prefer|bonus|skill|must|you have|you bring|stack|plus", re.I)


def _heading(line: str) -> bool:
    text = line.strip().rstrip(":").strip()
    if not text or len(text) > 60:
        return False
    return line.strip().endswith(":") or (bool(_HEADING_WORDS.match(text)) and len(text.split()) <= 5)


def split_job_post(text: str) -> dict[tuple[str, str], str]:
    """Group the lines of a pasted job post by (importance, section).

    importance: "preferred" under a nice-to-have heading or on a line that says so itself, else "required".
    section:    "skills" under a requirements/skills heading (so short names like Go or R count and leftover
                terms are matched by similarity), else "other" (exact dictionary names only).
    """
    groups: dict[tuple[str, str], list[str]] = {}
    importance, section = "required", "other"
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if _heading(line):
            importance = "preferred" if _NICE.search(line) else "required"
            section = "skills" if _SKILLS_HEADING.search(line) else "other"
            continue
        line_importance = "preferred" if _NICE.search(line) else importance
        groups.setdefault((line_importance, section), []).append(line)
    return {key: "\n".join(lines) for key, lines in groups.items()}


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
    # "high" needs MORE than PRIORITY_HIGH (Phase E3 fix): a missing "nice to have" skill scores exactly 0.6
    # (preferred importance x severity 1) and must not look as urgent as a missing required skill. With job-post
    # data a preferred skill can still be high when most posts ask for it.
    if score > config.PRIORITY_HIGH:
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
    def __init__(
        self,
        dictionary: SkillDictionary,
        config: ScoringConfig = SCORING,
        extractor: "SkillExtractor | None" = None,
        embeddings: "EmbeddingService | None" = None,
    ) -> None:
        self.dictionary = dictionary
        self.config = config
        self.extractor = extractor  # needed only for pasted job posts
        self.embeddings = embeddings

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
        stat = db.get(RoleMarketStat, role_id)
        # FR-30 / FR-71: job-post data counts only when the role has enough posts
        market_used = stat is not None and stat.post_count >= self.config.MIN_ROLE_POSTS
        return self._save(db, profile, items, started, role_id=role_id, market_used=market_used)

    def job_post_skills(self, text: str) -> list[RoleSkill]:
        """Skills a pasted job post asks for, as transient RoleSkill rows (required beats preferred)."""
        if self.extractor is None or self.embeddings is None:
            raise RuntimeError("SkillGapService needs the extractor and embeddings for job posts")
        from app.nlp.skill_normalizer import normalize_candidates

        levels: dict[str, str] = {}
        for (importance, section), part in sorted(split_job_post(text).items()):  # "preferred" < "required"
            candidates = self.extractor.extract({section: part})
            for found in normalize_candidates(candidates, self.dictionary, self.embeddings, self.config):
                if found.confirmed and self.dictionary.get(found.skill_id) is not None:
                    if levels.get(found.skill_id) != "required":
                        levels[found.skill_id] = importance
        return [RoleSkill(role_id="job_post", skill_id=s, importance_level=lvl) for s, lvl in levels.items()]

    def create_job_report(
        self, db: Session, profile: Profile, description: str, job_title: str | None = None,
        source: str = "job_description",
    ) -> SkillGapReport:
        """Skill gap against one job post: pasted (Phase E3) or from the job board (`source="job_post"`, Phase F2).
        Role importance only: no posting data."""
        started = time.perf_counter()
        job_skills = self.job_post_skills(description)
        if len(job_skills) < self.config.MIN_JOB_POST_SKILLS:
            raise JobPostTooVague(len(job_skills))
        items = classify(job_skills, self.user_skills(profile), self.dictionary, self.config)
        return self._save(db, profile, items, started, source=source, job_title=job_title)

    def _save(
        self,
        db: Session,
        profile: Profile,
        items: list[GapItem],
        started: float,
        *,
        role_id: str | None = None,
        source: str = "role",
        job_title: str | None = None,
        market_used: bool = False,
    ) -> SkillGapReport:
        matched = sum(i.status == "matched" for i in items)
        partial = sum(i.status == "partial" for i in items)
        total = len(items)
        report = SkillGapReport(
            report_id=new_id("rep"),
            profile_id=profile.profile_id,
            role_id=role_id,
            source=source,
            job_title=job_title,
            market_data_used=market_used,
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
        logger.info("Skill gap %s for %s: %.0f%% match in %.2fs", report.report_id, role_id or "a pasted job post",
                    report.match_percentage, time.perf_counter() - started)
        return report

    def market_context(
        self, db: Session, report: SkillGapReport, profile: Profile
    ) -> tuple[list[MarketInsight], MarketData | None]:
        """Insights (FR-27..30) and the data behind them, from the current statistics. Empty without enough data."""
        stat = db.get(RoleMarketStat, report.role_id) if report.role_id else None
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
