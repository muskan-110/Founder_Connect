"""Resume upload and structured extraction schemas."""

from pydantic import BaseModel, EmailStr, Field


class ExperienceItem(BaseModel):
    title: str | None = None
    organization: str | None = None
    duration: str | None = None
    description: str | None = None


class ProjectItem(BaseModel):
    name: str
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)


class ResumeProfileExtract(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    education: str | None = None
    university: str | None = None
    skills: list[str] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    career_goal: str | None = None


class ResumeUploadResponse(BaseModel):
    extracted: ResumeProfileExtract
    resume_text_preview: str = Field(max_length=5000)
    resume_filename: str
    resume_size_bytes: int = Field(ge=1)
