"""Startup discovery and management routes."""

import math
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..models import Startup, Founder
from ..models.startup_founder import StartupFounder
from ..schemas.common import Pagination
from ..schemas.startup import StartupCreate, StartupResponse, StartupUpdate
from ..security.authorization import get_trusted_writer

router = APIRouter(prefix="/api/startups", tags=["startups"])


def normalize_domain(value: str | None) -> str | None:
    if not value:
        return None
    domain = value.strip().lower().replace("https://", "", 1).replace("http://", "", 1)
    if domain.startswith("www."):
        domain = domain[4:]
    domain = domain.split("/", 1)[0].split(":", 1)[0]
    return domain or None


@router.get("", response_model=Pagination[StartupResponse], summary="List startups")
def list_startups(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=255),
    industry: str | None = Query(None, max_length=255),
    location: str | None = Query(None, max_length=255),
    stage: str | None = Query(None, max_length=100),
    sort: Literal["name", "-name", "created_at", "-created_at"] = "name",
    db: Session = Depends(get_db),
) -> Pagination[StartupResponse]:
    statement = select(Startup)
    statement = statement.where(
        Startup.research_disposition != "reviewed_excluded",
        Startup.operating_status != "acquired",
        Startup.research_operating_status != "acquired",
        Startup.research_india_origin_status != "not_indian_origin",
    )
    if search:
        statement = statement.where(Startup.name.ilike(f"%{search}%"))
    if industry:
        statement = statement.where(Startup.industry == industry)
    if location:
        statement = statement.where(Startup.location == location)
    if stage:
        statement = statement.where(Startup.stage == stage)

    sort_column = {"name": Startup.name, "-name": Startup.name, "created_at": Startup.created_at, "-created_at": Startup.created_at}[sort]
    statement = statement.order_by(sort_column.desc() if sort.startswith("-") else sort_column.asc())
    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    items = db.scalars(statement.offset((page - 1) * page_size).limit(page_size)).all()
    return Pagination(items=items, total=total, page=page, page_size=page_size, total_pages=math.ceil(total / page_size))


@router.get("/{startup_id}", response_model=StartupResponse, summary="Get startup details")
def get_startup(startup_id: UUID, db: Session = Depends(get_db)) -> StartupResponse:
    startup = db.scalar(select(Startup).options(selectinload(Startup.startup_founders)).where(
        Startup.id == startup_id,
        Startup.research_disposition != "reviewed_excluded",
        Startup.operating_status != "acquired",
        Startup.research_operating_status != "acquired",
        Startup.research_india_origin_status != "not_indian_origin",
    ))
    if not startup:
        raise HTTPException(status_code=404, detail="Startup not found")
    return startup


@router.post("", response_model=StartupResponse, status_code=201, summary="Create startup")
def create_startup(payload: StartupCreate, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> StartupResponse:
    normalized = normalize_domain(payload.domain)
    if normalized:
        existing = db.scalar(select(Startup.id).where(Startup.domain_normalized == normalized))
        if existing:
            raise HTTPException(status_code=409, detail="A startup with this domain already exists")
    startup = Startup(**payload.model_dump(), domain_normalized=normalized)
    db.add(startup)
    try:
        db.commit()
        db.refresh(startup)
        return startup
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="A startup with this domain already exists") from exc


@router.put("/{startup_id}", response_model=StartupResponse, summary="Update startup")
def update_startup(startup_id: UUID, payload: StartupUpdate, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> StartupResponse:
    startup = db.get(Startup, startup_id)
    if not startup:
        raise HTTPException(status_code=404, detail="Startup not found")
    changes = payload.model_dump(exclude_unset=True)
    if "domain" in changes:
        normalized = normalize_domain(changes["domain"])
        duplicate = db.scalar(select(Startup.id).where(Startup.domain_normalized == normalized, Startup.id != startup_id))
        if duplicate:
            raise HTTPException(status_code=409, detail="A startup with this domain already exists")
        changes["domain_normalized"] = normalized
    for key, value in changes.items():
        setattr(startup, key, value)
    try:
        db.commit()
        db.refresh(startup)
        return startup
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="The operation conflicts with existing data") from exc


@router.delete("/{startup_id}", status_code=204, summary="Delete startup")
def delete_startup(startup_id: UUID, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> None:
    startup = db.get(Startup, startup_id)
    if not startup:
        raise HTTPException(status_code=404, detail="Startup not found")
    db.delete(startup)
    db.commit()
