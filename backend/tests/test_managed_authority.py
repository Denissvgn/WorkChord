"""Real principal, transport, scoped-read and command-denial contracts."""

from datetime import timedelta
import json

import httpx
import jwt
import pytest
import pytest_asyncio
from cryptography.hazmat.primitives.asymmetric import rsa
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from app.config import get_settings
from app.main import app
from app.models.identity import Principal, IdentitySubject, ProjectMembership, WorkspaceMembership, WorkspaceAuthorityState
from app.models.recovery import ApplicationSnapshot
from app.models.saved_view import SavedView
from app.models.task import Task
from app.models.user_session import UserSession
from app.services.identity_service import digest, validate_id_token
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store


@pytest_asyncio.fixture
async def managed_store(delivery_store, monkeypatch):
    factory, scenario, snapshots = delivery_store
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
    monkeypatch.setenv("CORS_ORIGINS", '["https://test"]')
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "managed-operator-fixture")
    get_settings.cache_clear()
    tokens = ["a" * 43, "b" * 43]
    async with factory() as db:
        humans = [Principal(kind="human", display_name="Same display name") for _ in range(2)]
        system = Principal(kind="system", display_name="Operator API")
        db.add_all([*humans, system])
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=system.id))
        for i, human in enumerate(humans):
            db.add(IdentitySubject(principal_id=human.id, issuer="https://issuer.example", subject=f"subject-{i}"))
            db.add(ProjectMembership(principal_id=human.id, project_id=scenario.projects[i], role="editor"))
            db.add(UserSession(principal_id=human.id, session_token_hash=digest(tokens[i]), csrf_token=f"csrf-{i}",
                ip_address="192.0.2.1", user_agent="same-browser", authenticated_at=utc_now(), expires_at=utc_now() + timedelta(hours=1)))
        worker = Principal(kind="agent", display_name="Worker", agent_actor_id=scenario.actors[0])
        db.add(worker)
        await db.flush()
        db.add(ProjectMembership(principal_id=worker.id, project_id=scenario.projects[0], role="executor"))
        await db.commit()
        principal_ids = [p.id for p in humans]
    try:
        yield factory, scenario, tokens, principal_ids
    finally:
        get_settings.cache_clear()


def client(token=None, **headers):
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
        cookies={"workchord_session": token} if token else {}, headers=headers)


async def test_workspace_owner_deletes_empty_project_with_retained_audit(managed_store):
    from app.models.identity import CommandAudit
    from app.models.project import Project

    factory, _, tokens, principal_ids = managed_store
    async with factory() as db:
        db.add(WorkspaceMembership(principal_id=principal_ids[0], role="owner"))
        await db.commit()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
        base_url="https://test", cookies={"workchord_session": tokens[0]},
        headers={"X-CSRF-Token": "csrf-0", "Origin": "https://test"}) as owner:
        created = await owner.post("/api/projects", json={"name": "Empty project"})
        assert created.status_code == 201, created.text
        project_id = created.json()["id"]
        deleted = await owner.delete(f"/api/projects/{project_id}", headers={"X-Correlation-ID": "empty-project-deletion"})
        assert deleted.status_code == 200, deleted.text
    async with factory() as db:
        assert await db.get(Project, project_id) is None
        audits = (await db.scalars(select(CommandAudit).where(
            CommandAudit.action.like("projects:%"), CommandAudit.correlation_id == "empty-project-deletion"))).all()
        assert audits
        assert all(row.principal_id == principal_ids[0] and row.project_id is None for row in audits)
        assert any(row.details.get("entity_id") == project_id for row in audits)
        assert all(row.details.get("original_project_id") == project_id for row in audits)


async def create_empty_project_as_owner(managed_store):
    factory, _, tokens, principal_ids = managed_store
    async with factory() as db:
        db.add(WorkspaceMembership(principal_id=principal_ids[0], role="owner"))
        await db.commit()
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0", "Origin": "https://test"}) as owner:
        result = await owner.post("/api/projects", json={"name": "Disposable project"})
        assert result.status_code == 201, result.text
        return result.json()["id"]


