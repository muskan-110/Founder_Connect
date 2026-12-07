from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

from .source import SourceRecord


class DiscoveredFounder(BaseModel):
    full_name: str = Field(min_length=1, max_length=255)
    linkedin_url: str | None = None
    bio: str | None = None
    location: str | None = None
    designation: str
    startup_name: str
    source_url: str
    evidence_snippet: str
    accessed_at: datetime
    approval_status: Literal["needs_review", "approved", "rejected"] = "needs_review"
    confidence_score: float = Field(default=0.0, ge=0.0, le=100.0)
    sources: list[SourceRecord] = Field(default_factory=list)
