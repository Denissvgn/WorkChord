"""Fail-closed HTTP identity resolution and explicit public capability boundaries."""

from dataclasses import replace
import json
import re
import secrets
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy import select

from app.admin_read import ADMIN_READ_SCOPE, admin_read_route, record_admin_read
from app.authority import AGENT_TASK_READ_SCOPES, AGENT_TASK_WRITE_SCOPES, Authority, AuthorityError, internal_authority
from app.database import get_db
from app.config import get_settings
from app.models.identity import Principal, WorkspaceAuthorityState
from app.services.identity_service import IdentityService
from app.services.session_service import _get_session_by_token
from app.security import admin_api_key_is_valid, same_secret
from app.settings_read import READABLE_SETTINGS_PATHS, settings_reader
from app.utils.command_reason import MalformedCommandReason, decode_command_reason


PUBLIC_PATHS = {"/health", "/health/live", "/health/ready", "/.well-known/workchord-build.json", "/openapi.json", "/docs", "/redoc", "/docs/oauth2-redirect"}
# Outside the API prefix and checked by their own handler: the skill discovery document
# answers 401 without a key and 403 without skills:read, like the skill-bundle routes it points to.
HANDLER_AUTHORIZED_PATHS = {"/.well-known/workchord-agent-skills.json"}
AUTH_PUBLIC_PATHS = {"/auth/me", "/auth/login", "/auth/callback", "/auth/bootstrap"}
OPERATOR_PREFIXES = ("/system-settings", "/settings", "/email-settings", "/scheduling-rules", "/outbound-webhooks", "/github/status-automation-rules", "/maintenance-windows")
KNOWN_PREFIXES = ("/actor-directory", "/operating-teams", "/tasks", "/time-entries", "/notifications", "/iterations", "/projects", "/initiatives", "/milestones", "/releases", "/roadmap", "/team", "/calendars",
                  "/employees", "/vacations", "/request-source-links",
                  "/triage", "/labels", "/label-groups", "/templates", "/saved-views", "/plan-shares", "/request-sources",
                  "/external-links", "/llm", "/agent", "/supplier-accounts", "/supplier-capacity", "/session", "/auth", "/github", "/export", *OPERATOR_PREFIXES)


# The only requests besides reads that an observer credential may send: ending
# its own session, renewing it within the observer renewal cap, and recording an
# advisory runtime observation, which writes nothing but its own row.
OBSERVER_COMMANDS = {("POST", "/auth/logout"), ("POST", "/auth/native-token"), ("POST", "/agent/observations")}


def observer_may_send(method, relative):
    return method in {"GET", "HEAD"} or (method, relative) in OBSERVER_COMMANDS


# An agent exchanges its own key, holding admin:read, for a short read-only
# browser session here. The session reads what the key reads, admin reads
# included, and sends nothing but reads and its own sign-out: no renewal, no
# runtime observation, no public capability.
AGENT_ADMIN_SESSION_ROUTE = "/auth/agent-admin-session"
AGENT_SESSION_COMMANDS = {("POST", "/auth/logout")}


def agent_session_may_send(method, relative):
    return method in {"GET", "HEAD", "OPTIONS"} or (method, relative) in AGENT_SESSION_COMMANDS


def is_agent_admin_session(authority):
    """Whether this credential is an agent's read-only admin browser session (not its key)."""
    return authority is not None and authority.kind == "agent" and authority.session_id is not None


async def _agent_admin_session_context(identity, db, principal, session):
    """The authority of an agent's read-only browser session, or a refusal.

    The actor is read on every request, so disabling it or revoking admin:read
    ends the session on its next request. The full admin scope is never carried
    into a session: it reads as an admin reader, redacted, and writes nothing.
    """
    from app.models.agent import AgentActor
    actor = await db.get(AgentActor, principal.agent_actor_id) if principal.agent_actor_id else None
    scopes = frozenset(json.loads(actor.scopes)) if actor is not None else frozenset()
    if actor is None or not actor.enabled or actor.lifecycle_state != "active" or ADMIN_READ_SCOPE not in scopes:
        raise AuthorityError("session_revoked", "This agent no longer holds admin:read. Ask for a new session.", 401)
    context = await identity.context(principal, actor=actor, session=session)
    return replace(context, read_only=True, scopes=scopes - {"admin"})


