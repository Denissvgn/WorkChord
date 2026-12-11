"""Human sign-in, owner bootstrap, membership and session management."""

from datetime import datetime, timedelta
from typing import Annotated, Literal
import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, Response, Query
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import func, select, update

from app.authority import Authority, AuthorityError, internal_authority
from app.commands import commit_or_flush
from app.config import get_settings
from app.database import get_db
from app.admin_read import ADMIN_READ_SCOPE
from app.http_authority import is_agent_admin_session, is_workspace_admin, require_workspace_admin_authority, resolve_http_identity
from app.models.identity import Principal, WorkspaceMembership, WorkspaceAuthorityState, ProjectMembership, PrincipalProfileLink, CommandAudit
from app.models.user_session import UserSession
from app.project_access import NO_PROJECT_MEMBERSHIP, NOTICE_HEADER, project_access_notice
from app.security import admin_api_key_is_valid, require_admin_api_key
from app.services.admin_key_usage import admin_key_client_kind, admin_key_usage, record_admin_key_use
from app.server_features import SERVER_FEATURES
from app.services.language_service import resolve_runtime_ui_language
from app.services.identity_service import IdentityService, local_work_profile, renewable_until, require_identity_writes, session_grant
from app.services.profile_merge_service import refuse_merged_profile
from app.services.session_service import _cookie_options, _get_session_by_token, get_client_ip, get_current_session
from app.utils.time import utc_now

router = APIRouter(prefix="/auth")
Database = Annotated[object, Depends(get_db, scope="function")]


class BootstrapOwner(BaseModel):
    principal_id: int = Field(ge=1)


