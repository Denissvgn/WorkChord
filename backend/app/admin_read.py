"""The admin-read agent scope: admin reads with an agent's own key, redacted, never writes.

An owner or workspace admin grants ``admin:read`` to one agent actor. With it the
agent may send GET to the routes listed in ``ADMIN_READ_ROUTES`` and to nothing
else it could not already reach. It never satisfies a write, and it is not the
full ``admin`` scope. Each such read is recorded in the command audit, and its
JSON response passes through ``redact_admin_read`` before it leaves the server.
"""

import json
import re
from typing import Any

from starlette.types import ASGIApp, Message, Receive, Scope, Send


ADMIN_READ_SCOPE = "admin:read"
ADMIN_READ_AUDIT_ACTION = "admin_read"
ADMIN_READ_GRANTED_ACTION = "agent_admin_read_granted"
ADMIN_READ_REVOKED_ACTION = "agent_admin_read_revoked"

# Route templates (below the API prefix) that admin:read may read. GET only.
ADMIN_READ_ROUTES = frozenset({
    "/auth/principals",
    "/auth/admin-key-usage",
    "/system-settings",
    "/email-settings",
    "/scheduling-rules",
    "/outbound-webhooks/targets",
    "/outbound-webhooks/deliveries",
    "/github/status-automation-rules",
    "/maintenance-windows",
    "/maintenance-windows/{window_id}",
    "/agent/team-setup/starting-points",
    "/agent/team-setup/status",
    "/agent/team-setup/report",
    "/agent/actors",
    "/agent/runs/{run_id}",
    "/agent/profile-presets",
    "/agent/model-catalog",
    "/agent/model-catalog/{catalog_key}",
    "/agent/model-bindings",
    "/agent/model-bindings/{binding_id}",
    "/agent/routing-qualification-keys",
    "/agent/routing-qualification-keys/{key}",
    "/agent/routing-calibration-contracts",
    "/agent/routing-calibration-contracts/{key}",
    "/iterations/{iteration_id}/hierarchy-audit",
    "/tasks/migration-diagnostics",
})

# Scopes the stored read services check. An admin reader acts through a transient
# actor that holds these for the one request; its stored scopes are unchanged.
ADMIN_READ_SERVICE_SCOPES = ("planning:read", "assignments:read", "team:read")


def route_template(request) -> str | None:
    """The matched API route's path template below the API prefix, or None.

    The matched route carries its path as declared on its router; every API
    router is included at the API prefix, which the request path must carry.
    """
    from app.config import get_settings
    prefix = get_settings().api_prefix
    path = getattr(request.scope.get("route"), "path", None)
    if path is None or not request.url.path.startswith(prefix + "/"):
        return None
    return path[len(prefix):] if path.startswith(prefix + "/") else path


def admin_read_route(authority, request) -> str | None:
    """The route template when this request is an admin read by the scope, else None.

    Only an agent credential holding admin:read, without the full admin scope,
    sending GET to a listed route qualifies.
    """
    if (authority is None or authority.kind != "agent" or ADMIN_READ_SCOPE not in authority.scopes
            or "admin" in authority.scopes or request.method != "GET"):
        return None
    template = route_template(request)
    return template if template in ADMIN_READ_ROUTES else None


# A field is removed when its name says it holds secret or credential material
# and its value is not a plain flag or count. Names are compared with case,
# underscores and hyphens removed (APIKeys, ssh-key and api_key all match);
# the short words are compared as whole name parts only.
_SECRET_NAME_FRAGMENTS = ("apikey", "privatekey", "accesskey", "secretkey", "signingkey", "sshkey", "sessionkey", "keyhash",
                          "keymaterial", "keyprefix", "token", "secret", "password", "passwd", "passphrase", "credential",
                          "authorization", "cookie", "csrf", "jwt", "bearer", "signature")
_SECRET_NAME_PARTS = frozenset({"pwd", "auth", "otp"})
REDACTED = "[redacted]"
_SECRET_WORD = (r"(?:[a-z0-9]+[_\-])*(?:password|passwd|pwd|passphrase|token|secret|api[_\-]?key|access[_\-]?key|"
                r"private[_\-]?key|auth|credential|signature)s?")
# Values shaped like a credential are replaced wherever they appear, free text
# (run logs, trace messages) included. Each pattern keeps any surrounding text.
_SECRET_VALUES = (
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)"), REDACTED),
    # URL user information: https://user:password@host keeps the host.
    (re.compile(r"(?<=://)[^/\s:@]+:[^/\s@]+@"), REDACTED + "@"),
    # Incoming webhook URLs carry their secret in the path.
    (re.compile(r"https://hooks\.slack\.com/(?:services|workflows|triggers)/[A-Za-z0-9/_\-]+"), REDACTED),
    (re.compile(r"https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/[A-Za-z0-9/_\-]+"), REDACTED),
    # password=..., token: ..., "api_key": "..." keep the name and lose the value.
    (re.compile(r"(?i)\b(" + _SECRET_WORD + r")(\"?\s*[=:]\s*)(\"[^\"]*\"|'[^']*'|[^\s&,;\"']+)"), r"\1\2" + REDACTED),
    (re.compile(
        r"pmag_[A-Za-z0-9_\-]{8,}"
        r"|\bwcpm-[gis]\.[A-Za-z0-9_-]{32,}"
        r"|gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,}"
        r"|sk-[A-Za-z0-9_\-]{16,}|\b[rsp]k_(?:live|test)_[A-Za-z0-9]{8,}|\bwhsec_[A-Za-z0-9]{8,}"
        r"|xox[abprs]-[A-Za-z0-9\-]{8,}"
        r"|\b(?:AKIA|ASIA|AGPA|AIDA|AROA)[A-Z0-9]{16}\b"
        r"|\beyJ[A-Za-z0-9_\-]{5,}\.[A-Za-z0-9_\-]{5,}\.[A-Za-z0-9_\-]*"
        r"|(?i:bearer)\s+[A-Za-z0-9._~+/\-]{8,}=*"
        # Basic credentials are base64: mixed case past the first character tells
        # them from an ordinary word ("Basic dXNlcjpwYXNz", not "Basic settings").
        r"|(?i:basic)\s+(?=[A-Za-z0-9+/]+[A-Z0-9+/=])[A-Za-z0-9+/]{8,}={0,2}"
    ), REDACTED),
)


