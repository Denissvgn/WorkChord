"""An agent key without a project role is told why it sees nothing; one with a role sees no notice.

On a managed workspace an agent reads only the projects its principal holds a role in.
The server reports a missing role on the agent's identity and team status reads, on
every REST response and on its refusals, lists such agents on the roster, and never
grants a role by itself.
"""

import json

import pytest
from mcp.server.fastmcp.exceptions import ToolError
from sqlalchemy import func, select

from app import mcp_server
from app.utils.not_found import NotFoundError
from app.authority import Authority, AuthorityError
from app.config import get_settings
from app.models.agent import AgentActor
from app.models.identity import Principal, ProjectMembership
from app.project_access import NOTICE_HEADER, actor_project_access, project_access_notice
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import client, managed_store  # noqa: F401  (fixture)

ADMIN_KEY = "managed-operator-fixture"


def keys(scenario):
    """The worker holds an executor role in the first project; the verifier holds none."""
    return {"with_role": scenario.actor_keys[0], "without_role": scenario.actor_keys[1]}


async def principal_of(factory, actor_id):
    async with factory() as db:
        return await db.scalar(select(Principal.id).where(Principal.agent_actor_id == actor_id))


def assert_notice(notice, principal_id):
    assert notice["code"] == "no_project_membership"
    assert notice["principal_id"] == principal_id
    step = notice["next_step"]
    assert (step["kind"], step["authority"]) == ("ask_for_project_role", "workspace_owner_operator_or_project_manager")
    assert step["commands"] == {"rest": "PUT /api/auth/project-members/{project_id}/{principal_id}"}
    assert "never grants" in step["message"]


def test_only_a_managed_agent_without_a_project_role_is_marked():
    assert Authority(7, "agent", actor_id=3).no_membership
    assert Authority(7, "agent", actor_id=3, workspace_role="member").no_membership
    assert not Authority(7, "agent", actor_id=3, projects={1: "viewer"}).no_membership
    assert not Authority(7, "agent", actor_id=3, workspace_role="operator").no_membership
    # A trusted-local agent reads the whole workspace.
    assert not Authority(7, "agent", actor_id=3, local=True).no_membership
    # An admin:read request reads like an admin for that request.
    assert not Authority(7, "agent", actor_id=3, admin_read=True).no_membership
    assert not Authority(5, "human").no_membership
    assert project_access_notice(None) is None
    assert project_access_notice(Authority(5, "human")) is None


async def test_me_and_capabilities_give_the_reason_and_next_step_only_without_a_role(managed_store):
    factory, scenario, _, _ = managed_store
    agents = keys(scenario)
    async with client(**{"X-Agent-API-Key": agents["without_role"]}) as bare:
        me = await bare.get("/api/auth/me")
        capabilities = await bare.get("/api/agent/capabilities")
    assert me.status_code == 200 and capabilities.status_code == 200, (me.text, capabilities.text)
    principal_id = await principal_of(factory, scenario.actors[1])
    assert me.json()["projects"] == {}
    assert_notice(me.json()["access_notice"], principal_id)
    assert_notice(capabilities.json()["access_notice"], principal_id)
    assert me.headers[NOTICE_HEADER] == capabilities.headers[NOTICE_HEADER] == "no_project_membership"

    async with client(**{"X-Agent-API-Key": agents["with_role"]}) as member:
        me = await member.get("/api/auth/me")
        capabilities = await member.get("/api/agent/capabilities")
    assert me.json()["access_notice"] is None and capabilities.json()["access_notice"] is None
    assert NOTICE_HEADER not in me.headers and NOTICE_HEADER not in capabilities.headers


