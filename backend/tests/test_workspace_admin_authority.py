"""The workspace admin capability: one authority check for every admin route.

A workspace admin is a signed-in person whose workspace role is owner or
operator, or the static admin key. The matrix below walks the admin route
classes and checks each credential against them.
"""

from datetime import timedelta

import httpx
import pytest
from sqlalchemy import select

from app.main import app
from app.models.identity import CommandAudit, Principal, ProjectMembership, WorkspaceAuthorityState, WorkspaceMembership
from app.models.user_session import UserSession
from app.services.identity_service import digest
from app.utils.time import utc_now
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import managed_store  # noqa: F401  (fixture)


ADMIN_KEY = "managed-operator-fixture"
OBSERVER_TOKEN = "o" * 43


@pytest.fixture(autouse=True)
async def elevated_sessions(managed_store):
    """Both people's sessions hold a live elevation, so these tests see the admin capability alone.

    Sensitive writes without an elevation are covered with the step-up tests.
    """
    factory, _, _, ids = managed_store
    async with factory() as db:
        for session in (await db.scalars(select(UserSession).where(UserSession.principal_id.in_(ids)))).all():
            session.elevated_until = utc_now() + timedelta(hours=1)
        await db.commit()


def client(token=None, csrf=None, **headers):
    if csrf is not None:
        headers.update({"X-CSRF-Token": csrf, "Origin": "https://test"})
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test",
                             cookies={"workchord_session": token} if token else {}, headers=headers)


def key_client(**headers):
    return client(**{"X-Admin-API-Key": ADMIN_KEY, **headers})


def observer_client():
    return client(Authorization=f"Bearer {OBSERVER_TOKEN}")


async def set_role(factory, principal_id, role):
    async with factory() as db:
        existing = await db.get(WorkspaceMembership, principal_id)
        if role is None:
            if existing is not None:
                await db.delete(existing)
        elif existing is None:
            db.add(WorkspaceMembership(principal_id=principal_id, role=role))
        else:
            existing.role = role
        await db.commit()


async def add_observer(factory, principal_id):
    async with factory() as db:
        db.add(UserSession(principal_id=principal_id, session_token_hash=digest(OBSERVER_TOKEN), access="observe",
                           client_label="Admin reader", ip_address="192.0.2.9", authenticated_at=utc_now(),
                           expires_at=utc_now() + timedelta(hours=1)))
        await db.commit()


async def system_principal_id(factory):
    async with factory() as db:
        return (await db.get(WorkspaceAuthorityState, 1)).operator_principal_id


# Admin reads that a workspace member cannot make (class A in the design note).
def admin_reads(scenario):
    iteration = scenario.iterations[0]
    return [
        "/api/auth/principals",
        "/api/maintenance-windows",
        "/api/agent/team-setup/status",
        "/api/agent/team-setup/report",
        "/api/agent/actors",
        "/api/agent/profile-presets",
        "/api/agent/model-catalog",
        "/api/agent/model-bindings",
        "/api/agent/routing-qualification-keys",
        "/api/agent/routing-calibration-contracts",
        "/api/agent/runs/999999",
        f"/api/iterations/{iteration}/export",
        f"/api/iterations/{iteration}/hierarchy-audit",
        "/api/tasks/migration-diagnostics",
    ]


