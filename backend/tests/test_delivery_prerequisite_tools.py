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
from app.models.agent import AgentActor, AgentRun, TaskEvent
from app.models.delivery_dependency import DeliveryDependency
from app.models.external_link import ExternalLink
from app.models.identity import Principal, ProjectMembership
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.task import Task
from app.models.task_status_log import TaskStatusLog
from app.models.user_session import UserSession
from app.services.agent_service import hash_api_key
from app.services.external_link_service import ExternalLinkService
from app.services.identity_service import digest
from app.services.task_brief_service import TaskBriefService
from app.utils.time import utc_now
from tests.support.merge import record_verified_merge
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_github_reconciliation import FakeGitHub, MERGE, REPO, SHA_A, SHA_B, _delivery_payload, github  # noqa: F401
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
async def linked_team(managed_store):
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
        await db.commit()
    return factory, prerequisite, dependent, link.id


@pytest.fixture
async def team(linked_team):
    factory, prerequisite, _, _ = linked_team
    async with factory() as db:
        with internal_authority(db):
            reviewer = Principal(kind="human", display_name="Independent reviewer")
            db.add(reviewer)
            await db.flush()
            task = await db.get(Task, prerequisite)
            from tests.test_acceptance_attribution import historical_acceptance
            await historical_acceptance(db, task, reviewer.id)
        await db.commit()
    return linked_team


def _submitted_run(task_id, actor_id, number, sha):
    return AgentRun(task_id=task_id, actor_id=actor_id, status="succeeded", started_at=utc_now(), ended_at=utc_now(),
                    commit_url=f"{REPO}/commit/{sha}", pr_url=f"{REPO}/pull/{number}")


async def _review_submissions(managed_store, prerequisite, heads):
    factory, scenario, tokens, principals = managed_store
    worker = scenario.actors[0]
    async with factory() as db:
        with internal_authority(db):
            task = await db.get(Task, prerequisite)
            db.add_all([_submitted_run(task.id, worker, number, sha) for number, sha in heads.items()])
            task.status = "resolved"
            task.resolved_at = utc_now()
            task.executed_by_principal_id = await db.scalar(
                select(Principal.id).where(Principal.agent_actor_id == worker))
        # Pull request delivery is accepted only after its merge is verified.
        await record_verified_merge(db, prerequisite)
        await db.commit()
    async with client(tokens[1], **{"Origin": "https://test", "X-CSRF-Token": "csrf-1"}) as reviewer:
        result = await reviewer.post(f"/api/tasks/{prerequisite}/review", json={
            "expected_version": task.version, "brief_revision": task.brief_revision,
            "artifact_revision": task.artifact_revision,
            "verdict": "accept", "reason": "Reviewed the submitted changes",
            "evidence": "\n".join(f"{REPO}/pull/{number} at {sha}" for number, sha in heads.items()),
        })
        assert result.status_code == 200, result.text
        current = await reviewer.get(f"/api/tasks/{prerequisite}/reviews/current")
        assert current.status_code == 200, current.text
        receipt = current.json()["review"]
        assert (receipt["kind"], receipt["verdict"], receipt["principal_id"]) == ("review", "accept", principals[1])
        assert receipt["reviewed_task_version"] == task.version and receipt["task_version"] == task.version + 1
        return receipt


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


@pytest.fixture
def signed_pull_delivery(monkeypatch):
    secret = "fixture-link-edit-webhook"
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", secret)
    get_settings.cache_clear()

    async def deliver(delivery_id, action, pull):
        body = json.dumps(_delivery_payload(action, pull)).encode()
        signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
        async with client() as http:
            response = await http.post("/api/github/webhooks", content=body, headers={
                "X-GitHub-Event": "pull_request",
                "X-GitHub-Delivery": delivery_id,
                "X-Hub-Signature-256": signature,
            })
        assert response.status_code == 200, response.text
        return response.json()

    return deliver