@pytest.mark.parametrize("credential", ["owner", "operator"])
async def test_project_deletion_has_one_attributable_audit_and_outbox_outcome(managed_store, credential):
    from app.models.identity import CommandAudit
    from app.models.outbound_webhook import OutboundWebhookEvent
    from app.models.project import Project

    project_id = await create_empty_project_as_owner(managed_store)
    factory, _, tokens, principal_ids = managed_store
    headers = {"X-Correlation-ID": "project-removal", "X-Command-Reason": "Retire empty scope"}
    if credential == "owner":
        headers.update({"X-CSRF-Token": "csrf-0", "Origin": "https://test"})
        connection = client(tokens[0], **headers)
    else:
        headers["X-Admin-API-Key"] = "managed-operator-fixture"
        connection = client(**headers)
    async with connection as authorized:
        removed = await authorized.delete(f"/api/projects/{project_id}")
        assert removed.status_code == 200, removed.text
        assert (await authorized.delete(f"/api/projects/{project_id}")).status_code == 404
    async with factory() as db:
        assert await db.get(Project, project_id) is None
        rows = (await db.scalars(select(CommandAudit).where(CommandAudit.correlation_id == "project-removal"))).all()
        project_audits = [row for row in rows if row.action == "projects:delete"]
        assert len(project_audits) == 1
        deleted = project_audits[0]
        assert deleted.details["original_project_id"] == project_id
        assert deleted.project_id is None and deleted.reason == "Retire empty scope" and deleted.source == "rest"
        assert deleted.principal_id is not None
        if credential == "owner":
            assert deleted.principal_id == principal_ids[0]
        assert all(row.project_id is None and row.details["original_project_id"] == project_id for row in rows)
        assert await db.scalar(select(func.count()).select_from(OutboundWebhookEvent).where(
            OutboundWebhookEvent.event_type == "project.deleted", OutboundWebhookEvent.entity_id == project_id)) == 1


@pytest.mark.parametrize("role", ["viewer", "editor", "executor", "reviewer"])
async def test_scoped_nonmanager_deletion_is_denied_without_domain_changes(managed_store, role):
    from app.models.identity import CommandAudit
    from app.models.outbound_webhook import OutboundWebhookEvent
    from app.models.project import Project

    project_id = await create_empty_project_as_owner(managed_store)
    factory, _, tokens, principal_ids = managed_store
    async with factory() as db:
        db.add(ProjectMembership(principal_id=principal_ids[1], project_id=project_id, role=role))
        await db.commit()
        audit_count = await db.scalar(select(func.count()).select_from(CommandAudit))
        event_count = await db.scalar(select(func.count()).select_from(OutboundWebhookEvent))
    async with client(tokens[1], **{"X-CSRF-Token": "csrf-1", "Origin": "https://test"}) as scoped:
        response = await scoped.delete(f"/api/projects/{project_id}")
        assert response.status_code == 403, response.text
    async with factory() as db:
        assert await db.get(Project, project_id) is not None
        assert await db.scalar(select(func.count()).select_from(CommandAudit)) == audit_count
        assert await db.scalar(select(func.count()).select_from(OutboundWebhookEvent)) == event_count


