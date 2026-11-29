"""Skill gap schemas (types.ts: SkillGapReport, SkillGapItem, MarketInsight)."""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import UtcDatetime


class SkillGapRequest(BaseModel):
    role_id: str = Field(min_length=1, max_length=60)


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


class GapSummary(BaseModel):
    total_required: int
    matched_count: int
    partial_count: int
    missing_count: int
    match_percentage: float


class SkillGapReportOut(BaseModel):
    report_id: str
    profile_id: str
    role_id: str
    role_title: str
    created_at: UtcDatetime
    market_data_used: bool
    config_version: str
    summary: GapSummary
    items: list[SkillGapItemOut]
    market_insights: list[MarketInsightOut] = []

    @classmethod
    def from_report(cls, report) -> "SkillGapReportOut":
        return cls(
            report_id=report.report_id,
            profile_id=report.profile_id,
            role_id=report.role_id,
            role_title=report.role.title,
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
            market_insights=[],
        )