async def test_pull_link_edits_preserve_current_observation(managed_store, github, signed_pull_delivery):
    factory, scenario, tokens, principal_ids = managed_store
    project_id, task_id = scenario.projects[0], scenario.tasks["active"]
    links_path = f"/api/tasks/{task_id}/external-links"
    reconciliation_path = f"/api/tasks/{task_id}/github-reconciliation"
    async with factory() as db:
        db.add(ProjectMembership(principal_id=principal_ids[1], project_id=project_id, role="viewer"))
        await db.commit()
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as operator:
        rule = await operator.post("/api/github/status-automation-rules", json={
            "name": "Resolve on merge", "enabled": True, "github_event_type": "github_pr_merged",
            "from_status": "active", "target_status": "resolved", "target_branch": "main", "project_id": project_id,
        })
        assert rule.status_code == 201, rule.text

    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as editor:
        first = await editor.post(f"{links_path}/github", json={"url": f"{REPO}/pull/39"})
        sibling = await editor.post(links_path, json={"provider": "github", "url": f"{REPO}/pull/40"})
        assert first.status_code == sibling.status_code == 201
        link_id = first.json()["id"]
        edit_path = f"/api/external-links/{link_id}"
        initial = await editor.put(edit_path, json={"metadata_json": {"note": "Original", "obsolete": True}})
        assert initial.status_code == 200, initial.text

        updated_at = "2026-07-01T12:00:00Z"
        merge = FakeGitHub.payload(SHA_A, updated_at, state="closed", merged_at=updated_at)
        github.pulls[39] = merge
        refresh = await editor.post(f"{edit_path}/refresh-github")
        assert refresh.status_code == 200, refresh.text
        assert refresh.json()["metadata_json"]["checks_state"] == "success"
        observed = await signed_pull_delivery("link-merged", "closed", merge)
        assert [outcome["outcome"] for outcome in observed["automation_results"]] == ["skipped"]
        readback = await editor.get(links_path)
        assert readback.status_code == 200, readback.text
        confirmed = readback.json()[0]
        assert confirmed["status"] == "merged"
        assert confirmed["metadata_json"]["checks_state"] == "success"
        protected = {key: value for key, value in confirmed["metadata_json"].items() if key not in {"note", "obsolete"}}
        proof = {"external_key": "example/project#39", "base_ref": "main", "merge_commit_sha": MERGE}
        async with factory() as db:
            assert (await db.get(ExternalLink, link_id)).github_merge_observation == proof

        async with client(tokens[1], **{"X-CSRF-Token": "csrf-1"}) as viewer:
            assert (await viewer.put(edit_path, json={"title": "Restricted edit"})).status_code == 403
        for invalid in (
            {"provider": "unknown"}, {"entity_id": task_id}, {"github_merge_observation": {}},
            {"metadata_json": None}, {"metadata_json": []}, {"metadata_json": "note"},
            {"title": "x" * 501}, {"external_key": "x" * 256}, {"status": "x" * 101},
            {"url": "github.com/example/project/pull/39"}, {"url": "http://localhost:3000"},
        ):
            rejected = await editor.put(edit_path, json=invalid)
            assert rejected.status_code == 400, rejected.text
        assert (await editor.get(links_path)).json()[0] == confirmed

        equivalent = "https://GITHUB.COM:443/Example/Project/pull/039/files?diff=split"
        posted = confirmed
        for edit, user_fields in (
            ({}, {"note": "Original", "obsolete": True}),
            ({"title": None}, {"note": "Original", "obsolete": True}),
            ({"provider": "github"}, {"note": "Original", "obsolete": True}),
            ({"url": equivalent}, {"note": "Original", "obsolete": True}),
            ({"metadata_json": {"note": "Updated"}}, {"note": "Updated"}),
            ({"status": "open"}, {"note": "Updated"}),
            ({"provider": "github", "status": None, "metadata_json": {}}, {}),
            ({"url": equivalent, "status": "open", "metadata_json": {"note": "Reviewed", "number": 40}},
             {"note": "Reviewed"}),
            ({"external_key": "release checklist"}, {"note": "Reviewed"}),
            ({"url": equivalent, "external_key": "", "metadata_json": {}}, {}),
            ({"external_key": None, "metadata_json": {"note": "Final"}}, {"note": "Final"}),
        ):
            saved = await editor.put(edit_path, json=edit)
            assert saved.status_code == 200, saved.text
            row = saved.json()
            assert row["id"] == link_id
            assert row["url"] == edit.get("url", posted["url"])
            assert row["title"] == edit.get("title", posted["title"])
            assert row["external_key"] == edit.get("external_key", posted["external_key"])
            assert row["status"] == "merged"
            assert row["metadata_json"] == {**protected, **user_fields}
            assert (await editor.get(links_path)).json()[0] == row
            posted = row

        assert (await signed_pull_delivery("link-merged", "closed", merge))["ignored_reason"] == "duplicate_delivery"
        older_time = "2026-07-01T11:00:00Z"
        older_merge = FakeGitHub.payload("d" * 40, older_time, state="closed", merged_at=older_time)
        older_merge["base"]["ref"] = "release"
        await signed_pull_delivery("older-merge", "closed", older_merge)
        await signed_pull_delivery("older-open", "opened", FakeGitHub.payload("d" * 40, older_time))
        assert (await editor.get(links_path)).json()[0] == posted
        view = (await editor.get(reconciliation_path)).json()
        assert view["task_status"] == "active"
        pull = view["pull_requests"][0]
        assert (pull["state"], pull["target_branch"], pull["merge_commit_sha"], pull["observed_at"]) == (
            "merged", "main", MERGE, protected["observed_at"],
        )
        sibling_merge = FakeGitHub.payload(SHA_A, updated_at, number=40, state="closed", merged_at=updated_at)
        resolved = await signed_pull_delivery("sibling-merged", "closed", sibling_merge)
        assert [outcome["outcome"] for outcome in resolved["automation_results"]] == ["applied"]
        await signed_pull_delivery("sibling-merged", "closed", sibling_merge)

    async with factory() as db:
        assert (await db.get(ExternalLink, link_id)).github_merge_observation == proof
        task = await db.get(Task, task_id)
        assert (task.status, task.accepted_at, task.accepted_version, task.accepted_by_principal_id) == (
            "resolved", None, None, None,
        )
        transitions = (await db.scalars(select(TaskStatusLog).where(TaskStatusLog.task_id == task_id))).all()
        assert [(log.from_status, log.to_status) for log in transitions] == [("active", "resolved")]
        closures = (await db.scalars(select(TaskEvent.event_type).where(
            TaskEvent.task_id == task_id, TaskEvent.event_type.in_(["github_pr_merged", "github_pr_closed"]),
        ))).all()
        assert closures == ["github_pr_merged", "github_pr_merged"]


