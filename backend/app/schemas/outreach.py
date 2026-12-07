from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


OutreachStatus = Literal["drafted", "approved", "test_sent", "sent", "replied", "follow_up", "closed"]


class OutreachCreate(BaseModel):
    founder_id: UUID
    subject: str | None = Field(default=None, max_length=500)
    email_body: str | None = None
    match_score: Decimal | None = Field(default=None, ge=0, le=100, decimal_places=2)
    status: OutreachStatus = "drafted"
    test_recipient_email: EmailStr | None = None


class OutreachUpdate(BaseModel):
    subject: str | None = Field(default=None, max_length=500)
    email_body: str | None = None
    match_score: Decimal | None = Field(default=None, ge=0, le=100, decimal_places=2)
    status: OutreachStatus | None = None
    test_recipient_email: EmailStr | None = None


class OutreachResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    founder_id: UUID
    subject: str | None = None
    email_body: str | None = None
    match_score: Decimal | None = None
    status: OutreachStatus
    test_recipient_email: EmailStr | None = None
    created_at: datetime
    updated_at: datetime


class EmailDraftGenerateRequest(BaseModel):
    founder_id: UUID
    regenerate: bool = False


class GeneratedEmailDraft(BaseModel):
    subject: str = Field(min_length=1, max_length=500)
    email_body: str = Field(min_length=1)
    match_score: Decimal | None = Field(default=None, ge=0, le=100)
    provider: str
    outreach_id: UUID | None = None


class OutreachStatusUpdate(BaseModel):
    status: OutreachStatus


class OutreachTestSendRequest(BaseModel):
    recipient_email: EmailStr


class OutreachEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    event_type: str
    previous_status: str | None = None
    new_status: str | None = None
    details: str | None = None
    created_at: datetime
