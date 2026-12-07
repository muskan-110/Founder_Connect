"""Protected founder-contact and evidence routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Founder, FounderContact, Startup
from ..models.startup_founder import StartupFounder
from ..schemas.contact import FounderContactCreate, FounderContactResponse, FounderContactUpdate
from ..security.authentication import get_current_user
from ..security.authorization import get_trusted_writer

router = APIRouter(tags=["founder contacts"])


@router.get("/api/founders/{founder_id}/contacts", response_model=list[FounderContactResponse], summary="List protected founder contacts")
def founder_contacts(founder_id: UUID, db: Session = Depends(get_db), _: UUID = Depends(get_current_user)) -> list[FounderContactResponse]:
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
    return list(db.scalars(select(FounderContact).where(FounderContact.founder_id == founder_id)).all())


@router.post("/api/contacts", response_model=FounderContactResponse, status_code=201, summary="Create protected founder contact")
def create_contact(payload: FounderContactCreate, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> FounderContactResponse:
    if not db.get(Founder, payload.founder_id):
        raise HTTPException(status_code=404, detail="Founder not found")
    contact = FounderContact(**payload.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.get("/api/contacts/{contact_id}", response_model=FounderContactResponse, summary="Get protected founder contact")
def get_contact(contact_id: UUID, db: Session = Depends(get_db), _: UUID = Depends(get_current_user)) -> FounderContactResponse:
    contact = db.get(FounderContact, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Founder contact not found")
    return contact


@router.put("/api/contacts/{contact_id}", response_model=FounderContactResponse, summary="Update protected founder contact")
def update_contact(contact_id: UUID, payload: FounderContactUpdate, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> FounderContactResponse:
    contact = db.get(FounderContact, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Founder contact not found")
    changes = payload.model_dump(exclude_unset=True)
    status_value = changes.get("verification_status", contact.verification_status)
    method = changes.get("verification_method", contact.verification_method)
    verified_at = changes.get("verified_at", contact.verified_at)
    if status_value == "verified" and (not method or not verified_at):
        raise HTTPException(status_code=400, detail="Verified contacts require a method and verification timestamp")
    for key, value in changes.items():
        setattr(contact, key, value)
    db.commit()
    db.refresh(contact)
    return contact


@router.delete("/api/contacts/{contact_id}", status_code=204, summary="Delete protected founder contact")
def delete_contact(contact_id: UUID, db: Session = Depends(get_db), _: dict = Depends(get_trusted_writer)) -> None:
    contact = db.get(FounderContact, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Founder contact not found")
    db.delete(contact)
    db.commit()
