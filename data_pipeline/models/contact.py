from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

from .source import SourceRecord


class DiscoveredContact(BaseModel):
    email: str | None = None
    founder_name: str
    startup_name: str
    email_type: str = "unknown"
    discovery_method: str
    verification_status: Literal["verified", "unverified", "invalid", "unknown"] = "unknown"
    verification_evidence: str | None = None
    verification_method: str | None = None
    verified_at: datetime | None = None
    source_url: str | None = None
    accessed_at: datetime
    confidence_score: float = Field(default=0.0, ge=0.0, le=100.0)
    approval_status: Literal["needs_review", "approved", "rejected"] = "needs_review"
    sources: list[SourceRecord] = Field(default_factory=list)
