"""Founder matching API schemas."""

from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class MatchContact(BaseModel):
    email: str | None = None
    verification_status: str
    verification_method: str | None = None


class FounderMatchResponse(BaseModel):
    founder_id: UUID
    founder_name: str
    designation: str | None = None
    startup_id: UUID
    startup_name: str
    industry: str | None = None
    location: str | None = None
    match_score: Decimal = Field(ge=0, le=100)
    shared_skills: list[str] = Field(default_factory=list)
    shared_interests: list[str] = Field(default_factory=list)
    shared_education: list[str] = Field(default_factory=list)
    shared_experience: list[str] = Field(default_factory=list)
    explanation: str
    contact: MatchContact | None = None