# Admin writes, one or more per route class. The bodies are valid where the route
# checks authority inside the handler; elsewhere the check precedes validation.
# None of them writes outside the test database (scheduling rules are stored in the database).
def admin_writes(scenario, principal_ids):
    iteration = scenario.iterations[0]
    other = principal_ids[1]
    return [
        ("PUT", "/api/system-settings/app", {}),
        ("PUT", "/api/system-settings/llm", {}),
        ("PUT", "/api/email-settings", {}),
        ("PUT", "/api/scheduling-rules", []),  # not a rules object: refused before anything is stored
        ("POST", "/api/outbound-webhooks/targets", {}),
        ("DELETE", "/api/outbound-webhooks/targets/999999", None),
        ("POST", "/api/github/status-automation-rules", {}),
        ("POST", "/api/maintenance-windows", {}),
        ("POST", "/api/agent/team-setup/validate", {}),
        ("POST", "/api/agent/actors", {}),
        ("PATCH", "/api/agent/actors/999999", {}),
        ("POST", "/api/agent/model-catalog", {}),
        ("POST", "/api/agent/model-bindings", {}),
        ("POST", "/api/agent/routing-qualification-keys", {}),
        ("POST", "/api/agent/routing-calibration-contracts", {}),
        ("POST", f"/api/iterations/{iteration}/hierarchy-repair", {}),
        ("POST", f"/api/iterations/{iteration}/snapshots/import-legacy", {}),
        ("POST", f"/api/iterations/{iteration}/snapshots/missing.json/restore", {"confirm": False}),
        ("POST", "/api/iterations/import-context", None),
        ("POST", "/api/auth/sessions/cleanup", None),
        ("PUT", f"/api/auth/principals/{other}", {"enabled": True, "reason": "Confirm access stays on"}),
        ("PUT", f"/api/auth/principals/{other}/profile", {"profile_id": 999999, "reason": "Link the work profile"}),
    ]


def refused(response):
    return response.status_code in {401, 403}


@pytest.mark.parametrize("role", [None, "member"])
async def test_non_admin_sessions_are_refused_every_admin_route(managed_store, role):
    factory, scenario, tokens, ids = managed_store
    await set_role(factory, ids[0], role)
    async with client(tokens[0], csrf="csrf-0") as person:
        for path in admin_reads(scenario):
            result = await person.get(path)
            assert refused(result), (path, result.status_code, result.text)
        for method, path, body in admin_writes(scenario, ids):
            result = await person.request(method, path, json=body)
            assert refused(result), (method, path, result.status_code, result.text)
        assert (await person.get("/api/auth/me")).json()["admin"] is False


@pytest.mark.parametrize("credential", ["owner", "operator", "key"])
async def test_admin_sessions_and_the_key_pass_every_admin_route(managed_store, credential):
    factory, scenario, tokens, ids = managed_store
    if credential == "key":
        connection = key_client()
    else:
        await set_role(factory, ids[0], credential)
        connection = client(tokens[0], csrf="csrf-0")
    async with connection as admin:
        for path in admin_reads(scenario):
            result = await admin.get(path)
            assert not refused(result), (path, result.status_code, result.text)
            assert result.status_code != 503, (path, result.text)
        for method, path, body in admin_writes(scenario, ids):
            result = await admin.request(method, path, json=body)
            assert not refused(result), (method, path, result.status_code, result.text)
            assert result.status_code != 503, (method, path, result.text)
        assert (await admin.get("/api/auth/me")).json()["admin"] is True


async def test_settings_stay_readable_to_members_and_unredacted_for_admins(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "member")
    await set_role(factory, ids[1], "operator")
    async with client(tokens[0]) as member:
        result = await member.get("/api/system-settings")
        assert result.status_code == 200, result.text
        assert result.json()["redacted_fields"]
    async with client(tokens[1]) as admin:
        result = await admin.get("/api/system-settings")
        assert result.status_code == 200, result.text
        assert not result.json().get("redacted_fields")


async def test_read_only_admin_session_reads_but_never_writes(managed_store):
    factory, scenario, _, ids = managed_store
    await set_role(factory, ids[0], "operator")
    await add_observer(factory, ids[0])
    async with observer_client() as observer:
        for path in admin_reads(scenario):
            result = await observer.get(path)
            assert not refused(result), (path, result.status_code, result.text)
        for method, path, body in admin_writes(scenario, ids):
            result = await observer.request(method, path, json=body)
            assert result.status_code == 403, (method, path, result.status_code, result.text)
            assert result.json()["detail"]["code"] == "read_only_credential"
        assert (await observer.get("/api/auth/me")).json()["admin"] is False


