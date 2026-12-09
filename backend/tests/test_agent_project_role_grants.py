"""An agent key changes project roles only for other principals and only within its own role on the project."""

import httpx
import pytest
import pytest_asyncio
from sqlalchemy import func, select

from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor
from app.models.identity import CommandAudit, Principal, ProjectMembership, WorkspaceAuthorityState
from app.services.agent_service import hash_api_key
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)

ADMIN_KEY = "managed-operator-fixture"
GRANTER_KEY = "project-role-granter-key"
REASON = "Approved team membership"


def client(token=None, **headers):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                             cookies={"workchord_session": token} if token else {}, headers=headers)


async def add_granter(factory, project_id, role, scopes='["planning:write", "tasks:write"]'):
    """A PM agent with planning:write and the given role on the project (or none); returns its principal ID."""
    async with factory() as db:
        actor = AgentActor(name="project-role-granter", display_name="Project Role Granter", role="pm",
                           api_key_hash=hash_api_key(GRANTER_KEY), scopes=scopes, enabled=True)
        db.add(actor)
        await db.flush()
        principal = Principal(kind="agent", display_name=actor.display_name, agent_actor_id=actor.id)
        db.add(principal)
        await db.flush()
        if role is not None:
            db.add(ProjectMembership(principal_id=principal.id, project_id=project_id, role=role))
        await db.commit()
        return principal.id


async def add_agent_principal(factory, actor_id):
    async with factory() as db:
        principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == actor_id))
        if principal is None:
            principal = Principal(kind="agent", display_name=f"Agent {actor_id}", agent_actor_id=actor_id)
            db.add(principal)
            await db.commit()
        return principal.id


async def role_of(factory, project_id, principal_id):
    async with factory() as db:
        membership = await db.get(ProjectMembership, (principal_id, project_id))
        return None if membership is None else membership.role


async def audit_count(factory):
    async with factory() as db:
        return await db.scalar(select(func.count()).select_from(CommandAudit)
                               .where(CommandAudit.action == "project_membership_changed"))


async def put_role(caller, project_id, principal_id, role):
    return await caller.put(f"/api/auth/project-members/{project_id}/{principal_id}", json={"role": role, "reason": REASON})


def assert_refused(response, code):
    assert response.status_code == 403, response.text
    detail = response.json()["detail"]
    assert detail["code"] == code
    step = detail["next_step"]
    assert step["authority"] == "workspace_owner_or_operator"
    assert step["commands"] == {"rest": "PUT /api/auth/project-members/{project_id}/{principal_id}"}


@pytest_asyncio.fixture
async def local_store(delivery_store, monkeypatch):
    factory, scenario, _ = delivery_store
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", ADMIN_KEY)
    get_settings.cache_clear()
    async with factory() as db:
        if await db.get(WorkspaceAuthorityState, 1) is None:
            system = Principal(kind="system", display_name="Operator API")
            db.add(system)
            await db.flush()
            db.add(WorkspaceAuthorityState(id=1, operator_principal_id=system.id))
            await db.commit()
    try:
        yield factory, scenario
    finally:
        get_settings.cache_clear()


@pytest.mark.parametrize("own_role", ["manager", "executor", None])
async def test_an_agent_never_grants_or_revokes_its_own_project_role(local_store, own_role):
    factory, scenario = local_store
    project = scenario.projects[0]
    granter = await add_granter(factory, project, own_role)
    before = await audit_count(factory)
    async with client(**{"X-Agent-API-Key": GRANTER_KEY}) as agent:
        for role in ("manager", own_role or "viewer", None):
            assert_refused(await put_role(agent, project, granter, role), "project_role_self_change")
    assert await role_of(factory, project, granter) == own_role
    assert await audit_count(factory) == before


async def test_a_manager_agent_grants_and_revokes_the_roles_of_other_agents(local_store):
    factory, scenario = local_store
    project = scenario.projects[0]
    await add_granter(factory, project, "manager")
    worker = await add_agent_principal(factory, scenario.actors[0])
    before = await audit_count(factory)
    async with client(**{"X-Agent-API-Key": GRANTER_KEY}) as agent:
        for role in ("viewer", "editor", "executor", "reviewer"):
            granted = await put_role(agent, project, worker, role)
            assert granted.status_code == 200, granted.text
            assert await role_of(factory, project, worker) == role
        revoked = await put_role(agent, project, worker, None)
        assert revoked.status_code == 200, revoked.text
    assert await role_of(factory, project, worker) is None
    assert await audit_count(factory) == before + 5


