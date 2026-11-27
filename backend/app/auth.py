

"""
Authentication and Tenant Resolution for CICADA Backend.

Collector:
- Authenticates using SHA-256 hashed API keys.

Dashboard:
- Verifies Supabase JWT access tokens using Supabase JWKS.
- Resolves tenants using trusted app_metadata.
- Rejects missing, invalid, expired and unassigned tokens.
"""

import os
import hashlib
from functools import lru_cache
from pathlib import Path

import jwt
from dotenv import load_dotenv
from jwt import PyJWKClient

from fastapi import Header, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models import ApiKey, Tenant


# Explicitly load backend/.env
BACKEND_ENV = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(BACKEND_ENV, override=False)

security = HTTPBearer(auto_error=False)


def hash_key(plain_key: str) -> str:
    return hashlib.sha256(plain_key.encode("utf-8")).hexdigest()


def authenticate_collector(
    x_api_key: str = Header(..., alias="X-API-Key"),
    db: Session = Depends(get_db)
) -> dict:
    """Authenticate collector using its API key."""

    key_hashed = hash_key(x_api_key)

    api_key_record = (
        db.query(ApiKey)
        .filter_by(key_hash=key_hashed, revoked=False)
        .first()
    )

    if not api_key_record:
        raise HTTPException(
            status_code=401,
            detail="Invalid or revoked collector API key"
        )

    return {
        "tenant_id": api_key_record.tenant_id,
        "collector_id": api_key_record.collector_id
    }


def get_supabase_url() -> str:
    """Read and validate Supabase project URL."""

    supabase_url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")

    if not supabase_url:
        raise HTTPException(
            status_code=500,
            detail="SUPABASE_URL is missing from backend configuration"
        )

    return supabase_url


@lru_cache(maxsize=1)
def get_jwks_client():
    """Create a cached Supabase JWKS client."""

    supabase_url = get_supabase_url()

    jwks_url = (
        f"{supabase_url}/auth/v1/.well-known/jwks.json"
    )

    return PyJWKClient(jwks_url)


def get_current_tenant(
    credentials: HTTPAuthorizationCredentials = Security(security),
    db: Session = Depends(get_db)
) -> str:
    """
    Verify Supabase access token and resolve the user's tenant.
    No unauthenticated or default-tenant fallback is allowed.
    """

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    supabase_url = get_supabase_url()
    token = credentials.credentials

    try:
        signing_key = get_jwks_client().get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
            issuer=f"{supabase_url}/auth/v1",
            options={
                "require": ["exp", "iss", "aud", "sub"]
            }
        )

    except jwt.PyJWTError as e:
        print("JWT verification error:", type(e).__name__, str(e))
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        )

    except Exception as e:
        print("Unexpected authentication error:", type(e).__name__, str(e))
        raise HTTPException(
            status_code=401,
            detail="Unable to verify authentication token"
        )

    # Resolve tenant only from trusted app_metadata.
    app_metadata = payload.get("app_metadata") or {}
    tenant_id = app_metadata.get("tenant_id")

    if not tenant_id:
        raise HTTPException(
            status_code=403,
            detail="User is not assigned to an organisation"
        )

    tenant = (
        db.query(Tenant)
        .filter_by(id=tenant_id)
        .first()
    )

    if tenant is None:
        raise HTTPException(
            
            status_code=403,
            detail="Organisation not found"
        )

    return tenant.id
