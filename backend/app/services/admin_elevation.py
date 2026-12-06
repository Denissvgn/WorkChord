"""Short admin elevation for sensitive writes, and local admin confirmation.

A session elevates with a fresh re-authentication at the identity provider, or,
in a trusted-local workspace, with a single-use code minted on the server
machine. Elevation lasts a fixed time from the moment it is granted and is never
extended by use. Every start, grant and refusal is recorded in the command
audit; failed attempts are limited per person, or per session for local codes.
"""

from datetime import timedelta
import secrets

from sqlalchemy import delete, func, select, update

from app.authority import AuthorityError, internal_authority
from app.config import get_settings
from app.models.identity import CommandAudit, LocalAdminCode, WorkspaceAuthorityState, WorkspaceMembership
from app.utils.time import as_utc, utc_now


ELEVATION_STARTED = "admin_elevation_started"
ELEVATION_GRANTED = "admin_elevation_granted"
ELEVATION_REFUSED = "admin_elevation_refused"
# At most this many failed attempts in the window; then attempts are refused.
FAILURE_LIMIT = 5
FAILURE_WINDOW = timedelta(minutes=15)
RATE_LIMITED = "elevation_rate_limited"
LOCAL_CODE_LIFETIME = timedelta(minutes=5)
# Wrong local codes across all browser sessions in the window; then every session waits.
LOCAL_WORKSPACE_FAILURE_LIMIT = 50
# No 0/O, 1/I/L: the code is read from a terminal and typed into a browser.
LOCAL_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
LOCAL_CODE_LENGTH = 8
WORKSPACE_ADMIN_ROLES = frozenset({"owner", "operator"})


def now():
    return utc_now()


def step_up_enabled():
    return get_settings().workchord_admin_step_up_enabled


def elevation_ends():
    return now() + timedelta(seconds=get_settings().auth_step_up_seconds)


def is_elevated(authority):
    """Whether this credential's session holds a live elevation."""
    until = getattr(authority, "elevated_until", None)
    return until is not None and as_utc(until) > now()


def current_elevation(session):
    """The session's elevation end while it lasts, else None."""
    until = session.elevated_until if session is not None else None
    return until if until is not None and as_utc(until) > now() else None


def code_digest(code):
    import hashlib
    normalized = "".join(code.split()).replace("-", "").upper()
    return hashlib.sha256(normalized.encode()).hexdigest()


async def record(db, action, *, principal_id, session_id, method, correlation_id, reason=None, **details):
    """Add one elevation audit row. The caller commits it, also when refusing."""
    with internal_authority(db):
        db.add(CommandAudit(principal_id=principal_id, action=action, source="rest", correlation_id=correlation_id,
                            reason=None, created_at=now(),
                            details={"method": method, "session_id": session_id, **({"reason": reason} if reason else {}),
                                     **details}))
        await db.flush()


async def refuse(db, error, *, principal_id, session_id, method, correlation_id):
    """Record a refused attempt durably, then raise it.

    The request transaction rolls back on the error, so the audit row (and any
    attempt already consumed) is committed first.
    """
    await record(db, ELEVATION_REFUSED, principal_id=principal_id, session_id=session_id, method=method,
                 correlation_id=correlation_id, reason=error.code)
    await db.commit()
    raise error


def _refusals(*conditions, rate_limited=False):
    """Count refused attempts in the window matching the conditions, in the database."""
    reason = CommandAudit.details["reason"].as_string()
    return (select(func.count()).select_from(CommandAudit)
            .where(CommandAudit.action == ELEVATION_REFUSED, CommandAudit.created_at >= now() - FAILURE_WINDOW,
                   reason == RATE_LIMITED if rate_limited else reason != RATE_LIMITED, *conditions))


def _local_session(session_id):
    return (CommandAudit.principal_id.is_(None), CommandAudit.details["method"].as_string() == "local_code",
            CommandAudit.details["session_id"].as_integer() == session_id)


def _local_workspace():
    return (CommandAudit.principal_id.is_(None), CommandAudit.details["method"].as_string() == "local_code")


async def _count(db, query):
    with internal_authority(db):
        return await db.scalar(query)


async def recent_failures(db, *, principal_id=None, session_id=None):
    """Failed attempts in the window: by person, or by session for a local session.

    Refusals for the rate limit itself are not counted, so the limit lifts once
    the window has passed.
    """
    conditions = (CommandAudit.principal_id == principal_id,) if principal_id is not None else _local_session(session_id)
    return await _count(db, _refusals(*conditions))


def _rate_limited():
    return AuthorityError(RATE_LIMITED, "Too many failed attempts. Wait 15 minutes, then try again.", 429)