async def test_admin_session_write_without_a_valid_csrf_token_is_refused(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    for headers, reason in (({}, "csrf_missing"), ({"X-CSRF-Token": "wrong", "Origin": "https://test"}, "csrf_missing"),
                            ({"X-CSRF-Token": "csrf-0", "Origin": "https://attacker.example"}, "origin_not_allowed")):
        async with client(tokens[0], **headers) as admin:
            result = await admin.post("/api/auth/sessions/cleanup")
            assert result.status_code == 403, result.text
            detail = result.json()["detail"]
            assert detail["code"] == "request_integrity_required" and detail["reason"] == reason
            assert detail.get("origin") == (headers["Origin"] if reason == "origin_not_allowed" else None)
            assert "csrf-0" not in result.text


async def test_revoking_admin_ends_access_on_the_next_request_of_an_open_session(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "owner")
    await set_role(factory, ids[1], "operator")
    async with client(tokens[1], csrf="csrf-1") as operator, client(tokens[0], csrf="csrf-0") as owner:
        assert (await operator.get("/api/auth/principals")).status_code == 200
        revoked = await owner.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "member", "reason": "Admin no longer needed"})
        assert revoked.status_code == 200, revoked.text
        result = await operator.get("/api/auth/principals")
        assert result.status_code == 403 and result.json()["detail"]["code"] == "operator_required"
        assert (await operator.post("/api/auth/sessions/cleanup")).status_code == 403
        assert (await operator.get("/api/auth/me")).json()["admin"] is False


async def membership_audits(factory, principal_id):
    async with factory() as db:
        return (await db.scalars(select(CommandAudit).where(CommandAudit.action == "workspace_membership_changed")
                                 .order_by(CommandAudit.id))).all()


async def test_owner_grants_and_revokes_admin_with_attributed_audit(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "owner")
    async with client(tokens[0], csrf="csrf-0") as owner:
        granted = await owner.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "operator", "reason": "Runs the workspace settings"})
        assert granted.status_code == 200, granted.text
        async with factory() as db:
            membership = await db.get(WorkspaceMembership, ids[1])
            assert membership.role == "operator"
            assert membership.granted_by_principal_id == ids[0] and membership.granted_at is not None
        revoked = await owner.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": None, "reason": "Left the workspace team"})
        assert revoked.status_code == 200, revoked.text
    audits = await membership_audits(factory, ids[0])
    assert [(row.principal_id, row.source, row.details["role"], row.details["previous_role"]) for row in audits] == [
        (ids[0], "rest", "operator", None), (ids[0], "rest", None, "operator")]


@pytest.mark.parametrize("target_role", ["operator", "owner"])
async def test_a_non_owner_admin_cannot_grant_or_revoke_admin(managed_store, target_role):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    async with client(tokens[0], csrf="csrf-0") as operator:
        grant = await operator.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": target_role, "reason": "Should be refused here"})
        assert grant.status_code == 403, grant.text
        assert grant.json()["detail"]["code"] == "owner_required"
        await set_role(factory, ids[1], target_role)
        revoke = await operator.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "member", "reason": "Should be refused here"})
        assert revoke.status_code == 403, revoke.text
        # Non-admin roles stay with any workspace admin.
        await set_role(factory, ids[1], None)
        member = await operator.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "member", "reason": "Joins as a member"})
        assert member.status_code == 200, member.text
    async with factory() as db:
        assert (await db.get(WorkspaceMembership, ids[1])).role == "member"


async def test_a_member_cannot_grant_admin(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "member")
    async with client(tokens[0], csrf="csrf-0") as member:
        result = await member.put(f"/api/auth/workspace-members/{ids[0]}", json={"role": "operator", "reason": "Self-promotion attempt"})
        assert result.status_code == 403 and result.json()["detail"]["code"] == "operator_required"
    assert await membership_audits(factory, ids[0]) == []