@pytest.mark.parametrize("failure_point", ["before_delete", "outbox", "after_outbox", "audit"])
async def test_project_delete_failures_roll_back_domain_audit_and_outbox(managed_store, monkeypatch, failure_point):
    from sqlalchemy import event
    from sqlalchemy.ext.asyncio import AsyncSession
    from app.models.identity import CommandAudit
    from app.models.outbound_webhook import OutboundWebhookEvent
    from app.models.project import Project
    from app.services import project_service

    project_id = await create_empty_project_as_owner(managed_store)
    factory, _, tokens, _ = managed_store
    async with factory() as db:
        audit_count = await db.scalar(select(func.count()).select_from(CommandAudit))
        event_count = await db.scalar(select(func.count()).select_from(OutboundWebhookEvent))

    async def fail(*_args, **_kwargs):
        raise RuntimeError("Injected project deletion failure")

    hook_class = hook_name = hook = None
    if failure_point == "before_delete":
        original = AsyncSession.delete
        async def delete(db, obj):
            if isinstance(obj, Project):
                await fail()
            return await original(db, obj)
        monkeypatch.setattr(AsyncSession, "delete", delete)
    elif failure_point == "outbox":
        monkeypatch.setattr(project_service, "emit_outbound_webhook_event", fail)
    else:
        hook_class, hook_name = (OutboundWebhookEvent, "after_insert") if failure_point == "after_outbox" else (CommandAudit, "before_insert")
        def hook(_mapper, _connection, obj):
            if isinstance(obj, OutboundWebhookEvent) and obj.event_type == "project.deleted" or isinstance(obj, CommandAudit) and obj.correlation_id == "failed-project-removal":
                raise RuntimeError("Injected project deletion failure")
        event.listen(hook_class, hook_name, hook)
    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app, raise_app_exceptions=False),
            base_url="https://test", cookies={"workchord_session": tokens[0]}, headers={
                "X-CSRF-Token": "csrf-0", "Origin": "https://test", "X-Correlation-ID": "failed-project-removal"}) as owner:
            response = await owner.delete(f"/api/projects/{project_id}")
            assert response.status_code == 500
    finally:
        if hook is not None:
            event.remove(hook_class, hook_name, hook)
    async with factory() as db:
        assert await db.get(Project, project_id) is not None
        assert await db.scalar(select(func.count()).select_from(CommandAudit)) == audit_count
        assert await db.scalar(select(func.count()).select_from(OutboundWebhookEvent)) == event_count


async def test_command_audit_details_cannot_be_rewritten(managed_store):
    from app.models.identity import CommandAudit
    from app.models.project import Project

    project_id = await create_empty_project_as_owner(managed_store)
    factory, _, tokens, _ = managed_store
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0", "Origin": "https://test", "X-Correlation-ID": "immutable-removal"}) as owner:
        assert (await owner.delete(f"/api/projects/{project_id}")).status_code == 200
    async with factory() as db:
        row = await db.scalar(select(CommandAudit).where(CommandAudit.correlation_id == "immutable-removal", CommandAudit.action == "projects:delete"))
        row.details = {"original_project_id": 999}
        with pytest.raises(ValueError, match="append-only"):
            await db.commit()
        await db.rollback()
        with pytest.raises(ValueError, match="append-only"):
            await db.execute(update(CommandAudit).values(details={}))
    async with factory() as db:
        row = await db.scalar(select(CommandAudit).where(CommandAudit.correlation_id == "immutable-removal", CommandAudit.action == "projects:delete"))
        assert row.details["original_project_id"] == project_id and await db.get(Project, project_id) is None


@pytest.mark.parametrize("state", ["queued", "accepted"])
async def test_project_deletion_refuses_live_assignment_scope_without_partial_detach(managed_store, state):
    from app.models.agent import AgentTaskAssignment
    from app.models.project import Project

    factory, scenario, tokens, principal_ids = managed_store
    async with factory() as db:
        db.add(WorkspaceMembership(principal_id=principal_ids[0], role="owner"))
        db.add(AgentTaskAssignment(task_id=scenario.tasks["planned"], actor_id=scenario.actors[0],
            purpose="execution", state=state, task_version=1))
        await db.commit()
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0", "Origin": "https://test"}) as owner:
        response = await owner.delete(f"/api/projects/{scenario.projects[0]}?detach_tasks=true")
        assert response.status_code == 409, response.text
        assert response.json()["detail"]["code"] == "project_execution_in_use"
    async with factory() as db:
        assert await db.get(Project, scenario.projects[0]) is not None
        assert (await db.get(Task, scenario.tasks["planned"])).project_id == scenario.projects[0]


async def test_managed_mode_rejects_missing_forged_and_conflicting_identity(managed_store):
    _, scenario, tokens, _ = managed_store
    async with client() as anonymous:
        assert (await anonymous.get("/api/projects")).status_code == 401
    async with client("forged") as forged:
        assert (await forged.get("/api/projects")).status_code == 401
    async with client(tokens[0], **{"X-Agent-API-Key": scenario.actor_keys[0]}) as mixed:
        response = await mixed.get("/api/projects")
        assert response.status_code == 401
        assert response.json()["detail"]["code"] == "conflicting_credentials"