class NativeConnectionStart(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code_challenge: str = Field(pattern=r"^[A-Za-z0-9_-]{43}$")
    # "observe" asks for a session that only reads, for a background reader.
    access: Literal["full", "observe"] = "full"
    client_label: str | None = Field(default=None, min_length=1, max_length=80)

    @field_validator("client_label")
    @classmethod
    def plain_label(cls, value):
        if value is None:
            return value
        value = " ".join(value.split())
        if not value or not value.isprintable():
            raise ValueError("Use a short plain name for this reader")
        return value


class NativeConnectionExchange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: str = Field(pattern=r"^[A-Za-z0-9_-]{43}$")
    code_verifier: str = Field(pattern=r"^[A-Za-z0-9._~-]{43,128}$")


class NativeConnectionApproval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    verification_code: str = Field(pattern=r"^[A-Z2-9]{4}-[A-Z2-9]{4}$")


class NativeConnectionResponse(BaseModel):
    request_id: str
    verification_code: str
    verification_path: str
    expires_at: datetime
    access: Literal["full", "observe"]


class NativeConnectionDetails(BaseModel):
    verification_code: str
    expires_at: datetime
    approved: bool
    access: Literal["full", "observe"]
    client_label: str | None


class NativeApprovalResponse(BaseModel):
    approved: Literal[True]


class NativeDenialResponse(BaseModel):
    denied: Literal[True]


class NativePendingResponse(BaseModel):
    status: Literal["pending"]


class NativeTokenResponse(BaseModel):
    access_token: str
    token_type: Literal["Bearer"]
    expires_at: datetime
    access: Literal["full", "observe"]
    # Renewal stops here; after it the person signs in, or the reader pairs, again.
    renewable_until: datetime


@router.post("/native-connections/start", status_code=201, response_model=NativeConnectionResponse)
async def start_native_connection(data: NativeConnectionStart, request: Request, response: Response, db: Database):
    from app.services.native_session_service import NativeSessionService
    response.headers["Cache-Control"] = "no-store"
    return await NativeSessionService(db).start(data.code_challenge, await get_client_ip(request),
                                                access=data.access, client_label=data.client_label)


@router.post("/native-connections/exchange", response_model=NativePendingResponse | NativeTokenResponse)
async def exchange_native_connection(data: NativeConnectionExchange, request: Request, response: Response, db: Database):
    from app.services.native_session_service import NativeSessionService
    response.headers["Cache-Control"] = "no-store"
    return await NativeSessionService(db).exchange(data.request_id, data.code_verifier,
        await get_client_ip(request), request.headers.get("User-Agent"))


@router.get("/native-connections/{request_id}", response_model=NativeConnectionDetails)
async def describe_native_connection(request_id: str, response: Response, db: Database):
    from app.services.native_session_service import NativeSessionService
    response.headers["Cache-Control"] = "no-store"
    return await NativeSessionService(db).describe(request_id)


@router.post("/native-connections/{request_id}/approve", response_model=NativeApprovalResponse)
async def approve_native_connection(request_id: str, data: NativeConnectionApproval, response: Response, db: Database):
    from app.services.native_session_service import NativeSessionService
    response.headers["Cache-Control"] = "no-store"
    return await NativeSessionService(db).approve(request_id, data.verification_code)


@router.post("/native-connections/{request_id}/deny", response_model=NativeDenialResponse)
async def deny_native_connection(request_id: str, response: Response, db: Database):
    from app.services.native_session_service import NativeSessionService
    response.headers["Cache-Control"] = "no-store"
    return await NativeSessionService(db).deny(request_id)


class MembershipChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["owner", "operator", "member", "viewer", "editor", "executor", "reviewer", "manager"] | None
    reason: str = Field(min_length=8, max_length=2000)


class ProfileLinkRequest(BaseModel):
    profile_id: int = Field(ge=1)
    reason: str = Field(min_length=8, max_length=2000)


class LocalProfileChoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    profile_id: int | None = Field(default=None, ge=1)


class GuestTransferRequest(BaseModel):
    guest_token: str | None = Field(default=None, max_length=128)
    guest_session_id: int | None = Field(default=None, ge=1)
    principal_id: int | None = Field(default=None, ge=1)
    reason: str | None = Field(default=None, max_length=2000)


@router.get("/me")
async def me(request: Request, response: Response, db: Database):
    response.headers["Cache-Control"] = "no-store"
    authentication_error = None
    try:
        authority = await resolve_http_identity(request, db)
    except AuthorityError as exc:
        if exc.code == "conflicting_credentials":
            raise
        authority, authentication_error = None, exc.code
    settings = get_settings()
    result = {"mode": settings.workchord_auth_mode, "authenticated": authority is not None and authority.principal_id is not None,
              "configured": bool(settings.oidc_issuer_url and settings.oidc_client_id and settings.oidc_redirect_uri),
              "principal": None, "profile": None, "csrf_token": None, "workspace_role": None, "projects": {}, "authentication_error": authentication_error,
              "access": None, "observer": None, "admin": is_workspace_admin(authority), "agent_admin_session": None,
              "features": list(SERVER_FEATURES), "elevated_until": None, "local_admin_confirmed": False,
              # The workspace language, for every session and for the sign-in screen before anyone is signed in.
              "ui_language": await resolve_runtime_ui_language(db)}
    if authority is not None and authority.session_id is not None:
        from app.services.admin_elevation import current_elevation
        current = await db.get(UserSession, authority.session_id)
        if current is not None:
            result["access"] = current.access
            if result["admin"]:
                result["elevated_until"] = current_elevation(current)
            if authority.local_admin_confirmed:
                result["local_admin_confirmed"] = True
                result["csrf_token"] = current.csrf_token
            if current.read_only:
                agent_session = is_agent_admin_session(authority)
                result["observer"] = {"client_label": current.client_label, "expires_at": current.expires_at,
                                      "renewable_until": current.expires_at if agent_session else renewable_until(current)}
                if agent_session:
                    # Read-only admin view for an agent: it reads admin screens, redacted, and changes nothing.
                    result["agent_admin_session"] = {"actor_id": authority.actor_id, "expires_at": current.expires_at,
                                                     "renewable": False}
    if authority is not None and authority.principal_id is not None:
        principal = await db.get(Principal, authority.principal_id)
        result.update(principal={"id": principal.id, "kind": principal.kind, "display_name": principal.display_name},
                      workspace_role=authority.workspace_role, projects=authority.projects)
        if authority.profile_id is not None:
            from app.models.team_member import TeamMemberProfile
            profile = await db.get(TeamMemberProfile, authority.profile_id)
            result["profile"] = {"id": profile.id, "display_name": profile.display_name, "verified": True} if profile else None
        if authority.session_id:
            session = await db.get(UserSession, authority.session_id)
            result["csrf_token"] = session.csrf_token
    elif authority is not None and authority.is_local_person:
        profile = await local_work_profile(db, authority.profile_id)
        result["profile"] = {"id": profile.id, "display_name": profile.display_name, "verified": False} if profile else None
    # An agent whose principal holds no project role learns why it sees nothing, and what to ask for.
    result["access_notice"] = project_access_notice(authority)
    if result["access_notice"] is not None:
        response.headers[NOTICE_HEADER] = NO_PROJECT_MEMBERSHIP
    return result


@router.put("/local-profile")
async def choose_local_profile(data: LocalProfileChoice, response: Response, db: Database,
                               session: Annotated[UserSession, Depends(get_current_session)]):
    """Record which person profile a trusted-local session works as; local, not verified."""
    response.headers["Cache-Control"] = "no-store"
    if get_settings().workchord_auth_mode != "trusted_local" or session.principal_id is not None:
        raise AuthorityError("local_profile_unavailable", "Signed-in accounts are linked to a work profile by an operator.", 409)
    profile = await local_work_profile(db, data.profile_id)
    if data.profile_id is not None and profile is None:
        raise AuthorityError("profile_not_found", "Choose an existing person profile.", 404)
    refuse_merged_profile(profile)
    session.local_profile_id = profile.id if profile else None
    await commit_or_flush(db)
    return {"profile": {"id": profile.id, "display_name": profile.display_name, "verified": False} if profile else None}


@router.get("/login")
async def login(request: Request, db: Database, return_to: str = "/"):
    url, browser = await IdentityService(db).begin_login(return_to)
    response = RedirectResponse(url, status_code=303, headers={"Cache-Control": "no-store"})
    options = _cookie_options()
    response.set_cookie("workchord_login", browser, max_age=600, httponly=True, secure=options["secure"], samesite="lax", path=options["path"])
    guest = request.cookies.get(get_settings().session_cookie_name)
    from app.services.session_service import _get_session_by_token
    guest_session = await _get_session_by_token(db, guest)
    if guest_session is not None and guest_session.principal_id is None:
        response.set_cookie("workchord_guest_transfer", guest, max_age=600, httponly=True, secure=options["secure"], samesite="lax", path=options["path"])
    return response


@router.get("/callback")
async def callback(request: Request, db: Database, code: str, state: str):
    settings = get_settings()
    try:
        session, raw, target = await IdentityService(db).finish_login(code, state, request.cookies.get("workchord_login"),
            ip_address=await get_client_ip(request), user_agent=request.headers.get("User-Agent"),
            session_token=request.cookies.get(settings.session_cookie_name))
    except AuthorityError as exc:
        if exc.code != "invalid_login_state" or "text/html" not in request.headers.get("Accept", ""):
            raise
        # Propagate the failure through the request transaction so it rolls back.
        raise HTTPException(status_code=303, headers={
            "Location": "/sign-in/retry", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
        }) from exc
    response = RedirectResponse(target, status_code=303, headers={"Cache-Control": "no-store"})
    options = _cookie_options()
    options["max_age"] = settings.auth_session_max_age_seconds
    if raw is not None:
        # A completed elevation keeps the session it elevated.
        response.set_cookie(value=raw, **options)
    response.delete_cookie("workchord_login", path=options["path"], secure=options["secure"], httponly=True, samesite="lax")
    return response


@router.get("/elevate")
async def elevate(request: Request, db: Database, return_to: str = "/"):
    """Start a fresh sign-in that elevates this session for sensitive admin writes.

    The person is sent to the identity provider to sign in again; the callback
    elevates this session for the step-up lifetime and returns to return_to.
    """
    from app.services import admin_elevation
    authority = db.info.get("authority")
    settings = get_settings()
    if authority is not None and authority.kind == "local":
        raise AuthorityError("local_admin_code_required",
                             "Confirm admin access with a code from the local admin code command on the server.", 409)
    cookie = await _get_session_by_token(db, request.cookies.get(settings.session_cookie_name))
    if (authority is None or authority.kind != "human" or authority.read_only or cookie is None
            or cookie.id != authority.session_id):
        raise AuthorityError("authentication_required", "Sign in in this browser before confirming admin access.", 401)
    require_workspace_admin_authority(authority)
    audit = {"principal_id": authority.principal_id, "session_id": authority.session_id, "method": "oidc",
             "correlation_id": authority.correlation_id}
    await admin_elevation.refuse_if_rate_limited(db, **audit)
    url, browser = await IdentityService(db).begin_login(return_to, elevate_session_id=authority.session_id)
    await admin_elevation.record(db, admin_elevation.ELEVATION_STARTED, **audit)
    response = RedirectResponse(url, status_code=303, headers={"Cache-Control": "no-store"})
    options = _cookie_options()
    response.set_cookie("workchord_login", browser, max_age=600, httponly=True, secure=options["secure"], samesite="lax", path=options["path"])
    return response


class LocalAdminConfirmation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=8, max_length=16)


