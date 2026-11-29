"""Career role tables (SRDS Table 5.7)."""

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class CareerRole(Base):
    __tablename__ = "career_role"

    role_id: Mapped[str] = mapped_column(String(60), primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    category: Mapped[str] = mapped_column(String(100), default="")
    description: Mapped[str] = mapped_column(Text, default="")

    skills: Mapped[list["RoleSkill"]] = relationship(
        back_populates="role", cascade="all, delete-orphan", passive_deletes=True
    )


class RoleSkill(Base):
    __tablename__ = "role_skill"

    role_id: Mapped[str] = mapped_column(ForeignKey("career_role.role_id", ondelete="CASCADE"), primary_key=True)
    skill_id: Mapped[str] = mapped_column(ForeignKey("skill.skill_id", ondelete="CASCADE"), primary_key=True)
    importance_level: Mapped[str] = mapped_column(String(20), default="required")  # required|preferred|bonus
    posting_frequency: Mapped[float | None] = mapped_column(Float, nullable=True)  # from Job Market module, later

    role: Mapped[CareerRole] = relationship(back_populates="skills")
    skill: Mapped["Skill"] = relationship()  # noqa: F821
