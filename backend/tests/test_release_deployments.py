"""A release keeps a history of its deployments, written over REST and MCP within its project."""

from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError
from sqlalchemy import func, select

from app.authority import Authority, AuthorityError
from app.mcp_agent_tools import list_release_deployments, record_release_deployment
from app.mcp_server import mcp
from app.models.identity import ProjectMembership
from app.models.release import ReleaseDeployment
from app.schemas.release import ReleaseDeploymentCreate
from app.services.agent_service import AgentConflictError
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401

REVISION_A = "a" * 40
REVISION_B = "b" * 40
DIGEST_A = "1" * 64
DIGEST_B = "2" * 64
EARLIER = "2026-11-25T10:00:00Z"
LATER = "2026-11-26T09:30:00Z"


def deployment(**overrides):
    facts = {
        "environment": "staging",
        "source_revision": REVISION_A,
        "deployed_at": EARLIER,
        "downtime_seconds": 42,
        "recovery_point_reference": "pitr:2026-11-25T09:55:00Z",
        "acceptance_decision": "accepted",
        "receipt_digest": DIGEST_A,
    }
    facts.update(overrides)
    return facts


def editor_headers(index):
    return {"X-CSRF-Token": f"csrf-{index}", "Origin": "https://test"}


def agent_authority(project_id, role):
    return Authority(None, "agent", projects={project_id: role}, scopes=frozenset({"planning:write", "tasks:read"}),
                     source="mcp")


async def create_release(tokens, project_id):
    async with client(tokens[0], **editor_headers(0)) as editor:
        created = await editor.post(f"/api/projects/{project_id}/releases", json={"name": "1.0.0", "environment": "free text"})
    assert created.status_code == 201, created.text
    return created.json()["id"]


async def test_rest_and_mcp_deployments_appear_on_the_release_newest_first(managed_store):
    factory, scenario, tokens, _ = managed_store
    project_id = scenario.projects[0]
    release_id = await create_release(tokens, project_id)
    path = f"/api/projects/{project_id}/releases/{release_id}/deployments"

    async with client(tokens[0], **editor_headers(0)) as editor:
        rest = await editor.post(path, json=deployment())
    assert rest.status_code == 201, rest.text
    assert rest.json()["recorded_via"] == "rest"

    async with factory() as db:
        db.info["authority"] = agent_authority(project_id, "editor")
        recorded = await record_release_deployment(db, project_id, release_id, deployment(
            environment="production", source_revision=REVISION_B, deployed_at=LATER, downtime_seconds=None,
            recovery_point_reference=None, receipt_digest=DIGEST_B))
    assert recorded["created"] is True
    assert recorded["deployment"]["recorded_via"] == "mcp"

    async with client(tokens[0]) as reader:
        detail = await reader.get(f"/api/releases/{release_id}")
        listed = await reader.get(path)
    assert detail.status_code == 200, detail.text
    history = detail.json()["deployments"]
    assert listed.json() == history
    assert [(item["environment"], item["deployed_at"]) for item in history] == [
        ("production", "2026-11-26T09:30:00Z"), ("staging", "2026-11-25T10:00:00Z")]
    staging = history[1]
    assert staging["source_revision"] == REVISION_A
    assert staging["downtime_seconds"] == 42
    assert staging["recovery_point_reference"] == "pitr:2026-11-25T09:55:00Z"
    assert staging["acceptance_decision"] == "accepted"
    assert staging["receipt_digest"] == DIGEST_A
    assert staging["project_id"] == project_id and staging["release_id"] == release_id
    # A deployment event never changes the release's own state.
    assert detail.json()["status"] == "planned"
    assert detail.json()["shipped_at"] is None
    assert detail.json()["environment"] == "free text"

    async with factory() as db:
        db.info["authority"] = agent_authority(project_id, "viewer")
        assert await list_release_deployments(db, project_id, release_id) == history


async def test_a_repeated_deployment_is_recorded_once_and_a_distinct_one_is_added(managed_store):
    factory, scenario, tokens, _ = managed_store
    project_id = scenario.projects[0]
    release_id = await create_release(tokens, project_id)
    path = f"/api/projects/{project_id}/releases/{release_id}/deployments"

    async with client(tokens[0], **editor_headers(0)) as editor:
        first = await editor.post(path, json=deployment())
        again = await editor.post(path, json=deployment(deployed_at="2026-11-25T11:00:00+01:00"))
        changed = await editor.post(path, json=deployment(downtime_seconds=43))
        distinct = await editor.post(path, json=deployment(deployed_at=LATER))
    assert first.status_code == 201, first.text
    # The same instant in another offset is the same deployment.
    assert again.status_code == 200, again.text
    assert again.json() == first.json()
    assert changed.status_code == 409, changed.text
    assert distinct.status_code == 201, distinct.text
    assert distinct.json()["id"] != first.json()["id"]

    async with factory() as db:
        db.info["authority"] = agent_authority(project_id, "editor")
        replayed = await record_release_deployment(db, project_id, release_id, deployment())
        assert replayed == {"created": False, "deployment": first.json()}
        with pytest.raises(AgentConflictError):
            await record_release_deployment(db, project_id, release_id, deployment(receipt_digest=DIGEST_B))

    async with factory() as db:
        count = await db.scalar(select(func.count()).select_from(ReleaseDeployment))
    assert count == 2