async def test_the_last_owner_stays_unless_the_key_changes_it(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "owner")
    async with client(tokens[0], csrf="csrf-0") as owner:
        for role in ("operator", "member", None):
            result = await owner.put(f"/api/auth/workspace-members/{ids[0]}", json={"role": role, "reason": "Step down as owner"})
            assert result.status_code == 409, result.text
            assert result.json()["detail"]["code"] == "last_owner_required"
        # A second enabled owner lets the first step down.
        assert (await owner.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "owner", "reason": "Shares ownership"})).status_code == 200
        assert (await owner.put(f"/api/auth/workspace-members/{ids[0]}", json={"role": "operator", "reason": "Steps down as owner"})).status_code == 200
    # A disabled owner does not count as the remaining owner.
    async with factory() as db:
        (await db.get(Principal, ids[0])).enabled = False
        await db.commit()
    async with client(tokens[1], csrf="csrf-1") as second:
        result = await second.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "member", "reason": "Step down as owner"})
        assert result.status_code == 409, result.text
    async with key_client() as key:
        result = await key.put(f"/api/auth/workspace-members/{ids[1]}", json={"role": "member", "reason": "Break-glass recovery change"})
        assert result.status_code == 200, result.text
    system = await system_principal_id(factory)
    audits = await membership_audits(factory, ids[0])
    assert audits[-1].principal_id == system and audits[-1].details["previous_role"] == "owner"


async def test_admin_writes_are_attributed_to_the_session_person_or_the_key(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    body = {"enabled": True, "reason": "Confirm access stays on"}
    async with client(tokens[0], csrf="csrf-0", **{"X-Correlation-ID": "admin-by-person"}) as person:
        assert (await person.put(f"/api/auth/principals/{ids[1]}", json=body)).status_code == 200
        assert (await person.post("/api/agent/actors", json={"name": "person-worker", "display_name": "Person worker"})).status_code == 201
    async with key_client(**{"X-Correlation-ID": "admin-by-key"}) as key:
        assert (await key.put(f"/api/auth/principals/{ids[1]}", json=body)).status_code == 200
        assert (await key.post("/api/agent/actors", json={"name": "key-worker", "display_name": "Key worker"})).status_code == 201
    system = await system_principal_id(factory)
    async with factory() as db:
        for correlation, expected in (("admin-by-person", ids[0]), ("admin-by-key", system)):
            rows = (await db.scalars(select(CommandAudit).where(CommandAudit.correlation_id == correlation))).all()
            assert rows, correlation
            assert {row.principal_id for row in rows} == {expected}


async def test_team_writes_by_a_person_name_that_person_not_the_key(managed_store):
    from app.models.agent import AgentActor
    from app.routers.agent import workspace_admin_actor
    from app.services.agent_service import acts_as_authenticated_operator, is_admin_key_principal, is_operator_principal

    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "operator")
    async with client(tokens[0], csrf="csrf-0", **{"X-Correlation-ID": "actor-by-person"}) as person:
        created = await person.post("/api/agent/actors", json={"name": "person-made-worker", "display_name": "Person made worker",
                                                               "scopes": ["tasks:read"]})
        assert created.status_code == 201, created.text
        # The model catalog takes a signed-in admin without the key.
        assert (await person.get("/api/agent/model-catalog")).status_code == 200
    async with factory() as db:
        rows = (await db.scalars(select(CommandAudit).where(CommandAudit.correlation_id == "actor-by-person"))).all()
        assert rows and {row.principal_id for row in rows} == {ids[0]}
        assert await db.scalar(select(AgentActor).where(AgentActor.name == "person-made-worker")) is not None

        from app.authority import Authority
        person_authority = Authority(ids[0], "human", workspace_role="operator")
        actor = await workspace_admin_actor(db, person_authority)
        assert actor.id == 0 and actor.name == f"principal:{ids[0]}" and actor.display_name == "Same display name"
        assert is_operator_principal(actor) and not is_admin_key_principal(actor)
        assert acts_as_authenticated_operator(actor, person_authority)
        assert not acts_as_authenticated_operator(actor, Authority(ids[1], "human", workspace_role="operator"))
        system = await system_principal_id(factory)
        key_actor = await workspace_admin_actor(db, Authority(system, "system", workspace_role="operator"))
        assert is_admin_key_principal(key_actor)
        assert not acts_as_authenticated_operator(key_actor, person_authority)
        assert await workspace_admin_actor(db, Authority(ids[1], "human", workspace_role="member")) is None


