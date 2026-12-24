"""Every agent route answers each kind of caller as decided in the table below.

The routes come from the application's route table, so a new one fails here until it
has a decision. A 401 tells the browser that its session ended: a signed-in person or
a paired observer that merely may not use a route gets a coded 403 instead. A trusted-local
caller has no session credential, so a route only an agent key opens answers it 401.
"""

from datetime import timedelta
import re
from typing import Annotated

from fastapi import Header
from fastapi.routing import APIRoute
import pytest
from sqlalchemy import func, select

from app.admin_read import ADMIN_READ_AUDIT_ACTION
from app.config import get_settings
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment
from app.models.identity import CommandAudit, Principal, ProjectMembership, WorkspaceMembership
from app.models.task import Task
from app.models.user_session import UserSession
from app.routers.agent_skill_bundles import require_agent_skill_bundle_access
from app.services.agent_service import hash_api_key
from app.services.identity_service import digest
from app.utils.time import utc_now
from tests.support.routes import api_operations
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)
from tests.test_managed_authority import client, managed_store  # noqa: F401  (fixture)
from tests.test_observer_sessions import (  # noqa: F401  (fixtures)
    approve_with, bearer, exchange, local_store, pair_managed, start,
)

AGENT_KEY_HEADER = "X-Agent-API-Key"
# Takes an agent key although it neither sits under /agent nor declares the header.
OTHER_AGENT_ROUTES = {("POST", "/api/auth/agent-admin-session")}


def routes(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines()]


