"""Opaque browser-session resolution and trusted request audit metadata."""

from app.commands import commit_or_flush

from datetime import timedelta
import hashlib
from ipaddress import IPv4Address, IPv6Address, ip_address, ip_network
import logging
import re
import secrets
import threading
from typing import Annotated, Optional

from fastapi import Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.maintenance import MaintenanceModeError
from app.models.user_session import UserSession
from app.runtime_telemetry import metrics
from app.utils.time import as_utc, utc_now


_SESSION_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_-]{43,128}$")

logger = logging.getLogger(__name__)

UNTRUSTED_PROXY_WARNING_CODE = "untrusted_forwarding_proxy"
UNTRUSTED_PROXY_WARNING = (
    "Requests reach the backend from a private-network proxy that is not listed in "
    "TRUSTED_PROXY_IPS and that sends X-Forwarded-For, so the proxy's address is recorded "
    "for every client. Add that proxy's address or network to TRUSTED_PROXY_IPS."
)
# Set once per process; never holds an address or a header value.
_untrusted_proxy_seen = threading.Event()
_untrusted_proxy_lock = threading.Lock()


def _token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _new_token() -> str:
    return secrets.token_urlsafe(32)


def _cookie_options() -> dict:
    settings = get_settings()
    return {
        "key": settings.session_cookie_name,
        "max_age": settings.session_max_age_seconds,
        "httponly": True,
        "secure": settings.session_cookie_secure,
        "samesite": "lax",
        "path": settings.api_prefix or "/api",
    }


def _parse_address(value: str) -> IPv4Address | IPv6Address | None:
    try:
        address = ip_address(value.strip())
    except ValueError:
        return None
    if isinstance(address, IPv6Address) and address.ipv4_mapped is not None:
        return address.ipv4_mapped
    return address


def _note_untrusted_proxy() -> None:
    """Remember, and log once per process, that a forwarding proxy is not trusted."""
    if _untrusted_proxy_seen.is_set():
        return
    with _untrusted_proxy_lock:
        if _untrusted_proxy_seen.is_set():
            return
        _untrusted_proxy_seen.set()
    logger.warning(UNTRUSTED_PROXY_WARNING)


def untrusted_proxy_warnings() -> list[dict[str, str]]:
    """Warnings for the detailed readiness answer; empty until such a request arrives."""
    if not _untrusted_proxy_seen.is_set():
        return []
    return [{"code": UNTRUSTED_PROXY_WARNING_CODE, "message": UNTRUSTED_PROXY_WARNING}]


def reset_untrusted_proxy_warning() -> None:
    """Forget the warning; for tests that run several requests in one process."""
    with _untrusted_proxy_lock:
        _untrusted_proxy_seen.clear()


async def get_client_ip(request: Request) -> str:
    """Return the client address, reading forwarding headers only from trusted proxies.

    Each proxy appends the address it received the request from to
    X-Forwarded-For, so the header is read from the right: entries in
    TRUSTED_PROXY_IPS are proxies and are skipped, and the first other entry is
    the client. No trusted proxy vouches for entries further left (a client can
    write them), so they never decide the recorded address.
    """
    direct_ip = request.client.host if request.client else "unknown"
    networks = [ip_network(network, strict=False) for network in get_settings().trusted_proxy_ips]

    def trusted(address: IPv4Address | IPv6Address) -> bool:
        return any(address in network for network in networks)

    peer = _parse_address(direct_ip)
    if peer is None or not trusted(peer):
        if peer is not None and peer.is_private and request.headers.get("X-Forwarded-For", "").strip():
            _note_untrusted_proxy()
        return direct_ip

    entries = [
        entry
        for header in request.headers.getlist("X-Forwarded-For")
        for entry in header.split(",")
    ]
    if not entries:
        real_ip = _parse_address(request.headers.get("X-Real-IP", ""))
        return str(real_ip) if real_ip is not None else direct_ip

    # The nearest address a trusted hop vouched for; it stands in when the next
    # entry is malformed or every entry is a trusted proxy.
    nearest = direct_ip
    for entry in reversed(entries):
        address = _parse_address(entry)
        if address is None:
            return nearest
        if not trusted(address):
            return str(address)
        nearest = str(address)
    return nearest


async def _get_session_by_token(
    db: AsyncSession,
    token: str | None,
) -> UserSession | None:
    if not token or not _SESSION_TOKEN_PATTERN.fullmatch(token):
        return None
    result = await db.execute(
        select(UserSession).where(UserSession.session_token_hash == _token_digest(token))
    )
    session = result.scalar_one_or_none()
    if not session or session.revoked_at is not None:
        return None
    if session.expires_at is not None and as_utc(session.expires_at) <= utc_now():
        # Expiry is already fail-closed. Do not manufacture a hidden GET write;
        # explicit cleanup can mark old rows revoked outside request handling.
        return None
    return session


async def _create_session(
    db: AsyncSession,
    ip_address: str,
    user_agent: str | None,
) -> tuple[UserSession, str]:
    """Create an isolated session, retrying the vanishingly rare unique collision."""
    settings = get_settings()
    for _attempt in range(3):
        raw_token = _new_token()
        session = UserSession(
            public_id=secrets.token_hex(6),
            session_token_hash=_token_digest(raw_token),
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=utc_now() + timedelta(seconds=settings.session_max_age_seconds),
        )
        db.add(session)
        try:
            await commit_or_flush(db)
            await db.refresh(session)
            return session, raw_token
        except IntegrityError:
            await db.rollback()
    raise RuntimeError("Unable to allocate a unique browser session")


