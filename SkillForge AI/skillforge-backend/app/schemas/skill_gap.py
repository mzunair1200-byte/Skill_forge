"""Skill gap schemas (types.ts: SkillGapReport, SkillGapItem, MarketInsight)."""

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.schemas.common import UtcDatetime
from app.schemas.job_board import JobPostDetailOut


class SkillGapRequest(BaseModel):
    """One of: a career (`role_id`), a pasted job post (`job_description`, optional `job_title`; Phase E3),
    or a post from the job board (`job_post_id`; Phase F2)."""

    role_id: str | None = Field(default=None, min_length=1, max_length=60)
    job_post_id: str | None = Field(default=None, min_length=1, max_length=40)
    job_description: str | None = Field(default=None, max_length=8000)
    job_title: str | None = Field(default=None, max_length=150)

    @model_validator(mode="after")
    def one_target(self) -> "SkillGapRequest":
        if self.job_description is not None:
            self.job_description = self.job_description.strip()
            if len(self.job_description) < 20:
                raise ValueError("Paste the whole job post (at least 20 characters).")
        if self.job_title is not None:
            self.job_title = self.job_title.strip() or None
        if sum(x is not None for x in (self.role_id, self.job_description, self.job_post_id)) != 1:
            raise ValueError("Choose a career, a job post, or paste a job post (one of them).")
        return self


class SkillGapItemOut(BaseModel):
    item_id: str
    report_id: str
    skill_id: str
    skill_name: str
    category: str | None = None
    status: Literal["matched", "partial", "missing"]
    similarity: float
    matched_with_skill: str | None = None
    importance: str  # the role's level: required | preferred | bonus
    priority_score: float
    priority: Literal["high", "medium", "low"]
    posting_frequency: float | None = None  # left out of the JSON when unknown (the frontend tests !== undefined)


class MarketInsightOut(BaseModel):
    skill_name: str
    demand_level: Literal["high", "rising", "moderate", "low"]
    growth_trend: str
    note: str
    frequency_percent: float
    in_role_profile: bool = True  # False = FR-28 observation: common in posts but not on the role's skill list


class MarketDataOut(BaseModel):
    """What the market numbers are based on (plan E2/E3 source line)."""
    role_post_count: int
    sample_data: bool  # True = synthetic sample job data (always say so in the app)
    period_start: str | None = None
    period_end: str | None = None


class GapSummary(BaseModel):
    total_required: int
    matched_count: int
    partial_count: int
    missing_count: int
    match_percentage: float


class SkillGapReportOut(BaseModel):
    report_id: str
    profile_id: str
    role_id: str | None = None  # left out for a pasted job post
    role_title: str  # the career's title, or the job's title ("Pasted job post" without one)
    source: Literal["role", "job_description", "job_post"] = "role"  # job_post = a post from the job board
    job_title: str | None = None
    created_at: UtcDatetime
    market_data_used: bool
    config_version: str
    summary: GapSummary
    items: list[SkillGapItemOut]
    market_insights: list[MarketInsightOut] = []
    market_data: MarketDataOut | None = None
    job_post: JobPostDetailOut | None = None  # the board post this report is for (source job_post)

    @classmethod
    def from_report(cls, report, insights=(), market_data=None, job_post=None) -> "SkillGapReportOut":
        return cls(
            report_id=report.report_id,
            profile_id=report.profile_id,
            role_id=report.role_id,
            role_title=report.role.title if report.role else (report.job_title or "Pasted job post"),
            source=report.source or "role",
            job_title=report.job_title,
            created_at=report.created_at,
            market_data_used=report.market_data_used,
            config_version=report.config_version,
            summary=GapSummary(
                total_required=report.total_required,
                matched_count=report.matched_count,
                partial_count=report.partial_count,
                missing_count=report.missing_count,
                match_percentage=report.match_percentage,
            ),
            items=[
                SkillGapItemOut(
                    item_id=i.item_id, report_id=i.report_id, skill_id=i.skill_id, skill_name=i.skill_name,
                    category=i.category, status=i.status, similarity=i.similarity,
                    matched_with_skill=i.matched_with_skill, importance=i.importance,
                    priority_score=i.priority_score, priority=i.priority, posting_frequency=i.posting_frequency,
                )
                for i in report.items
            ],
            market_insights=[MarketInsightOut(**vars(m)) for m in insights],
            market_data=MarketDataOut(**vars(market_data)) if market_data else None,
            job_post=JobPostDetailOut.from_post(job_post) if job_post else None,
        )