# Paths are relative to /api, except the skill discovery document outside it.
ACCESS: dict[str, list[str]] = {
    # Only an agent key opens these; no role admits a person.
    "agent_key_read": routes("""
        GET /agent/capabilities
        GET /agent/me/claims
        GET /agent/me/maintenance-windows/current
        GET /agent/me/pm-harnesses
        GET /agent/me/reviews
        GET /agent/me/reviews/{assignment_id}/merge-approval
        GET /agent/me/runs
        GET /agent/me/work
        GET /agent/planning/iterations/{iteration_id}/readiness
        GET /agent/planning/tasks/{task_id}/replacement
        GET /agent/planning/tasks/{task_id}/routing-assessment
        GET /agent/planning/tasks/{task_id}/routing-assessments
        GET /agent/profile-skill-catalog
        GET /agent/recovery
        GET /agent/routes
        GET /agent/runs/{run_id}/usage
        GET /agent/skill-bundles
        GET /agent/skill-bundles/{skill_name}/{version}/download
        GET /agent/skill-bundles/{skill_name}/{version}/files/{file_path:path}
        GET /agent/skill-bundles/{skill_name}/{version}/manifest
        GET /agent/tasks/ready
        GET /agent/tasks/{task_id}/context
        GET /agent/tasks/{task_id}/reviewer-feasibility
    """),
    "agent_key_write": routes("""
        PATCH /agent/assignments/{assignment_id}
        PATCH /agent/planning/iterations/{iteration_id}
        PATCH /agent/planning/projects/{project_id}
        PATCH /agent/planning/projects/{project_id}/milestones/{milestone_id}
        PATCH /agent/planning/tasks/{task_id}
        PATCH /agent/planning/team-member-profiles/{profile_id}
        PATCH /agent/planning/team-members/{member_id}
        PATCH /agent/planning/triage/{triage_item_id}
        PATCH /agent/planning/vacations/{vacation_id}
        PATCH /agent/tasks/{task_id}
        DELETE /agent/planning/projects/{project_id}/milestones/{milestone_id}
        POST /agent/actors/{actor_id}/drain
        POST /agent/assignments
        POST /agent/discoveries
        POST /agent/me/maintenance-windows/{window_id}/acknowledge
        POST /agent/me/maintenance-windows/{window_id}/notice-receipt
        POST /agent/me/pm-harnesses/{installation_id}/activate
        POST /agent/me/pm-harnesses/{installation_id}/enroll
        POST /agent/me/reviews/merge-close
        POST /agent/me/reviews/verdict
        POST /agent/me/reviews/{assignment_id}/harness-sessions
        POST /agent/me/runs/{run_id}/attest-retained-output
        POST /agent/me/runs/{run_id}/harness-sessions
        POST /agent/me/work/begin
        POST /agent/me/work/fail
        POST /agent/me/work/renew
        POST /agent/me/work/submit
        POST /agent/planning/iterations
        POST /agent/planning/iterations/import/dry-run
        POST /agent/planning/iterations/{iteration_id}/import/dry-run
        POST /agent/planning/iterations/{iteration_id}/schedule/apply
        POST /agent/planning/iterations/{iteration_id}/schedule/preview
        POST /agent/planning/iterations/{iteration_id}/tasks
        POST /agent/planning/iterations/{iteration_id}/team-members
        POST /agent/planning/projects
        POST /agent/planning/projects/{project_id}/milestones
        POST /agent/planning/tasks/{task_id}/manual-provenance
        POST /agent/planning/tasks/{task_id}/replacement
        POST /agent/planning/tasks/{task_id}/routing-assessment
        POST /agent/planning/team-member-profiles
        POST /agent/planning/team-members/{member_id}/vacations
        POST /agent/planning/triage
        POST /agent/planning/triage/{triage_item_id}/accept
        POST /agent/planning/triage/{triage_item_id}/classify
        POST /agent/planning/triage/{triage_item_id}/convert-to-task
        POST /agent/planning/triage/{triage_item_id}/decline
        POST /agent/planning/triage/{triage_item_id}/mark-duplicate
        POST /agent/planning/triage/{triage_item_id}/snooze
        POST /agent/profile-presets/{preset_key}/apply
        POST /agent/projects/{project_id}/updates
        POST /agent/recovery/{task_id}/estimate
        POST /agent/recovery/{task_id}/release
        POST /agent/recovery/{task_id}/requeue
        POST /agent/runs
        POST /agent/runs/{run_id}/events
        POST /agent/runs/{run_id}/finish
        POST /agent/runs/{run_id}/usage
        POST /agent/supplier-quota/measurements
        POST /agent/tasks
        POST /agent/tasks/{task_id}/claim
        POST /agent/tasks/{task_id}/events
        POST /agent/tasks/{task_id}/release
        POST /agent/tasks/{task_id}/renew
        POST /agent/tasks/{task_id}/routing-preview
    """),
    # Work reads: a project role or a workspace role.
    "work_read": routes("""
        GET /agent/assignments
        GET /agent/assignments/page
        GET /agent/observations
        GET /agent/pipeline
        GET /agent/pipeline/page
        GET /agent/runs
    """),
    # The agent team is workspace-wide: a workspace role, or the trusted-local browser.
    "team_read": routes("""
        GET /agent/team-setup/topology
    """),
    # Workspace owner or operator role, or the admin key.
    "admin_read": routes("""
        GET /agent/actors
        GET /agent/model-bindings
        GET /agent/model-bindings/{binding_id}
        GET /agent/model-cards
        GET /agent/model-cards/{card_key}
        GET /agent/model-catalog
        GET /agent/model-catalog/{catalog_key}
        GET /agent/profile-presets
        GET /agent/routing-calibration-contracts
        GET /agent/routing-calibration-contracts/{key}
        GET /agent/routing-qualification-keys
        GET /agent/routing-qualification-keys/{key}
        GET /agent/runs/{run_id}
        GET /agent/team-setup/report
        GET /agent/team-setup/starting-points
        GET /agent/team-setup/status
    """),
    "admin_write": routes("""
        PATCH /agent/model-bindings/{binding_id}
        PATCH /agent/model-cards/{card_key}
        PATCH /agent/model-catalog/{catalog_id}
        PATCH /agent/routing-qualification-keys/{key}
        PUT /agent/routing-calibration-contracts/{key}
        POST /agent/model-bindings
        POST /agent/model-bindings/{binding_id}/disable
        POST /agent/model-cards
        POST /agent/model-cards/import
        POST /agent/model-cards/{card_key}/retire
        POST /agent/model-catalog
        POST /agent/model-catalog/execution-provenance/{run_id}/reconcile
        POST /agent/model-catalog/{catalog_id}/disable
        POST /agent/routing-calibration-contracts
        POST /agent/routing-calibration-contracts/{key}/approve
        POST /agent/routing-qualification-keys
        POST /agent/routing-qualification-keys/{key}/retire
        POST /agent/tasks/{task_id}/reconcile-planning-window
        POST /agent/tasks/{task_id}/review-evidence
        POST /agent/team-setup/connection/plan
        POST /agent/team-setup/plan
        POST /agent/team-setup/validate
    """),
    # Sensitive admin writes: an admin session must also confirm again.
    "step_up_write": routes("""
        PATCH /agent/actors/{actor_id}
        PUT /agent/team-setup/teams/{topology_key}/name
        PUT /agent/team-setup/teams/{topology_key}/primary-pm
        PUT /agent/team-setup/teams/{topology_key}/project-owners/{project_id}
        DELETE /agent/actors/{actor_id}/pm-harnesses/{installation_id}
        POST /agent/actors
        POST /agent/actors/{actor_id}/pm-harnesses
        POST /agent/team-setup/apply
        POST /agent/team-setup/connection/apply
        POST /agent/team-setup/members/{actor_key}/runtime-identity/acknowledge-change
        POST /agent/team-setup/teams/{topology_key}/removal
        POST /agent/team-setup/teams/{topology_key}/waiting/{actor_key}/removal
    """),
    "operator_read": routes("""
        GET /agent/actors/{actor_id}/pm-harnesses
        GET /agent/team-setup/teams
        GET /agent/team-setup/teams/{topology_key}/project-owners
        GET /agent/team-setup/teams/{topology_key}/removal
        GET /agent/team-setup/teams/{topology_key}/waiting/{actor_key}/removal
    """),
    "observation_record": routes("""
        POST /agent/observations
    """),
    "observation_cleanup": routes("""
        POST /agent/observations/cleanup
    """),
    # Takes a one-time handoff credential and refuses a session sent with it.
    "onboarding": routes("""
        POST /agent/team-setup/onboarding/acknowledge
    """),
    "agent_admin_session": routes("""
        POST /auth/agent-admin-session
    """),
    # Outside the API prefix, so no session is read and the browser client never calls it.
    "skill_discovery": routes("""
        GET /.well-known/workchord-agent-skills.json
    """),
}