@router.post("/local-admin/confirm")
async def confirm_local_admin(data: LocalAdminConfirmation, response: Response, db: Database,
                              session: Annotated[UserSession, Depends(get_current_session)]):
    """Confirm this trusted-local browser as workspace admin with a code minted on the server.

    The session is admin until it ends and may make sensitive admin writes for
    the step-up lifetime; a new code elevates it again. Admin writes from it
    carry the returned CSRF token.
    """
    from app.services import admin_elevation
    response.headers["Cache-Control"] = "no-store"
    authority = db.info.get("authority")
    if (get_settings().workchord_auth_mode != "trusted_local" or authority is None or authority.kind != "local"
            or authority.read_only or session.principal_id is not None or session.read_only):
        raise AuthorityError("local_admin_unavailable", "Only a trusted-local browser confirms admin access with a local code.", 409)
    require_identity_writes()
    await admin_elevation.confirm_local_admin(db, session, data.code, correlation_id=authority.correlation_id)
    return {"local_admin_confirmed": True, "elevated_until": session.elevated_until, "csrf_token": session.csrf_token}


@router.post("/bootstrap")
async def bootstrap(data: BootstrapOwner, request: Request, db: Database, _operator: Annotated[None, Depends(require_admin_api_key)]):
    """Make a signed-in person the first owner, with the admin key; only while no person is an admin."""
    await record_admin_key_use(db, request.headers.get("User-Agent"))
    require_identity_writes()
    with internal_authority(db):
        principal = await db.get(Principal, data.principal_id)
        if principal is None or principal.kind != "human" or not principal.enabled:
            raise AuthorityError("principal_not_found", "Sign in once to establish the owner's verified principal.", 404)
        state = await db.get(WorkspaceAuthorityState, 1)
        if state is None:
            raise AuthorityError("identity_migration_required", "Apply the identity migration first.", 503)
        if state.bootstrap_principal_id == principal.id:
            return {"bootstrapped": False, "already_bootstrapped": True}
        if state.bootstrap_principal_id is None and await _enabled_human_admins(db):
            raise AuthorityError("admin_already_present", ADMIN_ALREADY_PRESENT, 409)
        changed = await db.execute(update(WorkspaceAuthorityState).where(WorkspaceAuthorityState.id == 1, WorkspaceAuthorityState.bootstrap_principal_id.is_(None))
                                  .values(bootstrap_principal_id=principal.id))
        if changed.rowcount != 1:
            raise AuthorityError("owner_already_bootstrapped", "An owner has already been bootstrapped. Use explicit membership administration.", 409)
        db.add(WorkspaceMembership(principal_id=principal.id, role="owner",
                                   granted_by_principal_id=state.operator_principal_id, granted_at=utc_now()))
        db.add(CommandAudit(principal_id=state.operator_principal_id, action="workspace_owner_bootstrapped", source="operator",
                            correlation_id=secrets.token_hex(16), reason="One-time owner bootstrap using the configured operator credential",
                            details={"principal_id": principal.id}))
        return {"bootstrapped": True, "principal_id": principal.id}


