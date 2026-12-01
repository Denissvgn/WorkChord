"""Agents read GitHub reconciliation, run catch-up and retarget delivery prerequisites with the REST authority."""

import json
import hashlib
import hmac
from contextlib import asynccontextmanager
from datetime import timedelta

import httpx
import pytest
from sqlalchemy import select

from app import mcp_server
from app.authority import Authority, AuthorityError, internal_authority
from app.config import get_settings
from app.models.agent import AgentActor, TaskEvent
from app.models.delivery_dependency import DeliveryDependency
from app.models.identity import Principal, ProjectMembership
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.user_session import UserSession
from app.services.agent_service import hash_api_key
from app.services.external_link_service import ExternalLinkService
from app.services.identity_service import digest
from app.services.task_brief_service import TaskBriefService
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_github_reconciliation import FakeGitHub, MERGE, REPO, SHA_A, _delivery_payload, github  # noqa: F401
from tests.test_managed_authority import client, managed_store  # noqa: F401

PM_KEY = "delivery-tools-pm-key"
OTHER_PM_KEY = "delivery-tools-other-pm-key"
VIEWER_KEY = "delivery-tools-viewer-key"
READER_KEY = "delivery-tools-read-scope-key"
OBSERVER_TOKEN = "o" * 43
NEW_TOOLS = {
    "agent_get_github_reconciliation": {"task_id"},
    "agent_run_github_catch_up": {"task_id"},
    "agent_list_delivery_dependencies": {"task_id"},
    "agent_add_delivery_dependency": {"task_id", "payload", "idempotency_key", "rationale", "correlation_id"},
    "agent_retarget_delivery_dependency": {"task_id", "edge_id", "payload", "idempotency_key", "rationale",
                                           "correlation_id"},
}


async def _agent(db, key, name, *, scopes, memberships):
    actor = AgentActor(name=name, display_name=name, role="pm", api_key_hash=hash_api_key(key), scopes=json.dumps(scopes))
    db.add(actor)
    await db.flush()
    principal = Principal(kind="agent", display_name=name, agent_actor_id=actor.id)
    db.add(principal)
    await db.flush()
    db.add_all([ProjectMembership(principal_id=principal.id, project_id=project, role=role)
                for project, role in memberships.items()])


@pytest.fixture
async def team(managed_store):
    """The PM manages both projects; the others are refused for team scope, project role or credential scope."""
    factory, scenario, _, principal_ids = managed_store
    prerequisite, dependent = scenario.tasks["planned"], scenario.tasks["other_project"]
    both = scenario.projects
    async with factory() as db:
        elsewhere = Project(name="Elsewhere")
        db.add(elsewhere)
        await db.flush()
        write = ["planning:read", "planning:write"]
        await _agent(db, PM_KEY, "Delivery PM", scopes=write, memberships={p: "manager" for p in both})
        await _agent(db, OTHER_PM_KEY, "Other team PM", scopes=write, memberships={elsewhere.id: "manager"})
        await _agent(db, VIEWER_KEY, "Viewing PM", scopes=write, memberships={p: "viewer" for p in both})
        await _agent(db, READER_KEY, "Read-scoped PM", scopes=["planning:read"], memberships={p: "manager" for p in both})
        # The person already edits the dependent's project; as an observer they may manage both and change nothing.
        db.add(ProjectMembership(principal_id=principal_ids[1], project_id=both[0], role="manager"))
        db.add(UserSession(principal_id=principal_ids[1], session_token_hash=digest(OBSERVER_TOKEN), access="observe",
                           ip_address="192.0.2.9", user_agent="observer", authenticated_at=utc_now(),
                           expires_at=utc_now() + timedelta(hours=1)))
        with internal_authority(db):
            link = await ExternalLinkService(db).create_task_github_link(prerequisite, f"{REPO}/pull/39", commit=False)
            reviewer = Principal(kind="human", display_name="Independent reviewer")
            db.add(reviewer)
            await db.flush()
            task = await db.get(Task, prerequisite)
            task.status, task.accepted_at, task.accepted_version = "closed", utc_now(), task.version
            task.accepted_by_principal_id = reviewer.id
        await db.commit()
        link_id = link.id
    return factory, prerequisite, dependent, link_id