@pytest.mark.parametrize(("writer", "key_edit", "expected_key"), [
    pytest.param("rest", {}, "example/project#52", id="url-only"),
    pytest.param("mcp", {"external_key": "example/project#51"}, "Example/Project#52", id="echoed-key"),
    pytest.param("rest", {"external_key": "example/project#52"}, "example/project#52", id="new-key"),
    pytest.param("rest", {"external_key": "example/project#53"}, "example/project#53", id="caller-key"),
    pytest.param("rest", {"external_key": None}, None, id="clear-key"),
    pytest.param("rest", {"external_key": ""}, "", id="empty-key"),
    pytest.param("generic", {}, "example/project#53", id="inherited-caller-key"),
    pytest.param("keyless", {}, None, id="inherited-null-key"),
])
async def test_retargeted_task_link_can_register_both_pull_requests(
    managed_store, monkeypatch, github, signed_pull_delivery, writer, key_edit, expected_key,
):
    factory, scenario, tokens, _ = managed_store
    project_id, task_id = scenario.projects[0], scenario.tasks["planned"]
    links_path = f"/api/tasks/{task_id}/external-links"
    first_url = f"{REPO}/pull/51"
    second_url = "https://github.com:443/example/project/pull/052/files"
    create_args = {"task_id": task_id, "url": first_url, "idempotency_key": "opened-pull",
                   "rationale": "Record opened pull request", "correlation_id": "opened-pull"}
    async with factory() as db:
        await _agent(db, PM_KEY, "Linking PM", scopes=["planning:write", "tasks:read"], memberships={project_id: "manager"})
        await db.commit()

    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as editor:
        if writer == "mcp":
            async with transport_api("mcp", factory, monkeypatch) as mcp:
                ok, original = await mcp(PM_KEY, "workspace_create_task_github_link", "POST", "", arguments=create_args)
                assert ok, original
            second_url = "https://github.com:443/Example/Project/pull/052/files"
        else:
            if writer == "rest":
                created = await editor.post(f"{links_path}/github", json={"url": first_url})
            else:
                created = await editor.post(links_path, json={
                    "provider": "github", "url": first_url,
                    "external_key": "example/project#53" if writer == "generic" else None,
                })
            assert created.status_code == 201, created.text
            original = created.json()

        link_id = original["id"]
        edit_path = f"/api/external-links/{link_id}"
        assert (await editor.put(edit_path, json={"metadata_json": {"note": "Before", "optional": True}})).status_code == 200
        updated = "2026-07-01T12:00:00Z"
        merge = FakeGitHub.payload(SHA_A, updated, number=51, state="closed", merged_at=updated)
        await signed_pull_delivery("former-merge", "closed", merge)
        observed = (await editor.get(links_path)).json()[0]
        assert observed["status"] == "merged"
        edit = {"url": second_url, **key_edit}
        notes = {"note": "Before", "optional": True}
        if writer == "mcp":
            notes = {"note": "After"}
            edit.update(title="Replacement", status=observed["status"], metadata_json={
                key: value for key, value in observed["metadata_json"].items() if key != "optional"
            })
            edit["metadata_json"].update(notes)
        saved = await editor.put(edit_path, json=edit)
        assert saved.status_code == 200, saved.text
        row = saved.json()
        assert (row["id"], row["url"], row["external_key"], row["status"]) == (link_id, second_url, expected_key, None)
        assert row["title"] == edit.get("title", observed["title"])
        owner, repo = ("Example", "Project") if writer == "mcp" else ("example", "project")
        assert row["metadata_json"] == {
            "github_type": "pull_request", "owner": owner, "repo": repo,
            "repo_full_name": f"{owner}/{repo}", "number": 52, **notes,
        }
        assert (await editor.get(links_path)).json() == [row]
        async with factory() as db:
            assert (await db.get(ExternalLink, link_id)).github_merge_observation is None

        async with transport_api("mcp", factory, monkeypatch) as mcp:
            ok, listed = await mcp(PM_KEY, "workspace_list_external_links", "GET", "",
                                   arguments={"entity_type": "task", "entity_id": task_id})
            assert ok and listed == [row]
            if writer == "mcp":
                ok, replay = await mcp(PM_KEY, "workspace_create_task_github_link", "POST", "", arguments=create_args)
                assert ok and replay == original
                assert (await editor.get(links_path)).json() == [row]

        fresh = await editor.post(f"{links_path}/github", json={"url": first_url})
        assert fresh.status_code == 201, fresh.text
        registered = fresh.json()
        assert registered["id"] != link_id
        assert (registered["url"], registered["external_key"], registered["status"]) == (
            first_url, "example/project#51", None,
        )
        for number in (51, 52):
            conflict = await editor.post(f"{links_path}/github", json={"url": f"{REPO}/pull/{number}"})
            assert conflict.status_code == 409, conflict.text
        if expected_key == "example/project#53":
            distinct = await editor.post(f"{links_path}/github", json={"url": f"{REPO}/pull/53"})
            assert distinct.status_code == 201, distinct.text
            assert distinct.json()["id"] not in {link_id, registered["id"]}

        await signed_pull_delivery("former-merge", "closed", merge)
        duplicate = await signed_pull_delivery("former-merge", "closed", merge)
        assert duplicate["ignored_reason"] == "duplicate_delivery"
        links = (await editor.get(links_path)).json()
        assert links[0] == row
        assert links[1]["id"] == registered["id"] and links[1]["status"] == "merged"
    async with factory() as db:
        assert (await db.get(ExternalLink, link_id)).github_merge_observation is None
        assert (await db.get(ExternalLink, registered["id"])).github_merge_observation == {
            "external_key": "example/project#51", "base_ref": "main", "merge_commit_sha": MERGE,
        }