def secret_field_name(name: str) -> bool:
    compact = re.sub(r"[^a-z0-9]", "", name.lower())
    parts = set(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).lower().replace("-", "_").split("_"))
    return any(fragment in compact for fragment in _SECRET_NAME_FRAGMENTS) or bool(parts & _SECRET_NAME_PARTS)


def redact_text(value: str) -> str:
    for pattern, replacement in _SECRET_VALUES:
        value = pattern.sub(replacement, value)
    return value


def redact_admin_read(value: Any) -> Any:
    """Return the payload without secret or credential material.

    Fields named as keys, tokens, secrets, passwords or credential delivery are
    dropped unless they hold only a flag, a count or nothing (``api_key_set``
    stays, ``api_key`` goes); a secret-named field holding an object or a list
    goes whole. Strings shaped like a credential are replaced wherever they
    appear.
    """
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if isinstance(key, str) and secret_field_name(key) and not (item is None or isinstance(item, (bool, int, float))):
                continue
            result[key] = redact_admin_read(item)
        return result
    if isinstance(value, list):
        return [redact_admin_read(item) for item in value]
    if isinstance(value, str):
        return redact_text(value)
    return value


def _admin_read_request(scope: Scope) -> bool:
    authority = scope.get("state", {}).get("authority")
    return bool(getattr(authority, "admin_read", False))


class AdminReadRedactionMiddleware:
    """Pass every admin:read response through ``redact_admin_read``.

    Only requests that the authority check marked as admin reads are buffered;
    every other response streams through untouched. A marked response that is
    not JSON is withheld rather than sent unredacted.
    """

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        scope.setdefault("state", {})
        start: Message | None = None
        chunks: list[bytes] = []

        async def capture(message: Message) -> None:
            nonlocal start
            if message["type"] == "http.response.start":
                if not _admin_read_request(scope):
                    await send(message)
                    return
                start = message
                return
            if start is None or message["type"] != "http.response.body":
                await send(message)
                return
            chunks.append(message.get("body", b""))
            if message.get("more_body", False):
                return
            await self._send_redacted(start, b"".join(chunks), send)

        await self.app(scope, receive, capture)

    @staticmethod
    async def _send_redacted(start: Message, body: bytes, send: Send) -> None:
        headers = [(name, value) for name, value in start.get("headers", []) if name.lower() != b"content-length"]
        content_type = next((value for name, value in headers if name.lower() == b"content-type"), b"")
        status = start["status"]
        try:
            if not body:
                payload = b""
            elif content_type.startswith(b"application/json"):
                payload = json.dumps(redact_admin_read(json.loads(body)), separators=(",", ":")).encode()
            else:
                raise ValueError("not JSON")
        except ValueError:
            status = 500
            headers = [(name, value) for name, value in headers if name.lower() != b"content-type"]
            headers.append((b"content-type", b"application/json"))
            payload = json.dumps({"detail": {"code": "admin_read_unavailable",
                                             "message": "This response cannot be shared with an admin reader."}}).encode()
        headers.append((b"content-length", str(len(payload)).encode()))
        await send({**start, "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": payload, "more_body": False})


def record_admin_read_grant(db, actor_id: int, previous_scopes, scopes) -> None:
    """Audit a grant or revocation of admin:read on one actor, if this change is one.

    The grant is read from the actor on every request, so it takes effect on the
    actor's next request.
    """
    had, has = ADMIN_READ_SCOPE in set(previous_scopes), ADMIN_READ_SCOPE in set(scopes)
    if had == has:
        return
    from uuid import uuid4
    from app.models.identity import CommandAudit
    authority = db.info.get("authority")
    db.add(CommandAudit(
        principal_id=authority.principal_id if authority is not None else None,
        action=ADMIN_READ_GRANTED_ACTION if has else ADMIN_READ_REVOKED_ACTION,
        source=authority.source if authority is not None else "operator",
        correlation_id=authority.correlation_id if authority is not None else uuid4().hex,
        reason=authority.reason if authority is not None else None,
        details={"actor_id": actor_id, "previous_scopes": sorted(previous_scopes), "scopes": sorted(scopes)},
    ))


async def record_admin_read(db, authority, route: str, method: str = "GET") -> None:
    """Audit one admin read by route template (never query values); REST and MCP share it."""
    from app.authority import internal_authority
    from app.models.identity import CommandAudit
    details = {"actor_id": authority.actor_id, "method": method, "route": route}
    if authority.session_id is not None:
        # Read through the agent's read-only admin browser session rather than its key.
        details["session_id"] = authority.session_id
    with internal_authority(db):
        db.add(CommandAudit(principal_id=authority.principal_id, action=ADMIN_READ_AUDIT_ACTION, source=authority.source,
                            correlation_id=authority.correlation_id, details=details))
        await db.flush()
