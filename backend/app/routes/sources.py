"""Source evidence routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Founder, FounderContact, Source, Startup
from ..schemas.source import SourceCreate, SourceResponse
from ..security.authorization import get_trusted_writer

router = APIRouter(prefix="/api/sources", tags=["sources"])


@router.post("", response_model=SourceResponse, status_code=201, summary="Create source evidence")
def create_source(payload: SourceCreate, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> SourceResponse:
    if payload.startup_id and not db.get(Startup, payload.startup_id):
        raise HTTPException(status_code=404, detail="Startup not found")
    if payload.founder_id and not db.get(Founder, payload.founder_id):
        raise HTTPException(status_code=404, detail="Founder not found")
    if payload.founder_contact_id and not db.get(FounderContact, payload.founder_contact_id):
        raise HTTPException(status_code=404, detail="Founder contact not found")
    data = payload.model_dump()
    source = Source(**data)
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


@router.get("", response_model=list[SourceResponse], summary="List source evidence")
def list_sources(startup_id: UUID | None = None, founder_id: UUID | None = None, db: Session = Depends(get_db)) -> list[SourceResponse]:
    statement = select(Source)
    if startup_id:
        statement = statement.where(Source.startup_id == startup_id)
    if founder_id:
        statement = statement.where(Source.founder_id == founder_id)
    return list(db.scalars(statement.order_by(Source.created_at.desc())).all())


@router.get("/{source_id}", response_model=SourceResponse, summary="Get source evidence")
def get_source(source_id: UUID, db: Session = Depends(get_db)) -> SourceResponse:
    source = db.get(Source, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source