@pytest.mark.parametrize(("destination", "url", "expected_key", "identity"), [
    pytest.param("clear", None, None, {}, id="null-url"),
    pytest.param("clear", " ", None, {}, id="blank-url"),
    pytest.param("custom", None, None, {}, id="provider-only"),
    pytest.param("generic", "https://example.com/handbook", "handbook", {}, id="generic-url"),
    pytest.param("github", f"{REPO}/issues/51", "example/project#51", {"github_type": "issue", "number": 51},
                 id="issue"),
    pytest.param("github", f"{REPO}/tree/Release", "example/project@Release", {"github_type": "branch", "branch": "Release"},
                 id="branch"),
    pytest.param("github", f"{REPO}/releases/tag/v2", "example/project@refs/tags/v2", {"github_type": "tag", "tag": "v2"},
                 id="tag"),
    pytest.param("github", f"{REPO}/pull/51/commits/{SHA_A}", f"example/project@{SHA_A}",
                 {"github_type": "commit", "sha": SHA_A}, id="commit-under-pull"),
])
async def test_task_link_edits_can_leave_pull_membership(
    managed_store, github, signed_pull_delivery, destination, url, expected_key, identity,
):
    factory, scenario, tokens, _ = managed_store
    task_id = scenario.tasks["planned"]
    links_path = f"/api/tasks/{task_id}/external-links"
    original_url = f"{REPO}/pull/51"
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as editor:
        created = await editor.post(f"{links_path}/github", json={"url": original_url})
        assert created.status_code == 201, created.text
        link_id = created.json()["id"]
        edit_path = f"/api/external-links/{link_id}"
        assert (await editor.put(edit_path, json={"metadata_json": {"note": "Original"}})).status_code == 200
        updated = "2026-07-01T12:00:00Z"
        merge = FakeGitHub.payload(SHA_A, updated, number=51, state="closed", merged_at=updated)
        await signed_pull_delivery("former-merge", "closed", merge)
        before = (await editor.get(links_path)).json()[0]
        assert before["status"] == "merged"

        edit = {"provider": "custom"} if destination == "custom" else {"url": url}
        note = "Original"
        if destination != "clear":
            note = "Edited"
            edit.update(external_key=before["external_key"], status=before["status"],
                        metadata_json={**before["metadata_json"], "note": note})
        if destination == "generic":
            edit["external_key"] = "handbook"
        saved = await editor.put(edit_path, json=edit)
        assert saved.status_code == 200, saved.text
        row = saved.json()
        assert row["provider"] == ("custom" if destination == "custom" else "github")
        expected_url = original_url if destination == "custom" else (None if destination == "clear" else url)
        assert (row["id"], row["url"], row["external_key"], row["status"]) == (link_id, expected_url, expected_key, None)
        if identity:
            identity = {**identity, "owner": "example", "repo": "project", "repo_full_name": "example/project"}
        assert row["metadata_json"] == {**identity, "note": note}
        view = (await editor.get(f"/api/tasks/{task_id}/github-reconciliation")).json()
        assert view["pull_requests"] == []
        await signed_pull_delivery("former-merge", "closed", merge)
        assert (await editor.get(links_path)).json() == [row]

        if destination == "custom":
            ordinary = {"title": "Deploy guide", "status": "ready", "metadata_json": {"owner": "Documentation", "note": "New"}}
            updated_link = await editor.put(edit_path, json=ordinary)
            assert updated_link.status_code == 200, updated_link.text
            assert all(updated_link.json()[field] == value for field, value in ordinary.items())
            assert (await editor.get(links_path)).json() == [updated_link.json()]

        fresh = await editor.post(f"{links_path}/github", json={"url": original_url})
        assert fresh.status_code == 201, fresh.text
        assert fresh.json()["id"] != link_id and fresh.json()["status"] is None

    async with factory() as db:
        assert (await db.get(ExternalLink, link_id)).github_merge_observation is None