async def refuse_agent_session_writes(request, db, relative):
    """Refuse every request but a read and its own sign-out on an agent's admin session.

    Runs before any route decides, public capabilities and unauthenticated
    identity routes included, so the session cannot reach a write that would
    otherwise need no credential at all.
    """
    if agent_session_may_send(request.method, relative):
        return
    raw = [request.cookies.get(get_settings().session_cookie_name)]
    scheme, _, token = (request.headers.get("Authorization") or "").partition(" ")
    if scheme.lower() == "bearer":
        raw.append(token)
    with internal_authority(db):
        for value in raw:
            session = await _get_session_by_token(db, value)
            if session is None or session.principal_id is None:
                continue
            principal = await db.get(Principal, session.principal_id)
            if principal is not None and principal.kind == "agent":
                raise AuthorityError("read_only_credential", "This agent session can only read.")


def is_workspace_admin(authority, *, write=True):
    """Whether this credential may do workspace admin work.

    A workspace admin is a signed-in person whose workspace role is owner or
    operator, or the static admin key (the system principal). The role is read
    from the membership on every request, so a revoked role ends admin access on
    the next request of every existing session. A read-only credential holding
    the role may read admin data but never change it. An agent holding
    admin:read passes the read half on the listed admin reads only
    (app.admin_read); it never passes a write.
    """
    if authority is None:
        return False
    if not write and authority.admin_read:
        # An agent's admin:read, admitted for this listed admin read only.
        return True
    if not authority.operator:
        return False
    return not (write and authority.read_only)


def require_workspace_admin_authority(authority, *, write=True):
    """Refuse a credential that is not a workspace admin for this read or write."""
    if not is_workspace_admin(authority, write=write):
        if authority is not None and authority.local_admin_confirmed and not authority.read_only:
            # A confirmed trusted-local session sent an admin write that failed the
            # request-integrity check: a disallowed origin or no CSRF token.
            raise local_integrity_refusal(authority)
        raise AuthorityError("operator_required", "Workspace operator permission is required.")
    return authority


# Sensitive admin writes (class A+S in the admin authority model): a workspace
# admin's session needs a live elevation for these, a fresh re-authentication or,
# in a trusted-local workspace, a local admin code. The admin key and agent keys
# are not sessions and are not asked. Paths are relative to the API prefix.
STEP_UP_ROUTES = (
    ("PUT", "/auth/workspace-members/{principal_id}"),
    ("PUT", "/auth/principals/{principal_id}"),
    ("PUT", "/auth/principals/{principal_id}/profile"),
    ("PUT", "/system-settings/llm"),
    ("PUT", "/system-settings/github"),
    ("PUT", "/system-settings/web-intake"),
    ("PUT", "/email-settings"),
    ("POST", "/outbound-webhooks/targets"),
    ("PUT", "/outbound-webhooks/targets/{target_id}"),
    ("POST", "/agent/team-setup/apply"),
    ("POST", "/agent/team-setup/connection/apply"),
    ("PUT", "/agent/team-setup/teams/{topology_key}/name"),
    ("POST", "/agent/actors/{actor_id}/pm-harnesses"),
    ("DELETE", "/agent/actors/{actor_id}/pm-harnesses/{installation_id}"),
    ("PUT", "/agent/team-setup/teams/{topology_key}/project-owners/{project_id}"),
    ("PUT", "/agent/team-setup/teams/{topology_key}/primary-pm"),
    ("POST", "/agent/team-setup/teams/{topology_key}/removal"),
    ("POST", "/agent/team-setup/teams/{topology_key}/waiting/{actor_key}/removal"),
    ("POST", "/agent/team-setup/members/{actor_key}/runtime-identity/acknowledge-change"),
    ("POST", "/agent/actors"),
    ("PATCH", "/agent/actors/{actor_id}"),
    ("POST", "/team-directory/agents/{actor_id}/deletion"),
    ("POST", "/team-directory/agents/{actor_id}/archive"),
    ("POST", "/team-directory/cleanup"),
    ("POST", "/team-directory/model-cleanup"),
    ("POST", "/team-directory/binding-cleanup"),
    ("POST", "/iterations/{iteration_id}/snapshots/{filename}/restore"),
    ("POST", "/iterations/{iteration_id}/import"),
    ("POST", "/team-member-profiles/{profile_id}/seed-key"),
    # A profile merge moves agent actors, capacity rows and task ownership to another profile.
    ("POST", "/team-member-profiles/{profile_id}/merge"),
    # Supplier cost limits, quota windows and per-agent allocations decide whether agents may start runs.
    ("PATCH", "/supplier-accounts/{account_id}/windows/{window_key}"),
    ("PUT", "/supplier-accounts/{account_id}/allocations/{actor_id}"),
    ("DELETE", "/supplier-accounts/{account_id}/allocations/{actor_id}"),
)
_STEP_UP_PATTERNS = tuple((method, re.compile("^" + re.sub(r"\\\{[a-z_]+\\\}", "[^/]+", re.escape(path)) + "$"))
                          for method, path in STEP_UP_ROUTES)