ADMIN_ALREADY_PRESENT = "A person already administers this workspace. Ask an owner to grant access."


async def _enabled_human_admins(db):
    """How many enabled people hold an admin role (owner or operator)."""
    return await db.scalar(select(func.count()).select_from(WorkspaceMembership)
        .join(Principal, Principal.id == WorkspaceMembership.principal_id)
        .where(WorkspaceMembership.role.in_(("owner", "operator")), Principal.kind == "human", Principal.enabled.is_(True)))


class AdminClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")
    admin_key: str = Field(min_length=1, max_length=1024)


@router.post("/admin-claim")
async def claim_admin(data: AdminClaim, request: Request, response: Response, db: Database):
    """Become the workspace owner by presenting the admin key from your own session.

    For a server where no person administers the workspace yet. It succeeds
    only while no enabled person holds the owner or operator role; afterwards
    it is refused with ``admin_already_present``. The key travels in the body,
    never in the header, so the request carries one identity: the caller's.
    """
    response.headers["Cache-Control"] = "no-store"
    authority = db.info.get("authority")
    if authority is None or authority.kind != "human" or authority.session_id is None or authority.read_only:
        raise AuthorityError("signed_in_person_required", "Sign in with your own account to claim admin access.")
    require_identity_writes()
    if not get_settings().workchord_admin_api_key:
        raise AuthorityError("admin_key_not_configured", "This server has no admin key configured.", 503)
    if not admin_api_key_is_valid(data.admin_key):
        raise AuthorityError("admin_key_invalid", "The admin key is not valid.")
    now = utc_now()
    with internal_authority(db):
        # Recording this use of the key also locks the workspace state row, so
        # two claims cannot both pass the "no admin yet" check below.
        recorded = await db.execute(update(WorkspaceAuthorityState).where(WorkspaceAuthorityState.id == 1).values(
            admin_key_last_used_at=now, admin_key_last_client=admin_key_client_kind(request.headers.get("User-Agent"))))
        if recorded.rowcount != 1:
            raise AuthorityError("identity_migration_required", "Apply the identity migration first.", 503)
        if await _enabled_human_admins(db):
            raise AuthorityError("admin_already_present", ADMIN_ALREADY_PRESENT, 409)
        state = await db.get(WorkspaceAuthorityState, 1, populate_existing=True)
        existing = await db.get(WorkspaceMembership, authority.principal_id)
        previous_role = existing.role if existing else None
        if existing is None:
            db.add(WorkspaceMembership(principal_id=authority.principal_id, role="owner",
                                       granted_by_principal_id=state.operator_principal_id, granted_at=now))
        else:
            existing.role, existing.granted_by_principal_id, existing.granted_at = "owner", state.operator_principal_id, now
        bootstrap_set = state.bootstrap_principal_id is None
        if bootstrap_set:
            state.bootstrap_principal_id = authority.principal_id
        db.add(CommandAudit(principal_id=authority.principal_id, action="workspace_admin_claimed", source=authority.source,
                            correlation_id=authority.correlation_id, reason="Admin claim with the configured admin key",
                            details={"principal_id": authority.principal_id, "role": "owner", "previous_role": previous_role,
                                     "bootstrap_principal_set": bootstrap_set}))
        await db.flush()
    return {"claimed": True, "principal_id": authority.principal_id, "role": "owner"}