PASSES = "passes"  # authorization admits the caller; validation or lookup may still refuse
AGENT_KEY = (403, "agent_key_required")
SHARED_WRITE = (403, "permission_denied")
READ_ONLY = (403, "read_only_credential")
ROLE = (403, "workspace_role_required")
OPERATOR = (403, "operator_required")
STEP_UP = (403, "step_up_required")
CONFLICT = (401, "conflicting_credentials")
UNREAD = (401, None)

# Callers that are not agents: signed in without any role, a member of one project, a workspace operator,
# observers paired by the first two, and the browser and an observer of a trusted-local workspace.
PEOPLE = ("norole", "member", "operator", "norole_observer", "member_observer")
LOCAL = ("local", "local_observer")


def answers(norole, member, operator, norole_observer, member_observer, local, local_observer):
    return dict(zip(PEOPLE + LOCAL, (norole, member, operator, norole_observer, member_observer, local, local_observer)))


EXPECTED = {
    "agent_key_read": answers(AGENT_KEY, AGENT_KEY, AGENT_KEY, AGENT_KEY, AGENT_KEY, UNREAD, AGENT_KEY),
    "agent_key_write": answers(SHARED_WRITE, SHARED_WRITE, AGENT_KEY, READ_ONLY, READ_ONLY, UNREAD, READ_ONLY),
    "work_read": answers(ROLE, PASSES, PASSES, ROLE, PASSES, PASSES, PASSES),
    "team_read": answers(ROLE, ROLE, PASSES, ROLE, ROLE, PASSES, PASSES),
    "admin_read": answers(ROLE, ROLE, PASSES, ROLE, ROLE, ROLE, ROLE),
    "admin_write": answers(SHARED_WRITE, SHARED_WRITE, PASSES, READ_ONLY, READ_ONLY, ROLE, READ_ONLY),
    "step_up_write": answers(SHARED_WRITE, SHARED_WRITE, STEP_UP, READ_ONLY, READ_ONLY, STEP_UP, READ_ONLY),
    "operator_read": answers(OPERATOR, OPERATOR, PASSES, OPERATOR, OPERATOR, OPERATOR, OPERATOR),
    "observation_record": answers(SHARED_WRITE, SHARED_WRITE, PASSES, PASSES, PASSES, PASSES, PASSES),
    "observation_cleanup": answers(SHARED_WRITE, SHARED_WRITE, PASSES, READ_ONLY, READ_ONLY, OPERATOR, READ_ONLY),
    "onboarding": answers(CONFLICT, CONFLICT, CONFLICT, CONFLICT, CONFLICT, PASSES, CONFLICT),
    "agent_admin_session": answers((403, "agent_scope_required"), (403, "agent_scope_required"),
                                   (403, "agent_scope_required"), READ_ONLY, READ_ONLY,
                                   (403, "agent_scope_required"), READ_ONLY),
    "skill_discovery": answers(*[UNREAD] * 7),
}