async def _observe_merge(factory, link_id, base):
    from app.models.external_link import ExternalLink
    async with factory() as db:
        with internal_authority(db):
            link = await db.get(ExternalLink, link_id)
            link.status = "merged"
            link.metadata_json = {**link.metadata_json, "base_ref": base, "merge_commit_sha": MERGE,
                                  "observed_at": "2026-11-24T10:00:00Z"}
        await db.commit()


async def _version(factory, task_id):
    async with factory() as db:
        with internal_authority(db):
            return (await db.get(Task, task_id)).version


@asynccontextmanager
async def transport_api(transport, factory, monkeypatch):
    """Call one command through REST or MCP; a refusal returns the error text instead of the result."""
    monkeypatch.setattr(mcp_server, "_session_factory", factory)
    server = mcp_server.create_mcp_server() if transport == "mcp" else None
    application = mcp_server.MCPAgentKeyMiddleware(server.streamable_http_app()) if server else None
    async with server.session_manager.run() if server else _nothing():
        async with (httpx.AsyncClient(transport=httpx.ASGITransport(app=application), base_url="http://localhost:8001")
                    if server else client()) as http:
            async def call(key, tool, method, path, *, arguments=None, body=None, receipt=None):
                headers = {"X-Agent-API-Key": key}
                if server:
                    args = dict(arguments or {})
                    if body is not None:
                        args.update(payload=body, idempotency_key=receipt, rationale="Follow the prerequisite branch",
                                    correlation_id=receipt)
                    headers["Accept"] = "application/json, text/event-stream"
                    response = await http.post("/", headers=headers, json={
                        "jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args}})
                    assert response.status_code == 200, response.text
                    result = response.json()["result"]
                    if result["isError"]:
                        return False, result["content"][0]["text"]
                    value = result.get("structuredContent")
                    value = value.get("result", value) if isinstance(value, dict) and set(value) == {"result"} else value
                    if value is None:
                        value = json.loads(result["content"][0]["text"])
                    if body is not None:
                        value = value["result"]["delivery_dependencies"]
                    return True, value
                response = await http.request(method, path, headers=headers, json=body)
                if response.status_code >= 400:
                    return False, f"{response.status_code} {response.text}"
                return True, response.json()
            yield call


@asynccontextmanager
async def _nothing():
    yield


async def test_opened_pull_links_share_rest_mcp_permissions_and_reconciliation(managed_store, monkeypatch, github):
    factory, scenario, tokens, principal_ids = managed_store
    project_id = scenario.projects[0]
    task_id = scenario.tasks["active"]
    secret = "fixture-webhook-key"
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", secret)
    get_settings.cache_clear()
    async with factory() as db:
        db.add(ProjectMembership(principal_id=principal_ids[1], project_id=project_id, role="viewer"))
        task = await db.get(Task, task_id)
        task.executed_by_principal_id = principal_ids[0]
        task.brief = {"goal": "Deliver export", "acceptance_criteria": [{"id": "delivery", "revision": 1}]}
        task.brief_revision = 1
        task.progress = None
        await _agent(db, PM_KEY, "Linking PM", scopes=["planning:write", "tasks:read"], memberships={project_id: "manager"})
        await _agent(db, VIEWER_KEY, "Viewing PM", scopes=["planning:write", "tasks:read"], memberships={project_id: "viewer"})
        await db.commit()

    links_path = f"/api/tasks/{task_id}/external-links"
    shorthand = "github.com/example/project/pull/040?diff=split"
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as editor:
        rest = await editor.post(f"{links_path}/github", json={"url": f"{REPO}/pull/039/files"})
        assert rest.status_code == 201, rest.text
        assert (rest.json()["url"], rest.json()["external_key"]) == (f"{REPO}/pull/39", "example/project#39")
        duplicate = await editor.post(f"{links_path}/github", json={"url": "https://github.com/Example/Project/pull/39"})
        assert duplicate.status_code == 409, duplicate.text
        assert (await editor.post(f"{links_path}/github", json={"url": shorthand})).status_code == 400
        assert (await editor.post(links_path, json={"provider": "github", "url": shorthand})).status_code == 400
    async with transport_api("mcp", factory, monkeypatch) as mcp:
        create_args = {"task_id": task_id, "url": shorthand, "idempotency_key": "pr-link",
                       "rationale": "Record the opened pull request", "correlation_id": "pr-link"}
        ok, created = await mcp(PM_KEY, "workspace_create_task_github_link", "POST", "", arguments=create_args)
        assert ok, created
        ok, refused = await mcp(VIEWER_KEY, "workspace_create_task_github_link", "POST", "", arguments=create_args)
        assert not ok and "permission" in refused.lower()
        ok, mcp_links = await mcp(VIEWER_KEY, "workspace_list_external_links", "GET", "",
                                  arguments={"entity_type": "task", "entity_id": task_id})
        assert ok, mcp_links
        assert [row["url"] for row in mcp_links] == [f"{REPO}/pull/39", f"{REPO}/pull/40"]
        assert [row["external_key"] for row in mcp_links] == ["example/project#39", "example/project#40"]
        ok, view = await mcp(PM_KEY, "agent_get_github_reconciliation", "GET", "", arguments={"task_id": task_id})
        assert ok and all(pull["state"] == "unobserved" for pull in view["pull_requests"])
        github.pulls[40] = FakeGitHub.payload(SHA_A, "2026-07-01T11:00:00Z", number=40)
        ok, view = await mcp(PM_KEY, "agent_run_github_catch_up", "POST", "", arguments={"task_id": task_id})
        assert ok, view
        assert [(pull["state"], pull["target_branch"], bool(pull["observed_at"]))
                for pull in view["pull_requests"]] == [("open", "main", True)] * 2
    async with client(tokens[1], **{"X-CSRF-Token": "csrf-1"}) as viewer:
        rest_links = await viewer.get(links_path)
        assert rest_links.status_code == 200, rest_links.text
        assert [(row["id"], row["external_key"], row["url"]) for row in rest_links.json()] == [
            (row["id"], row["external_key"], row["url"]) for row in mcp_links
        ]
        assert (await viewer.post(f"{links_path}/github", json={"url": f"{REPO}/pull/41"})).status_code == 403

    rule = {"name": "Resolve on merge", "enabled": True, "github_event_type": "github_pr_merged",
            "from_status": "active", "target_status": "resolved", "project_id": project_id, "target_branch": "refs/heads/main"}
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as operator:
        bad = await operator.post("/api/github/status-automation-rules", json={**rule, "target_branch": None})
        assert bad.status_code == 400, bad.text
        created = await operator.post("/api/github/status-automation-rules", json=rule)
        assert created.status_code == 201, created.text
        assert created.json()["target_branch"] == "main"

    now = "2026-07-01T12:00:00Z"
    first = FakeGitHub.payload(SHA_A, now, state="closed", merged_at=now)
    body = json.dumps(_delivery_payload("closed", first)).encode()
    signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    async with client() as github_client:
        headers = {"X-GitHub-Event": "pull_request", "X-GitHub-Delivery": "fixture-merge"}
        rejected = await github_client.post("/api/github/webhooks", content=body, headers=headers)
        assert rejected.status_code == 401, rejected.text
        observed = await github_client.post("/api/github/webhooks", content=body,
                                            headers={**headers, "X-Hub-Signature-256": signature})
        assert observed.status_code == 200, observed.text
        assert observed.json()["automation_results"][0]["outcome"] == "skipped"

    github.pulls[39] = first
    github.pulls[40] = FakeGitHub.payload(SHA_A, now, number=40, state="closed", merged_at=now)
    async with transport_api("mcp", factory, monkeypatch) as mcp:
        ok, view = await mcp(PM_KEY, "agent_run_github_catch_up", "POST", "", arguments={"task_id": task_id})
        assert ok, view
        assert all(pull["state"] == "merged" and pull["target_branch"] == "main" for pull in view["pull_requests"])
    async with factory() as db:
        task = await db.get(Task, task_id)
        assert (task.status, task.accepted_at) == ("resolved", None)
        assert task.executed_by_principal_id == principal_ids[0]
        db.info["authority"] = Authority(principal_ids[0], "human", projects={project_id: "manager"})
        with pytest.raises(AuthorityError, match="Another reviewer"):
            await TaskBriefService(db).require_review(task, accepting=True)
        db.info["authority"] = Authority(principal_ids[1], "human", projects={project_id: "manager"})
        with pytest.raises(ValueError, match="Current brief evidence is required"):
            await TaskBriefService(db).require_review(task, accepting=True)

    async with client(tokens[1]) as viewer:
        observed = await viewer.get(f"/api/tasks/{task_id}/github-reconciliation")
        assert observed.status_code == 200, observed.text
        assert not observed.json()["accepted"]
        assert {(pull["state"], pull["target_branch"], pull["merge_commit_sha"]) for pull in observed.json()["pull_requests"]} == {
            ("merged", "main", MERGE),
        }


def _retarget(call, key, task_id, edge_id, version, branch, receipt):
    return call(key, "agent_retarget_delivery_dependency", "PATCH",
                f"/api/tasks/{task_id}/delivery-dependencies/{edge_id}",
                arguments={"task_id": task_id, "edge_id": edge_id},
                body={"expected_version": version, "target_branch": branch}, receipt=receipt)


def _add(call, key, task_id, target_id, version, branch, receipt):
    return call(key, "agent_add_delivery_dependency", "POST", f"/api/tasks/{task_id}/delivery-dependencies",
                arguments={"task_id": task_id},
                body={"kind": "task", "target_id": target_id, "expected_version": version, "target_branch": branch},
                receipt=receipt)


def _list(call, key, task_id):
    return call(key, "agent_list_delivery_dependencies", "GET", f"/api/tasks/{task_id}/delivery-dependencies",
                arguments={"task_id": task_id})


async def test_new_tools_declare_their_inputs_and_contract_features():
    from app.agent_contract import agent_contract_features
    from app.server_features import SERVER_FEATURES

    tools = {tool.name: tool for tool in await mcp_server.mcp.list_tools()}
    for name, fields in NEW_TOOLS.items():
        schema = tools[name].inputSchema
        assert set(schema["properties"]) == fields, name
        assert set(schema["required"]) == fields, name
        assert schema["properties"]["task_id"]["type"] == "integer"
    assert tools["agent_retarget_delivery_dependency"].inputSchema["properties"]["edge_id"]["type"] == "integer"
    assert tools["agent_get_github_reconciliation"].annotations.readOnlyHint
    assert not tools["agent_run_github_catch_up"].annotations.readOnlyHint
    features = agent_contract_features(include_skill_bundles=False)
    assert {"github-reconciliation-v1", "delivery-prerequisite-branches-v1"} <= set(features)
    assert "delivery-prerequisite-retarget-v1" in SERVER_FEATURES


def test_retarget_body_requires_an_explicit_branch_or_null():
    from pydantic import ValidationError
    from app.schemas.delivery_dependency import DeliveryDependencyRetarget

    with pytest.raises(ValidationError):
        DeliveryDependencyRetarget.model_validate({"expected_version": 1})
    with pytest.raises(ValidationError):
        DeliveryDependencyRetarget.model_validate({"expected_version": 1, "target_branch": "main", "kind": "task"})
    assert DeliveryDependencyRetarget.model_validate({"expected_version": 1, "target_branch": None}).target_branch is None


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_retarget_releases_and_holds_dependent_work_and_is_on_the_timeline(team, transport, monkeypatch):
    factory, prerequisite, dependent, link_id = team
    await _observe_merge(factory, link_id, "main")
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, added = await _add(call, PM_KEY, dependent, prerequisite, await _version(factory, dependent), "release", "add-1")
        assert ok, added
        (edge,) = added
        assert edge["target_branch"] == "release" and not edge["ready"]
        assert edge["merge"]["state"] == "merged_on_other_branch" and edge["hold"]["next_owner"] == "pm"

        # Retargeting to the branch the accepted code merged on releases the dependent work.
        ok, released = await _retarget(call, PM_KEY, dependent, edge["id"], await _version(factory, dependent),
                                       "refs/heads/main", "retarget-1")
        assert ok, released
        assert released[0]["ready"] and released[0]["target_branch"] == "main" and released[0]["hold"] is None
        ok, listed = await _list(call, PM_KEY, dependent)
        assert ok and listed == released

        # Another branch holds it again; null keeps only the acceptance gate.
        ok, held = await _retarget(call, PM_KEY, dependent, edge["id"], await _version(factory, dependent),
                                   "release", "retarget-2")
        assert ok and not held[0]["ready"] and held[0]["hold"]["case"] == "merged_on_other_branch"
        ok, cleared = await _retarget(call, PM_KEY, dependent, edge["id"], await _version(factory, dependent),
                                      None, "retarget-3")
        assert ok and cleared[0]["ready"] and cleared[0]["target_branch"] is None and cleared[0]["merge"] is None

        # A stale version is refused; the same branch again is a no-op that keeps the version.
        version = await _version(factory, dependent)
        ok, stale = await _retarget(call, PM_KEY, dependent, edge["id"], version - 1, "main", "retarget-stale")
        assert not ok and "version" in stale
        ok, _ = await _retarget(call, PM_KEY, dependent, edge["id"], version, None, "retarget-same")
        assert ok and await _version(factory, dependent) == version
        ok, missing = await _retarget(call, PM_KEY, dependent, edge["id"] + 999, version, "main", "retarget-missing")
        assert not ok and "not found" in missing
        ok, invalid = await _retarget(call, PM_KEY, dependent, edge["id"], version, "bad branch", "retarget-bad")
        assert not ok and "branch" in invalid

    async with factory() as db:
        events = (await db.scalars(select(TaskEvent).where(TaskEvent.task_id == dependent,
            TaskEvent.event_type == "delivery_prerequisite_retargeted").order_by(TaskEvent.id))).all()
    payloads = [json.loads(event.payload) for event in events]
    assert [(p["previous_target_branch"], p["target_branch"]) for p in payloads] == [
        ("release", "main"), ("main", "release"), ("release", None)]
    assert {event.actor_type for event in events} == {"agent"}
    assert {p["source"] for p in payloads} == {"mcp" if transport == "mcp" else "rest"}
    assert all(p["delivery_dependency_id"] == edge["id"] and p["target_id"] == prerequisite for p in payloads)


async def test_an_mcp_retry_with_the_same_key_replays_the_receipt(team, monkeypatch):
    factory, prerequisite, dependent, _ = team
    async with transport_api("mcp", factory, monkeypatch) as call:
        ok, (edge,) = await _add(call, PM_KEY, dependent, prerequisite, await _version(factory, dependent), None, "add")
        assert ok
        version = await _version(factory, dependent)
        first = await _retarget(call, PM_KEY, dependent, edge["id"], version, "main", "retarget-once")
        again = await _retarget(call, PM_KEY, dependent, edge["id"], version, "main", "retarget-once")
    assert first == again and first[0]
    assert await _version(factory, dependent) == version + 1


REFUSED = {OTHER_PM_KEY: ("404", "not_found", "inaccessible"), VIEWER_KEY: ("403", "permission_denied"),
           READER_KEY: ("403", "scope")}


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("key", [OTHER_PM_KEY, VIEWER_KEY, READER_KEY])
async def test_another_teams_pm_and_read_only_credentials_change_nothing(team, github, transport, key, monkeypatch):
    factory, prerequisite, dependent, _ = team
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, (edge,) = await _add(call, PM_KEY, dependent, prerequisite, await _version(factory, dependent), "main", "seed")
        assert ok
        version = await _version(factory, dependent)
        attempts = [
            await _retarget(call, key, dependent, edge["id"], version, "release", "refused-retarget"),
            await _add(call, key, prerequisite, dependent, await _version(factory, prerequisite), None, "refused-add"),
            await call(key, "agent_run_github_catch_up", "POST",
                       f"/api/tasks/{prerequisite}/github-reconciliation/catch-up", arguments={"task_id": prerequisite}),
        ]
        reads = [
            await call(key, "agent_get_github_reconciliation", "GET",
                       f"/api/tasks/{prerequisite}/github-reconciliation", arguments={"task_id": prerequisite}),
            await _list(call, key, dependent),
        ]
    for ok, detail in attempts:
        assert not ok and any(marker in detail for marker in REFUSED[key]), detail
    if key == OTHER_PM_KEY:
        assert not any(ok for ok, _ in reads)
    else:
        assert all(ok for ok, _ in reads), reads
    assert github.requests == []
    assert await _version(factory, dependent) == version
    async with factory() as db:
        with internal_authority(db):
            stored = (await db.scalars(select(DeliveryDependency).order_by(DeliveryDependency.id))).all()
    assert [(row.task_id, row.target_branch) for row in stored] == [(dependent, "main")]


async def test_an_observer_session_reads_but_cannot_retarget_or_catch_up(team, github):
    factory, prerequisite, dependent, _ = team
    async with client(**{"X-Agent-API-Key": PM_KEY}) as pm:
        added = await pm.post(f"/api/tasks/{dependent}/delivery-dependencies", json={
            "kind": "task", "target_id": prerequisite, "expected_version": await _version(factory, dependent),
            "target_branch": "main"})
        assert added.status_code == 200, added.text
    edge = added.json()[0]["id"]
    async with client(Authorization="Bearer " + OBSERVER_TOKEN) as observer:
        assert (await observer.get(f"/api/tasks/{dependent}/delivery-dependencies")).status_code == 200
        assert (await observer.get(f"/api/tasks/{prerequisite}/github-reconciliation")).status_code == 200
        retarget = await observer.patch(f"/api/tasks/{dependent}/delivery-dependencies/{edge}",
                                        json={"expected_version": await _version(factory, dependent), "target_branch": None})
        catch_up = await observer.post(f"/api/tasks/{prerequisite}/github-reconciliation/catch-up")
    for response in (retarget, catch_up):
        assert response.status_code == 403 and "read_only_credential" in response.text, response.text
    assert github.requests == []


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_catch_up_records_the_missed_merge_and_releases_the_dependent(team, github, transport, monkeypatch):
    factory, prerequisite, dependent, _ = team
    github.pull = github.payload("a" * 40, "2026-11-24T12:00:00Z", state="closed", merged_at="2026-11-24T12:00:00Z")
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, (edge,) = await _add(call, PM_KEY, dependent, prerequisite, await _version(factory, dependent), "main", "add")
        assert ok and not edge["ready"] and "catch-up" in edge["hold"]["next_action"]
        ok, before = await call(PM_KEY, "agent_get_github_reconciliation", "GET",
                                f"/api/tasks/{prerequisite}/github-reconciliation", arguments={"task_id": prerequisite})
        assert ok and before["task_id"] == prerequisite and github.requests == []
        ok, view = await call(PM_KEY, "agent_run_github_catch_up", "POST",
                              f"/api/tasks/{prerequisite}/github-reconciliation/catch-up",
                              arguments={"task_id": prerequisite})
        assert ok, view
        assert view["pull_requests"][0]["state"] == "merged" and github.requests
        ok, again = await call(PM_KEY, "agent_run_github_catch_up", "POST",
                               f"/api/tasks/{prerequisite}/github-reconciliation/catch-up",
                               arguments={"task_id": prerequisite})
        assert ok and [pull["state"] for pull in again["pull_requests"]] == ["merged"]
        ok, (after,) = await _list(call, PM_KEY, dependent)
    assert ok and after["merge"]["state"] == "merged_on_target" and after["merge"]["verified"], json.dumps(after)
    assert after["ready"] and after["hold"] is None, json.dumps(after)
    async with factory() as db:
        merges = (await db.scalars(select(TaskEvent).where(TaskEvent.task_id == prerequisite,
            TaskEvent.event_type.like("%merge%")))).all()
    assert len({event.event_type for event in merges}) == len(merges)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_catch_up_records_every_linked_pull_requests_own_observation(team, github, transport, monkeypatch):
    from app.models.external_link import ExternalLink

    factory, prerequisite, _, first_link = team
    async with factory() as db:
        with internal_authority(db):
            for number in (40, 41):
                await ExternalLinkService(db).create_task_github_link(prerequisite, f"{REPO}/pull/{number}", commit=False)
        await db.commit()
    merged_at = "2026-11-24T12:00:00Z"
    github.pulls = {
        39: github.payload("1" * 40, "2026-11-24T10:00:00Z", number=39),
        40: github.payload("2" * 40, merged_at, number=40, state="closed", merged_at=merged_at),
        41: github.payload("3" * 40, merged_at, number=41, state="closed"),
    }
    github.pulls[41]["closed_at"] = merged_at
    async with factory() as db:
        with internal_authority(db):
            before = await db.get(Task, prerequisite)
            version_before, iteration_id = before.version, before.iteration_id
            revision_before = (await db.get(Iteration, iteration_id)).revision
    async with transport_api(transport, factory, monkeypatch) as call:
        for attempt in range(2):
            ok, view = await call(PM_KEY, "agent_run_github_catch_up", "POST",
                                  f"/api/tasks/{prerequisite}/github-reconciliation/catch-up",
                                  arguments={"task_id": prerequisite})
            assert ok, view
            if attempt == 0:
                async with factory() as db:
                    with internal_authority(db):
                        first = await db.get(Task, prerequisite)
                        revision_after = (await db.get(Iteration, iteration_id)).revision
                        changed = [json.loads(event.payload)["version"] for event in (await db.scalars(
                            select(TaskEvent).where(TaskEvent.task_id == prerequisite,
                                                    TaskEvent.event_type == "task_context_changed"))).all()
                                   if json.loads(event.payload)["version"] > version_before]
                        version_after = first.version
    seen = {pull["url"].rsplit("/", 1)[-1]: (pull["state"], pull["observed_head_sha"]) for pull in view["pull_requests"]}
    assert seen == {"39": ("open", "1" * 40), "40": ("merged", "2" * 40), "41": ("closed_unmerged", "3" * 40)}
    async with factory() as db:
        with internal_authority(db):
            links = (await db.scalars(select(ExternalLink).where(ExternalLink.entity_id == prerequisite)
                                      .order_by(ExternalLink.id))).all()
            events = (await db.scalars(select(TaskEvent).where(
                TaskEvent.task_id == prerequisite, TaskEvent.event_type.in_(["github_pr_merged", "github_pr_closed"])
            ))).all()
    assert [(link.status, link.metadata_json["head_sha"]) for link in links] == [
        ("open", "1" * 40), ("merged", "2" * 40), ("closed", "3" * 40)]
    assert sorted(event.event_type for event in events) == ["github_pr_closed", "github_pr_merged"]
    # The first catch-up reserves the task and its iteration once for all three links.
    assert version_after == version_before + 1 and changed == [version_after]
    assert revision_after == revision_before + 1


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@pytest.mark.parametrize("case", ["heads_match", "one_head_moved", "provider_error_and_match"])
async def test_catch_up_over_several_links_keeps_acceptance_only_for_the_submitted_heads(
        team, github, transport, case, monkeypatch):
    from app.models.agent import AgentActor, AgentRun

    factory, prerequisite, dependent, _ = team
    merged_at = "2026-11-24T12:00:00Z"
    submitted = {39: "a" * 40, 40: "b" * 40}
    async with factory() as db:
        with internal_authority(db):
            await ExternalLinkService(db).create_task_github_link(prerequisite, f"{REPO}/pull/40", commit=False)
            actor = AgentActor(name="multi-link-worker", display_name="Worker", api_key_hash="multi-link-hash")
            db.add(actor)
            await db.flush()
            for number, sha in submitted.items():
                db.add(AgentRun(task_id=prerequisite, actor_id=actor.id, status="succeeded",
                                commit_url=f"{REPO}/commit/{sha}", pr_url=f"{REPO}/pull/{number}"))
            task = await db.get(Task, prerequisite)
            task.accepted_version = task.version  # still accepted after the extra link and runs
        await db.commit()
    heads = {39: submitted[39], 40: "f" * 40 if case == "one_head_moved" else submitted[40]}
    github.pulls = {number: github.payload(head, merged_at, number=number, state="closed", merged_at=merged_at)
                    for number, head in heads.items()}
    if case == "provider_error_and_match":
        github.failing = {40}
    version_before = await _version(factory, prerequisite)
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, (edge,) = await _add(call, PM_KEY, dependent, prerequisite, await _version(factory, dependent), "main", "add")
        assert ok, edge
        ok, view = await call(PM_KEY, "agent_run_github_catch_up", "POST",
                              f"/api/tasks/{prerequisite}/github-reconciliation/catch-up",
                              arguments={"task_id": prerequisite})
        assert ok, view
        ok, (after,) = await _list(call, PM_KEY, dependent)
        assert ok
    async with factory() as db:
        with internal_authority(db):
            task = await db.get(Task, prerequisite)
            preserved = (await db.scalars(select(TaskEvent).where(
                TaskEvent.task_id == prerequisite,
                TaskEvent.event_type == "acceptance_preserved_after_observation"))).all()
    assert task.version == version_before + 1
    if case == "one_head_moved":
        assert task.accepted_version != task.version and preserved == []
        assert not after["ready"]
    else:
        assert task.accepted_version == task.version and len(preserved) == 1
        assert [pull["state"] for pull in view["pull_requests"]][0] == "merged"
    if case == "heads_match":
        assert after["ready"] and after["hold"] is None, json.dumps(after)