async def test_empty_reads_carry_the_header_and_refusals_carry_the_reason(managed_store):
    factory, scenario, _, _ = managed_store
    agents = keys(scenario)
    task_path = f"/api/tasks/{scenario.tasks['active']}"
    async with client(**{"X-Agent-API-Key": agents["without_role"]}) as bare:
        projects = await bare.get("/api/projects")
        task = await bare.get(task_path)
    assert projects.status_code == 200 and projects.json() == []
    assert projects.headers[NOTICE_HEADER] == "no_project_membership"
    assert task.status_code in {403, 404}, task.text
    assert task.headers[NOTICE_HEADER] == "no_project_membership"
    body = task.json()
    assert "detail" in body
    assert_notice(body["access_notice"], await principal_of(factory, scenario.actors[1]))
    assert int(task.headers["content-length"]) == len(task.content)

    async with client(**{"X-Agent-API-Key": agents["with_role"]}) as member:
        projects = await member.get("/api/projects")
        task = await member.get(task_path)
    assert projects.status_code == 200 and projects.json()
    assert task.status_code == 200, task.text
    assert NOTICE_HEADER not in projects.headers and NOTICE_HEADER not in task.headers


async def test_a_role_ends_the_notice_and_the_server_grants_none_itself(managed_store):
    factory, scenario, _, _ = managed_store
    key = keys(scenario)["without_role"]
    async with client(**{"X-Agent-API-Key": key}) as bare:
        assert (await bare.get("/api/auth/me")).json()["access_notice"] is not None
    principal_id = await principal_of(factory, scenario.actors[1])
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(ProjectMembership)
                               .where(ProjectMembership.principal_id == principal_id)) == 0
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as operator:
        granted = await operator.put(f"/api/auth/project-members/{scenario.projects[0]}/{principal_id}",
                                     json={"role": "viewer", "reason": "Agent needs to read its project"})
        assert granted.status_code == 200, granted.text
    async with client(**{"X-Agent-API-Key": key}) as member:
        me = await member.get("/api/auth/me")
    assert me.json()["access_notice"] is None and NOTICE_HEADER not in me.headers


async def test_team_status_explains_a_missing_role(managed_store):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        for actor_id in scenario.actors:
            (await db.get(AgentActor, actor_id)).scopes = '["tasks:read", "planning:read"]'
        await db.commit()
    agents = keys(scenario)
    async with client(**{"X-Agent-API-Key": agents["without_role"]}) as bare:
        status = await bare.get("/api/agent/team-setup/status")
    assert status.status_code == 200, status.text
    assert_notice(status.json()["access_notice"], await principal_of(factory, scenario.actors[1]))
    async with client(**{"X-Agent-API-Key": agents["with_role"]}) as member:
        status = await member.get("/api/agent/team-setup/status")
    assert status.status_code == 200, status.text
    assert status.json()["access_notice"] is None


async def test_the_roster_says_which_agents_read_no_project(managed_store):
    factory, scenario, _, _ = managed_store
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as operator:
        roster = await operator.get("/api/agent/actors", params={"include_disabled": True})
    assert roster.status_code == 200, roster.text
    access = {row["id"]: row["project_access"] for row in roster.json()}
    worker, verifier = scenario.actors
    # The verifier never signed in, so it has no principal and no role.
    assert access[worker] is True and access[verifier] is False


async def test_every_agent_reads_the_workspace_on_a_trusted_local_one(managed_store, monkeypatch):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        assert await actor_project_access(db, scenario.actors) == {scenario.actors[0]: True, scenario.actors[1]: False}
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
    get_settings.cache_clear()
    async with factory() as db:
        assert await actor_project_access(db, scenario.actors) == dict.fromkeys(scenario.actors, True)
    async with client(**{"X-Agent-API-Key": keys(scenario)["without_role"]}) as local:
        me = await local.get("/api/auth/me")
    assert me.json()["access_notice"] is None and NOTICE_HEADER not in me.headers


@pytest.fixture
def mcp_store(managed_store):
    mcp_server.set_mcp_session_factory(managed_store[0])
    yield managed_store
    mcp_server.reset_mcp_session_factory()


async def call(name, key, **arguments):
    token = mcp_server._http_agent_key.set(key)
    try:
        result = await mcp_server.mcp.call_tool(name, arguments)
    finally:
        mcp_server._http_agent_key.reset(token)
    return result[1] if isinstance(result, tuple) else json.loads(result[0].text)


