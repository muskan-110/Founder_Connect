
"""Authenticated outreach draft routes."""

import math
from decimal import Decimal
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select, or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas.common import Pagination
from ..schemas.outreach import (
    OutreachCreate,
    OutreachResponse,
    OutreachUpdate,
    EmailDraftGenerateRequest,
    GeneratedEmailDraft,
    OutreachStatusUpdate,
    OutreachTestSendRequest,
    OutreachEventResponse,
)
from ..security.authentication import get_current_user
from ..security.authorization import require_owned_resource
from ..services.email_generation_service import (
    EmailGenerationService,
    render_email,
)
from ..models import Founder, Outreach, Startup, StartupFounder, UserProfile
from ..models.outreach_event import OutreachEvent
from ..services.outreach_workflow_service import validate_status_transition
from ..services.test_email_service import (
    TestEmailProvider,
    TestEmailSendError,
)
from ..services.matching_service import score_match


router = APIRouter(prefix="/api/outreach", tags=["outreach"])


def add_outreach_event(
    db: Session,
    outreach_id: UUID,
    event_type: str,
    previous_status: str | None = None,
    new_status: str | None = None,
    details: str | None = None,
) -> None:
    db.add(
        OutreachEvent(
            outreach_id=outreach_id,
            event_type=event_type,
            previous_status=previous_status,
            new_status=new_status,
            details=details,
        )
    )


def get_owned_profile(db: Session, current_user: UUID) -> UserProfile:
    profile = db.scalar(
        select(UserProfile).where(
            UserProfile.auth_user_id == current_user
        )
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Create a user profile before creating outreach",
        )

    return profile