async def test_admin_call_before_the_identity_repair_names_the_repairs_only_step(managed_store):
    factory, _, _, _ = managed_store
    async with factory() as db:
        state = await db.get(WorkspaceAuthorityState, 1)
        state.operator_principal_id = None
        await db.commit()
    async with client(**{"X-Admin-API-Key": "managed-operator-fixture"}) as operator:
        response = await operator.get("/api/projects")
    assert response.status_code == 503
    detail = response.json()["detail"]
    assert detail["code"] == "identity_migration_required"
    assert detail["next_step"]["kind"] == "run_repairs_only"
    assert "--repairs-only" in detail["next_step"]["message"]


async def test_project_reads_hide_unrelated_ids_counts_and_people(managed_store):
    _, scenario, tokens, _ = managed_store
    async with client(tokens[0]) as first:
        projects = await first.get("/api/projects")
        assert projects.status_code == 200, projects.text
        assert [p["id"] for p in projects.json()] == [scenario.projects[0]]
        for path in [f"/api/projects/{scenario.projects[1]}", f"/api/tasks/{scenario.tasks['other_project']}",
                     f"/api/iterations/{scenario.iterations[1]}/snapshots"]:
            result = await first.get(path)
            assert result.status_code in {403, 404}, (path, result.text)
            assert "Harbor" not in result.text
        own = await first.get(f"/api/iterations/{scenario.iterations[0]}/tasks")
        assert own.status_code == 200, own.text
        assert "Harbor" not in own.text
        me = await first.get("/api/auth/me")
        assert me.json()["workspace_role"] is None
        assert me.json()["authenticated"] is True


async def test_pipeline_pages_and_counts_follow_project_access(managed_store):
    _, scenario, tokens, _ = managed_store
    async with client() as anonymous:
        assert (await anonymous.get("/api/agent/pipeline/page")).status_code == 401
    async with client(tokens[0]) as member:
        legacy = await member.get("/api/agent/pipeline")
        assert legacy.status_code == 200, legacy.text
        expected = legacy.json()
        assert any(expected.values())
        for stage, tasks in expected.items():
            reply = await member.get("/api/agent/pipeline/page", params={"stage": stage})
            assert reply.status_code == 200, reply.text
            data = reply.json()
            assert data["counts"] == {name: len(items) for name, items in expected.items()}
            assert [item["id"] for item in data["items"]] == [item["id"] for item in tasks]
            assert all(item["project_id"] == scenario.projects[0] for item in data["items"])
        hidden = await member.get("/api/agent/pipeline/page", params={"project_id": scenario.projects[1]})
        assert hidden.status_code == 200, hidden.text
        assert not hidden.json()["items"]
        assert not any(hidden.json()["counts"].values())


async def test_cookie_mutations_require_request_integrity(managed_store):
    _, scenario, tokens, _ = managed_store
    path = f"/api/tasks/{scenario.tasks['planned']}"
    async with client(tokens[0]) as first:
        denied = await first.put(path, json={"title": "Missing integrity"})
        assert denied.status_code == 403
        allowed = await first.put(path, json={"title": "Authorized edit", "expected_version": 1},
            headers={"X-CSRF-Token": "csrf-0", "Origin": "https://test"})
        assert allowed.status_code == 200, allowed.text
        assert (await first.get(path)).json()["title"] == "Authorized edit"
        cross_site = await first.put(path, json={"title": "Wrong origin"},
            headers={"X-CSRF-Token": "csrf-0", "Origin": "https://foreign.example"})
        assert cross_site.status_code == 403


async def test_execution_actor_cannot_accept_via_ordinary_status_route(managed_store):
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        before_snapshots = await db.scalar(select(func.count()).select_from(ApplicationSnapshot))
    async with client(**{"X-Agent-API-Key": scenario.actor_keys[0]}) as worker:
        response = await worker.put(f"/api/tasks/{scenario.tasks['resolved']}/status", json={"status": "closed", "expected_version": 1})
        assert response.status_code == 403, response.text
        assert response.json()["detail"]["code"] == "independent_review_required"
    async with factory() as db:
        assert (await db.get(Task, scenario.tasks["resolved"])).status == "resolved"
        assert await db.scalar(select(func.count()).select_from(ApplicationSnapshot)) == before_snapshots