async def get_or_create_session(
    db: AsyncSession,
    ip_address: str,
    user_agent: Optional[str] = None,
    session_token: str | None = None,
) -> tuple[UserSession, str]:
    """Resolve an opaque token or create a fresh session without IP ownership."""
    session = await _get_session_by_token(db, session_token)
    if session is None:
        mode = get_settings().maintenance_mode
        if mode != "off":
            raise MaintenanceModeError(
                operation="browser session creation",
                mode=mode,
            )
        return await _create_session(db, ip_address, user_agent)

    now = utc_now()
    settings = get_settings()
    if settings.maintenance_mode != "off":
        return session, session_token

    last_seen = as_utc(session.last_seen_at)
    touch_due = now - last_seen >= timedelta(
        seconds=settings.session_touch_interval_seconds
    )
    metadata_changed = (
        session.ip_address != ip_address
        or (user_agent is not None and session.user_agent != user_agent)
    )
    if touch_due or metadata_changed:
        session.last_seen_at = now
        if session.principal_id is None:
            session.expires_at = now + timedelta(seconds=settings.session_max_age_seconds)
        if session.ip_address != ip_address:
            session.ip_address = ip_address
        if user_agent is not None and session.user_agent != user_agent:
            session.user_agent = user_agent
        await commit_or_flush(db)
        await db.refresh(session)
        metrics.increment("workchord_browser_session_touches_total")
    else:
        metrics.increment("workchord_browser_session_touch_skips_total")
    return session, session_token


async def get_current_session(
    request: Request,
    response: Response,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> UserSession:
    """FastAPI dependency resolving the current browser and refreshing its cookie."""
    settings = get_settings()
    authority = db.info.get("authority")
    if authority is not None and authority.read_only:
        # An observer has its own session and never gets a browser session made for it.
        from app.authority import AuthorityError, internal_authority
        with internal_authority(db):
            session = await db.get(UserSession, authority.session_id) if authority.session_id else None
        if session is None:
            raise AuthorityError("authentication_required", "A valid session is required.", 401)
        return session
    if authority is not None and authority.session_id is not None:
        session = await _get_session_by_token(db, request.cookies.get(settings.session_cookie_name))
        if session is not None:
            return session
    if settings.workchord_auth_mode == "managed":
        from app.authority import AuthorityError
        raise AuthorityError("authentication_required", "A valid browser session is required.", 401)
    session, raw_token = await get_or_create_session(
        db=db,
        ip_address=await get_client_ip(request),
        user_agent=request.headers.get("User-Agent"),
        session_token=request.cookies.get(settings.session_cookie_name),
    )
    response.set_cookie(value=raw_token, **_cookie_options())
    return session


async def rotate_session(
    db: AsyncSession,
    session: UserSession,
    response: Response,
) -> UserSession:
    """Rotate a raw token while preserving ownership links on the session row."""
    from app.authority import AuthorityError
    from app.services.identity_service import require_identity_writes
    require_identity_writes()
    if session.revoked_at is not None or session.expires_at is None or as_utc(session.expires_at) <= utc_now():
        raise AuthorityError("session_expired", "Expired or revoked sessions cannot be rotated.", 401)
    now = utc_now()
    if session.principal_id is not None:
        from app.services.identity_service import renewable_until, session_lifetimes
        # A signed-in session rotates within the same absolute cap as native renewal.
        expires = min(now + timedelta(seconds=session_lifetimes(session.access)[0]), renewable_until(session))
        if expires <= now:
            raise AuthorityError("session_renewal_limit", "Sign in again to continue.", 401)
    else:
        expires = now + timedelta(seconds=get_settings().session_max_age_seconds)
    raw_token = _new_token()
    # A confirmed trusted-local admin keeps sending a token with its admin writes.
    confirmed_local = session.principal_id is None and session.local_admin_confirmed_at is not None
    session.csrf_token = secrets.token_urlsafe(32) if session.principal_id is not None or confirmed_local else None
    session.session_token_hash = _token_digest(raw_token)
    session.expires_at = expires
    await commit_or_flush(db)
    await db.refresh(session)
    options = _cookie_options()
    if session.principal_id is not None:
        options["max_age"] = get_settings().auth_session_max_age_seconds
    response.set_cookie(value=raw_token, **options)
    return session


async def revoke_session(
    db: AsyncSession,
    session: UserSession,
    response: Response,
) -> None:
    """Revoke the current browser identity and remove its cookie."""
    session.revoked_at = utc_now()
    await commit_or_flush(db)
    options = _cookie_options()
    response.delete_cookie(
        key=options["key"],
        path=options["path"],
        secure=options["secure"],
        httponly=True,
        samesite="lax",
    )


async def get_session_by_ip(db: AsyncSession, ip_address: str) -> Optional[UserSession]:
    """Return the latest audit match; IP must never be used for authorization."""
    result = await db.execute(
        select(UserSession)
        .where(UserSession.ip_address == ip_address)
        .order_by(UserSession.id.desc())
    )
    return result.scalars().first()