@pytest.mark.parametrize(("origin", "expected_key"), [
    pytest.param("issue", "example/project#52", id="typed-issue"),
    pytest.param("branch", "example/project#52", id="typed-branch"),
    pytest.param("custom", "release-note", id="provider-only"),
])
async def test_task_link_edits_can_enter_pull_membership(managed_store, origin, expected_key):
    factory, scenario, tokens, _ = managed_store
    task_id = scenario.tasks["planned"]
    links_path = f"/api/tasks/{task_id}/external-links"
    pull_url = f"{REPO}/pull/52"
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as editor:
        if origin == "custom":
            created = await editor.post(links_path, json={
                "provider": "custom", "url": pull_url, "external_key": "release-note",
            })
            edit = {"provider": "github"}
        else:
            url = f"{REPO}/issues/51" if origin == "issue" else f"{REPO}/tree/Release"
            created = await editor.post(f"{links_path}/github", json={"url": url})
            edit = {"url": pull_url}
        assert created.status_code == 201, created.text
        if origin == "branch":
            edit["external_key"] = created.json()["external_key"]
        link_id = created.json()["id"]
        edit_path = f"/api/external-links/{link_id}"
        original = await editor.put(edit_path, json={
            "status": "ready", "metadata_json": {**created.json()["metadata_json"], "note": "Release instructions"},
        })
        assert original.status_code == 200, original.text
        assert original.json()["status"] == "ready"
        updated = await editor.put(edit_path, json=edit)
        assert updated.status_code == 200, updated.text
        row = updated.json()
        assert (row["id"], row["provider"], row["url"], row["external_key"], row["status"]) == (
            link_id, "github", pull_url, expected_key, None,
        )
        assert row["metadata_json"] == {
            "github_type": "pull_request", "owner": "example", "repo": "project", "repo_full_name": "example/project",
            "number": 52, "note": "Release instructions",
        }
        assert (await editor.get(links_path)).json() == [row]
        view = (await editor.get(f"/api/tasks/{task_id}/github-reconciliation")).json()
        assert [(pull["link_id"], pull["state"], pull["target_branch"]) for pull in view["pull_requests"]] == [
            (link_id, "unobserved", None),
        ]
        if origin == "issue":
            issue = await editor.post(f"{links_path}/github", json={"url": f"{REPO}/issues/52"})
            assert issue.status_code == 201, issue.text
            assert issue.json()["external_key"] == row["external_key"] and issue.json()["id"] != link_id
            assert (await editor.post(f"{links_path}/github", json={"url": f"{REPO}/issues/52"})).status_code == 409
    async with factory() as db:
        assert (await db.get(ExternalLink, link_id)).github_merge_observation is None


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
async def test_catch_up_records_the_missed_merge_and_releases_the_dependent(
        linked_team, managed_store, github, transport, monkeypatch):
    factory, prerequisite, dependent, _ = linked_team
    await _review_submissions(managed_store, prerequisite, {39: SHA_A})
    github.pull = github.payload(SHA_A, "2026-11-24T12:00:00Z", state="closed", merged_at="2026-11-24T12:00:00Z")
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
@pytest.mark.parametrize("case", ["heads_match", "one_head_moved", "late_submission", "provider_error_and_match"])
async def test_catch_up_over_several_links_keeps_acceptance_only_for_the_submitted_heads(
        linked_team, managed_store, github, transport, case, monkeypatch):
    factory, prerequisite, dependent, _ = linked_team
    _, scenario, tokens, _ = managed_store
    merged_at = "2026-11-24T12:00:00Z"
    async with factory() as db:
        with internal_authority(db):
            await ExternalLinkService(db).create_task_github_link(prerequisite, f"{REPO}/pull/40", commit=False)
        await db.commit()
    reviewed = {39: SHA_A} if case == "late_submission" else {39: SHA_A, 40: SHA_B}
    receipt = await _review_submissions(managed_store, prerequisite, reviewed)
    if case == "late_submission":
        async with factory() as db:
            with internal_authority(db):
                db.add(_submitted_run(prerequisite, scenario.actors[0], 40, SHA_B))
                await db.commit()
    heads = {39: SHA_A, 40: "f" * 40 if case == "one_head_moved" else SHA_B}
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
    async with client(tokens[1]) as reviewer:
        history = await reviewer.get(f"/api/tasks/{prerequisite}/reviews")
        current = await reviewer.get(f"/api/tasks/{prerequisite}/reviews/current")
    assert history.status_code == 200 and history.json() == [receipt]
    remains_current = case in ("heads_match", "provider_error_and_match")
    assert current.status_code == 200 and current.json() == {
        "task_version": task.version, "review": receipt if remains_current else None}
    first, second = view["pull_requests"]
    assert first["state"] == "merged" and first["observed_head_sha"] == SHA_A
    assert after["merge"]["verified"] and after["merge"]["state"] == "merged_on_target"
    if not remains_current:
        assert task.accepted_version == version_before and preserved == []
        assert not view["accepted"] and not after["ready"] and after["hold"]["case"] == "not_accepted"
    else:
        assert task.accepted_version == task.version and len(preserved) == 1
        assert view["accepted"]
        assert after["ready"] and after["hold"] is None, json.dumps(after)
    assert second["submitted_sha"] == SHA_B
    if case == "provider_error_and_match":
        assert second["observation_error"] == "GitHub returned 500"
        # The merge verified before the review stays recorded; the failed read changes nothing.
        assert second["state"] == "merged" and second["observed_head_sha"] == SHA_B
    else:
        assert second["state"] == "merged" and second["observed_head_sha"] == heads[40]