def needs_step_up(method, relative):
    return any(method == step_method and pattern.match(relative) for step_method, pattern in _STEP_UP_PATTERNS)


def step_up_refusal(request, authority):
    """The refusal for a sensitive write without a live elevation, naming how to get one."""
    from urllib.parse import quote, urlsplit
    from app.services.identity_service import safe_return_path
    if authority.kind == "local":
        return AuthorityError("step_up_required", "Confirm admin access with a code from the local admin code command on the server.",
                              extra={"local_confirm_url": f"{get_settings().api_prefix}/auth/local-admin/confirm"})
    # Return the person to the page they were on when it is one of ours.
    referer = urlsplit(request.headers.get("Referer", ""))
    page = "/"
    if referer.path and (f"{referer.scheme}://{referer.netloc}" in get_settings().cors_origins
                         or referer.netloc == request.headers.get("Host")):
        page = safe_return_path(referer.path + (f"?{referer.query}" if referer.query else ""))
    return AuthorityError("step_up_required", "Sign in again to confirm this change.",
                          extra={"elevate_url": f"{get_settings().api_prefix}/auth/elevate?return_to={quote(page, safe='')}"})


def require_step_up(request, authority, relative):
    """Refuse a sensitive admin write from a session without a live elevation.

    A trusted-local browser needs a local admin code before any such write; a
    signed-in admin needs a fresh re-authentication. A caller that is not an
    admin falls through to the route's own admin check. With step-up switched
    off these writes need workspace admin only.
    """
    from app.services import admin_elevation
    if not needs_step_up(request.method, relative) or authority.read_only:
        return
    if authority.kind == "local" and authority.principal_id is None:
        if authority.local_admin_confirmed and not authority.local_admin:
            raise local_integrity_refusal(authority)
        if not admin_elevation.step_up_enabled():
            if not authority.local_admin:
                raise AuthorityError("operator_required", "Workspace operator permission is required.")
            return
        if not (authority.local_admin and admin_elevation.is_elevated(authority)):
            raise step_up_refusal(request, authority)
        return
    if (authority.kind == "human" and authority.session_id is not None and is_workspace_admin(authority)
            and admin_elevation.step_up_enabled() and not admin_elevation.is_elevated(authority)):
        raise step_up_refusal(request, authority)


async def require_workspace_admin(request: Request):
    """Route dependency: admin reads for GET and HEAD, admin writes for every other method.

    A write from a cookie session has already passed the request-integrity
    (CSRF and origin) check in resolve_http_identity before any route runs.
    """
    write = request.method not in {"GET", "HEAD"}
    return require_workspace_admin_authority(getattr(request.state, "authority", None), write=write)


def public_capability(path, method):
    if path in {"/auth/native-connections/start", "/auth/native-connections/exchange"} and method == "POST":
        return True
    if path in {"/intake/web", "/github/webhooks"} and method == "POST":
        return True
    if path.startswith("/plan-shares/") and path.count("/") == 2 and method == "GET":
        return True
    if path.startswith("/agent/skill-bundles") and method == "GET" and get_settings().agent_skill_bundles_public:
        return True
    return False


ORIGIN_NOT_ALLOWED = "origin_not_allowed"
CSRF_MISSING = "csrf_missing"
# The received Origin is echoed in a refusal; a longer header is cut to this length.
ECHOED_ORIGIN_LIMIT = 200


def request_integrity_reason(request, session, *, own_origin=False):
    """Why a cookie-session write fails the request-integrity check, or None when it passes.

    ``origin_not_allowed``: the Origin header names an origin outside CORS_ORIGINS
    (and, with ``own_origin``, not the server's own host). ``csrf_missing``: the
    request does not carry the session's CSRF token (absent or not matching).
    """
    from urllib.parse import urlsplit
    origin = request.headers.get("Origin")
    if origin and origin not in get_settings().cors_origins and not (
            own_origin and urlsplit(origin).netloc == request.headers.get("Host")):
        return ORIGIN_NOT_ALLOWED
    if not session.csrf_token or not same_secret(request.headers.get("X-CSRF-Token", ""), session.csrf_token):
        return CSRF_MISSING
    return None


