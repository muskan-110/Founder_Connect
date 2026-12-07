from datetime import datetime
from uuid import UUID

from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class FounderContactCreate(BaseModel):
    founder_id: UUID
    email: EmailStr | None = None
    email_type: str | None = Field(default=None, max_length=100)
    verification_status: Literal["verified", "unverified", "invalid", "unknown"] = "unknown"
    verification_method: str | None = None
    verified_at: datetime | None = None
    source_url: str | None = Field(default=None, max_length=2048)
    source_name: str | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def require_verification_evidence(self):
        if self.verification_status == "verified":
            if not self.verification_method:
                raise ValueError("Verified contacts require verification_method")
        return self


class FounderContactUpdate(BaseModel):
    email: EmailStr | None = None
    email_type: str | None = Field(default=None, max_length=100)
    verification_status: Literal["verified", "unverified", "invalid", "unknown"] | None = None
    verification_method: str | None = None
    verified_at: datetime | None = None
    source_url: str | None = Field(default=None, max_length=2048)
    source_name: str | None = Field(default=None, max_length=255)


class FounderContactResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    founder_id: UUID
    email: EmailStr | None = None
    email_type: str | None = None
    verification_status: str
    verification_method: str | None = None
    verified_at: datetime | None = None
    source_url: str | None = None
    source_name: str | None = None
    created_at: datetime