@router.get("/admin-key-usage")
async def get_admin_key_usage(response: Response, db: Database):
    """Whether the admin key is configured and when and from what kind of client it was last used."""
    require_workspace_admin_authority(db.info.get("authority"), write=False)
    response.headers["Cache-Control"] = "no-store"
    return await admin_key_usage(db)


@router.get("/principals")
async def list_principals(db: Database, limit: int = Query(100, ge=1, le=500)):
    require_workspace_admin_authority(db.info.get("authority"), write=False)
    rows = (await db.execute(
        select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id)
        .order_by(Principal.id).limit(limit))).all()
    return [{"id": p.id, "kind": p.kind, "display_name": p.display_name, "enabled": p.enabled, "agent_actor_id": p.agent_actor_id,
             "workspace_role": m.role if m else None,
             "granted_by_principal_id": m.granted_by_principal_id if m else None,
             "granted_at": m.granted_at if m else None} for p, m in rows]


WORKSPACE_ADMIN_ROLES = frozenset({"owner", "operator"})


async def _other_enabled_human_owners(db, principal_id):
    return await db.scalar(select(func.count()).select_from(WorkspaceMembership)
        .join(Principal, Principal.id == WorkspaceMembership.principal_id)
        .where(WorkspaceMembership.role == "owner", WorkspaceMembership.principal_id != principal_id,
               Principal.kind == "human", Principal.enabled.is_(True)))


def _owner_caller(authority):
    """A signed-in owner, or the admin key: the only callers that grant or end admin access."""
    return authority.kind == "system" or authority.kind == "human" and authority.workspace_role == "owner"