async def test_viewer_cannot_reorder_via_bulk_sql(managed_store):
    factory, scenario, tokens, ids = managed_store
    async with factory() as db:
        membership = await db.get(ProjectMembership, (ids[0], scenario.projects[0]))
        membership.role = "viewer"
        await db.commit()
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as viewer:
        response = await viewer.post("/api/tasks/reorder", json={"task_ids": [scenario.tasks["active"], scenario.tasks["planned"]], "iteration_id": scenario.iterations[0]})
        assert response.status_code == 403, response.text


async def test_guest_transfer_requires_token_and_preserves_original_attribution(managed_store):
    factory, _, tokens, ids = managed_store
    proof = "g" * 43
    async with factory() as db:
        guest = UserSession(session_token_hash=digest(proof), ip_address="192.0.2.9", expires_at=utc_now() + timedelta(days=1))
        db.add(guest)
        await db.flush()
        view = SavedView(name="Guest view", scope="personal", view_type="tasks", created_by_session_id=guest.id)
        db.add(view)
        await db.commit()
        guest_id, view_id = guest.id, view.id
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as human:
        denied = await human.post("/api/auth/transfer-guest", json={"guest_session_id": guest_id})
        assert denied.status_code == 403
        transferred = await human.post("/api/auth/transfer-guest", json={"guest_token": proof})
        assert transferred.status_code == 200, transferred.text
        again = await human.post("/api/auth/transfer-guest", json={"guest_token": proof})
        assert again.status_code == 200
        assert again.json()["already_transferred"] is True
    async with factory() as db:
        view = await db.get(SavedView, view_id)
        assert view.owner_principal_id == ids[0]
        assert view.created_by_session_id == guest_id
        assert (await db.get(UserSession, guest_id)).principal_id is None
    async with client(tokens[1], **{"X-CSRF-Token": "csrf-1"}) as other:
        assert (await other.post("/api/auth/transfer-guest", json={"guest_token": proof})).status_code == 403


async def test_logout_revokes_bearer_and_cookie_access(managed_store):
    _, _, tokens, _ = managed_store
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as human:
        assert (await human.post("/api/auth/logout")).status_code == 200
    async with client(**{"Authorization": "Bearer " + tokens[0]}) as replay:
        assert (await replay.get("/api/projects")).status_code == 401


async def test_issuer_subject_unique_without_name_or_ip_identity(managed_store):
    factory, _, _, ids = managed_store
    assert ids[0] != ids[1]
    async with factory() as db:
        db.add(IdentitySubject(principal_id=ids[1], issuer="https://issuer.example", subject="subject-0"))
        with pytest.raises(IntegrityError):
            await db.flush()
        await db.rollback()


def test_oidc_signature_nonce_issuer_audience_and_expiry(monkeypatch):
    monkeypatch.setenv("OIDC_ISSUER_URL", "https://issuer.example")
    monkeypatch.setenv("OIDC_CLIENT_ID", "workchord-client")
    get_settings.cache_clear()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key()))
    jwk["kid"] = "trusted"
    claims = {"iss": "https://issuer.example", "sub": "verified-subject", "aud": "workchord-client",
              "iat": int(utc_now().timestamp()), "exp": int((utc_now() + timedelta(minutes=5)).timestamp()), "nonce": "bound-nonce"}
    token = jwt.encode(claims, key, algorithm="RS256", headers={"kid": "trusted"})
    assert validate_id_token(token, {"keys": [jwk]}, "bound-nonce")["sub"] == "verified-subject"
    from app.authority import AuthorityError
    for override in [{"iss": "https://wrong.example"}, {"aud": "wrong-client"}, {"nonce": "wrong-nonce"}, {"exp": 1}]:
        invalid = jwt.encode({**claims, **override}, key, algorithm="RS256", headers={"kid": "trusted"})
        with pytest.raises(AuthorityError):
            validate_id_token(invalid, {"keys": [jwk]}, "bound-nonce")
    forged = jwt.encode(claims, "attacker-supplied-secret-with-32-characters", algorithm="HS256", headers={"kid": "trusted"})
    with pytest.raises(AuthorityError):
        validate_id_token(forged, {"keys": [jwk]}, "bound-nonce")
    get_settings.cache_clear()