def request_integrity_refusal(reason, origin, *, own_origin=False):
    """The request_integrity_required refusal, naming which half of the check failed.

    The code stays the same for every cause, so clients that read it keep working;
    ``reason`` names the cause and, for a disallowed origin, ``origin`` the Origin
    header received. The session's CSRF token is never echoed.
    """
    if reason == ORIGIN_NOT_ALLOWED:
        shown = (origin or "")[:ECHOED_ORIGIN_LIMIT]
        allowed = "an origin listed in the server's CORS_ORIGINS setting" + (" or its own address" if own_origin else "")
        return AuthorityError(
            "request_integrity_required",
            f"This change came from {shown}, which the server does not allow. Open WorkChord from {allowed} and reload"
            " your session; if this is how you reach WorkChord, add it to CORS_ORIGINS and restart the server.",
            extra={"reason": ORIGIN_NOT_ALLOWED, "origin": shown})
    return AuthorityError("request_integrity_required",
                          "This change did not carry your session's request token. Reload your session before submitting it.",
                          extra={"reason": CSRF_MISSING})


def local_integrity_refusal(authority):
    """The refusal for a confirmed trusted-local admin write that failed the integrity check."""
    reason, origin = authority.local_integrity or (CSRF_MISSING, None)
    return request_integrity_refusal(reason, origin, own_origin=True)


def local_request_integrity(request, session):
    """Why a write from a confirmed trusted-local session is not an admin write, or None.

    Admin access of such a session applies to a write only with its CSRF token,
    sent from an allowed or the server's own origin; without it the write is an
    ordinary local write, and an admin write is refused with the returned reason.
    """
    return request_integrity_reason(request, session, own_origin=True)