@router.put("/workspace-members/{principal_id}")
async def workspace_member(principal_id: int, data: MembershipChange, db: Database):
    """Grant, change or revoke a workspace role.

    The admin roles (owner and operator) are granted and revoked only by a
    signed-in owner or the admin key. At least one enabled human owner remains
    unless the admin key makes the change.
    """
    authority = require_workspace_admin_authority(db.info.get("authority"))
    require_identity_writes()
    if data.role not in {None, "owner", "operator", "member"}:
        raise AuthorityError("invalid_workspace_role", "Choose a workspace role.", 422)
    owner_caller = _owner_caller(authority)
    with internal_authority(db):
        if await db.get(Principal, principal_id) is None:
            raise AuthorityError("principal_not_found", "Principal not found.", 404)
        existing = await db.get(WorkspaceMembership, principal_id)
        previous_role = existing.role if existing else None
        if (data.role in WORKSPACE_ADMIN_ROLES or previous_role in WORKSPACE_ADMIN_ROLES) and data.role != previous_role and not owner_caller:
            raise AuthorityError("owner_required", "Only a workspace owner can grant or revoke admin access.")
        if (previous_role == "owner" and data.role != "owner" and authority.kind != "system"
                and not await _other_enabled_human_owners(db, principal_id)):
            raise AuthorityError("last_owner_required", "Keep at least one owner: make someone else an owner first.", 409)
        if data.role is None:
            if existing:
                await db.delete(existing)
        elif existing:
            if existing.role != data.role:
                existing.role, existing.granted_by_principal_id, existing.granted_at = data.role, authority.principal_id, utc_now()
        else:
            db.add(WorkspaceMembership(principal_id=principal_id, role=data.role,
                                       granted_by_principal_id=authority.principal_id, granted_at=utc_now()))
        db.add(CommandAudit(principal_id=authority.principal_id, action="workspace_membership_changed", source=authority.source,
            correlation_id=authority.correlation_id, reason=data.reason,
            details={"principal_id": principal_id, "role": data.role, "previous_role": previous_role}))
        await db.flush()
        if data.role not in WORKSPACE_ADMIN_ROLES:
            # Without the admin role no elevation of theirs may outlast it, even if the role returns.
            from app.services.admin_elevation import end_elevation
            await end_elevation(db, principal_id)
    return {"principal_id": principal_id, "role": data.role}


def _refuse_agent_role_change(authority, project_id, principal_id, role, current_role):
    """Keep an agent key's project role changes to other principals and within its own role.

    A manager agent may grant, change and revoke every role of another principal; any other agent
    only its own role, and an agent without a role on the project nothing. People, operators and
    the admin key are not limited here.
    """
    if principal_id == authority.principal_id:
        raise AuthorityError("project_role_self_change", "An agent cannot change its own project role.", 403,
                             extra={"principal_id": principal_id, "project_id": project_id})
    own = authority.projects.get(project_id)
    reach = PROJECT_ROLES if own == "manager" else {own} if own is not None else set()
    if (role is not None and role not in reach) or (current_role is not None and current_role not in reach):
        raise AuthorityError("project_role_above_own", "This project role change reaches beyond the agent's own role on the project.",
                             403, extra={"project_id": project_id, "principal_id": principal_id, "own_role": own})


PROJECT_ROLES = frozenset({"viewer", "editor", "executor", "reviewer", "manager"})


@router.put("/project-members/{project_id}/{principal_id}")
async def project_member(project_id: int, principal_id: int, data: MembershipChange, db: Database):
    authority = db.info["authority"]
    if not authority.allows(project_id, "manage"):
        raise AuthorityError()
    require_identity_writes()
    if data.role not in {None, "viewer", "editor", "executor", "reviewer", "manager"}:
        raise AuthorityError("invalid_project_role", "Choose a project role.", 422)
    from app.models.project import Project
    with internal_authority(db):
        if await db.get(Principal, principal_id) is None or await db.get(Project, project_id) is None:
            raise AuthorityError("resource_not_found", "Principal or project not found.", 404)
        existing = await db.get(ProjectMembership, (principal_id, project_id))
        if authority.kind == "agent" and not authority.operator:
            _refuse_agent_role_change(authority, project_id, principal_id, data.role, existing.role if existing else None)
        if data.role is None:
            if existing:
                await db.delete(existing)
        elif existing:
            existing.role = data.role
        else:
            db.add(ProjectMembership(principal_id=principal_id, project_id=project_id, role=data.role))
        db.add(CommandAudit(principal_id=authority.principal_id, project_id=project_id, action="project_membership_changed", source=authority.source,
            correlation_id=authority.correlation_id, reason=data.reason, details={"principal_id": principal_id, "role": data.role}))
        await db.flush()
    return {"principal_id": principal_id, "project_id": project_id, "role": data.role}


