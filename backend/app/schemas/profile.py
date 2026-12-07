from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserProfileCreate(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = None
    education: str | None = None
    skills: list[str] | None = None
    interests: list[str] | None = None
    experience: dict[str, Any] | list[dict[str, Any]] | None = None
    career_goal: str | None = None
    resume_text: str | None = None
    university: str | None = Field(default=None, max_length=255)
    projects: list[dict[str, Any]] | None = None
    certifications: list[str] | None = None


class UserProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = None
    education: str | None = None
    skills: list[str] | None = None
    interests: list[str] | None = None
    experience: dict[str, Any] | list[dict[str, Any]] | None = None
    career_goal: str | None = None
    resume_text: str | None = None
    university: str | None = Field(default=None, max_length=255)
    projects: list[dict[str, Any]] | None = None
    certifications: list[str] | None = None


class UserProfileListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    full_name: str | None = None
    interests: list[str] | None = None
    career_goal: str | None = None
    created_at: datetime
    updated_at: datetime


class UserProfileResponse(UserProfileCreate):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    resume_original_filename: str | None = None
    resume_mime_type: str | None = None
    resume_size_bytes: int | None = None
    created_at: datetime
    updated_at: datetime
