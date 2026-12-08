"""Read-only settings for people without the admin key.

Workspace members and trusted-local sessions may read the settings that explain
how the workspace behaves. Every change needs a workspace admin. Values that
are not secrets but are still sensitive are withheld from these readers:
endpoint URLs are reduced to their host, and the mail host and login, webhook
header values, and delivery response bodies and errors are left out. Secrets
are never returned to anyone; responses only say whether one is set.
"""

from urllib.parse import urlsplit

from fastapi import Request

READABLE_SETTINGS_PATHS = frozenset({
    "/system-settings", "/email-settings", "/scheduling-rules",
    "/outbound-webhooks/targets", "/outbound-webhooks/deliveries", "/github/status-automation-rules",
})


def settings_reader(authority) -> bool:
    """Who may read settings without the admin key: a workspace member, or any trusted-local
    credential, an agent key included, as these are workspace-wide reads."""
    return authority is not None and (authority.local or authority.kind == "human" and authority.workspace_role is not None)


def withholds(authority) -> bool:
    """Whether a settings response must leave out sensitive values."""
    return authority is None or not authority.operator


def host_only(url: str | None) -> str:
    try:
        return urlsplit(url or "").hostname or ""
    except ValueError:
        return ""


async def require_settings_access(request: Request) -> None:
    """Let settings readers read; every other request needs a workspace admin."""
    if request.method in {"GET", "HEAD"} and settings_reader(getattr(request.state, "authority", None)):
        return
    from app.http_authority import require_workspace_admin
    await require_workspace_admin(request)


def redact_system_settings(response):
    response.llm.api_url = host_only(response.llm.api_url)
    response.github.api_url = host_only(response.github.api_url)
    response.redacted_fields = ["llm.api_url", "github.api_url"]
    return response


def redact_email_settings(response):
    return response.model_copy(update={"smtp_host": "", "smtp_user": "", "redacted_fields": ["smtp_host", "smtp_user"]})


def redact_webhook_target(response):
    return response.model_copy(update={"url": host_only(response.url), "headers_json": {name: "" for name in response.headers_json},
                                       "redacted_fields": ["url", "headers_json"]})


def redact_webhook_delivery(response):
    return response.model_copy(update={"target_url": host_only(response.target_url), "last_error": None, "last_response_body": None,
                                       "event": response.event.model_copy(update={"payload_json": {}}),
                                       "redacted_fields": ["target_url", "last_error", "last_response_body", "event.payload_json"]})
