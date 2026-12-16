"""Send an HTTP request as a given authority without hand-patching the identity resolver.

Interface::

    import pytest
    from tests.support.authority import as_authority, http_authority_override  # noqa: F401

    @pytest.mark.usefixtures("http_authority_override")
    async def test_something(client):
        viewer = as_authority(client, "human", project_roles={project_id: "viewer"})
        agent = as_authority(client, "agent", scopes={"tasks:read"}, project_roles={project_id: "manager"})
        assert (await viewer.post("/api/tasks", json=body)).status_code == 403
        assert (await agent.get(f"/api/tasks/{task_id}")).status_code == 200
        response = await client.get("/api/tasks", headers=viewer.headers)  # the same, by hand

    http_authority_override (fixture)
        Replaces ``app.http_authority.resolve_http_identity`` for the test with a
        resolver keyed by the ``X-Test-Authority`` header. A request carrying the
        header resolves to the authority registered under its value; a request
        without it goes to the real resolver, so a credential test in the same
        module keeps sending real headers. An unknown header value raises
        ``LookupError`` (a test bug, not a refusal). Registrations end with the
        test.

    as_authority(client, kind="human", *, scopes=(), project_roles=None,
                 workspace_role=None, principal_id=None, agent_key=None,
                 **fields) -> AuthorityClient
        Builds a real ``app.authority.Authority`` (``project_roles`` becomes its
        ``projects``, ``scopes`` a frozenset, ``fields`` any other Authority field
        such as ``profile_id``, ``read_only`` or ``local``) and registers it. Pass
        an existing ``Authority`` as ``kind`` to send that one unchanged; the other
        Authority arguments must then be left out. ``agent_key``, for an agent
        authority only, is a real agent key the wrapper also sends as
        ``X-Agent-API-Key``, so a route that authenticates the key in a
        dependency (``get_agent_actor``) reaches the actor and its own service
        checks. Raises ``RuntimeError`` when the fixture is not active.

    await mint_agent_key(db, actor_id) -> str
        Gives an existing ``AgentActor`` a new key the way the delivery scenario
        does: stores its hash on the actor, replacing the actor's current key,
        commits the session and returns the plain key for ``agent_key``. Raises
        ``LookupError`` for an unknown actor.

    AuthorityClient
        Wraps ``client`` (any ``httpx.AsyncClient`` on the app) and adds the
        header, and the agent key when one was given, to each call: ``request``,
        ``get``, ``head``, ``options``, ``post``, ``put``, ``patch`` and
        ``delete`` take the same arguments as the client's methods.
        ``authority`` is the registered Authority and ``headers`` the headers to
        pass by hand. Several wrappers share one client, so a test switches
        authority per call.

What the helper bypasses: everything ``resolve_http_identity`` does to turn
credentials into an authority. No API key, admin key, session cookie or bearer
token is parsed or looked up; the principal, agent actor and session rows are
not read, so a disabled principal or a revoked membership does not apply, and
the project roles are the ones passed here, not the memberships in the database.
The cookie CSRF and origin check, the conflicting-credentials check, the
trusted-local fallback, the agent admin session context and admin key usage
recording do not run. As in the real resolver, ``X-Command-Reason``,
``X-Review-Override`` and ``X-Correlation-ID`` still set ``reason``,
``review_override`` and ``correlation_id``.

What still runs unchanged: every check after identity resolution in
``enforce_http_authority`` (read-only credentials, agent scopes, admin reads,
step-up for sensitive admin writes), route dependencies such as
``require_workspace_admin``, ``Authority.allows`` and the domain and ORM
authorization on ``db.info["authority"]``. ``/auth/me`` and the other identity
routes that import the resolver by name are not affected. A test of credential
handling itself must send real credentials and not use this helper.

With ``agent_key``, the request authority is still the registered one, not the
actor the key belongs to: the key only reaches dependencies that read
``X-Agent-API-Key`` themselves. Those authenticate the key for real (an unknown,
disabled or inactive actor is refused) and the service checks that follow use
the actor's own stored scopes, which the ``scopes`` given here do not change.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import replace
from typing import Any
from uuid import uuid4

import httpx
import pytest

from app import http_authority
from app.authority import Authority
from app.models.agent import AgentActor
from app.services.agent_service import hash_api_key

TEST_AUTHORITY_HEADER = "X-Test-Authority"
"""The request header whose value names a registered test authority."""
AGENT_KEY_HEADER = "X-Agent-API-Key"

_registered: dict[str, Authority] = {}


async def _resolve_test_authority(request, db, **options):
    key = request.headers.get(TEST_AUTHORITY_HEADER)
    if key is None:
        return await _real_resolver(request, db, **options)
    authority = _registered.get(key)
    if authority is None:
        raise LookupError(f"no test authority is registered under {TEST_AUTHORITY_HEADER}: {key}")
    # The request headers the real resolver applies to every authority it returns.
    reason = request.headers.get("X-Command-Reason")
    return replace(authority, reason=reason[:2000] if reason else None,
                   review_override=request.headers.get("X-Review-Override") == "true",
                   correlation_id=request.headers.get("X-Correlation-ID", authority.correlation_id)[:128])


_real_resolver = http_authority.resolve_http_identity


@pytest.fixture
def http_authority_override(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Resolve requests carrying the test authority header to their registered authority."""
    monkeypatch.setattr(http_authority, "resolve_http_identity", _resolve_test_authority)
    try:
        yield
    finally:
        _registered.clear()


