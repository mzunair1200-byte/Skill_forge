"""Skill dictionary and profile skill tables (SRDS Table 5.6)."""

from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow


class Skill(Base):
    __tablename__ = "skill"

    skill_id: Mapped[str] = mapped_column(String(60), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    category: Mapped[str] = mapped_column(String(30), default="other")
    description: Mapped[str] = mapped_column(Text, default="")
    topics: Mapped[list[str]] = mapped_column(JSON, default=list)
    # Short names that are also ordinary words ("Go", "C", "R", "Swift") only match resume text with exact case.
    case_sensitive: Mapped[bool] = mapped_column(Boolean, default=False)

    aliases: Mapped[list["SkillAlias"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan", passive_deletes=True
    )


class SkillAlias(Base):
    __tablename__ = "skill_alias"

    alias_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skill.skill_id", ondelete="CASCADE"), index=True)
    alias_text: Mapped[str] = mapped_column(String(100), unique=True)  # stored normalized (lower-case)

    skill: Mapped[Skill] = relationship(back_populates="aliases")


class SkillPrerequisite(Base):
    __tablename__ = "skill_prerequisite"

    skill_id: Mapped[str] = mapped_column(ForeignKey("skill.skill_id", ondelete="CASCADE"), primary_key=True)
    prerequisite_skill_id: Mapped[str] = mapped_column(
        ForeignKey("skill.skill_id", ondelete="CASCADE"), primary_key=True
    )


class ProfileSkill(Base):
    """One skill on a user's profile.

    `skill_id` is null when the term isn't in the dictionary (a flagged or custom skill).
    `original_name` keeps what the resume said (FR-06 evidence) even after the user edits the skill.
    Skills the user removes are soft-deleted (`removed_by_user`) so a later resume analysis
    does not bring them back.
    """

    __tablename__ = "profile_skill"

    profile_skill_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    skill_id: Mapped[str | None] = mapped_column(
        ForeignKey("skill.skill_id", ondelete="SET NULL"), nullable=True, index=True
    )
    skill_name: Mapped[str] = mapped_column(String(100))
    original_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    category: Mapped[str | None] = mapped_column(String(30), nullable=True)
    source: Mapped[str] = mapped_column(String(10), default="user")  # resume | user | both
    section_found: Mapped[str | None] = mapped_column(String(20), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    confirmed_by_user: Mapped[bool] = mapped_column(Boolean, default=True)
    flagged_reason: Mapped[str | None] = mapped_column(String(300), nullable=True)
    user_edited: Mapped[bool] = mapped_column(Boolean, default=False)
    removed_by_user: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    profile: Mapped["Profile"] = relationship(back_populates="skills")  # noqa: F821
    skill: Mapped[Skill | None] = relationship()
