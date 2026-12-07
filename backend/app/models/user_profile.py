"""Extensible user profile model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Index, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    auth_user_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    full_name: Mapped[str | None] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(320))
    education: Mapped[str | None] = mapped_column(Text)
    skills: Mapped[list[str] | None] = mapped_column(ARRAY(String(255)))
    interests: Mapped[list[str] | None] = mapped_column(ARRAY(String(255)))
    experience: Mapped[dict | None] = mapped_column(JSONB)
    career_goal: Mapped[str | None] = mapped_column(Text)
    resume_text: Mapped[str | None] = mapped_column(Text)
    university: Mapped[str | None] = mapped_column(String(255))
    projects: Mapped[list[dict] | None] = mapped_column(JSONB)
    certifications: Mapped[list[str] | None] = mapped_column(ARRAY(String(255)))
    resume_storage_path: Mapped[str | None] = mapped_column(Text)
    resume_original_filename: Mapped[str | None] = mapped_column(String(255))
    resume_mime_type: Mapped[str | None] = mapped_column(String(100))
    resume_size_bytes: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    outreach: Mapped[list["Outreach"]] = relationship(back_populates="user_profile", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_user_profiles_email", "email"),
        Index("ix_user_profiles_auth_user_id", "auth_user_id", unique=True),
    )