async def test_viewer_denials_cover_alternate_commands_and_private_reads(managed_store):
    factory, scenario, tokens, ids = managed_store
    async with factory() as db:
        (await db.get(ProjectMembership, (ids[0], scenario.projects[0]))).role = "viewer"
        await db.commit()
        before = [(task.id, task.version, task.title, task.status) for task in (await db.scalars(select(Task).order_by(Task.id))).all()]
        snapshots = await db.scalar(select(func.count()).select_from(ApplicationSnapshot))
    task_id, iteration_id = scenario.tasks["planned"], scenario.iterations[0]
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as viewer:
        for method, path, body in [
            ("PUT", f"/api/tasks/{task_id}", {"title": "Denied"}),
            ("DELETE", f"/api/tasks/{task_id}", None),
            ("POST", f"/api/tasks/{task_id}/ai/suggest", {"intent": "improve_description"}),
            ("POST", f"/api/iterations/{iteration_id}/tasks/merge", {"task_ids": [task_id, scenario.tasks["active"]], "parent_title": "Denied"}),
            ("POST", f"/api/iterations/{iteration_id}/tasks/batch-update", {"tasks": [{"task_id": task_id, "update": {"title": "Denied"}}]}),
            ("POST", f"/api/iterations/{iteration_id}/schedule", {}),
        ]:
            result = await viewer.request(method, path, json=body)
            assert result.status_code == 403, (method, path, result.status_code, result.text)
        for path in [f"/api/tasks/{scenario.tasks['other_project']}/timeline", f"/api/tasks/{scenario.tasks['other_project']}/status-history",
                     f"/api/iterations/{scenario.iterations[1]}/gantt", f"/api/projects/{scenario.projects[1]}/summary"]:
            result = await viewer.get(path)
            assert result.status_code in {403, 404}, (path, result.text)
            assert "Harbor" not in result.text
    async with factory() as db:
        assert [(task.id, task.version, task.title, task.status) for task in (await db.scalars(select(Task).order_by(Task.id))).all()] == before
        assert await db.scalar(select(func.count()).select_from(ApplicationSnapshot)) == snapshots


async def test_editor_relationship_change_uses_the_shared_version_boundary(managed_store):
    factory, scenario, tokens, _ = managed_store
    task_id = scenario.tasks["planned"]
    async with client(tokens[0], **{"X-CSRF-Token": "csrf-0"}) as editor:
        result = await editor.post(f"/api/tasks/{task_id}/external-links", json={"provider": "custom", "url": "https://example.com/artifact"})
        assert result.status_code == 201, result.text
        task = (await editor.get(f"/api/tasks/{task_id}")).json()
        assert task["version"] == 2
    async with factory() as db:
        assert await db.scalar(select(func.count()).select_from(ApplicationSnapshot)) == 1


async def test_worker_bulk_sql_cannot_bypass_review_authority(managed_store):
    from app.authority import Authority, AuthorityError
    from app.commands import command_transaction
    factory, scenario, _, _ = managed_store
    async with factory() as db:
        principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == scenario.actors[0]))
        db.info['authority'] = Authority(principal.id, 'agent', projects={scenario.projects[0]: 'editor'},
            actor_id=scenario.actors[0], actor_role='worker', scopes=frozenset({'tasks:write'}))
        with pytest.raises(AuthorityError, match='Execution cannot accept'):
            async with command_transaction(db):
                await db.execute(update(Task).where(Task.id == scenario.tasks['resolved']).values(status='closed'))
    async with factory() as db:
        assert (await db.get(Task, scenario.tasks['resolved'])).status == 'resolved'


TRIAGE_VIEW = {"name": "Mine", "view_type": "triage", "scope": "personal", "schema_version": 2,
    "filters_json": {"active": False, "statuses": ["new"], "q": "a&b", "source": "email", "labels": ["calendar"],
                     "needs_details": True}}


def signed_write(csrf):
    return {"X-CSRF-Token": csrf, "Origin": "https://test"}


def refusal_without_the_number(response):
    return response.status_code, "".join(ch for ch in json.dumps(response.json()) if not ch.isdigit())


