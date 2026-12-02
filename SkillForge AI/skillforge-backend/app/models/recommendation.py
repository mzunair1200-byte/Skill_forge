"""Career recommendation tables (SRDS 5.3.2, Table 5.8; Algorithm 5.3; plan Phase E4).

recommendation_run       one "recommend careers" request: the weights and factors actually used
career_recommendation    one ranked career in a run, with every factor score and the explanation shown to the user
"""

from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.ids import utcnow


class RecommendationRun(Base):
    __tablename__ = "recommendation_run"

    run_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    profile_id: Mapped[str] = mapped_column(ForeignKey("profile.profile_id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    weights_used: Mapped[dict] = mapped_column(JSON, default=dict)  # after rescaling over the factors used
    factors_used: Mapped[list[str]] = mapped_column(JSON, default=list)
    rebalanced_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    config_version: Mapped[str] = mapped_column(String(20))

    recommendations: Mapped[list["CareerRecommendation"]] = relationship(
        back_populates="run", cascade="all, delete-orphan", passive_deletes=True,
        order_by="CareerRecommendation.rank",
    )


class CareerRecommendation(Base):
    __tablename__ = "career_recommendation"

    recommendation_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    run_id: Mapped[str] = mapped_column(ForeignKey("recommendation_run.run_id", ondelete="CASCADE"), index=True)
    role_id: Mapped[str] = mapped_column(ForeignKey("career_role.role_id", ondelete="CASCADE"))
    rank: Mapped[int] = mapped_column(Integer)
    final_score: Mapped[float] = mapped_column(Float)  # 0-100
    skill_match_score: Mapped[float] = mapped_column(Float)
    semantic_score: Mapped[float] = mapped_column(Float)
    demand_score: Mapped[float | None] = mapped_column(Float, nullable=True)  # null = no job data
    interest_score: Mapped[float | None] = mapped_column(Float, nullable=True)  # null = no interests given
    explanation: Mapped[str] = mapped_column(Text, default="")
    top_matching_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    key_missing_skills: Mapped[list[str]] = mapped_column(JSON, default=list)

    run: Mapped[RecommendationRun] = relationship(back_populates="recommendations")
    role: Mapped["CareerRole"] = relationship()  # noqa: F821
