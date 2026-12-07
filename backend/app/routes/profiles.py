"""Authenticated user-profile routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import UserProfile
from ..schemas.profile import UserProfileCreate, UserProfileResponse, UserProfileUpdate
from ..security.authentication import get_current_user
from ..security.authorization import require_owned_resource
from ..services.resume_service import remove_safe_resume, validate_and_store_resume
from ..schemas.resume import ResumeUploadResponse

router = APIRouter(prefix="/api/profiles", tags=["profiles"])


@router.post("", response_model=UserProfileResponse, status_code=201, summary="Create authenticated user's profile")
def create_profile(payload: UserProfileCreate, db: Session = Depends(get_db), current_user: UUID = Depends(get_current_user)) -> UserProfileResponse:
    existing = db.scalar(select(UserProfile).where(UserProfile.auth_user_id == current_user))
    if existing:
        raise HTTPException(status_code=409, detail="An authenticated user profile already exists")
    profile = UserProfile(auth_user_id=current_user, **payload.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/me", response_model=UserProfileResponse, summary="Get authenticated user's profile")
def get_my_profile(db: Session = Depends(get_db), current_user: UUID = Depends(get_current_user)) -> UserProfileResponse:
    profile = db.scalar(select(UserProfile).where(UserProfile.auth_user_id == current_user))
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    return profile



@router.post("/resume/upload", response_model=ResumeUploadResponse, summary="Upload and extract a private PDF resume")
async def upload_resume(
    resume: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> ResumeUploadResponse:
    profile = db.scalar(
        select(UserProfile).where(UserProfile.auth_user_id == current_user)
    )
    previous_storage_path = profile.resume_storage_path if profile else None

    # The service returns (resume_data, storage_path, content_type)
    resume_data, storage_path, content_type = await validate_and_store_resume(
        resume, current_user
    )

    extracted = resume_data["extracted"]

    try:
        if not profile:
            profile = UserProfile(auth_user_id=current_user)
            db.add(profile)

        profile.full_name = profile.full_name or extracted.full_name
        profile.email = str(extracted.email) if extracted.email else profile.email
        profile.education = profile.education or extracted.education
        profile.university = extracted.university or profile.university
        profile.skills = list(
            dict.fromkeys((profile.skills or []) + extracted.skills)
        )
        profile.projects = [
            project.model_dump() for project in extracted.projects
        ]
        profile.certifications = extracted.certifications
        profile.experience = [
            item.model_dump(exclude_none=True)
            for item in extracted.experience
        ]

        profile.resume_text = resume_data["resume_text"]
        profile.resume_storage_path = storage_path
        profile.resume_original_filename = resume_data["resume_filename"]
        profile.resume_mime_type = "application/pdf"
        profile.resume_size_bytes = resume_data["resume_size_bytes"]

        db.commit()
        db.refresh(profile)

    except Exception:
        db.rollback()
        remove_safe_resume(storage_path)
        raise

    # Remove the previous resume only after the new one is saved.
    if previous_storage_path and previous_storage_path != storage_path:
        remove_safe_resume(previous_storage_path)

    return ResumeUploadResponse(
        extracted=extracted,
        resume_text_preview=resume_data["resume_text_preview"],
        resume_filename=resume_data["resume_filename"],
        resume_size_bytes=resume_data["resume_size_bytes"],
    )



@router.delete("/resume", status_code=204, summary="Delete the authenticated user's private resume")
def delete_resume(db: Session = Depends(get_db), current_user: UUID = Depends(get_current_user)) -> None:
    profile = db.scalar(select(UserProfile).where(UserProfile.auth_user_id == current_user))
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    previous_storage_path = profile.resume_storage_path
    profile.resume_text = None
    profile.resume_storage_path = None
    profile.resume_original_filename = None
    profile.resume_mime_type = None
    profile.resume_size_bytes = None
    try:
        db.commit()
        db.refresh(profile)
    except Exception:
        db.rollback()
        raise
    remove_safe_resume(previous_storage_path)


@router.get("/{profile_id}", response_model=UserProfileResponse, summary="Get authorized profile")
def get_profile(profile_id: UUID, db: Session = Depends(get_db), current_user: UUID = Depends(get_current_user)) -> UserProfileResponse:
    profile = db.get(UserProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    require_owned_resource(profile.auth_user_id, current_user)
    return profile


@router.put("/{profile_id}", response_model=UserProfileResponse, summary="Update authorized profile")
def update_profile(profile_id: UUID, payload: UserProfileUpdate, db: Session = Depends(get_db), current_user: UUID = Depends(get_current_user)) -> UserProfileResponse:
    profile = db.get(UserProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    require_owned_resource(profile.auth_user_id, current_user)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile


@router.delete("/{profile_id}", status_code=204, summary="Delete authorized profile")
def delete_profile(profile_id: UUID, db: Session = Depends(get_db), current_user: UUID = Depends(get_current_user)) -> None:
    profile = db.get(UserProfile, profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")
    require_owned_resource(profile.auth_user_id, current_user)
    db.delete(profile)
    db.commit()