async def refuse_if_rate_limited(db, *, principal_id, session_id, method, correlation_id):
    if await recent_failures(db, principal_id=principal_id, session_id=session_id) >= FAILURE_LIMIT:
        await refuse(db, _rate_limited(), principal_id=principal_id, session_id=session_id, method=method,
                     correlation_id=correlation_id)


async def refuse_if_local_codes_rate_limited(db, *, session_id, correlation_id):
    """Limit wrong local codes per browser session and across the workspace.

    New sessions get their own five attempts, so the workspace as a whole also
    stops after LOCAL_WORKSPACE_FAILURE_LIMIT failures in the window. While a
    limit holds, one rate-limit refusal is recorded per session (or one for the
    workspace) in the window, so repeated attempts cannot grow the audit without bound.
    """
    scopes = ((_local_workspace(), LOCAL_WORKSPACE_FAILURE_LIMIT, "workspace"),
              (_local_session(session_id), FAILURE_LIMIT, "session"))
    for conditions, limit, scope in scopes:
        if await _count(db, _refusals(*conditions)) < limit:
            continue
        recorded = _local_workspace() if scope == "workspace" else _local_session(session_id)
        if await _count(db, _refusals(*recorded, rate_limited=True)):
            raise _rate_limited()
        await refuse(db, _rate_limited(), principal_id=None, session_id=session_id, method="local_code",
                     correlation_id=correlation_id)


async def holds_admin_role(db, principal_id):
    with internal_authority(db):
        membership = await db.get(WorkspaceMembership, principal_id)
    return membership is not None and membership.role in WORKSPACE_ADMIN_ROLES


async def end_elevation(db, principal_id):
    """End every elevation of a person, for example when their admin role is revoked."""
    from app.models.user_session import UserSession
    with internal_authority(db):
        await db.execute(update(UserSession).where(UserSession.principal_id == principal_id,
                                                   UserSession.elevated_until.is_not(None))
                         .values(elevated_until=None).execution_options(synchronize_session=False))


async def mint_local_admin_code(db):
    """Store a new single-use local admin code and return it with its expiry.

    Only the server machine runs this; no HTTP route mints codes.
    """
    code = "".join(secrets.choice(LOCAL_CODE_ALPHABET) for _ in range(LOCAL_CODE_LENGTH))
    issued = now()
    expires = issued + LOCAL_CODE_LIFETIME
    with internal_authority(db):
        # Used and expired codes prove nothing any more; keep the table small.
        await db.execute(delete(LocalAdminCode).where(
            (LocalAdminCode.used_at.is_not(None)) | (LocalAdminCode.expires_at <= issued)))
        db.add(LocalAdminCode(code_hash=code_digest(code), expires_at=expires, created_at=issued))
        state = await db.get(WorkspaceAuthorityState, 1)
        await db.flush()
    await record(db, ELEVATION_STARTED, principal_id=state.operator_principal_id if state else None, session_id=None,
                 method="local_code", correlation_id=secrets.token_hex(16), via="server_command",
                 expires_at=expires.isoformat())
    return code, expires


async def confirm_local_admin(db, session, code, *, correlation_id):
    """Confirm a trusted-local session as workspace admin and elevate it.

    The code is used once, within its lifetime. The session stays admin until it
    ends; elevation for sensitive writes lasts the step-up lifetime, after which a
    new code elevates it again.
    """
    method = "local_code"
    await refuse_if_local_codes_rate_limited(db, session_id=session.id, correlation_id=correlation_id)
    issued = now()
    with internal_authority(db):
        used = await db.execute(update(LocalAdminCode).where(
            LocalAdminCode.code_hash == code_digest(code), LocalAdminCode.used_at.is_(None),
            LocalAdminCode.expires_at > issued).values(used_at=issued).execution_options(synchronize_session=False))
    if used.rowcount != 1:
        await refuse(db, AuthorityError("local_admin_code_invalid",
                                        "This code is wrong, used or expired. Run the local admin code command on the server again.", 403),
                     principal_id=None, session_id=session.id, method=method, correlation_id=correlation_id)
    with internal_authority(db):
        session.local_admin_confirmed_at = session.local_admin_confirmed_at or issued
        session.elevated_until = issued + timedelta(seconds=get_settings().auth_step_up_seconds)
        if not session.csrf_token:
            # Admin writes from this session now carry this token.
            session.csrf_token = secrets.token_urlsafe(32)
        await db.flush()
    await record(db, ELEVATION_GRANTED, principal_id=None, session_id=session.id, method=method,
                 correlation_id=correlation_id, elevated_until=session.elevated_until.isoformat())
    return session
