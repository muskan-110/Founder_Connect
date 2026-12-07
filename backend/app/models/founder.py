"""Founder data model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, Index, String, Text, event, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Founder(Base):
    __tablename__ = "founders"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    linkedin_url: Mapped[str | None] = mapped_column(Text)
    linkedin_url_normalized: Mapped[str | None] = mapped_column(Text)
    bio: Mapped[str | None] = mapped_column(Text)
    location: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    startup_founders: Mapped[list["StartupFounder"]] = relationship(back_populates="founder", cascade="all, delete-orphan")
    contacts: Mapped[list["FounderContact"]] = relationship(back_populates="founder", cascade="all, delete-orphan")
    sources: Mapped[list["Source"]] = relationship(back_populates="founder")
    outreach: Mapped[list["Outreach"]] = relationship(back_populates="founder")

    __table_args__ = (
        Index("ix_founders_full_name", "full_name"),
        Index("ix_founders_location", "location"),
        Index("ix_founders_linkedin_normalized", "linkedin_url_normalized", unique=True),
        CheckConstraint(
            "linkedin_url_normalized IS NULL OR linkedin_url_normalized = lower(btrim(linkedin_url_normalized))",
            name="ck_founders_normalized_linkedin",
        ),
    )


@event.listens_for(Founder, "before_insert")
@event.listens_for(Founder, "before_update")
def normalize_founder_linkedin(mapper, connection, target: Founder) -> None:
    """Normalize LinkedIn profile URLs while preserving the original URL."""
    url = (target.linkedin_url or "").strip().lower().rstrip("/")
    if url:
        url = url.replace("https://", "", 1).replace("http://", "", 1)
        if url.startswith("www."):
            url = url[4:]
        if not url.startswith("linkedin.com/"):
            url = f"linkedin.com/{url}" if "/" in url else f"linkedin.com/in/{url}"
    target.linkedin_url_normalized = url or None