# The role refusals name whom to ask; the step follows what would admit the person.
ROLE_STEPS = {"work_read": "ask_for_project_or_workspace_role", "team_read": "ask_for_workspace_role",
              "admin_read": "ask_for_workspace_admin", "admin_write": "ask_for_workspace_admin"}

AGENT_KEY_MESSAGE = "This request needs an agent key; signing in does not provide one."
FEASIBILITY_QUERY = {"expected_task_version": 1, "executor_actor_id": 1, "executor_binding_id": 1,
                     "reviewer_profile_id": 1, "reviewer_binding_id": 1}


def _dependency_calls(dependant):
    for dependency in dependant.dependencies:
        yield dependency
        yield from _dependency_calls(dependency)


def agent_operations(operations) -> set[str]:
    """The operations of the route table that take an agent's credential."""
    found = set()
    for path, method, route in operations:
        dependants = [route.dependant, *_dependency_calls(route.dependant)]
        declares_key = any(param.alias == AGENT_KEY_HEADER for item in dependants for param in item.header_params)
        takes_key = declares_key or any(item.call is require_agent_skill_bundle_access for item in dependants)
        if path.startswith("/api/agent/") or takes_key or (method, path) in OTHER_AGENT_ROUTES:
            found.add(f"{method} {path.removeprefix('/api')}")
    return found


def class_of() -> dict[str, str]:
    return {operation: name for name, listed in ACCESS.items() for operation in listed}


def test_every_agent_route_has_an_access_decision():
    found = agent_operations(api_operations())
    decided = class_of()
    assert len(decided) == sum(len(listed) for listed in ACCESS.values()), "a route is listed twice"
    assert set(ACCESS) == set(EXPECTED)
    assert not sorted(found - set(decided)), "Decide who may call these routes and add them to ACCESS"
    assert not sorted(set(decided) - found), "Remove the routes the application no longer has from ACCESS"


def test_a_route_added_without_a_decision_is_found():
    async def under_the_prefix():
        return None

    async def with_the_key(key: Annotated[str | None, Header(alias=AGENT_KEY_HEADER)] = None):
        return None

    added = [(path, "GET", APIRoute(path, endpoint, methods=["GET"]))
             for path, endpoint in (("/api/agent/new-route", under_the_prefix), ("/api/new-report", with_the_key))]
    found = agent_operations([*api_operations(), *added])
    assert found - set(class_of()) == {"GET /agent/new-route", "GET /new-report"}


async def sweep(connection, scenario, operations=None, *, missing_ids=False):
    """Send every operation once and return (status, code, detail) for each."""
    results = {}
    for operation in operations or class_of():
        method, path = operation.split(" ", 1)
        ids = {"task_id": 999999 if missing_ids else scenario.tasks["planned"],
               "project_id": 999999 if missing_ids else scenario.projects[0]}
        url = re.sub(r"\{([a-z_]+)(:path)?\}", lambda match: str(ids.get(match[1], 999999)), path)
        if not url.startswith("/.well-known/"):
            url = "/api" + url
        options = {"json": {}} if method in {"POST", "PUT", "PATCH"} else {}
        if path.endswith("/reviewer-feasibility"):
            options["params"] = FEASIBILITY_QUERY
        response = await connection.request(method, url, **options)
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        code = detail.get("code") if isinstance(detail, dict) else None
        results[operation] = response.status_code, code, detail
    return results


def mismatches(results, caller):
    wrong = []
    for operation, (status, code, detail) in results.items():
        group = class_of()[operation]
        expected = EXPECTED[group][caller]
        if expected == PASSES:
            matched = status not in {401, 403}
        else:
            matched = (status, code) == expected
        if matched and expected == ROLE:
            # A signed-in person is named to whoever grants the role; the trusted-local browser has no principal.
            matched = detail["next_step"]["kind"] == ROLE_STEPS[group] and ("principal_id" in detail) == (caller in PEOPLE)
        if matched and expected == AGENT_KEY:
            matched = detail == {"code": "agent_key_required", "message": AGENT_KEY_MESSAGE}
        if not matched:
            wrong.append(f"{caller}: {operation} answered {status} {code or detail}, expected {expected}")
    return wrong


