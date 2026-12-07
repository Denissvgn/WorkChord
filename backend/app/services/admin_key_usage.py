"""Record when the static admin key is used and what kind of client used it.

The static key stays the break-glass and automation credential. Its use is
made visible to workspace admins: the time of the last request made with it
and the kind of client, derived from the User-Agent. The key value and the
full User-Agent are never stored or logged.
"""

from datetime import timedelta

from app.authority import internal_authority
from app.config import get_settings
from app.models.identity import WorkspaceAuthorityState
from app.utils.time import as_utc, utc_now


ADMIN_KEY_CLIENT_KINDS = ("cli", "script", "browser", "other")
# A use is written at most once a minute, unless the kind of client changed.
ADMIN_KEY_USE_WRITE_INTERVAL = timedelta(seconds=60)


def admin_key_client_kind(user_agent):
    """Classify the client from its User-Agent: cli, script, browser or other."""
    agent = (user_agent or "").strip().lower()
    if agent.startswith("python-httpx") or "workchord" in agent:
        return "cli"
    if agent.startswith(("curl/", "wget/")):
        return "script"
    if agent.startswith("mozilla/"):
        return "browser"
    return "other"


def admin_key_use_due(state, kind, now):
    last = state.admin_key_last_used_at
    return (last is None or state.admin_key_last_client != kind
            or now - as_utc(last) >= ADMIN_KEY_USE_WRITE_INTERVAL)


async def record_admin_key_use(db, user_agent):
    """Note a request made with a valid static key, throttled.

    Called while the request's credentials are resolved, before the request
    changes anything, and committed at once so the record stands even when the
    request itself is later refused. Nothing is written while a deployment
    write fence is active.
    """
    if get_settings().maintenance_mode != "off":
        return
    kind, now = admin_key_client_kind(user_agent), utc_now()
    with internal_authority(db):
        state = await db.get(WorkspaceAuthorityState, 1)
        if state is None or not admin_key_use_due(state, kind, now):
            return
        state.admin_key_last_used_at, state.admin_key_last_client = now, kind
        await db.commit()


async def admin_key_usage(db):
    """What an admin may read about the key: whether it is set and its last use."""
    with internal_authority(db):
        state = await db.get(WorkspaceAuthorityState, 1)
    return {"configured": bool(get_settings().workchord_admin_api_key),
            "last_used_at": state.admin_key_last_used_at if state else None,
            "last_client": state.admin_key_last_client if state else None}
