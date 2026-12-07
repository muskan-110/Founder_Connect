"""Outreach status transitions and audit event helpers."""

from fastapi import HTTPException, status


ALLOWED_TRANSITIONS = {
    "drafted": {"approved", "closed"},
    "approved": {"test_sent", "closed", "drafted"},
    "test_sent": {"approved", "sent", "closed"},
    "sent": {"replied", "follow_up", "closed"},
    "replied": {"follow_up", "closed"},
    "follow_up": {"replied", "closed", "sent"},
    "closed": set(),
}


def validate_status_transition(current: str, target: str) -> None:
    if target not in ALLOWED_TRANSITIONS:
        raise HTTPException(status_code=422, detail="Invalid outreach status")
    if target not in ALLOWED_TRANSITIONS.get(current, set()):
        raise HTTPException(
            status_code=409,
            detail=f"Cannot transition outreach from '{current}' to '{target}'",
        )