async def test_authoring_helpers_need_project_edit_not_the_admin_key(managed_store):
    factory, scenario, tokens, ids = managed_store
    task_id, other_task = scenario.tasks["planned"], scenario.tasks["other_project"]
    async with client(tokens[0], csrf="csrf-0", **{"X-Correlation-ID": "authoring-call"}) as editor:
        draft = await editor.post("/api/tasks/draft/improve-description", json={"current_description": "Draft text"})
        assert draft.status_code == 200, draft.text
        own = await editor.post(f"/api/tasks/{task_id}/improve-description", json={"current_description": "Task text"})
        assert own.status_code == 200, own.text
        assert (await editor.post(f"/api/tasks/{other_task}/improve-description", json={})).status_code in {403, 404}
        foreign = await editor.post("/api/tasks/ai/suggest", json={"title": "Draft", "project_id": scenario.projects[1]})
        assert foreign.status_code == 403, foreign.text
    async with factory() as db:
        rows = (await db.scalars(select(CommandAudit).where(CommandAudit.action == "ai_authoring_requested")
                                 .order_by(CommandAudit.id))).all()
        assert [(row.principal_id, row.details["operation"], row.details["task_id"]) for row in rows] == [
            (ids[0], "improve_description_draft", None), (ids[0], "improve_description", task_id)]
        assert rows[1].project_id == scenario.projects[0]
        (await db.get(ProjectMembership, (ids[0], scenario.projects[0]))).role = "viewer"
        await db.commit()
    async with client(tokens[0], csrf="csrf-0") as viewer:
        for path, body in ((f"/api/tasks/{task_id}/improve-description", {}),
                           ("/api/tasks/draft/improve-description", {"current_description": "Draft"}),
                           (f"/api/iterations/{scenario.iterations[0]}/explain-schedule", None)):
            result = await viewer.post(path, json=body)
            assert result.status_code == 403, (path, result.text)


async def test_disabling_an_admin_follows_the_grant_rules(managed_store):
    factory, _, tokens, ids = managed_store
    await set_role(factory, ids[0], "owner")
    await set_role(factory, ids[1], "operator")
    disable = {"enabled": False, "reason": "Account is no longer in use"}
    async with client(tokens[1], csrf="csrf-1") as operator:
        for target in (ids[0], ids[1]):
            result = await operator.put(f"/api/auth/principals/{target}", json=disable)
            assert result.status_code == 403, result.text
            assert result.json()["detail"]["code"] == "owner_required"
    async with client(tokens[0], csrf="csrf-0") as owner:
        result = await owner.put(f"/api/auth/principals/{ids[0]}", json=disable)
        assert result.status_code == 409, result.text
        assert result.json()["detail"]["code"] == "last_owner_required"
        assert (await owner.put(f"/api/auth/principals/{ids[1]}", json=disable)).status_code == 200
    async with factory() as db:
        assert (await db.get(Principal, ids[0])).enabled is True
        assert (await db.get(Principal, ids[1])).enabled is False
    async with key_client() as key:
        assert (await key.put(f"/api/auth/principals/{ids[0]}", json=disable)).status_code == 200
    async with factory() as db:
        assert (await db.get(Principal, ids[0])).enabled is False


async def test_a_member_without_a_project_role_cannot_use_the_authoring_helpers(managed_store):
    factory, scenario, tokens, ids = managed_store
    await set_role(factory, ids[0], "member")
    async with factory() as db:
        await db.delete(await db.get(ProjectMembership, (ids[0], scenario.projects[0])))
        await db.commit()
    async with client(tokens[0], csrf="csrf-0") as member:
        for path, body in (("/api/tasks/draft/improve-description", {"current_description": "Draft"}),
                           ("/api/tasks/draft/formalize", {"title": "Draft"}),
                           ("/api/tasks/ai/suggest", {"title": "Draft"})):
            result = await member.post(path, json=body)
            assert result.status_code == 403, (path, result.text)
            assert result.json()["detail"]["code"] == "project_write_required"
    async with factory() as db:
        assert (await db.scalars(select(CommandAudit).where(CommandAudit.action == "ai_authoring_requested"))).all() == []


