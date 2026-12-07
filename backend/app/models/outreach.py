"""AI-assisted outreach draft and delivery tracking model."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class Outreach(Base):
    __tablename__ = "outreach"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_profile_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)
    founder_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("founders.id", ondelete="CASCADE"), nullable=False)
    subject: Mapped[str | None] = mapped_column(Text)
    email_body: Mapped[str | None] = mapped_column(Text)
    match_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="drafted")
    test_recipient_email: Mapped[str | None] = mapped_column(String(320))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user_profile: Mapped["UserProfile"] = relationship(back_populates="outreach")
    founder: Mapped["Founder"] = relationship(back_populates="outreach")

    __table_args__ = (
        CheckConstraint(
            "status IN ('drafted', 'approved', 'test_sent', 'sent', 'replied', 'follow_up', 'closed')",
            name="ck_outreach_status",
        ),
        CheckConstraint("match_score IS NULL OR (match_score >= 0 AND match_score <= 100)", name="ck_outreach_match_score"),
        Index("ix_outreach_user_profile_id", "user_profile_id"),
        Index("ix_outreach_founder_id", "founder_id"),
        Index("ix_outreach_status", "status"),
    )
