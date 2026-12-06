"""Job-post data tables (SRDS Table 5.9, FR-59..61, FR-71; plan Phase E2).

data_source         where a set of posts came from (name, type, licence note, collection date: FR-60)
job_posting         one post: title, mapped role (null = SkillForge has no matching role), skills found
role_market_stat    per role: how many posts, and how many in the last 6 months vs the 6 before
skill_market_stat   per role and skill: share of the role's posts that mention the skill, now and before

The two *_stat tables are rebuilt from job_posting by `services.market.job_data.rebuild_market_stats`.
"""

from datetime import date, datetime

from sqlalchemy import JSON, Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow

SOURCE_TYPES = ("synthetic", "dataset", "api", "manual")


class DataSource(Base):
    __tablename__ = "data_source"

    source_id: Mapped[str] = mapped_column(String(60), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    type: Mapped[str] = mapped_column(String(20))  # synthetic | dataset | api | manual
    licence_note: Mapped[str] = mapped_column(Text, default="")
    collected_at: Mapped[date | None] = mapped_column(Date, nullable=True)
    record_count: Mapped[int] = mapped_column(Integer, default=0)  # posts stored (after removing duplicates)
    loaded_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    postings: Mapped[list["JobPosting"]] = relationship(
        back_populates="source", cascade="all, delete-orphan", passive_deletes=True
    )

    @property
    def is_synthetic(self) -> bool:
        return self.type == "synthetic"


class JobPosting(Base):
    __tablename__ = "job_posting"

    posting_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("data_source.source_id", ondelete="CASCADE"), index=True)
    external_id: Mapped[str] = mapped_column(String(120))
    title: Mapped[str] = mapped_column(String(200))
    role_id: Mapped[str | None] = mapped_column(
        ForeignKey("career_role.role_id", ondelete="SET NULL"), nullable=True, index=True
    )
    company: Mapped[str] = mapped_column(String(200), default="")
    location: Mapped[str] = mapped_column(String(120), default="")
    posted_at: Mapped[date] = mapped_column(Date, index=True)
    description: Mapped[str] = mapped_column(Text)
    # Phase F3c: what the post asks for in plain words ("1 to 3 years", "Fresh graduates welcome"); "" = not given
    experience: Mapped[str] = mapped_column(String(60), default="")
    # Phase F5 job cards (optional in the file): On-site | Hybrid | Remote, Full-time | Internship, PKR a month
    work_setup: Mapped[str | None] = mapped_column(String(20), nullable=True)
    job_type: Mapped[str | None] = mapped_column(String(20), nullable=True)
    salary_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    skill_ids: Mapped[list[str]] = mapped_column(JSON, default=list)

    source: Mapped[DataSource] = relationship(back_populates="postings")


class RoleMarketStat(Base):
    __tablename__ = "role_market_stat"

    role_id: Mapped[str] = mapped_column(ForeignKey("career_role.role_id", ondelete="CASCADE"), primary_key=True)
    post_count: Mapped[int] = mapped_column(Integer, default=0)
    recent_count: Mapped[int] = mapped_column(Integer, default=0)  # last 6 months of the data
    previous_count: Mapped[int] = mapped_column(Integer, default=0)  # the 6 months before
    period_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    period_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    synthetic_only: Mapped[bool] = mapped_column(Boolean, default=True)  # every post came from sample data
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class SkillMarketStat(Base):
    __tablename__ = "skill_market_stat"

    role_id: Mapped[str] = mapped_column(ForeignKey("career_role.role_id", ondelete="CASCADE"), primary_key=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skill.skill_id", ondelete="CASCADE"), primary_key=True)
    post_count: Mapped[int] = mapped_column(Integer, default=0)
    frequency: Mapped[float] = mapped_column(Float, default=0.0)  # share of the role's posts, 0-1
    recent_frequency: Mapped[float | None] = mapped_column(Float, nullable=True)
    previous_frequency: Mapped[float | None] = mapped_column(Float, nullable=True)
    in_role_profile: Mapped[bool] = mapped_column(Boolean, default=False)