async def add_person(factory, token, *, workspace_role=None, expired=False, revoked=False):
    async with factory() as db:
        principal = Principal(kind="human", display_name="Matrix person")
        db.add(principal)
        await db.flush()
        if workspace_role:
            db.add(WorkspaceMembership(principal_id=principal.id, role=workspace_role))
        db.add(UserSession(principal_id=principal.id, session_token_hash=digest(token), csrf_token="csrf-matrix",
            ip_address="192.0.2.1", authenticated_at=utc_now() - timedelta(hours=2),
            expires_at=utc_now() + timedelta(hours=-1 if expired else 1), revoked_at=utc_now() if revoked else None))
        await db.commit()


def person(token, csrf="csrf-matrix"):
    return client(token, **{"X-CSRF-Token": csrf, "Origin": "https://test"})


async def stored_state(factory):
    async with factory() as db:
        counts = [await db.scalar(select(func.count()).select_from(model))
                  for model in (AgentActor, AgentRun, AgentTaskAssignment, Task)]
        # An admin read is itself audited; every other audit record is a write.
        writes = await db.scalar(select(func.count()).select_from(CommandAudit)
                                 .where(CommandAudit.action != ADMIN_READ_AUDIT_ACTION))
        return counts, writes, await db.scalar(select(func.sum(Task.version)))


@pytest.fixture(autouse=True)
def skill_bundles_need_a_key(monkeypatch):
    monkeypatch.setenv("AGENT_SKILL_BUNDLES_PUBLIC", "false")
    get_settings.cache_clear()


async def test_each_person_gets_a_coded_refusal_that_keeps_the_session(managed_store):
    factory, scenario, tokens, _ = managed_store
    norole, operator = "n" * 43, "p" * 43
    await add_person(factory, norole)
    await add_person(factory, operator, workspace_role="operator")
    observers = {"norole_observer": (await pair_managed(norole, "csrf-matrix"))["access_token"],
                 "member_observer": (await pair_managed(tokens[0], "csrf-0"))["access_token"]}
    connections = {"norole": lambda: person(norole), "member": lambda: person(tokens[0], "csrf-0"),
                   **{name: lambda token=token: bearer(token) for name, token in observers.items()}}
    before = await stored_state(factory)
    wrong = []
    for caller, connect in connections.items():
        async with connect() as connection:
            wrong += mismatches(await sweep(connection, scenario), caller)
    # None of those requests may write: only an operator's or an observer's observation passes, and it is empty.
    assert await stored_state(factory) == before
    async with person(operator) as connection:
        wrong += mismatches(await sweep(connection, scenario), "operator")
    assert not wrong, "\n".join(wrong)


async def test_a_refusal_does_not_say_whether_the_record_exists(managed_store):
    factory, scenario, _, _ = managed_store
    norole = "n" * 43
    await add_person(factory, norole)
    async with person(norole) as connection:
        existing = await sweep(connection, scenario)
        missing = await sweep(connection, scenario, missing_ids=True)
    refused = {operation for operation, (status, _, _) in existing.items() if status in {401, 403}}
    assert len(refused) > 100
    assert {operation: existing[operation] for operation in refused} == {operation: missing[operation] for operation in refused}


async def test_the_trusted_local_browser_and_its_observer_keep_their_access(local_store):
    _, scenario, _ = local_store
    wrong = []
    async with client() as script:
        wrong += mismatches(await sweep(script, scenario), "local")
    started = await start()
    async with client() as browser:
        await browser.get("/api/session/whoami")
        # The browser's own session cookie changes no answer, except that the handoff route refuses it.
        with_cookie = await sweep(browser, scenario)
        assert with_cookie.pop("POST /agent/team-setup/onboarding/acknowledge")[:2] == CONFLICT
        wrong += mismatches(with_cookie, "local")
        await approve_with(browser, started.json())
    async with bearer((await exchange(started.json())).json()["access_token"]) as observer:
        wrong += mismatches(await sweep(observer, scenario), "local_observer")
    assert not wrong, "\n".join(wrong)


# Routes whose answer to a missing or refused credential comes from their own handler.
def credential_exceptions(caller):
    if caller in {"anonymous", "invalid_key"}:
        # The handoff route reads its own credential, so an empty body is refused as invalid first.
        return {"POST /agent/team-setup/onboarding/acknowledge": (422, None)}
    if caller in {"expired", "revoked"}:
        return {"POST /agent/team-setup/onboarding/acknowledge": CONFLICT}
    return {}