async def test_explain_schedule_does_not_reveal_a_foreign_iteration(managed_store):
    _, scenario, tokens, _ = managed_store
    async with client(tokens[0], csrf="csrf-0") as editor:
        foreign = await editor.post(f"/api/iterations/{scenario.iterations[1]}/explain-schedule")
        missing = await editor.post("/api/iterations/999999/explain-schedule")
    assert foreign.status_code == missing.status_code == 404, (foreign.text, missing.text)
    assert (foreign.json()["detail"].replace(str(scenario.iterations[1]), "N")
            == missing.json()["detail"].replace("999999", "N"))


async def _schedule_state(factory, iteration_id):
    from app.models.capacity import PlanningState
    from app.models.iteration import Iteration
    from app.models.task import Task
    async with factory() as db:
        tasks = (await db.scalars(select(Task).where(Task.iteration_id == iteration_id).order_by(Task.id))).all()
        iteration = await db.get(Iteration, iteration_id)
        planning = await db.get(PlanningState, 1)
        return ([(t.id, t.start_date, t.end_date, t.version, t.baseline_revision) for t in tasks],
                iteration.revision, planning.revision if planning else None)


async def test_explaining_a_schedule_changes_no_dates_or_revisions_and_still_audits(managed_store):
    factory, scenario, tokens, ids = managed_store
    iteration_id = scenario.iterations[0]
    before = await _schedule_state(factory, iteration_id)
    async with client(tokens[0], csrf="csrf-0") as editor:
        result = await editor.post(f"/api/iterations/{iteration_id}/explain-schedule")
    assert result.status_code == 200, result.text
    assert await _schedule_state(factory, iteration_id) == before
    async with factory() as db:
        rows = (await db.scalars(select(CommandAudit).where(CommandAudit.action == "ai_authoring_requested"))).all()
        assert [(row.principal_id, row.details["operation"], row.details["iteration_id"]) for row in rows] == [
            (ids[0], "explain_schedule", iteration_id)]


async def test_explaining_a_schedule_leaves_nothing_behind_without_the_audit_write(managed_store, monkeypatch):
    from app.routers import llm

    async def skipped(*args, **kwargs):
        return None

    monkeypatch.setattr(llm, "_record_authoring_call", skipped)
    factory, scenario, tokens, _ = managed_store
    iteration_id = scenario.iterations[0]
    before = await _schedule_state(factory, iteration_id)
    async with client(tokens[0], csrf="csrf-0") as editor:
        result = await editor.post(f"/api/iterations/{iteration_id}/explain-schedule")
    assert result.status_code == 200, result.text
    assert await _schedule_state(factory, iteration_id) == before
    async with factory() as db:
        assert (await db.scalars(select(CommandAudit).where(CommandAudit.action == "ai_authoring_requested"))).all() == []


@pytest.mark.parametrize(("method", "path", "mode"), [
    ("POST", "/api/iterations/7/explain-schedule", "preview"),
    ("POST", "/api/iterations/7/schedule/preview", "preview"),
    ("PATCH", "/api/agent/model-cards/explain-schedule", "apply"),
    ("POST", "/api/agent/model-cards/explain-schedule", "apply"),
    ("POST", "/api/iterations/7/explain-schedule/extra", "apply"),
    ("POST", "/api/iterations/seven/explain-schedule", "apply"),
])
async def test_only_the_explain_schedule_route_runs_as_a_preview(method, path, mode):
    from starlette.requests import Request
    from app.database import request_command_mode

    request = Request({"type": "http", "method": method, "path": path, "headers": [], "query_string": b""})
    assert await request_command_mode(request) == mode
