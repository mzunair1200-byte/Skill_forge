"""Resume and ATS result tables (SRDS Tables 5.5, 5.8)."""

from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow


class Resume(Base):
    __tablename__ = "resume"

    resume_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    file_name: Mapped[str] = mapped_column(String(255))
    file_type: Mapped[str] = mapped_column(String(10))  # pdf | docx
    file_size: Mapped[int] = mapped_column(Integer)
    upload_date: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    processing_status: Mapped[str] = mapped_column(String(20), default="pending")  # pending|processing|completed|failed
    stored_path: Mapped[str | None] = mapped_column(String(500), nullable=True)  # deleted after analysis (NFR-S04)
    extracted_text: Mapped[str | None] = mapped_column(Text, nullable=True)  # cleared after analysis (NFR-S09)

    profile: Mapped["Profile"] = relationship(back_populates="resumes")  # noqa: F821
    ats_results: Mapped[list["AtsResult"]] = relationship(
        back_populates="resume", cascade="all, delete-orphan", passive_deletes=True
    )


class AtsResult(Base):
    __tablename__ = "ats_result"

    ats_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    resume_id: Mapped[str] = mapped_column(ForeignKey("resume.resume_id", ondelete="CASCADE"), index=True)
    total_score: Mapped[int] = mapped_column(Integer)
    criteria_scores: Mapped[dict] = mapped_column(JSON)
    suggestions: Mapped[list] = mapped_column(JSON, default=list)
    config_version: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    resume: Mapped[Resume] = relationship(back_populates="ats_results")