@pytest.mark.parametrize(("own_role", "allowed"), [("executor", "executor"), ("reviewer", "reviewer"), ("editor", "editor"),
                                                   ("viewer", "viewer"), (None, None)])
async def test_an_agent_below_manager_grants_only_its_own_role(local_store, own_role, allowed):
    factory, scenario = local_store
    project = scenario.projects[0]
    await add_granter(factory, project, own_role)
    worker = await add_agent_principal(factory, scenario.actors[0])
    before = await audit_count(factory)
    async with client(**{"X-Agent-API-Key": GRANTER_KEY}) as agent:
        for role in ("viewer", "editor", "executor", "reviewer", "manager"):
            if role == allowed:
                continue
            refused = await put_role(agent, project, worker, role)
            assert_refused(refused, "project_role_above_own")
            assert refused.json()["detail"]["own_role"] == own_role
        assert await role_of(factory, project, worker) is None
        assert await audit_count(factory) == before
        if allowed is not None:
            granted = await put_role(agent, project, worker, allowed)
            assert granted.status_code == 200, granted.text
            assert await role_of(factory, project, worker) == allowed
            assert await audit_count(factory) == before + 1


async def test_an_agent_cannot_change_or_revoke_a_role_beyond_its_own(local_store):
    factory, scenario = local_store
    project = scenario.projects[0]
    await add_granter(factory, project, "executor")
    worker = await add_agent_principal(factory, scenario.actors[0])
    async with factory() as db:
        db.add(ProjectMembership(principal_id=worker, project_id=project, role="manager"))
        await db.commit()
    before = await audit_count(factory)
    async with client(**{"X-Agent-API-Key": GRANTER_KEY}) as agent:
        for role in ("executor", None):
            assert_refused(await put_role(agent, project, worker, role), "project_role_above_own")
    assert await role_of(factory, project, worker) == "manager"
    assert await audit_count(factory) == before


async def test_a_role_on_another_project_admits_nothing(local_store):
    factory, scenario = local_store
    await add_granter(factory, scenario.projects[1], "manager")
    worker = await add_agent_principal(factory, scenario.actors[0])
    async with client(**{"X-Agent-API-Key": GRANTER_KEY}) as agent:
        assert_refused(await put_role(agent, scenario.projects[0], worker, "viewer"), "project_role_above_own")
    assert await role_of(factory, scenario.projects[0], worker) is None


async def test_operators_and_the_admin_key_grant_any_role_as_before(local_store):
    factory, scenario = local_store
    project = scenario.projects[0]
    granter = await add_granter(factory, project, None, scopes='["admin"]')
    before = await audit_count(factory)
    # A trusted-local admin agent is an operator: it is not limited, even for its own principal.
    async with client(**{"X-Agent-API-Key": GRANTER_KEY}) as operator_agent:
        granted = await put_role(operator_agent, project, granter, "manager")
        assert granted.status_code == 200, granted.text
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as admin:
        revoked = await put_role(admin, project, granter, None)
        assert revoked.status_code == 200, revoked.text
    # The local browser is the person at the machine.
    async with client() as browser:
        granted = await put_role(browser, project, granter, "manager")
        assert granted.status_code == 200, granted.text
    assert await role_of(factory, project, granter) == "manager"
    assert await audit_count(factory) == before + 3


async def test_on_a_managed_workspace_a_manager_agent_grants_others_and_people_keep_their_rights(managed_store):
    factory, scenario, tokens, people = managed_store
    project = scenario.projects[0]
    granter = await add_granter(factory, project, "manager")
    worker = await add_agent_principal(factory, scenario.actors[0])
    async with client(**{"X-Agent-API-Key": GRANTER_KEY}) as agent:
        granted = await put_role(agent, project, worker, "reviewer")
        assert granted.status_code == 200, granted.text
        assert_refused(await put_role(agent, project, granter, None), "project_role_self_change")
    assert await role_of(factory, project, granter) == "manager"
    # A person who manages the project grants any role, their own included, as before.
    async with factory() as db:
        (await db.get(ProjectMembership, (people[0], project))).role = "manager"
        await db.commit()
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0", "Origin": "https://test"}) as person:
        assert (await put_role(person, project, worker, "manager")).status_code == 200
        assert (await put_role(person, project, people[0], "manager")).status_code == 200
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as admin:
        assert (await put_role(admin, project, granter, "viewer")).status_code == 200
    assert await role_of(factory, project, worker) == "manager"
    assert await role_of(factory, project, granter) == "viewer"