async def test_callers_without_permission_on_the_owning_project_are_refused(managed_store):
    factory, scenario, tokens, principal_ids = managed_store
    owning, other = scenario.projects[0], scenario.projects[1]
    release_id = await create_release(tokens, owning)

    async with client(tokens[1], **editor_headers(1)) as outsider:
        hidden = await outsider.post(f"/api/projects/{owning}/releases/{release_id}/deployments", json=deployment())
        relabelled = await outsider.post(f"/api/projects/{other}/releases/{release_id}/deployments", json=deployment())
        unreadable = await outsider.get(f"/api/projects/{owning}/releases/{release_id}/deployments")
    assert hidden.status_code == 404, hidden.text
    assert relabelled.status_code == 404, relabelled.text
    assert unreadable.status_code == 404, unreadable.text

    async with factory() as db:
        db.add(ProjectMembership(principal_id=principal_ids[1], project_id=owning, role="viewer"))
        await db.commit()
    async with client(tokens[0], **editor_headers(0)) as editor:
        assert (await editor.post(f"/api/projects/{owning}/releases/{release_id}/deployments",
                                  json=deployment())).status_code == 201
    async with client(tokens[1], **editor_headers(1)) as viewer:
        refused = await viewer.post(f"/api/projects/{owning}/releases/{release_id}/deployments", json=deployment())
        # A replay of a recorded deployment is refused too, not echoed back.
        assert refused.status_code == 403, refused.text
        assert (await viewer.get(f"/api/projects/{owning}/releases/{release_id}/deployments")).status_code == 200

    async with factory() as db:
        db.info["authority"] = agent_authority(other, "editor")
        assert await record_release_deployment(db, owning, release_id, deployment(deployed_at=LATER)) is None
        assert await record_release_deployment(db, other, release_id, deployment(deployed_at=LATER)) is None
    async with factory() as db:
        db.info["authority"] = agent_authority(owning, "viewer")
        with pytest.raises(AuthorityError):
            await record_release_deployment(db, owning, release_id, deployment(deployed_at=LATER))

    async with factory() as db:
        count = await db.scalar(select(func.count()).select_from(ReleaseDeployment))
    assert count == 1


@pytest.mark.parametrize("overrides", [
    {"recovery_point_reference": "/var/lib/workchord/backups/latest.dump"},
    {"recovery_point_reference": "s3://bucket/backups/latest"},
    {"recovery_point_reference": "postgresql://user:pass@db/workchord"},
    {"recovery_point_reference": "backup:token-1234"},
    {"recovery_point_reference": "backup:C:\\backups\\x"},
    {"environment": "../production"},
    {"environment": "/srv/workchord"},
    {"source_revision": "main"},
    {"receipt_digest": "sha256:" + "1" * 64},
    {"receipt_digest": None},
    {"acceptance_decision": "not_run"},
    {"acceptance_decision": "shipped"},
    {"deployed_at": "2026-11-25T10:00:00"},
    {"downtime_seconds": -1},
    {"receipt": {"raw": "receipt"}},
    {"api_key": "wcagent_x"},
])
def test_only_safe_allow_listed_facts_are_accepted(overrides):
    with pytest.raises(ValidationError):
        ReleaseDeploymentCreate.model_validate(deployment(**overrides))


def test_a_future_deployment_time_is_refused():
    future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    with pytest.raises(ValidationError):
        ReleaseDeploymentCreate.model_validate(deployment(deployed_at=future))


def test_a_deployment_without_acceptance_has_no_receipt():
    data = ReleaseDeploymentCreate.model_validate(deployment(acceptance_decision="not_run", receipt_digest=None))
    assert data.receipt_digest is None


async def test_removing_a_project_removes_its_release_deployments(managed_store):
    from app.models.identity import WorkspaceMembership

    factory, _, tokens, principal_ids = managed_store
    async with factory() as db:
        db.add(WorkspaceMembership(principal_id=principal_ids[0], role="owner"))
        await db.commit()
    async with client(tokens[0], **editor_headers(0)) as owner:
        project_id = (await owner.post("/api/projects", json={"name": "Disposable"})).json()["id"]
        release_id = await create_release(tokens, project_id)
        recorded = await owner.post(f"/api/projects/{project_id}/releases/{release_id}/deployments", json=deployment())
        assert recorded.status_code == 201, recorded.text
        removed = await owner.delete(f"/api/projects/{project_id}")
        assert removed.status_code == 200, removed.text
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(ReleaseDeployment)) == 0


async def test_the_mcp_tools_are_registered_with_their_scopes():
    tools = {tool.name: tool for tool in await mcp.list_tools()}
    assert tools["workspace_list_release_deployments"].annotations.readOnlyHint is True
    record = tools["workspace_record_release_deployment"]
    assert record.annotations.readOnlyHint is False
    assert record.annotations.destructiveHint is False
    assert {"project_id", "release_id", "environment", "source_revision", "deployed_at", "acceptance_decision",
            "receipt_digest", "downtime_seconds", "recovery_point_reference"} == set(record.inputSchema["properties"])