async def resolve_http_identity(request, db, *, observe=True):
    settings = get_settings()
    contexts = []
    identity = IdentityService(db)
    agent_key = request.headers.get("X-Agent-API-Key")
    admin_key = request.headers.get("X-Admin-API-Key")
    authorization = request.headers.get("Authorization")
    from app.services.pm_harness_service import is_pm_harness_credential
    if authorization:
        scheme, _, bearer = authorization.partition(" ")
        if scheme.lower() == "bearer" and is_pm_harness_credential(bearer):
            if agent_key and not same_secret(agent_key, bearer):
                raise AuthorityError("conflicting_credentials", "Send one agent credential per request.", 401)
            agent_key, authorization = bearer, None
    with internal_authority(db):
        if agent_key:
            from app.services.agent_service import AgentService
            actor = await AgentService(db).authenticate(agent_key, touch=False)
            if actor is None:
                bootstrap = settings.agent_bootstrap_api_key and same_secret(agent_key, settings.agent_bootstrap_api_key)
                relative = request.url.path.removeprefix(settings.api_prefix)
                allowed = relative.startswith(("/agent/actors", "/agent/team-setup", "/agent/model-catalog", "/agent/model-bindings"))
                if not bootstrap or not allowed:
                    raise AuthorityError("authentication_required", "The credential is invalid or unavailable for this operation.", 401)
                state = await db.get(WorkspaceAuthorityState, 1)
                principal = await db.get(Principal, state.operator_principal_id) if state and state.operator_principal_id else None
                if principal is None or not principal.enabled:
                    raise AuthorityError("identity_migration_required", "Apply the identity migration before bootstrap provisioning.", 503)
                contexts.append(Authority(principal.id, "system", workspace_role="operator", source="agent_bootstrap"))
            else:
                contexts.append(await identity.actor_context(actor, provision=observe))
                db.info["agent_request_key"] = agent_key
        if admin_key:
            if not admin_api_key_is_valid(admin_key):
                raise AuthorityError("authentication_required", "The operator credential is invalid.", 401)
            state = await db.get(WorkspaceAuthorityState, 1)
            if state is None or state.operator_principal_id is None:
                raise AuthorityError("identity_migration_required", "Apply the identity migration before using operator access.", 503)
            principal = await db.get(Principal, state.operator_principal_id)
            if principal is None or principal.kind != "system" or not principal.enabled:
                raise AuthorityError("authentication_required", "The operator identity is disabled.", 401)
            from app.services.admin_key_usage import record_admin_key_use
            await record_admin_key_use(db, request.headers.get("User-Agent"))
            contexts.append(Authority(state.operator_principal_id, "system", workspace_role="operator"))
        raw_cookie = request.cookies.get(settings.session_cookie_name)
        cookie_session = await _get_session_by_token(db, raw_cookie)
        if raw_cookie and cookie_session is None and settings.workchord_auth_mode == "managed":
            from app.models.user_session import UserSession
            from app.services.identity_service import digest
            stored = await db.scalar(select(UserSession).where(UserSession.session_token_hash == digest(raw_cookie)))
            code = "session_revoked" if stored is not None and stored.revoked_at is not None else "session_expired" if stored is not None else "authentication_required"
            raise AuthorityError(code, "Sign in again to continue.", 401)
        tokens = []
        local_observer = None
        if cookie_session is not None and cookie_session.principal_id is not None:
            tokens.append(cookie_session)
        if authorization:
            scheme, _, token = authorization.partition(" ")
            if scheme.lower() != "bearer" or not token:
                raise AuthorityError("authentication_required", "Use a supported credential.", 401)
            bearer_session = await _get_session_by_token(db, token)
            if bearer_session is None:
                raise AuthorityError("authentication_required", "The session credential is invalid or expired.", 401)
            if bearer_session.principal_id is not None:
                tokens.append(bearer_session)
            elif bearer_session.read_only and settings.workchord_auth_mode == "trusted_local":
                # Paired from a trusted-local browser with no signed-in person:
                # attributed by its own session and label, never a principal.
                local_observer = bearer_session
            else:
                raise AuthorityError("authentication_required", "The session credential is invalid or expired.", 401)
        for session in tokens:
            principal = await db.get(Principal, session.principal_id)
            if principal is not None and principal.enabled and principal.kind == "agent" and session.read_only:
                contexts.append(await _agent_admin_session_context(identity, db, principal, session))
                continue
            if principal is None or not principal.enabled or principal.kind != "human":
                raise AuthorityError("account_disabled", "This account is disabled.", 401)
            context = await identity.context(principal, session=session)
            contexts.append(replace(context, read_only=True) if session.read_only else context)
        if local_observer is not None:
            contexts.append(Authority(None, "local", session_id=local_observer.id, local=True, read_only=True))
        if contexts and cookie_session is not None and cookie_session.principal_id is None and cookie_session.read_only:
            # A read-only browser session without a person counts as an observer credential when another credential
            # travels with it, so the request is refused below instead of writing with the other credential.
            contexts.append(Authority(None, "local", session_id=cookie_session.id, local=True, read_only=True))
    if len(contexts) > 1 and any(ctx.read_only for ctx in contexts):
        raise AuthorityError("conflicting_credentials", "Send an observer credential on its own.", 401)
    identities = {ctx.principal_id for ctx in contexts}
    if len(identities) > 1:
        raise AuthorityError("conflicting_credentials", "Use one account or agent credential per request.", 401)
    authority = contexts[0] if contexts else None
    if cookie_session is not None and cookie_session.principal_id is not None and request.method not in {"GET", "HEAD", "OPTIONS"}:
        failure = request_integrity_reason(request, cookie_session)
        if failure is not None:
            raise request_integrity_refusal(failure, request.headers.get("Origin"))
    if authority is None and settings.workchord_auth_mode == "trusted_local":
        confirmed = (cookie_session is not None and cookie_session.principal_id is None and not cookie_session.read_only
                     and cookie_session.local_admin_confirmed_at is not None)
        integrity = None
        if confirmed and request.method not in {"GET", "HEAD", "OPTIONS"}:
            failure = local_request_integrity(request, cookie_session)
            integrity = (failure, request.headers.get("Origin")) if failure is not None else None
        authority = Authority(None, "local", session_id=cookie_session.id if cookie_session else None, local=True,
                              profile_id=cookie_session.local_profile_id if cookie_session else None,
                              read_only=cookie_session is not None and cookie_session.read_only,
                              local_admin_confirmed=confirmed,
                              local_admin=confirmed and integrity is None,
                              local_integrity=integrity,
                              elevated_until=cookie_session.elevated_until if confirmed else None)
    if authority is not None:
        reason = request.headers.get("X-Command-Reason")
        if reason:
            try:
                reason = decode_command_reason(reason)
            except MalformedCommandReason as exc:
                raise AuthorityError(
                    "command_reason_malformed",
                    f"X-Command-Reason cannot be used: {exc}.", 400) from exc
        authority = replace(authority, reason=reason[:2000] if reason else None,
            review_override=request.headers.get("X-Review-Override") == "true",
            correlation_id=request.headers.get("X-Correlation-ID", authority.correlation_id)[:128])
    return authority


