"""Learning path schemas (types.ts: LearningPath, LearningStep, LearningResource)."""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import UtcDatetime


class LearningPathRequest(BaseModel):
    role_id: str = Field(min_length=1, max_length=60)


class LearningResourceOut(BaseModel):
    resource_id: str
    title: str
    description: str
    url: str
    resource_type: Literal["course", "tutorial", "documentation", "book", "project"]
    source: str
    topics: list[str]
    estimated_hours: float | None = None
    relevance_score: float


class LearningStepOut(BaseModel):
    step_id: str
    path_id: str
    skill_id: str
    skill_name: str
    step_order: int
    reason: str
    added_as_prerequisite: bool
    prerequisite_for: str | None = None
    estimated_duration_weeks: int
    resources: list[LearningResourceOut]
    no_resources_found: bool


class LearningPathOut(BaseModel):
    path_id: str
    profile_id: str
    role_id: str
    role_title: str
    report_id: str
    created_at: UtcDatetime
    total_estimated_weeks: int
    steps: list[LearningStepOut]

    @classmethod
    def from_path(cls, path) -> "LearningPathOut":
        return cls(
            path_id=path.path_id,
            profile_id=path.profile_id,
            role_id=path.role_id,
            role_title=path.role.title,
            report_id=path.report_id,
            created_at=path.created_at,
            total_estimated_weeks=path.total_estimated_weeks,
            steps=[
                LearningStepOut(
                    step_id=s.step_id, path_id=s.path_id, skill_id=s.skill_id, skill_name=s.skill_name,
                    step_order=s.step_order, reason=s.reason, added_as_prerequisite=s.added_as_prerequisite,
                    prerequisite_for=s.prerequisite_for, estimated_duration_weeks=s.estimated_duration_weeks,
                    no_resources_found=s.no_resources_found,
                    resources=[
                        LearningResourceOut(
                            resource_id=sr.resource.resource_id, title=sr.resource.title,
                            description=sr.resource.description or "", url=sr.resource.url,
                            resource_type=sr.resource.resource_type, source=sr.resource.source or "",
                            topics=list(sr.resource.topics or []), estimated_hours=sr.resource.estimated_hours,
                            relevance_score=sr.relevance_score,
                        )
                        for sr in s.resources
                    ],
                )
                for s in path.steps
            ],
        )
