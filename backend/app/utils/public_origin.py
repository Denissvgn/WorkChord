"""The external origin that client-facing links are generated against."""
from __future__ import annotations

from urllib.parse import urlsplit

from starlette.requests import Request

from app.config import get_settings


def configured_public_origin() -> str | None:
    """Return ``scheme://host[:port]`` from ``PUBLIC_BASE_URL``, or None when unset or unusable."""
    raw = (get_settings().public_base_url or "").strip()
    if not raw:
        return None
    try:
        parsed = urlsplit(raw)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        return None
    if parsed.scheme not in {"http", "https"} or not hostname or parsed.username or parsed.password:
        return None
    host = f"[{hostname}]" if ":" in hostname else hostname
    return f"{parsed.scheme}://{host}" + (f":{port}" if port is not None else "")


def external_server_url(request: Request) -> str:
    """The origin clients should use to reach this server.

    Behind a TLS gateway the backend sees plain HTTP and an internal peer, so the
    request URL would advertise the wrong scheme. A configured ``PUBLIC_BASE_URL``
    wins; without one the request's own origin is the fallback.
    """
    return configured_public_origin() or str(request.base_url).rstrip("/")
