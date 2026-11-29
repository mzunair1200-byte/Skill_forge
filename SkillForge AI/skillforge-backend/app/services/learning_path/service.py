"""LearningPathService: gap report -> ordered roadmap with relevance-checked resources (UC-07, FR-43..52).

1. Use the latest skill gap report for (profile, role) if it is newer than the user's last skill change,
   otherwise create a fresh one (so the plan always matches the current skills).
2. Sequence the partial and missing skills with their missing prerequisites (sequencer.py).
3. For each skill keep resources at or above RELEVANCE_THRESHOLD, best MAX_RESOURCES first (relevance_scorer.py);
   none -> no_resources_found (FR-51).
4. Weeks per step = ceil(hours of the kept resources / HOURS_PER_WEEK), at least 1; 2 when no hours are known.
5. Save the path, steps and step resources.
"""

import logging
import math
import time
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import SCORING, ScoringConfig, get_settings
from app.ids import new_id
from app.models import (
    CareerRole, LearningPath, LearningResource, LearningStep, Profile, ResourceSkill, SkillGapReport, StepResource,
)
from app.nlp.embedding_service import EmbeddingService
from app.nlp.skill_dictionary import SkillDictionary
from app.services.learning_path.relevance_scorer import RelevanceScorer, Resource, ScoredResource
from app.services.learning_path.sequencer import SequencedSkill, Target, sequence
from app.services.skill_gap_service import RoleNotFound, SkillGapService

logger = logging.getLogger("skillforge")


def load_resources(db: Session) -> list[Resource]:
    skills_by_resource: dict[str, list[str]] = {}
    for rs in db.scalars(select(ResourceSkill)):
        skills_by_resource.setdefault(rs.resource_id, []).append(rs.skill_id)
    return [
        Resource(
            resource_id=r.resource_id, title=r.title, description=r.description or "", url=r.url,
            resource_type=r.resource_type, source=r.source or "", topics=tuple(r.topics or []),
            skills=tuple(sorted(skills_by_resource.get(r.resource_id, []))), estimated_hours=r.estimated_hours,
        )
        for r in db.scalars(select(LearningResource).order_by(LearningResource.resource_id))
    ]


def _naive(value: datetime) -> datetime:
    """UTC without tzinfo: SQLite returns naive datetimes, new objects carry UTC."""
    return value.astimezone(UTC).replace(tzinfo=None) if value.tzinfo else value


def weeks_for(resources: list[ScoredResource], hours_per_week: int) -> int:
    hours = [r.resource.estimated_hours for r in resources if r.resource.estimated_hours]
    if not hours:
        return 2
    return max(1, math.ceil(sum(hours) / hours_per_week))


def reason_for(skill: SequencedSkill, role_title: str) -> str:
    if skill.added_as_prerequisite:
        return f"Needed before {skill.prerequisite_for}."
    if skill.status == "partial" and skill.matched_with_skill:
        return f"Partly there for {role_title}: you know {skill.matched_with_skill}, which is close. {skill.priority.capitalize()} priority."
    return f"Missing for {role_title}, {skill.priority} priority."


class LearningPathService:
    def __init__(
        self,
        dictionary: SkillDictionary,
        embeddings: EmbeddingService,
        resources: list[Resource],
        gap_service: SkillGapService,
        config: ScoringConfig = SCORING,
    ) -> None:
        self.dictionary = dictionary
        self.gap_service = gap_service
        self.config = config
        self.scorer = RelevanceScorer(resources, dictionary, embeddings, config)

    def current_report(self, db: Session, profile: Profile, role_id: str) -> SkillGapReport:
        if db.get(CareerRole, role_id) is None:
            raise RoleNotFound(role_id)
        report = SkillGapService.latest_report(db, profile.profile_id, role_id)
        last_change = max((max(_naive(s.created_at), _naive(s.updated_at)) for s in profile.skills), default=None)
        if report is None or (last_change is not None and last_change > _naive(report.created_at)):
            report = self.gap_service.create_report(db, profile, role_id)
        return report

    def create_path(self, db: Session, profile: Profile, role_id: str) -> LearningPath:
        started = time.perf_counter()
        report = self.current_report(db, profile, role_id)
        role_title = report.role.title

        targets = [
            Target(i.skill_id, i.skill_name, i.priority_score, i.status, i.matched_with_skill, i.priority)
            for i in report.items if i.status in ("partial", "missing")
        ]
        user_ids = {u.skill_id for u in self.gap_service.user_skills(profile)}
        names = {sid: s.name for sid, s in self.dictionary.skills.items()}
        ordered, dropped = sequence(targets, self.dictionary.prerequisites, user_ids, names)
        if dropped:
            logger.warning("Broke prerequisite cycle(s) for %s: %s", role_id, dropped)

        path = LearningPath(
            path_id=new_id("path"), profile_id=profile.profile_id, role_id=role_id, report_id=report.report_id,
            config_version=get_settings().config_version,
        )
        total_weeks = 0
        for order, skill in enumerate(ordered, start=1):
            kept = self.scorer.best_for(skill.skill_id)
            weeks = weeks_for(kept, self.config.HOURS_PER_WEEK)
            total_weeks += weeks
            step = LearningStep(
                step_id=new_id("step"), skill_id=skill.skill_id, skill_name=skill.skill_name, step_order=order,
                reason=reason_for(skill, role_title), added_as_prerequisite=skill.added_as_prerequisite,
                prerequisite_for=skill.prerequisite_for, estimated_duration_weeks=weeks,
                no_resources_found=not kept,
            )
            step.resources = [
                StepResource(resource_id=s.resource.resource_id, relevance_score=s.relevance, rank=rank)
                for rank, s in enumerate(kept, start=1)
            ]
            path.steps.append(step)
        path.total_estimated_weeks = total_weeks

        db.add(path)
        db.commit()
        db.refresh(path)
        logger.info("Learning path %s for %s: %d steps, %d weeks in %.2fs", path.path_id, role_id,
                    len(path.steps), total_weeks, time.perf_counter() - started)
        return path
