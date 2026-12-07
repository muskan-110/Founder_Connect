
"""Authenticated founder matching API."""

import math
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, or_
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Startup, StartupFounder, UserProfile
from ..models.founder import Founder
from ..schemas.common import Pagination
from ..schemas.matching import FounderMatchResponse, MatchContact
from ..security.authentication import get_current_user
from ..services.matching_service import score_match

router = APIRouter(prefix="/api/matching", tags=["matching"])


@router.get(
    "/founders",
    response_model=Pagination[FounderMatchResponse],
    summary="Rank eligible founders",
)
def rank_founders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user),
) -> Pagination[FounderMatchResponse]:

    profile = db.scalar(
        select(UserProfile).where(
            UserProfile.auth_user_id == current_user
        )
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Create a user profile before requesting matches",
        )

    relationships = db.scalars(
        select(StartupFounder)
        .join(Startup, Startup.id == StartupFounder.startup_id)
        .join(Founder, Founder.id == StartupFounder.founder_id)
        .where(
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
        .options(
            selectinload(StartupFounder.startup),
            selectinload(
                StartupFounder.founder
            ).selectinload(Founder.contacts),
        )
    ).all()

    matches = []

    for relationship in relationships:
        startup = relationship.startup
        founder = relationship.founder

        score = score_match(profile, startup, founder)

        contacts = [
            contact
            for contact in founder.contacts
            if contact.verification_status in {"verified", "unverified"}
        ]

        contact = contacts[0] if contacts else None

        matches.append(
            FounderMatchResponse(
                founder_id=founder.id,
                founder_name=founder.full_name,
                designation=relationship.designation,
                startup_id=startup.id,
                startup_name=startup.name,
                industry=startup.industry,
                location=startup.location,
                match_score=Decimal(str(score["match_score"])),
                shared_skills=score["shared_skills"],
                shared_interests=score["shared_interests"],
                shared_education=score["shared_education"],
                shared_experience=score["shared_experience"],
                explanation=score["explanation"],
                contact=(
                    MatchContact(
                        email=contact.email,
                        verification_status=contact.verification_status,
                        verification_method=contact.verification_method,
                    )
                    if contact
                    else None
                ),
            )
        )

    matches.sort(
        key=lambda item: item.match_score,
        reverse=True,
    )

    total = len(matches)
    start = (page - 1) * page_size
    items = matches[start:start + page_size]

    return Pagination(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total else 0,
    )