async def test_mcp_capabilities_and_refusals_carry_the_same_notice(mcp_store):
    factory, scenario, _, _ = mcp_store
    agents = keys(scenario)
    bare = await call("agent_get_capabilities", agents["without_role"])
    principal_id = await principal_of(factory, scenario.actors[1])
    assert_notice(bare["access_notice"], principal_id)
    assert (await call("agent_get_capabilities", agents["with_role"]))["access_notice"] is None

    with pytest.raises(ToolError) as refused:
        await call("agent_get_task_actions", agents["without_role"], task_id=scenario.tasks["active"])
    envelope = json.loads(str(refused.value).partition(": ")[2])
    assert envelope["message"] == "Task not found or inaccessible"
    assert_notice(envelope["access_notice"], principal_id)
    actions = await call("agent_get_task_actions", agents["with_role"], task_id=scenario.tasks["active"])
    assert "access_notice" not in actions


async def test_a_missing_task_is_reported_as_not_found_over_mcp(mcp_store):
    factory, scenario, _, _ = mcp_store
    agents = keys(scenario)
    await call("agent_get_capabilities", agents["without_role"])  # registers the agent's principal
    absent = 987654
    for name, notified in (("with_role", False), ("without_role", True)):
        with pytest.raises(ToolError) as refused:
            await call("agent_get_task_actions", agents[name], task_id=absent)
        envelope = json.loads(str(refused.value).partition(": ")[2])
        assert envelope["code"] == "agent_resource_not_found", (name, envelope)
        assert envelope["code"] != "agent_validation_error"
        if notified:
            assert_notice(envelope["access_notice"], await principal_of(factory, scenario.actors[1]))
        else:
            assert "access_notice" not in envelope


def test_a_refusal_unrelated_to_reading_keeps_its_envelope():
    notice = project_access_notice(Authority(7, "agent", actor_id=3))
    conflict = AuthorityError("conflicting_credentials", "Use one credential.", 401)
    assert json.loads(mcp_server._structured_tool_error(conflict, access_notice=notice)) == conflict.detail()
    unauthenticated = mcp_server.MCPAuthError("Missing key")
    assert "access_notice" not in json.loads(mcp_server._structured_tool_error(unauthenticated, access_notice=notice))
    # Malformed input is refused the same way whatever roles the agent holds.
    malformed = ValueError("expected_evidence_digest must be 64 lowercase hexadecimal characters.")
    assert "access_notice" not in json.loads(mcp_server._structured_tool_error(malformed, access_notice=notice))
    missing = NotFoundError("Task not found or inaccessible")
    reported = json.loads(mcp_server._structured_tool_error(missing, access_notice=notice))
    assert reported["access_notice"] == notice and reported["code"] == "agent_resource_not_found"
    # The type decides: an invalid value is never explained as a missing record, whatever its text says.
    worded_alike = ValueError("Task not found or inaccessible")
    invalid = json.loads(mcp_server._structured_tool_error(worded_alike, access_notice=notice))
    assert invalid == {"code": "agent_validation_error", "message": "Task not found or inaccessible"}
    denied = AuthorityError("resource_unavailable", "Task not found or inaccessible.", 404)
    assert json.loads(mcp_server._structured_tool_error(denied, access_notice=notice))["access_notice"] == notice
    assert "access_notice" not in json.loads(mcp_server._structured_tool_error(denied))


async def set_workspace_language(factory, language):
    from app.services.system_settings_service import RuntimeSettingsService

    async with factory() as db:
        await RuntimeSettingsService(db).set_value("app.ui_language", language)
        await db.commit()


async def test_me_reports_the_workspace_language_to_every_session_and_to_nobody_signed_in(managed_store):
    factory, scenario, tokens, _ = managed_store
    async with client() as anonymous:
        assert (await anonymous.get("/api/auth/me")).json()["ui_language"] == "en"
    await set_workspace_language(factory, "ru")
    async with client() as anonymous, client(tokens[1]) as member, client(**{"X-Agent-API-Key": keys(scenario)["with_role"]}) as agent:
        anonymous_me, member_me, agent_me = [await c.get("/api/auth/me") for c in (anonymous, member, agent)]
    assert member_me.json()["authenticated"] and not member_me.json()["admin"]
    assert anonymous_me.json()["ui_language"] == member_me.json()["ui_language"] == agent_me.json()["ui_language"] == "ru"
    async with client(**{"X-Admin-API-Key": ADMIN_KEY}) as admin:
        assert (await admin.get("/api/auth/me")).json()["ui_language"] == "ru"
