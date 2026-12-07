"""Evidence-preserving founder contact model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class FounderContact(Base):
    __tablename__ = "founder_contacts"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    founder_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("founders.id", ondelete="CASCADE"), nullable=False)
    email: Mapped[str | None] = mapped_column(String(320))
    email_type: Mapped[str | None] = mapped_column(String(100))
    verification_status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="unknown")
    verification_method: Mapped[str | None] = mapped_column(Text)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    source_url: Mapped[str | None] = mapped_column(Text)
    source_name: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    founder: Mapped["Founder"] = relationship(back_populates="contacts")
    sources: Mapped[list["Source"]] = relationship(back_populates="founder_contact")

    __table_args__ = (
        CheckConstraint(
            "verification_status IN ('verified', 'unverified', 'invalid', 'unknown')",
            name="ck_founder_contacts_verification_status",
        ),
        CheckConstraint(
            "verification_status != 'verified' OR verification_method IS NOT NULL",
            name="ck_founder_contacts_verified_evidence",
        ),
        Index("ix_founder_contacts_founder_id", "founder_id"),
        Index("ix_founder_contacts_email", "email"),
    )
