# authority Module

**Path:** `backend/tests/support/authority.py`

## Description

Send an HTTP request as a given authority without hand-patching the identity resolver.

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

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `http_authority` |
| `app.authority` | `Authority` |
| `app.models.agent` | `AgentActor` |
| `app.services.agent_service` | `hash_api_key` |
| `collections.abc` | `Iterable`, `Iterator`, `Mapping` |
| `dataclasses` | `replace` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `typing` | `Any` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/http_authority.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/services/agent_service.py"]
    n4["backend/tests/support/authority.py"]
    n5["backend/tests/test_agent_write_route_authority.py"]
    n6["backend/tests/test_quota_observation.py"]
    n7["backend/tests/test_quota_planning.py"]
    n8["backend/tests/test_release_move_archive.py"]
    n9["backend/tests/test_support_authority.py"]
    n10["backend/tests/test_time_entries.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n3 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n4
    n6 --> n0
    n6 --> n2
    n6 --> n4
    n6 --> n7
    n7 --> n0
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n8 --> n0
    n8 --> n2
    n8 --> n4
    n9 --> n2
    n9 --> n4
    n10 --> n0
    n10 --> n4
    click n0 "../modules/app_authority.md"
    click n1 "../modules/http_authority.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/support_authority.md"
    click n5 "../modules/test_agent_write_route_authority.md"
    click n6 "../modules/test_quota_observation.md"
    click n7 "../modules/test_quota_planning.md"
    click n8 "../modules/test_release_move_archive.md"
    click n9 "../modules/test_support_authority.md"
    click n10 "../modules/test_time_entries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_agent_write_route_authority](../modules/test_agent_write_route_authority.md) |
| Inbound | [test_quota_observation](../modules/test_quota_observation.md) |
| Inbound | [test_quota_planning](../modules/test_quota_planning.md) |
| Inbound | [test_release_move_archive](../modules/test_release_move_archive.md) |
| Inbound | [test_support_authority](../modules/test_support_authority.md) |
| Inbound | [test_time_entries](../modules/test_time_entries.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [http_authority](../modules/http_authority.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [agent_service](../modules/agent_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AuthorityClient](../entities/AuthorityClient.md) | 128 | — | A client wrapper that sends every request as one registered authority. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_resolve_test_authority` | *(async)* `(request, db, **options)` | — | — |
| `http_authority_override` | `(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]` | `@pytest.fixture` | Resolve requests carrying the test authority header to their registered authority. |
| `as_authority` | `(client: httpx.AsyncClient, kind: str \| Authority = 'human', *, scopes: Iterable[str] = (), project_roles: Mapping[int, str] \| None = None, workspace_role: str \| None = None, principal_id: int \| None = None, agent_key: str \| None = None, **fields: Any) -> AuthorityClient` | — | Wrap ``client`` so its requests resolve to this authority; see the module docstring. |
| `mint_agent_key` | *(async)* `(db: Any, actor_id: int) -> str` | — | Give an existing agent actor a new key and return it; see the module docstring. |
