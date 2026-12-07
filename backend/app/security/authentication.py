"""Supabase Auth access-token verification."""

from functools import lru_cache
from uuid import UUID

import httpx
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ..config import get_settings

bearer_scheme = HTTPBearer(auto_error=False)


@lru_cache
def get_jwks(jwks_url: str) -> dict:
    with httpx.Client(timeout=5.0) as client:
        response = client.get(jwks_url)
        response.raise_for_status()
        return response.json()


def verify_supabase_token(credentials: HTTPAuthorizationCredentials | None) -> UUID:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")

    settings = get_settings()
    token = credentials.credentials
    issuer = settings.supabase_jwt_issuer or (
        f"{settings.supabase_url.rstrip('/')}/auth/v1" if settings.supabase_url else None
    )

    try:
        headers = jwt.get_unverified_header(token)
        kid = headers.get("kid")
        if kid and settings.supabase_url:
            jwks_url = f"{settings.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json"
            signing_key = jwt.PyJWKClient(jwks_url).get_signing_key_from_jwt(token).key
            algorithms = ["RS256", "ES256"]
        elif settings.supabase_jwt_secret:
            signing_key = settings.supabase_jwt_secret
            algorithms = ["HS256"]
        else:
            raise HTTPException(status_code=401, detail="Token verification is not configured")

        claims = jwt.decode(
            token,
            signing_key,
            algorithms=algorithms,
            audience=settings.supabase_jwt_audience,
            issuer=issuer,
            options={"verify_aud": True, "verify_iss": issuer is not None},
        )
        subject = claims.get("sub")
        if not subject:
            raise jwt.InvalidTokenError("missing subject")
        return UUID(subject)
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(status_code=401, detail="Authentication token has expired") from exc
    except (jwt.InvalidTokenError, ValueError, httpx.HTTPError) as exc:
        raise HTTPException(status_code=401, detail="Invalid authentication token") from exc


def verify_supabase_claims(credentials: HTTPAuthorizationCredentials | None) -> dict:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")

    settings = get_settings()
    token = credentials.credentials
    issuer = settings.supabase_jwt_issuer or (
        f"{settings.supabase_url.rstrip('/')}/auth/v1" if settings.supabase_url else None
    )
    try:
        headers = jwt.get_unverified_header(token)
        if headers.get("kid") and settings.supabase_url:
            signing_key = jwt.PyJWKClient(
                f"{settings.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json"
            ).get_signing_key_from_jwt(token).key
            algorithms = ["RS256", "ES256"]
        elif settings.supabase_jwt_secret:
            signing_key = settings.supabase_jwt_secret
            algorithms = ["HS256"]
        else:
            raise HTTPException(status_code=401, detail="Token verification is not configured")
        return jwt.decode(
            token,
            signing_key,
            algorithms=algorithms,
            audience=settings.supabase_jwt_audience,
            issuer=issuer,
            options={"verify_aud": True, "verify_iss": issuer is not None},
        )
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(status_code=401, detail="Authentication token has expired") from exc
    except (jwt.InvalidTokenError, httpx.HTTPError) as exc:
        raise HTTPException(status_code=401, detail="Invalid authentication token") from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UUID:
    return verify_supabase_token(credentials)
