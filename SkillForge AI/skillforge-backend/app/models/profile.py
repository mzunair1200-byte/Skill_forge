"""Profile tables (SRDS Table 5.5)."""

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow

_CHILD = {"cascade": "all, delete-orphan", "passive_deletes": True}


class Profile(Base):
    __tablename__ = "profile"

    profile_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    # One profile per account (FR-02). Deleting the account deletes the profile and everything under it.
    account_id: Mapped[str] = mapped_column(
        ForeignKey("user_account.account_id", ondelete="CASCADE"), unique=True, index=True
    )
    academic_background: Mapped[str] = mapped_column(Text, default="")
    career_goal: Mapped[str] = mapped_column(String(200), default="")
    interests: Mapped[list[str]] = mapped_column(JSON, default=list)
    # Phase E4 (team document, Career Recommendation inputs). "" = not given.
    experience_level: Mapped[str] = mapped_column(String(20), default="")  # student|fresh_graduate|1_3_years|3_plus_years
    preferred_industry: Mapped[str] = mapped_column(String(100), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    account: Mapped["UserAccount"] = relationship(back_populates="profile")  # noqa: F821
    education: Mapped[list["ProfileEducation"]] = relationship(back_populates="profile", **_CHILD)
    experience: Mapped[list["ProfileExperience"]] = relationship(back_populates="profile", **_CHILD)
    projects: Mapped[list["ProfileProject"]] = relationship(back_populates="profile", **_CHILD)
    skills: Mapped[list["ProfileSkill"]] = relationship(  # noqa: F821
        back_populates="profile", order_by="ProfileSkill.sort_order", **_CHILD
    )
    resumes: Mapped[list["Resume"]] = relationship(back_populates="profile", **_CHILD)  # noqa: F821
    gap_reports: Mapped[list["SkillGapReport"]] = relationship(**_CHILD)  # noqa: F821
    learning_paths: Mapped[list["LearningPath"]] = relationship(**_CHILD)  # noqa: F821
    recommendation_runs: Mapped[list["RecommendationRun"]] = relationship(**_CHILD)  # noqa: F821


class ProfileEducation(Base):
    __tablename__ = "profile_education"

    education_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    institution: Mapped[str] = mapped_column(String(200), default="")
    degree: Mapped[str] = mapped_column(String(200), default="")
    field: Mapped[str] = mapped_column(String(200), default="")
    start_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    end_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source: Mapped[str] = mapped_column(String(10), default="resume")  # resume | user

    profile: Mapped[Profile] = relationship(back_populates="education")


class ProfileExperience(Base):
    __tablename__ = "profile_experience"

    experience_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), default="")
    organization: Mapped[str] = mapped_column(String(200), default="")
    type: Mapped[str] = mapped_column(String(20), default="job")  # job | internship | freelance | research
    start_date: Mapped[str] = mapped_column(String(20), default="")
    end_date: Mapped[str | None] = mapped_column(String(20), nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String(10), default="resume")

    profile: Mapped[Profile] = relationship(back_populates="experience")


class ProfileProject(Base):
    __tablename__ = "profile_project"

    project_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    link: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source: Mapped[str] = mapped_column(String(10), default="resume")
    skills: Mapped[list[str]] = mapped_column(JSON, default=list)

    profile: Mapped[Profile] = relationship(back_populates="projects")