class AuthorityClient:
    """A client wrapper that sends every request as one registered authority."""

    def __init__(self, client: httpx.AsyncClient, authority: Authority, key: str, agent_key: str | None = None):
        self.client = client
        self.authority = authority
        self.headers = {TEST_AUTHORITY_HEADER: key}
        if agent_key is not None:
            self.headers[AGENT_KEY_HEADER] = agent_key

    async def request(self, method: str, url: str, *, headers: Mapping[str, str] | None = None,
                      **kwargs: Any) -> httpx.Response:
        return await self.client.request(method, url, headers={**(headers or {}), **self.headers}, **kwargs)

    async def get(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("GET", url, **kwargs)

    async def head(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("HEAD", url, **kwargs)

    async def options(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("OPTIONS", url, **kwargs)

    async def post(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("POST", url, **kwargs)

    async def put(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("PUT", url, **kwargs)

    async def patch(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("PATCH", url, **kwargs)

    async def delete(self, url: str, **kwargs: Any) -> httpx.Response:
        return await self.request("DELETE", url, **kwargs)


def as_authority(client: httpx.AsyncClient, kind: str | Authority = "human", *, scopes: Iterable[str] = (),
                 project_roles: Mapping[int, str] | None = None, workspace_role: str | None = None,
                 principal_id: int | None = None, agent_key: str | None = None, **fields: Any) -> AuthorityClient:
    """Wrap ``client`` so its requests resolve to this authority; see the module docstring."""
    if http_authority.resolve_http_identity is not _resolve_test_authority:
        raise RuntimeError("as_authority needs the http_authority_override fixture in this test")
    if isinstance(kind, Authority):
        if scopes or project_roles is not None or workspace_role is not None or principal_id is not None or fields:
            raise TypeError("pass either an Authority or the fields to build one, not both")
        authority = kind
    else:
        authority = Authority(principal_id, kind, workspace_role=workspace_role, projects=dict(project_roles or {}),
                              scopes=frozenset(scopes), **fields)
    if agent_key is not None and authority.kind != "agent":
        raise TypeError("agent_key is for an agent authority")
    key = uuid4().hex
    _registered[key] = authority
    return AuthorityClient(client, authority, key, agent_key)


async def mint_agent_key(db: Any, actor_id: int) -> str:
    """Give an existing agent actor a new key and return it; see the module docstring."""
    actor = await db.get(AgentActor, actor_id)
    if actor is None:
        raise LookupError(f"no agent actor {actor_id}")
    key = f"test-agent-key-{uuid4().hex}"
    actor.api_key_hash = hash_api_key(key)
    await db.commit()
    return key