async def enforce_http_authority(request: Request, db: Annotated[object, Depends(get_db, scope="function")]):
    path = request.url.path
    prefix = get_settings().api_prefix
    relative = path[len(prefix):] if path.startswith(prefix + "/") else path
    if request.method == "OPTIONS":
        return
    await refuse_agent_session_writes(request, db, relative)
    if path in PUBLIC_PATHS or path in HANDLER_AUTHORIZED_PATHS or path.startswith("/.well-known/workchord/agent"):
        return
    if relative == "/agent/team-setup/onboarding/acknowledge" and request.method == "POST":
        # This credential is intentionally inactive for ordinary agent APIs.
        # The exact handoff handler verifies it before acquiring integration authority.
        if request.headers.get("Authorization") or request.headers.get("X-Admin-API-Key") or request.cookies.get(get_settings().session_cookie_name):
            raise AuthorityError("conflicting_credentials", "Use only the restricted onboarding credential for acknowledgement.", 401)
        return
    if relative in AUTH_PUBLIC_PATHS or public_capability(relative, request.method):
        return
    # A feasibility read must not provision an identity or make an idle PM appear ready.
    preflight = request.method == "GET" and relative.startswith("/agent/tasks/") and relative.endswith("/reviewer-feasibility")
    if preflight and request.headers.get("X-Admin-API-Key"):
        raise AuthorityError("authentication_required", "Use a PM agent credential for this read.", 401)
    authority = await resolve_http_identity(request, db, observe=not preflight)
    if authority is None:
        raise AuthorityError("authentication_required", "Sign in to continue.", 401)
    if is_agent_admin_session(authority) and not agent_session_may_send(request.method, relative):
        raise AuthorityError("read_only_credential", "This agent session can only read.")
    if authority.read_only and not observer_may_send(request.method, relative):
        raise AuthorityError("read_only_credential", "This credential can only read.")
    admin_read = admin_read_route(authority, request)
    if admin_read is not None:
        authority = replace(authority, admin_read=True, read_only=True)
    if relative.startswith("/agent/"):
        authority = replace(authority, source="agent_rest")
    elif (authority.kind == "agent" and admin_read is None and (request.method, relative) != ("POST", AGENT_ADMIN_SESSION_ROUTE)
          and not (is_agent_admin_session(authority) and (request.method, relative) in AGENT_SESSION_COMMANDS)):
        # The session exchange checks admin:read itself, and an agent session may
        # always sign itself out; neither is a task write.
        read = request.method in {"GET", "HEAD"}
        required = set(AGENT_TASK_READ_SCOPES if read else AGENT_TASK_WRITE_SCOPES)
        if relative.startswith("/tasks/") and relative.endswith("/delivery-stages"):
            required |= {"work:execute", "verification:write"}  # The command asks for an assignment on the task.
        if relative.startswith(("/team", "/employees", "/vacations")):
            required = {"team:read", "admin"} if read else {"team:write", "admin"}
        if relative.startswith(("/actor-directory", "/operating-teams")):
            required = {"planning:read", "team:read", "assignments:read", "assignments:write", "admin"} if read else {"admin"}
        if relative.startswith(("/supplier-accounts", "/supplier-capacity")):
            required = {"planning:read", "team:read", "admin"} if read else {"admin"}
        own_capacity = read and relative == "/supplier-capacity"  # a worker reads its own; the service limits it
        if not authority.scopes.intersection(required) and not relative.endswith("/status") and not own_capacity:
            raise AuthorityError("agent_scope_required", "The agent credential does not permit this operation.")
    if admin_read is not None:
        await record_admin_read(db, authority, admin_read, request.method)
    from app.commands import current_command
    from app.services.pm_harness_service import observe_pm_harness
    from app.services.pm_ownership_service import begin_pm_command

    mode = current_command(db)
    harness_exchange = request.method == "POST" and relative.startswith("/agent/me/pm-harnesses/") and (
        relative.endswith("/enroll") or relative.endswith("/activate")
    )
    onboarding = (request.method, relative) == ("POST", "/agent/team-setup/onboarding/acknowledge")
    # Team setup routes authorize their own operator and onboarding operations.
    team_setup = relative.startswith("/agent/team-setup/")
    if (authority.actor_role == "pm" and not authority.read_only and request.method not in {"GET", "HEAD"}
            and not (harness_exchange or team_setup) and (mode is None or mode.mode == "apply")):
        authority = await begin_pm_command(db, authority, db.info.get("agent_request_key"))
    if not (harness_exchange or onboarding or preflight):
        await observe_pm_harness(db)
    request.state.authority = authority
    db.info["authority"] = authority
    revision_header = request.headers.get("X-Expected-Revisions")
    if revision_header is not None:
        try:
            if len(revision_header) > 16_384:
                raise ValueError("Revision context is too large")
            revisions = json.loads(revision_header)
            if not isinstance(revisions, dict) or len(revisions) > 500:
                raise ValueError("Expected a bounded revision map")
            if any(not str(key).isdigit() or int(key) <= 0 or type(value) is not int or value < 1 for key, value in revisions.items()):
                raise ValueError("Use positive iteration IDs and revisions")
            db.info["request_expected_revisions"] = {int(key): value for key, value in revisions.items()}
        except (ValueError, TypeError) as exc:
            raise AuthorityError("invalid_revision_context", "X-Expected-Revisions must contain a bounded JSON map of positive iteration IDs to revisions.", 422) from exc
    if path in {"/health/ready", "/metrics"}:
        if not authority.operator and not authority.local:
            raise AuthorityError()
        return
    if not relative.startswith(KNOWN_PREFIXES):
        raise AuthorityError("unclassified_route", "This operation has no configured access policy.")
    require_step_up(request, authority, relative)
    if request.method not in {"GET", "HEAD"} and relative.startswith("/tasks/"):
        from app.authority import require_project
        from app.models.task import Task
        task_id = request.path_params.get("task_id")
        if task_id is not None:
            task = await db.get(Task, int(task_id))
            if task is None:
                raise AuthorityError("resource_unavailable", "Task not found or inaccessible.", 404)
            action = "edit"
            if relative.endswith("/subscription"):
                action = "read"
            elif "/comments" in relative:
                action = "execute" if authority.allows(task.project_id, "execute") else "review"
            if relative.endswith("/delivery-stages"):
                action = next((name for name in ("edit", "execute", "review") if authority.allows(task.project_id, name)), "edit")
            if relative.endswith("/progress"):
                action = "execute"
            elif relative.endswith(("/review", "/owner-acceptance", "/acceptance")):
                action = "review"
            elif relative.endswith(("/manual-provenance", "/approvals")):
                action = "manage"
            elif relative.endswith("/commands"):
                payload = await request.json()
                command = payload.get("action") if isinstance(payload, dict) else None
                action = "execute" if command in {"start_manual", "resolve_manual"} else "manage" if command in {"cancel", "reopen"} else "edit"
            elif relative.endswith(("/postpone", "/reactivate")):
                action = "manage"
            if relative.endswith("/status"):
                payload = await request.json()
                action = "review" if isinstance(payload, dict) and payload.get("status") == "closed" else "execute"
                if action == "review" and authority.kind == "agent" and authority.actor_role != "verifier":
                    raise AuthorityError("independent_review_required", "Execution cannot accept its own work.")
            require_project(db, task.project_id, action)
    if relative.startswith("/llm") and request.method not in {"GET", "HEAD"} and not (authority.operator or authority.local or any(role in {"editor", "manager"} for role in authority.projects.values()) or authority.allows(None, "edit")):
        raise AuthorityError()
    settings_read = request.method in {"GET", "HEAD"} and relative in READABLE_SETTINGS_PATHS and settings_reader(authority)
    if relative.startswith(OPERATOR_PREFIXES) and not settings_read:
        require_workspace_admin_authority(authority, write=request.method not in {"GET", "HEAD"})
    if relative.startswith("/agent") and authority.kind not in {"agent", "system"} and not authority.operator and not authority.is_local_person:
        if request.method not in {"GET", "HEAD"} and not (authority.read_only and observer_may_send(request.method, relative)):
            raise AuthorityError()
