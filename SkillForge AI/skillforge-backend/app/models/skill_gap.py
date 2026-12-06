"""Skill gap report tables (SRDS Table 5.8)."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow


class SkillGapReport(Base):
    __tablename__ = "skill_gap_report"

    report_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    # A report is for a career (role_id) or for a job post (role_id null): pasted (source job_description) or
    # picked from the job board (source job_post, job_title = the post's title; Phase F2).
    role_id: Mapped[str | None] = mapped_column(
        ForeignKey("career_role.role_id", ondelete="CASCADE"), index=True, nullable=True
    )
    source: Mapped[str] = mapped_column(String(20), default="role")  # role | job_description | job_post
    job_title: Mapped[str | None] = mapped_column(String(150), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    market_data_used: Mapped[bool] = mapped_column(Boolean, default=False)
    config_version: Mapped[str] = mapped_column(String(20))
    total_required: Mapped[int] = mapped_column(Integer, default=0)
    matched_count: Mapped[int] = mapped_column(Integer, default=0)
    partial_count: Mapped[int] = mapped_column(Integer, default=0)
    missing_count: Mapped[int] = mapped_column(Integer, default=0)
    match_percentage: Mapped[float] = mapped_column(Float, default=0.0)

    role: Mapped["CareerRole | None"] = relationship()  # noqa: F821
    items: Mapped[list["SkillGapItem"]] = relationship(
        back_populates="report",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="SkillGapItem.sort_order",
    )


class SkillGapItem(Base):
    __tablename__ = "skill_gap_item"

    item_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    report_id: Mapped[str] = mapped_column(
        ForeignKey("skill_gap_report.report_id", ondelete="CASCADE"), index=True
    )
    skill_id: Mapped[str] = mapped_column(ForeignKey("skill.skill_id", ondelete="CASCADE"))
    skill_name: Mapped[str] = mapped_column(String(100))
    category: Mapped[str | None] = mapped_column(String(30), nullable=True)
    status: Mapped[str] = mapped_column(String(10))  # matched | partial | missing
    similarity: Mapped[float] = mapped_column(Float, default=0.0)
    matched_with_skill: Mapped[str | None] = mapped_column(String(100), nullable=True)
    importance: Mapped[str] = mapped_column(String(20))
    priority_score: Mapped[float] = mapped_column(Float, default=0.0)
    priority: Mapped[str] = mapped_column(String(10))  # high | medium | low
    posting_frequency: Mapped[float | None] = mapped_column(Float, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    report: Mapped[SkillGapReport] = relationship(back_populates="items")