REPAIR_KEY = "delivery-tools-repair-pm-key"


@pytest.fixture
async def accepted_unlinked(managed_store):
    """A closed prerequisite accepted on a submitted pull request that was never linked to it."""
    factory, scenario, _, _ = managed_store
    prerequisite, dependent = scenario.tasks["planned"], scenario.tasks["other_project"]
    async with factory() as db:
        # Reopening returns the task to work, so an agent credential also needs work:execute.
        scopes = ["planning:read", "planning:write", "tasks:read", "tasks:write", "work:execute"]
        await _agent(db, REPAIR_KEY, "Repair PM", scopes=scopes,
                     memberships={project: "manager" for project in scenario.projects})
        with internal_authority(db):
            db.add(_submitted_run(prerequisite, scenario.actors[0], 39, SHA_A))
            await db.flush()
            reviewer = Principal(kind="human", display_name="Independent reviewer")
            db.add(reviewer)
            await db.flush()
            from tests.test_acceptance_attribution import historical_acceptance
            await historical_acceptance(db, await db.get(Task, prerequisite), reviewer.id)
    return factory, prerequisite, dependent


async def _accepted(factory, task_id):
    async with factory() as db:
        with internal_authority(db):
            task = await db.get(Task, task_id)
            return task.accepted_version == task.version


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_linking_the_merged_pull_request_after_closure_keeps_the_dependent_released(
        accepted_unlinked, github, transport, monkeypatch):
    factory, prerequisite, dependent = accepted_unlinked
    github.pull = github.payload(SHA_A, "2026-11-24T12:00:00Z", state="closed", merged_at="2026-11-24T12:00:00Z")
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, (edge,) = await _add(call, REPAIR_KEY, dependent, prerequisite, await _version(factory, dependent), "main", "add")
        assert ok and edge["reason"] == "prerequisite_merge_not_observed", edge
        url = f"{REPO}/pull/39"
        if transport == "rest":
            ok, link = await call(REPAIR_KEY, None, "POST", f"/api/tasks/{prerequisite}/external-links/github",
                                  body={"url": url})
        else:
            ok, link = await call(REPAIR_KEY, "workspace_create_task_github_link", "POST", "", arguments={
                "task_id": prerequisite, "url": url, "idempotency_key": "late-link", "rationale": "Record the merged PR",
                "correlation_id": "late-link"})
        assert ok, link
        assert await _accepted(factory, prerequisite)
        ok, (linked,) = await _list(call, REPAIR_KEY, dependent)
        assert ok and linked["reason"] == "prerequisite_merge_not_observed" and linked["hold"]["next_owner"] == "pm"
        ok, view = await call(REPAIR_KEY, "agent_run_github_catch_up", "POST",
                              f"/api/tasks/{prerequisite}/github-reconciliation/catch-up",
                              arguments={"task_id": prerequisite})
        assert ok and view["accepted"] and view["pull_requests"][0]["state"] == "merged", view
        ok, (after,) = await _list(call, REPAIR_KEY, dependent)
    assert ok and after["ready"] and after["hold"] is None, json.dumps(after)
    assert await _accepted(factory, prerequisite)


