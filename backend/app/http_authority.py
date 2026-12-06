"""Fail-closed HTTP identity resolution and explicit public capability boundaries."""

from dataclasses import replace
import json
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
from app.security import admin_api_key_is_valid
from app.settings_read import READABLE_SETTINGS_PATHS, settings_reader


PUBLIC_PATHS = {"/health", "/health/live", "/health/ready", "/.well-known/workchord-build.json", "/openapi.json", "/docs", "/redoc", "/docs/oauth2-redirect"}
AUTH_PUBLIC_PATHS = {"/auth/me", "/auth/login", "/auth/callback", "/auth/bootstrap"}
OPERATOR_PREFIXES = ("/system-settings", "/settings", "/email-settings", "/scheduling-rules", "/outbound-webhooks", "/github/status-automation-rules", "/maintenance-windows")
KNOWN_PREFIXES = ("/tasks", "/time-entries", "/notifications", "/iterations", "/projects", "/initiatives", "/milestones", "/releases", "/roadmap", "/team", "/calendars",
                  "/employees", "/vacations", "/request-source-links",
                  "/triage", "/labels", "/label-groups", "/templates", "/saved-views", "/plan-shares", "/request-sources",
                  "/external-links", "/llm", "/agent", "/session", "/auth", "/github", "/export", *OPERATOR_PREFIXES)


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
        raise AuthorityError("operator_required", "Workspace operator permission is required.")
    return authority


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


async def resolve_http_identity(request, db):
    settings = get_settings()
    contexts = []
    identity = IdentityService(db)
    agent_key = request.headers.get("X-Agent-API-Key")
    admin_key = request.headers.get("X-Admin-API-Key")
    authorization = request.headers.get("Authorization")
    with internal_authority(db):
        if agent_key:
            from app.services.agent_service import AgentService
            actor = await AgentService(db).authenticate(agent_key, touch=False)
            if actor is None:
                bootstrap = settings.agent_bootstrap_api_key and secrets.compare_digest(agent_key, settings.agent_bootstrap_api_key)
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
                contexts.append(await identity.actor_context(actor))
        if admin_key:
            if not admin_api_key_is_valid(admin_key):
                raise AuthorityError("authentication_required", "The operator credential is invalid.", 401)
            state = await db.get(WorkspaceAuthorityState, 1)
            if state is None or state.operator_principal_id is None:
                raise AuthorityError("identity_migration_required", "Apply the identity migration before using operator access.", 503)
            principal = await db.get(Principal, state.operator_principal_id)
            if principal is None or principal.kind != "system" or not principal.enabled:
                raise AuthorityError("authentication_required", "The operator identity is disabled.", 401)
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
    if len(contexts) > 1 and any(ctx.read_only for ctx in contexts):
        raise AuthorityError("conflicting_credentials", "Send an observer credential on its own.", 401)
    identities = {ctx.principal_id for ctx in contexts}
    if len(identities) > 1:
        raise AuthorityError("conflicting_credentials", "Use one account or agent credential per request.", 401)
    authority = contexts[0] if contexts else None
    if cookie_session is not None and cookie_session.principal_id is not None and request.method not in {"GET", "HEAD", "OPTIONS"}:
        supplied = request.headers.get("X-CSRF-Token", "")
        origin = request.headers.get("Origin")
        if origin and origin not in settings.cors_origins or not cookie_session.csrf_token or not secrets.compare_digest(supplied, cookie_session.csrf_token):
            raise AuthorityError("request_integrity_required", "Reload your session before submitting this change.")
    if authority is None and settings.workchord_auth_mode == "trusted_local":
        authority = Authority(None, "local", session_id=cookie_session.id if cookie_session else None, local=True,
                              profile_id=cookie_session.local_profile_id if cookie_session else None,
                              read_only=cookie_session is not None and cookie_session.read_only)
    if authority is not None:
        reason = request.headers.get("X-Command-Reason")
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
    if path in PUBLIC_PATHS or path.startswith("/.well-known/workchord/agent"):
        return
    if relative == "/agent/team-setup/onboarding/acknowledge" and request.method == "POST":
        # This credential is intentionally inactive for ordinary agent APIs.
        # The exact handoff handler verifies it before acquiring integration authority.
        if request.headers.get("Authorization") or request.headers.get("X-Admin-API-Key") or request.cookies.get(get_settings().session_cookie_name):
            raise AuthorityError("conflicting_credentials", "Use only the restricted onboarding credential for acknowledgement.", 401)
        return
    if relative in AUTH_PUBLIC_PATHS or public_capability(relative, request.method):
        return
    authority = await resolve_http_identity(request, db)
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
        if relative.startswith(("/team", "/employees", "/vacations")):
            required = {"team:read", "admin"} if read else {"team:write", "admin"}
        if not authority.scopes.intersection(required) and not relative.endswith("/status"):
            raise AuthorityError("agent_scope_required", "The agent credential does not permit this operation.")
    if admin_read is not None:
        await record_admin_read(db, authority, admin_read, request.method)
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
            if relative.endswith("/progress"):
                action = "execute"
            elif relative.endswith(("/review", "/owner-acceptance")):
                action = "review"
            elif relative.endswith("/manual-provenance"):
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
    if relative.startswith("/agent") and authority.kind not in {"agent", "system"} and not authority.operator and not authority.local:
        if request.method not in {"GET", "HEAD"} and not (authority.read_only and observer_may_send(request.method, relative)):
            raise AuthorityError()
