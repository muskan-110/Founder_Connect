"""Traceable source evidence model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    startup_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("startups.id", ondelete="CASCADE"))
    founder_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("founders.id", ondelete="CASCADE"))
    founder_contact_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("founder_contacts.id", ondelete="CASCADE"))
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str | None] = mapped_column(String(100))
    information_found: Mapped[str | None] = mapped_column(Text)
    accessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    startup: Mapped["Startup | None"] = relationship(back_populates="sources")
    founder: Mapped["Founder | None"] = relationship(back_populates="sources")
    founder_contact: Mapped["FounderContact | None"] = relationship(back_populates="sources")

    __table_args__ = (
        Index("ix_sources_startup_id", "startup_id"),
        Index("ix_sources_founder_id", "founder_id"),
        Index("ix_sources_founder_contact_id", "founder_contact_id"),
    )
