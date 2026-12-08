"""Tell an agent without a project role why it sees nothing, and say which agents have none.

On a managed workspace an agent reads only the projects its principal holds a role
in, so after a workspace switches from trusted-local to managed sign-in every agent
key sees nothing until its principal is given one. The server reports this, on the
agent's identity and team status reads, on each REST response and on its refusals,
and names the next step; it never grants a role by itself.
"""

import json

from sqlalchemy import select
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.authority import internal_authority
from app.config import get_settings
from app.refusal_next_steps import with_next_step

NO_PROJECT_MEMBERSHIP = "no_project_membership"
# Every REST response to such an agent carries this header, an empty list included.
NOTICE_HEADER = "X-WorkChord-Notice"
NOTICE_MESSAGE = ("This agent's principal holds no project role on this server, so its project reads come back empty and"
                  " project resources answer as not found.")
# The refusals an agent without a project role meets on project resources.
EXPLAINED_STATUSES = frozenset({403, 404})


def project_access_notice(authority):
    """The notice for an agent without a project role, with its next step; None for every other caller."""
    if authority is None or not authority.no_membership:
        return None
    return with_next_step({"code": NO_PROJECT_MEMBERSHIP, "message": NOTICE_MESSAGE, "principal_id": authority.principal_id})


def db_project_access_notice(db):
    """The notice for the authority a database session acts under."""
    return project_access_notice(getattr(db, "info", {}).get("authority"))


def with_access_notice(status, authority):
    """A team status read with the caller's notice, when it has one."""
    from app.schemas.project_access import ProjectAccessNotice
    notice = project_access_notice(authority)
    return status if notice is None else status.model_copy(update={"access_notice": ProjectAccessNotice.model_validate(notice)})


async def actor_project_access(db, actor_ids):
    """Whether each agent actor's principal reads any project, by actor id.

    On a trusted-local workspace every agent reads the whole workspace. On a managed
    one an agent reads a project only through a project role of its principal, or
    every project as a workspace owner or operator; an actor that never signed in
    has no principal yet, so no role.
    """
    from app.models.identity import Principal, ProjectMembership, WorkspaceMembership
    actor_ids = list(actor_ids)
    if get_settings().workchord_auth_mode == "trusted_local":
        return dict.fromkeys(actor_ids, True)
    if not actor_ids:
        return {}
    with internal_authority(db):
        principals = dict((await db.execute(
            select(Principal.agent_actor_id, Principal.id).where(Principal.agent_actor_id.in_(actor_ids)))).all())
        reading = set()
        if principals:
            ids = list(principals.values())
            reading.update((await db.scalars(
                select(ProjectMembership.principal_id).where(ProjectMembership.principal_id.in_(ids)))).all())
            reading.update((await db.scalars(select(WorkspaceMembership.principal_id).where(
                WorkspaceMembership.principal_id.in_(ids), WorkspaceMembership.role.in_(("owner", "operator"))))).all())
    return {actor_id: principals.get(actor_id) in reading for actor_id in actor_ids}


class ProjectAccessNoticeMiddleware:
    """Mark each REST response to an agent without a project role, and explain its refusals.

    The authority check leaves the request's authority in the scope state. A response
    to such an agent gets the notice header; a 403 or 404 JSON refusal also gets the
    notice with its next step as ``access_notice``. Every other response streams through.
    """

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        scope.setdefault("state", {})
        held: tuple[Message, dict] | None = None
        chunks: list[bytes] = []

        async def capture(message: Message) -> None:
            nonlocal held
            if message["type"] == "http.response.start":
                notice = project_access_notice(scope["state"].get("authority"))
                if notice is None:
                    await send(message)
                    return
                headers = [*message.get("headers", []), (NOTICE_HEADER.lower().encode(), NO_PROJECT_MEMBERSHIP.encode())]
                message = {**message, "headers": headers}
                content_type = next((value for name, value in headers if name.lower() == b"content-type"), b"")
                if message["status"] in EXPLAINED_STATUSES and content_type.startswith(b"application/json"):
                    held = (message, notice)
                    return
                await send(message)
                return
            if held is None or message["type"] != "http.response.body":
                await send(message)
                return
            chunks.append(message.get("body", b""))
            if message.get("more_body", False):
                return
            await self._send_explained(*held, b"".join(chunks), send)

        await self.app(scope, receive, capture)

    @staticmethod
    async def _send_explained(start: Message, notice: dict, body: bytes, send: Send) -> None:
        try:
            payload = json.loads(body) if body else None
        except ValueError:
            payload = None
        if isinstance(payload, dict) and "access_notice" not in payload:
            body = json.dumps({**payload, "access_notice": notice}, separators=(",", ":")).encode()
        headers = [(name, value) for name, value in start.get("headers", []) if name.lower() != b"content-length"]
        headers.append((b"content-length", str(len(body)).encode()))
        await send({**start, "headers": headers})
        await send({"type": "http.response.body", "body": body, "more_body": False})
