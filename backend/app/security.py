"""Shared request authorization helpers."""
from typing import Annotated, Optional
import secrets

from fastapi import Header, HTTPException, status, Request

from app.config import get_settings
from app.demo_mode import is_demo_admin_key

ADMIN_API_KEY_HEADER = "X-Admin-API-Key"


def same_secret(supplied: str, expected: str) -> bool:
    """Compare a header value with a secret in constant time.

    Header values may hold any character; comparing their UTF-8 bytes keeps a
    non-ASCII value an ordinary mismatch instead of an error.
    """
    return secrets.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8"))


def admin_api_key_is_valid(api_key: Optional[str]) -> bool:
    """Return whether a provided admin API key matches configured settings."""
    settings = get_settings()
    configured = settings.workchord_admin_api_key
    if not configured or not api_key:
        return False
    if is_demo_admin_key(configured) and not settings.workchord_demo_mode:
        return False
    return same_secret(api_key, configured)


async def require_admin_api_key(
    api_key: Annotated[Optional[str], Header(alias=ADMIN_API_KEY_HEADER)] = None,
    request: Request = None,
) -> None:
    """Require the configured admin API key for control-plane API routes."""
    authority = getattr(request.state, "authority", None) if request is not None else None
    if authority is not None and authority.operator:
        return
    if not get_settings().workchord_admin_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin API key is not configured.",
        )
    if not admin_api_key_is_valid(api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Missing or invalid {ADMIN_API_KEY_HEADER} header.",
        )
