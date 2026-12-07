"""Reusable ownership checks."""

from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from .authentication import bearer_scheme, verify_supabase_claims


def require_owned_resource(resource_owner_id: UUID | None, current_user_id: UUID) -> None:
    if resource_owner_id != current_user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")


def get_trusted_writer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    claims = verify_supabase_claims(credentials)
    role = claims.get("role")
    app_metadata = claims.get("app_metadata") or {}
    metadata_role = app_metadata.get("role") if isinstance(app_metadata, dict) else None
    if role not in {"service_role", "admin"} and metadata_role not in {"service_role", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Trusted backend or admin role required")
    return claims