@router.put("/principals/{principal_id}/profile")
async def link_profile(principal_id: int, data: ProfileLinkRequest, db: Database):
    require_workspace_admin_authority(db.info.get("authority"))
    require_identity_writes()
    from app.models.team_member import TeamMemberProfile
    with internal_authority(db):
        principal = await db.get(Principal, principal_id)
        profile = await db.get(TeamMemberProfile, data.profile_id)
        if principal is None or profile is None:
            raise AuthorityError("resource_not_found", "Principal or profile not found.", 404)
        refuse_merged_profile(profile)
        other = await db.scalar(select(PrincipalProfileLink).where(PrincipalProfileLink.profile_id == profile.id))
        if other is not None and other.principal_id != principal_id:
            raise AuthorityError("profile_already_linked", "This profile already belongs to another principal.", 409)
        link = await db.get(PrincipalProfileLink, principal_id)
        if link:
            link.profile_id, link.linked_by_principal_id = profile.id, db.info["authority"].principal_id
        else:
            db.add(PrincipalProfileLink(principal_id=principal_id, profile_id=profile.id, linked_by_principal_id=db.info["authority"].principal_id))
        authority = db.info["authority"]
        db.add(CommandAudit(principal_id=authority.principal_id, action="principal_profile_linked", source=authority.source,
            correlation_id=authority.correlation_id, reason=data.reason, details={"principal_id": principal_id, "profile_id": profile.id}))
        await db.flush()
    return {"principal_id": principal_id, "profile_id": data.profile_id}


@router.post("/transfer-guest")
async def transfer_guest(data: GuestTransferRequest, request: Request, response: Response, db: Database):
    authority = db.info["authority"]
    result = await IdentityService(db).transfer_guest(data.guest_token or request.cookies.get("workchord_guest_transfer"),
        data.principal_id or authority.principal_id, operator_reason=data.reason, guest_id=data.guest_session_id)
    response.delete_cookie("workchord_guest_transfer", path=_cookie_options()["path"])
    return result


@router.post("/native-token", response_model=NativeTokenResponse)
async def native_token(request: Request, response: Response, db: Database):
    """Exchange a browser session for a native one, or renew a native or observer session.

    A bearer caller is rotated: its old token ends when the new one is issued.
    Every successor keeps the caller's access level and original sign-in time,
    so renewal stops at the absolute cap.
    """
    authority = db.info["authority"]
    if is_agent_admin_session(authority):
        raise AuthorityError("session_renewal_unavailable", "An agent admin session is never renewed. Ask for a new one.", 401)
    if authority.session_id is None or not (authority.kind == "human" or authority.read_only):
        raise AuthorityError()
    source_id, rotate = authority.session_id, authority.read_only
    authorization = request.headers.get("Authorization")
    if authorization:
        with internal_authority(db):
            bearer = await _get_session_by_token(db, authorization.partition(" ")[2])
        if bearer is None:
            raise AuthorityError("authentication_required", "The session credential is invalid or expired.", 401)
        source_id, rotate = bearer.id, True
    session, raw = await IdentityService(db).renew_session(source_id, await get_client_ip(request),
                                                           request.headers.get("User-Agent"), rotate=rotate)
    response.headers["Cache-Control"] = "no-store"
    return session_grant(session, raw)


@router.post("/agent-admin-session", status_code=201)
async def agent_admin_session(request: Request, response: Response, db: Database):
    """Exchange an agent key holding admin:read for a short, read-only admin browser session.

    The session is a cookie for this browser. It reads what the agent's key
    reads, admin screens included (redacted and audited as admin reads), and
    sends nothing but reads and its own sign-out. It ends after the configured
    lifetime and is never renewed; ask for a new one.
    """
    authority = db.info["authority"]
    if authority.kind != "agent" or authority.session_id is not None or ADMIN_READ_SCOPE not in authority.scopes:
        raise AuthorityError("agent_scope_required", "A read-only admin session needs an agent key that holds admin:read.")
    session, raw = await IdentityService(db).issue_agent_admin_session(
        authority, await get_client_ip(request), request.headers.get("User-Agent"))
    options = _cookie_options()
    options["max_age"] = get_settings().auth_agent_admin_session_seconds
    response.set_cookie(value=raw, **options)
    response.headers["Cache-Control"] = "no-store"
    return {"access": session.access, "expires_at": session.expires_at, "renewable": False,
            "lifetime_seconds": get_settings().auth_agent_admin_session_seconds, "session": session.public_id}


def _session_row(row, authority):
    return {"public_id": row.public_id, "created_at": row.created_at, "expires_at": row.expires_at,
            "revoked_at": row.revoked_at, "user_agent": row.user_agent, "current": row.id == authority.session_id,
            "access": row.access, "client_label": row.client_label}