async def test_missing_invalid_and_ended_credentials_keep_their_401(managed_store):
    factory, scenario, tokens, _ = managed_store
    expired, revoked = "e" * 43, "r" * 43
    await add_person(factory, expired, expired=True)
    await add_person(factory, revoked, revoked=True)
    before = await stored_state(factory)
    callers = {
        "anonymous": (lambda: client(), (401, "authentication_required")),
        "invalid_key": (lambda: client(**{AGENT_KEY_HEADER: "pmag_not-a-real-agent-key"}), (401, "authentication_required")),
        "expired": (lambda: person(expired), (401, "session_expired")),
        "revoked": (lambda: person(revoked), (401, "session_revoked")),
        "session_and_key": (lambda: client(tokens[0], **{AGENT_KEY_HEADER: scenario.actor_keys[0],
            "X-CSRF-Token": "csrf-0", "Origin": "https://test"}), CONFLICT),
    }
    wrong = []
    for caller, (connect, expected) in callers.items():
        async with connect() as connection:
            results = await sweep(connection, scenario)
        for operation, (status, code, detail) in results.items():
            if operation in ACCESS["skill_discovery"]:
                # No session is read outside the API prefix; with both, the key alone decides.
                allowed = (403, None) if caller == "session_and_key" else UNREAD
            else:
                allowed = credential_exceptions(caller).get(operation, expected)
            if (status, code) != allowed:
                wrong.append(f"{caller}: {operation} answered {status} {code or detail}, expected {allowed}")
    assert not wrong, "\n".join(wrong)
    assert await stored_state(factory) == before


# A scopeless agent still reaches its own connection, identity and maintenance notices.
NEEDS_NO_SCOPE = {
    "GET /agent/capabilities",
    "GET /agent/me/maintenance-windows/current",
    "GET /agent/me/pm-harnesses",
    "POST /agent/me/maintenance-windows/{window_id}/acknowledge",
    "POST /agent/me/maintenance-windows/{window_id}/notice-receipt",
    "POST /agent/team-setup/onboarding/acknowledge",
}
ALL_SCOPES = ('["admin","assignments:read","assignments:write","catalog:write","events:write","planning:read",'
              '"planning:write","runs:write","skills:read","tasks:read","tasks:write","team:read","team:write",'
              '"verification:read","verification:write","work:execute"]')


async def add_agent(factory, scenario, name, scopes):
    key = f"matrix-key-{name}"
    async with factory() as db:
        actor = AgentActor(name=name, display_name=name, api_key_hash=hash_api_key(key), scopes=scopes,
                           enabled=True, role="worker")
        db.add(actor)
        await db.flush()
        principal = Principal(kind="agent", display_name=name, agent_actor_id=actor.id)
        db.add(principal)
        await db.flush()
        db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role="executor"))
        await db.commit()
    return key


async def test_agents_are_judged_by_scope_and_role_and_never_get_a_persons_answer(managed_store):
    factory, scenario, _, _ = managed_store
    # Two registered clients with the same grants and different runtime labels, and one with none.
    clients = {"claude-code-client": ALL_SCOPES, "codex-client": ALL_SCOPES, "scopeless-client": "[]"}
    results = {}
    for name, scopes in clients.items():
        key = await add_agent(factory, scenario, name, scopes)
        async with client(**{AGENT_KEY_HEADER: key, "User-Agent": name}) as agent:
            results[name] = await sweep(agent, scenario)
    for name, answered in results.items():
        assert not [operation for operation, (status, code, _) in answered.items()
                    if status == 401 or code == "agent_key_required"], name
    # The same grants give the same answers, whatever the runtime calls itself.
    first, second = results["claude-code-client"], results["codex-client"]
    assert {key: value[:2] for key, value in first.items()} == {key: value[:2] for key, value in second.items()}
    scopeless = results["scopeless-client"]
    assert {operation for operation, (status, _, _) in scopeless.items() if status != 403} == NEEDS_NO_SCOPE
    assert not [operation for operation, (_, _, detail) in first.items()
                if isinstance(detail, str) and detail.startswith("Missing required scope")]


async def test_an_agents_read_only_session_writes_nothing_and_gets_no_persons_answer(managed_store):
    from tests.test_agent_admin_session import create_agent, open_session

    factory, scenario, _, _ = managed_store
    _, key = await create_agent("matrix-reader", ["admin:read", "planning:read"])
    _, session = await open_session(key)
    before = await stored_state(factory)
    async with client(session) as browser:
        results = await sweep(browser, scenario)
    writes = {operation: value[:2] for operation, value in results.items() if not operation.startswith("GET ")}
    assert set(writes.values()) == {READ_ONLY}
    assert not [operation for operation, (_, code, _) in results.items() if code == "agent_key_required"]
    assert await stored_state(factory) == before
