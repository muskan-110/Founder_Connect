"""Founder discovery and relationship routes."""

import math
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Founder, Source, Startup
from ..models.startup_founder import StartupFounder
from ..schemas.common import Pagination
from ..schemas.founder import FounderCreate, FounderResponse, FounderUpdate
from ..schemas.source import SourceResponse
from ..security.authorization import get_trusted_writer

router = APIRouter(prefix="/api/founders", tags=["founders"])


@router.get("", response_model=Pagination[FounderResponse], summary="List founders")
def list_founders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=255),
    location: str | None = Query(None, max_length=255),
    startup_id: UUID | None = None,
    sort: Literal["full_name", "-full_name", "created_at", "-created_at"] = "full_name",
    db: Session = Depends(get_db),
) -> Pagination[FounderResponse]:
    statement = (
        select(Founder)
        .join(StartupFounder, StartupFounder.founder_id == Founder.id)
        .join(Startup, Startup.id == StartupFounder.startup_id)
        .where(
            StartupFounder.is_current.is_(True),
            StartupFounder.role_status == "current",
            Startup.research_disposition != "reviewed_excluded",
            Startup.operating_status != "acquired",
            Startup.research_operating_status != "acquired",
            Startup.research_india_origin_status != "not_indian_origin",
        )
    )
    if search:
        statement = statement.where(Founder.full_name.ilike(f"%{search}%"))
    if location:
        statement = statement.where(Founder.location == location)
    if startup_id:
        statement = statement.join(StartupFounder, StartupFounder.founder_id == Founder.id).where(StartupFounder.startup_id == startup_id)

    sort_column = {"full_name": Founder.full_name, "-full_name": Founder.full_name, "created_at": Founder.created_at, "-created_at": Founder.created_at}[sort]
    statement = statement.order_by(sort_column.desc() if sort.startswith("-") else sort_column.asc())
    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    items = db.scalars(statement.offset((page - 1) * page_size).limit(page_size)).all()
    return Pagination(items=items, total=total, page=page, page_size=page_size, total_pages=math.ceil(total / page_size))


@router.get("/{founder_id}", response_model=FounderResponse, summary="Get founder details")
def get_founder(founder_id: UUID, db: Session = Depends(get_db)) -> FounderResponse:
    founder = db.scalar(
        select(Founder)
        .join(StartupFounder, StartupFounder.founder_id == Founder.id)
        .join(Startup, Startup.id == StartupFounder.startup_id)
        .options(selectinload(Founder.startup_founders))
        .where(
            Founder.id == founder_id,
            StartupFounder.is_current.is_(True),
            StartupFounder.role_status == "current",
            Startup.research_disposition != "reviewed_excluded",
            Startup.operating_status != "acquired",
            Startup.research_operating_status != "acquired",
            Startup.research_india_origin_status != "not_indian_origin",
        )
    )
    if not founder:
        raise HTTPException(status_code=404, detail="Founder not found")
    return founder


@router.post("", response_model=FounderResponse, status_code=201, summary="Create founder")
def create_founder(payload: FounderCreate, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> FounderResponse:
    founder = Founder(**payload.model_dump())
    db.add(founder)
    try:
        db.commit()
        db.refresh(founder)
        return founder
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="A founder with this LinkedIn profile already exists") from exc


@router.put("/{founder_id}", response_model=FounderResponse, summary="Update founder")
def update_founder(founder_id: UUID, payload: FounderUpdate, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> FounderResponse:
    founder = db.get(Founder, founder_id)
    if not founder:
        raise HTTPException(status_code=404, detail="Founder not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(founder, key, value)
    try:
        db.commit()
        db.refresh(founder)
        return founder
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="The operation conflicts with existing data") from exc


@router.delete("/{founder_id}", status_code=204, summary="Delete founder")
def delete_founder(founder_id: UUID, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> None:
    founder = db.get(Founder, founder_id)
    if not founder:
        raise HTTPException(status_code=404, detail="Founder not found")
    db.delete(founder)
    db.commit()


@router.get("/{founder_id}/sources", response_model=list[SourceResponse], summary="List founder evidence")
def founder_sources(founder_id: UUID, db: Session = Depends(get_db)) -> list[SourceResponse]:
    active = db.scalar(
        select(Founder.id)
        .join(StartupFounder, StartupFounder.founder_id == Founder.id)
        .join(Startup, Startup.id == StartupFounder.startup_id)
        .where(
            Founder.id == founder_id,
            StartupFounder.is_current.is_(True),
            StartupFounder.role_status == "current",
            Startup.research_disposition != "reviewed_excluded",
            Startup.operating_status != "acquired",
            Startup.research_operating_status != "acquired",
            Startup.research_india_origin_status != "not_indian_origin",
        )
    )
    if not active:
        raise HTTPException(status_code=404, detail="Founder not found")
    return list(db.scalars(select(Source).where(Source.founder_id == founder_id).order_by(Source.created_at.desc())).all())


@router.post("/{founder_id}/startups/{startup_id}", status_code=201, summary="Link founder to startup")
def link_founder_startup(
    founder_id: UUID,
    startup_id: UUID,
    designation: str | None = Query(None, max_length=255),
    db: Session = Depends(get_db),
    _: dict = Depends(get_trusted_writer),
) -> dict[str, str]:
    startup = db.get(Startup, startup_id)
    if not db.get(Founder, founder_id) or not startup:
        raise HTTPException(status_code=404, detail="Founder or startup not found")
    if (
        startup.research_disposition == "reviewed_excluded"
        or startup.operating_status == "acquired"
        or startup.research_operating_status == "acquired"
        or startup.research_india_origin_status == "not_indian_origin"
    ):
        raise HTTPException(status_code=409, detail="Excluded startup cannot be used for active founder matching")
    existing = db.scalar(select(StartupFounder.id).where(
        StartupFounder.founder_id == founder_id,
        StartupFounder.startup_id == startup_id,
    ))
    if existing:
        raise HTTPException(status_code=409, detail="This startup-founder relationship already exists")
    db.add(StartupFounder(founder_id=founder_id, startup_id=startup_id, designation=designation))
    db.commit()
    return {"message": "Founder linked to startup"}
