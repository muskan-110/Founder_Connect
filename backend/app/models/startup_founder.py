"""Association model between startups and founders."""

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class StartupFounder(Base):
    __tablename__ = "startup_founders"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    startup_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("startups.id", ondelete="CASCADE"), nullable=False)
    founder_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("founders.id", ondelete="CASCADE"), nullable=False)
    designation: Mapped[str | None] = mapped_column(String(255))
    role_status: Mapped[str | None] = mapped_column(String(50))
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true", nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    startup: Mapped["Startup"] = relationship(back_populates="startup_founders")
    founder: Mapped["Founder"] = relationship(back_populates="startup_founders")

    __table_args__ = (
        UniqueConstraint("startup_id", "founder_id", name="uq_startup_founders_pair"),
        Index("ix_startup_founders_founder_id", "founder_id"),
    )
