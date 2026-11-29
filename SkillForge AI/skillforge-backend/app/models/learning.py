"""Learning resources and learning path tables (SRDS Table 5.9)."""

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow


class LearningResource(Base):
    __tablename__ = "learning_resource"

    resource_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    title: Mapped[str] = mapped_column(String(250))
    description: Mapped[str] = mapped_column(Text, default="")
    url: Mapped[str] = mapped_column(String(500))
    resource_type: Mapped[str] = mapped_column(String(20))  # course|tutorial|documentation|book|project
    source: Mapped[str] = mapped_column(String(100), default="")
    topics: Mapped[list[str]] = mapped_column(JSON, default=list)
    estimated_hours: Mapped[float | None] = mapped_column(Float, nullable=True)

    skills: Mapped[list["ResourceSkill"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)


class ResourceSkill(Base):
    __tablename__ = "resource_skill"

    resource_id: Mapped[str] = mapped_column(
        ForeignKey("learning_resource.resource_id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[str] = mapped_column(ForeignKey("skill.skill_id", ondelete="CASCADE"), primary_key=True)


class LearningPath(Base):
    __tablename__ = "learning_path"

    path_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    role_id: Mapped[str] = mapped_column(ForeignKey("career_role.role_id", ondelete="CASCADE"))
    report_id: Mapped[str] = mapped_column(ForeignKey("skill_gap_report.report_id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    total_estimated_weeks: Mapped[int] = mapped_column(Integer, default=0)
    config_version: Mapped[str] = mapped_column(String(20))

    role: Mapped["CareerRole"] = relationship()  # noqa: F821
    steps: Mapped[list["LearningStep"]] = relationship(
        back_populates="path",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="LearningStep.step_order",
    )


class LearningStep(Base):
    __tablename__ = "learning_step"

    step_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    path_id: Mapped[str] = mapped_column(ForeignKey("learning_path.path_id", ondelete="CASCADE"), index=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skill.skill_id", ondelete="CASCADE"))
    skill_name: Mapped[str] = mapped_column(String(100))
    step_order: Mapped[int] = mapped_column(Integer)
    reason: Mapped[str] = mapped_column(String(300), default="")
    added_as_prerequisite: Mapped[bool] = mapped_column(Boolean, default=False)
    prerequisite_for: Mapped[str | None] = mapped_column(String(100), nullable=True)
    estimated_duration_weeks: Mapped[int] = mapped_column(Integer, default=1)
    no_resources_found: Mapped[bool] = mapped_column(Boolean, default=False)

    path: Mapped[LearningPath] = relationship(back_populates="steps")
    resources: Mapped[list["StepResource"]] = relationship(
        cascade="all, delete-orphan", passive_deletes=True, order_by="StepResource.rank"
    )


class StepResource(Base):
    __tablename__ = "step_resource"

    step_id: Mapped[str] = mapped_column(ForeignKey("learning_step.step_id", ondelete="CASCADE"), primary_key=True)
    resource_id: Mapped[str] = mapped_column(
        ForeignKey("learning_resource.resource_id", ondelete="CASCADE"), primary_key=True
    )
    relevance_score: Mapped[float] = mapped_column(Float)
    rank: Mapped[int] = mapped_column(Integer)

    resource: Mapped[LearningResource] = relationship()