@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_the_stale_acceptance_hold_names_a_reopen_command_that_succeeds_verbatim(
        accepted_unlinked, transport, monkeypatch):
    factory, prerequisite, dependent = accepted_unlinked
    async with factory() as db:
        with internal_authority(db):
            (await db.get(Task, prerequisite)).version += 1
        await db.commit()
    async with transport_api(transport, factory, monkeypatch) as call:
        ok, (edge,) = await _add(call, REPAIR_KEY, dependent, prerequisite, await _version(factory, dependent), "main", "add")
        assert ok and edge["reason"] == "prerequisite_acceptance_required", edge
        command = edge["hold"]["command"]
        assert command["rest"] in edge["hold"]["next_action"] and command["mcp"] in edge["hold"]["next_action"]
        # The status route cannot leave closed, which is why the hold names the task command.
        if transport == "rest":
            ok, refused = await call(REPAIR_KEY, None, "PUT", f"/api/tasks/{prerequisite}/status", body={
                "status": "active", "expected_version": command["payload"]["expected_version"], "reason": "Reopen"})
            assert not ok, refused
            method, path = command["rest"].split(" ", 1)
            ok, reopened = await call(REPAIR_KEY, None, method, path, body=command["payload"])
        else:
            ok, reopened = await call(REPAIR_KEY, command["mcp"], "POST", "", arguments=command["mcp_arguments"])
        assert ok, reopened
    assert reopened["status"] == "active" and reopened["id"] == prerequisite
    async with factory() as db:
        with internal_authority(db):
            task = await db.get(Task, prerequisite)
            assert task.status == "active" and task.accepted_version is None