def _local_observers(authority):
    """A trusted-local browser manages the observers paired without a signed-in person."""
    return (authority.principal_id is None and authority.is_local_person and not authority.read_only
            and get_settings().workchord_auth_mode == "trusted_local")


@router.get("/sessions")
async def sessions(db: Database):
    authority = db.info["authority"]
    if authority.read_only:
        # An observer sees only itself, not the sessions of the person it reads for.
        query = select(UserSession).where(UserSession.id == authority.session_id)
    elif authority.principal_id is not None:
        query = select(UserSession).where(UserSession.principal_id == authority.principal_id)
    elif _local_observers(authority):
        query = select(UserSession).where(UserSession.principal_id.is_(None), UserSession.access == "observe")
    else:
        raise AuthorityError("authentication_required", "Sign in to manage sessions.", 401)
    rows = (await db.scalars(query.order_by(UserSession.created_at.desc()).limit(100))).all()
    return [_session_row(row, authority) for row in rows]


@router.delete("/sessions/{public_id}")
async def revoke_owned_session(public_id: str, db: Database):
    require_identity_writes()
    authority = db.info["authority"]
    if authority.principal_id is not None:
        owned = UserSession.principal_id == authority.principal_id
    elif _local_observers(authority):
        owned = (UserSession.principal_id.is_(None)) & (UserSession.access == "observe")
    else:
        raise AuthorityError("session_not_found", "Session not found.", 404)
    with internal_authority(db):
        session = await db.scalar(select(UserSession).where(UserSession.public_id == public_id, owned))
        if session is None:
            raise AuthorityError("session_not_found", "Session not found.", 404)
        session.revoked_at, session.csrf_token = utc_now(), None
    return {"revoked": True}


@router.post("/logout")
async def logout(response: Response, db: Database):
    require_identity_writes()
    authority = db.info["authority"]
    if authority.session_id:
        with internal_authority(db):
            session = await db.get(UserSession, authority.session_id)
            session.revoked_at, session.csrf_token, session.elevated_until = utc_now(), None, None
            # Flushed here, so an observer's own sign-out is not refused as a write.
            await db.flush()
    options = _cookie_options()
    response.delete_cookie(options["key"], path=options["path"], secure=options["secure"], httponly=True, samesite="lax")
    response.headers["Cache-Control"] = "no-store"
    return {"signed_out": True}


@router.post("/sessions/cleanup")
async def cleanup(db: Database, limit: int = Query(100, ge=1, le=500)):
    return await IdentityService(db).cleanup_sessions(limit=limit)


class PrincipalRecoveryRequest(BaseModel):
    enabled: bool
    reason: str = Field(min_length=8, max_length=2000)


@router.put("/principals/{principal_id}")
async def recover_principal(principal_id: int, data: PrincipalRecoveryRequest, db: Database):
    require_workspace_admin_authority(db.info.get("authority"))
    require_identity_writes()
    authority = db.info["authority"]
    with internal_authority(db):
        principal = await db.get(Principal, principal_id)
        if principal is None:
            raise AuthorityError("principal_not_found", "Principal not found.", 404)
        if not data.enabled and principal.enabled:
            # Disabling an admin ends their admin access, so it follows the grant rules.
            membership = await db.get(WorkspaceMembership, principal_id)
            role = membership.role if membership else None
            if role in WORKSPACE_ADMIN_ROLES and not _owner_caller(authority):
                raise AuthorityError("owner_required", "Only a workspace owner can disable an owner or operator.")
            if (role == "owner" and principal.kind == "human" and authority.kind != "system"
                    and not await _other_enabled_human_owners(db, principal_id)):
                raise AuthorityError("last_owner_required", "Keep at least one owner: make someone else an owner first.", 409)
        principal.enabled = data.enabled
        if not data.enabled:
            await db.execute(update(UserSession).where(UserSession.principal_id == principal_id, UserSession.revoked_at.is_(None))
                             .values(revoked_at=utc_now(), csrf_token=None, elevated_until=None))
        db.add(CommandAudit(principal_id=authority.principal_id, action="principal_access_changed", source=authority.source,
            correlation_id=authority.correlation_id, reason=data.reason, details={"principal_id": principal_id, "enabled": data.enabled}))
        await db.flush()
    return {"principal_id": principal_id, "enabled": data.enabled, "old_sessions_remain_revoked": True}