@router.post(
    "/generate",
    response_model=GeneratedEmailDraft,
    summary="Generate a cold-email draft",
)
def generate_email_draft(
    payload: EmailDraftGenerateRequest,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> GeneratedEmailDraft:

    profile = get_owned_profile(db, current_user)

    relationship = db.scalar(
        select(StartupFounder)
        .join(Startup, Startup.id == StartupFounder.startup_id)
        .join(Founder, Founder.id == StartupFounder.founder_id)
        .where(
            StartupFounder.founder_id == payload.founder_id,
            StartupFounder.is_current.is_(True),
            StartupFounder.role_status == "current",

            or_(
                Startup.research_disposition.is_(None),
                Startup.research_disposition != "reviewed_excluded",
            ),

            or_(
                Startup.operating_status.is_(None),
                Startup.operating_status != "acquired",
            ),

            or_(
                Startup.research_operating_status.is_(None),
                Startup.research_operating_status != "acquired",
            ),

            or_(
                Startup.research_india_origin_status.is_(None),
                Startup.research_india_origin_status != "not_indian_origin",
            ),
        )
    )

    if not relationship:
        raise HTTPException(
            status_code=404,
            detail="Eligible founder not found",
        )

    founder = db.get(Founder, payload.founder_id)
    startup = db.get(Startup, relationship.startup_id)

    if not founder or not startup:
        raise HTTPException(
            status_code=404,
            detail="Founder or startup information not found",
        )

    draft, provider = EmailGenerationService().generate(
        profile,
        founder,
        startup,
        relationship,
    )

    match_context = score_match(profile, startup, founder)

    outreach = Outreach(
        user_profile_id=profile.id,
        founder_id=founder.id,
        subject=draft.subject,
        email_body=render_email(draft),
        match_score=Decimal(str(match_context["match_score"])),
        status="drafted",
    )

    db.add(outreach)
    db.flush()

    add_outreach_event(
        db,
        outreach.id,
        "draft_created",
        new_status="drafted",
    )

    try:
        db.commit()
        db.refresh(outreach)
    except Exception:
        db.rollback()
        raise

    return GeneratedEmailDraft(
        subject=draft.subject,
        email_body=render_email(draft),
        match_score=Decimal(str(match_context["match_score"])),
        provider=provider,
        outreach_id=outreach.id,
    )


@router.post(
    "",
    response_model=OutreachResponse,
    status_code=201,
    summary="Create outreach draft",
)
def create_outreach(
    payload: OutreachCreate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> OutreachResponse:

    profile = get_owned_profile(db, current_user)

    if not db.get(Founder, payload.founder_id):
        raise HTTPException(
            status_code=404,
            detail="Founder not found",
        )

    outreach = Outreach(
        user_profile_id=profile.id,
        founder_id=payload.founder_id,
        subject=payload.subject,
        email_body=payload.email_body,
        match_score=payload.match_score,
        status=payload.status,
        test_recipient_email=payload.test_recipient_email,
    )

    db.add(outreach)
    db.commit()
    db.refresh(outreach)

    return outreach


@router.get(
    "",
    response_model=Pagination[OutreachResponse],
    summary="List authenticated user's outreach",
)
def list_outreach(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: Literal[
        "drafted",
        "approved",
        "test_sent",
        "sent",
        "replied",
        "follow_up",
        "closed",
    ] | None = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> Pagination[OutreachResponse]:

    profile = get_owned_profile(db, current_user)

    statement = select(Outreach).where(
        Outreach.user_profile_id == profile.id
    )

    if status_filter:
        statement = statement.where(
            Outreach.status == status_filter
        )

    statement = statement.order_by(Outreach.created_at.desc())

    total = (
        db.scalar(
            select(func.count()).select_from(statement.subquery())
        )
        or 0
    )

    items = db.scalars(
        statement
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return Pagination(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size),
    )


@router.get(
    "/{outreach_id}",
    response_model=OutreachResponse,
    summary="Get owned outreach",
)
def get_outreach(
    outreach_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> OutreachResponse:

    outreach = db.get(Outreach, outreach_id)

    if not outreach:
        raise HTTPException(
            status_code=404,
            detail="Outreach not found",
        )

    profile = db.get(UserProfile, outreach.user_profile_id)

    require_owned_resource(
        profile.auth_user_id if profile else None,
        current_user,
    )

    return outreach


@router.put(
    "/{outreach_id}",
    response_model=OutreachResponse,
    summary="Update owned outreach",
)
def update_outreach(
    outreach_id: UUID,
    payload: OutreachUpdate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> OutreachResponse:

    outreach = db.get(Outreach, outreach_id)

    if not outreach:
        raise HTTPException(
            status_code=404,
            detail="Outreach not found",
        )

    profile = db.get(UserProfile, outreach.user_profile_id)

    require_owned_resource(
        profile.auth_user_id if profile else None,
        current_user,
    )

    previous_status = outreach.status

    if payload.status is not None:
        validate_status_transition(previous_status, payload.status)
        outreach.status = payload.status

    for key, value in payload.model_dump(exclude_unset=True).items():
        if key == "status":
            continue
        setattr(outreach, key, value)

    db.flush()

    add_outreach_event(
        db,
        outreach.id,
        (
            "draft_edited"
            if payload.subject is not None or payload.email_body is not None
            else "status_changed"
        ),
        previous_status=previous_status,
        new_status=outreach.status,
    )

    try:
        db.commit()
        db.refresh(outreach)
    except Exception:
        db.rollback()
        raise

    return outreach


@router.delete(
    "/{outreach_id}",
    status_code=204,
    summary="Delete owned outreach",
)
def delete_outreach(
    outreach_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> None:

    outreach = db.get(Outreach, outreach_id)

    if not outreach:
        raise HTTPException(
            status_code=404,
            detail="Outreach not found",
        )

    profile = db.get(UserProfile, outreach.user_profile_id)

    require_owned_resource(
        profile.auth_user_id if profile else None,
        current_user,
    )

    db.delete(outreach)
    db.commit()


@router.patch(
    "/{outreach_id}/status",
    response_model=OutreachResponse,
    summary="Change outreach status",
)
def change_outreach_status(
    outreach_id: UUID,
    payload: OutreachStatusUpdate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> OutreachResponse:

    outreach = db.get(Outreach, outreach_id)

    if not outreach:
        raise HTTPException(
            status_code=404,
            detail="Outreach not found",
        )

    profile = db.get(UserProfile, outreach.user_profile_id)

    require_owned_resource(
        profile.auth_user_id if profile else None,
        current_user,
    )

    previous_status = outreach.status

    validate_status_transition(previous_status, payload.status)

    outreach.status = payload.status
    db.flush()

    event_type = (
        "draft_approved"
        if payload.status == "approved"
        else "status_changed"
    )

    add_outreach_event(
        db,
        outreach.id,
        event_type,
        previous_status,
        payload.status,
    )

    try:
        db.commit()
        db.refresh(outreach)
    except Exception:
        db.rollback()
        raise

    return outreach


@router.get(
    "/{outreach_id}/history",
    response_model=list[OutreachEventResponse],
    summary="Get outreach audit history",
)
def get_outreach_history(
    outreach_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> list[OutreachEventResponse]:

    outreach = db.get(Outreach, outreach_id)

    if not outreach:
        raise HTTPException(
            status_code=404,
            detail="Outreach not found",
        )

    profile = db.get(UserProfile, outreach.user_profile_id)

    require_owned_resource(
        profile.auth_user_id if profile else None,
        current_user,
    )

    events = db.scalars(
        select(OutreachEvent)
        .where(OutreachEvent.outreach_id == outreach_id)
        .order_by(OutreachEvent.created_at.asc())
    ).all()

    return list(events)


@router.post(
    "/{outreach_id}/test-send",
    summary="Send a development test copy to the user's own email",
)
def test_send_outreach(
    outreach_id: UUID,
    payload: OutreachTestSendRequest,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> dict[str, str]:

    outreach = db.get(Outreach, outreach_id)

    if not outreach:
        raise HTTPException(
            status_code=404,
            detail="Outreach not found",
        )

    profile = db.get(UserProfile, outreach.user_profile_id)

    require_owned_resource(
        profile.auth_user_id if profile else None,
        current_user,
    )

    if not profile.email:
        raise HTTPException(
            status_code=400,
            detail="Your profile email is required for test sends",
        )

    if str(payload.recipient_email).lower() != str(profile.email).lower():
        raise HTTPException(
            status_code=403,
            detail="Test emails may only be sent to your own profile email",
        )

    if outreach.status == "test_sent":
        raise HTTPException(
            status_code=409,
            detail="A test email was already sent for this outreach",
        )

    previous_status = outreach.status

    try:
        provider_id = TestEmailProvider().send(
            str(payload.recipient_email),
            outreach.subject or "Founder outreach test",
            outreach.email_body or "",
        )
    except TestEmailSendError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc

    outreach.status = "test_sent"
    outreach.test_recipient_email = str(payload.recipient_email)

    db.flush()

    add_outreach_event(
        db,
        outreach.id,
        "test_email_sent",
        previous_status=previous_status,
        new_status="test_sent",
        details=f"Provider message ID: {provider_id}",
    )

    try:
        db.commit()
        db.refresh(outreach)
    except Exception:
        db.rollback()
        raise

    return {
        "status": "test_sent",
        "provider_message_id": provider_id,
    }