async def test_personal_triage_view_belongs_to_one_person(managed_store):
    factory, _, tokens, principal_ids = managed_store
    owner_token, again_token, observer_token = "o" * 43, "s" * 43, "r" * 43
    async with factory() as db:
        owner = Principal(kind="human", display_name="Workspace owner")
        db.add(owner)
        await db.flush()
        db.add(WorkspaceMembership(principal_id=owner.id, role="owner"))
        for token, principal_id, csrf, access in ((owner_token, owner.id, "csrf-owner", "full"),
                (again_token, principal_ids[0], "csrf-again", "full"), (observer_token, principal_ids[0], None, "observe")):
            db.add(UserSession(principal_id=principal_id, session_token_hash=digest(token), csrf_token=csrf, access=access,
                ip_address="192.0.2.1", user_agent="same-browser", authenticated_at=utc_now(),
                expires_at=utc_now() + timedelta(hours=1)))
        await db.commit()
    async with client(tokens[0]) as person:
        created = await person.post("/api/saved-views", json=TRIAGE_VIEW, headers=signed_write("csrf-0"))
        assert created.status_code == 201, created.text
        view_id = created.json()["id"]
        assert created.json()["owner_principal_id"] == principal_ids[0]

    for token, csrf in ((tokens[1], "csrf-1"), (owner_token, "csrf-owner")):
        async with client(token) as other:
            listed = await other.get("/api/saved-views?view_type=triage")
            assert listed.status_code == 200
            assert view_id not in [view["id"] for view in listed.json()]
            missing = refusal_without_the_number(await other.get("/api/saved-views/999999"))
            assert missing[0] == 404
            headers = signed_write(csrf)
            for refused in (await other.get(f"/api/saved-views/{view_id}"),
                    await other.put(f"/api/saved-views/{view_id}", json={"name": "Taken"}, headers=headers),
                    await other.delete(f"/api/saved-views/{view_id}", headers=headers),
                    await other.post(f"/api/saved-views/{view_id}/duplicate", json={}, headers=headers)):
                assert refusal_without_the_number(refused) == missing
    async with factory() as db:
        stored = await db.get(SavedView, view_id)
        assert stored.name == "Mine" and stored.owner_principal_id == principal_ids[0]

    async with client(again_token) as again, client(**{"Authorization": f"Bearer {observer_token}"}) as observer:
        for reader in (again, observer):
            assert (await reader.get(f"/api/saved-views/{view_id}")).status_code == 200
            assert view_id in [view["id"] for view in (await reader.get("/api/saved-views?view_type=triage")).json()]
        refused = await observer.delete(f"/api/saved-views/{view_id}")
        assert refused.status_code == 403, refused.text
        assert refused.json()["detail"]["code"] == "read_only_credential"


async def test_local_browsers_and_the_admin_key_each_keep_their_own_triage_views(delivery_store, monkeypatch):
    factory, _, _ = delivery_store
    monkeypatch.setenv("WORKCHORD_AUTH_MODE", "trusted_local")
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "local-operator-fixture")
    get_settings.cache_clear()
    key = {"X-Admin-API-Key": "local-operator-fixture"}
    try:
        async with factory() as db:
            operator = Principal(kind="system", display_name="Operator API")
            db.add(operator)
            await db.flush()
            db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
            await db.commit()
            operator_id = operator.id
        async with client() as first, client() as second:
            for browser in (first, second):
                assert (await browser.get("/api/session/whoami")).status_code == 200
            own = await first.post("/api/saved-views", json=TRIAGE_VIEW)
            assert own.status_code == 201, own.text
            assert own.json()["owner_principal_id"] is None
            assert (await second.get("/api/saved-views?view_type=triage")).json() == []
            assert (await second.get(f"/api/saved-views/{own.json()['id']}")).status_code == 404

            keyed = await first.post("/api/saved-views", json=dict(TRIAGE_VIEW, name="Keyed"), headers=key)
            assert keyed.status_code == 201, keyed.text
            assert keyed.json()["owner_principal_id"] == operator_id
            assert (await second.get(f"/api/saved-views/{keyed.json()['id']}")).status_code == 404
            assert (await second.get(f"/api/saved-views/{keyed.json()['id']}", headers=key)).status_code == 200
    finally:
        get_settings.cache_clear()
