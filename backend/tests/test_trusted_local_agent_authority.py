"""Trusted-local agent keys: workspace-wide reads, never the local person's own powers.

On a trusted-local workspace every credential is ``local``. An agent key keeps the
workspace-wide reads that gives it, and an admin-scoped agent stays an operator, but
a check that stands in for the person at the machine admits only ``is_local_person``.
"""

import ast
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from app.authority import Authority, AuthorityError
from app.main import app
from app.models.agent import AgentActor
from app.routers.agent import _reads_work_as_person
from app.routers.identity import _local_observers
from app.schemas.team import TeamMemberProfileSeedKeyBind
from app.services.agent_service import hash_api_key
from app.services.capacity_service import CapacityService
from app.services.identity_service import acting_principal_id
from app.services.snapshot_service import SnapshotService
from app.services.supplier_quota_service import AGENT as AGENT_ACCESS, FULL, read_access
from app.services.task_detail_service import TaskDetailService
from app.services.task_reactivation_service import require_owner_decision
from app.services.team_service import TeamService
from app.settings_read import settings_reader
from tests.test_delivery_scenarios import delivery_store  # noqa: F401  (fixture)

PROFILE_ID = 11
SCOPES = frozenset({"tasks:read", "tasks:write", "planning:read", "planning:write", "team:read", "team:write"})
AGENT = Authority(7, "agent", actor_id=3, profile_id=PROFILE_ID, local=True, scopes=SCOPES)
PERSON = Authority(None, "local", profile_id=PROFILE_ID, local=True)


async def _settle():
    return None


def session(authority):
    """The authority of a command that never reaches the database."""
    return SimpleNamespace(info={"authority": authority}, flush=_settle, commit=_settle, rollback=_settle)


async def manages_availability(authority):
    CapacityService(session(authority)).require_owner(PROFILE_ID + 1)


async def records_owner_decision(authority):
    require_owner_decision(session(authority))


async def reads_supplier_quota_in_full(authority):
    if read_access(authority) != FULL:
        raise AuthorityError()


async def reads_work_as_person(authority):
    if not _reads_work_as_person(authority):
        raise AuthorityError()


async def manages_local_observers(authority):
    if not _local_observers(authority):
        raise AuthorityError()


async def binds_profile_seed_key(authority):
    db = session(authority)

    async def no_profile(_profile_id):
        return None
    service = TeamService(db)
    service._get_profile_by_id = no_profile
    await service.bind_profile_seed_key(PROFILE_ID, TeamMemberProfileSeedKeyBind(seed_key="local-owner"))


async def acts_as_local_profile(authority):
    if authority.principal_id is not None:
        # A credential with its own principal is recorded under it, never a local profile.
        assert await acting_principal_id(session(authority)) == authority.principal_id
        raise AuthorityError()


async def opens_my_work(authority):
    if authority.kind not in {"human", "local"}:
        result = await TaskDetailService(session(authority)).my_work()
        assert result["state"] == "profile_unlinked"
        raise AuthorityError()


# Each person-only check: whether the local person passes it without a database, and
# whether an admin-scoped agent passes it as an operator.
PERSON_CHECKS = {
    "availability management": (manages_availability, True, True),
    "owner decision": (records_owner_decision, True, False),
    "full supplier quota view": (reads_supplier_quota_in_full, True, True),
    "pipeline read as a person": (reads_work_as_person, True, False),
    "local observer management": (manages_local_observers, True, False),
    "profile seed key binding": (binds_profile_seed_key, True, False),
    "local profile attribution": (acts_as_local_profile, False, False),
    "my work queues": (opens_my_work, False, False),
}


def test_only_people_are_local_persons():
    assert PERSON.is_local_person
    assert Authority(5, "human", local=True).is_local_person
    assert AGENT.local and not AGENT.is_local_person
    assert not Authority(5, "human").is_local_person


@pytest.mark.parametrize("check", PERSON_CHECKS, ids=list(PERSON_CHECKS))
async def test_a_trusted_local_agent_key_fails_each_person_check(check):
    run, person_passes, operator_passes = PERSON_CHECKS[check]
    with pytest.raises(AuthorityError):
        await run(AGENT)
    admin = Authority(7, "agent", actor_id=3, local=True, scopes=SCOPES | {"admin"})
    if operator_passes:
        await run(admin)
    else:
        with pytest.raises(AuthorityError):
            await run(admin)
    if person_passes:
        await run(PERSON)


def test_a_trusted_local_agent_keeps_workspace_wide_reads():
    reader = Authority(7, "agent", actor_id=3, local=True, scopes=frozenset({"tasks:read"}))
    assert not reader.projects and reader.workspace_role is None
    assert all(reader.allows(project_id, "read") for project_id in (1, 2, None))
    assert not reader.allows(1, "edit")
    assert AGENT.allows(2, "edit")
    assert settings_reader(reader)
    assert SnapshotService(session(reader))._payload_visible({"tasks": [{"project_id": 1}, {"project_id": 2}]})
    CapacityService(session(reader)).require_owner(PROFILE_ID + 1, write=False)
    assert read_access(AGENT) == AGENT_ACCESS


def test_admin_scoped_local_agents_keep_operator_authority():
    assert Authority(7, "agent", local=True, scopes=frozenset({"admin"})).operator
    assert not AGENT.operator
    assert not Authority(7, "agent", scopes=frozenset({"admin"})).operator
    # A confirmed local admin code belongs to the person who entered it.
    assert Authority(None, "local", local=True, local_admin=True).operator
    assert not Authority(7, "agent", local=True, local_admin=True, scopes=SCOPES).operator


WORKER_KEY = "trusted-local-worker-key"
ADMIN_KEY = "trusted-local-admin-agent-key"


async def test_agent_keys_keep_reads_and_lose_availability_management_over_http(delivery_store):
    factory, scenario, _ = delivery_store
    async with factory() as db:
        db.add_all([
            AgentActor(name="local-worker", display_name="Local worker", role="worker",
                       api_key_hash=hash_api_key(WORKER_KEY), scopes='["tasks:read", "team:read", "team:write"]'),
            AgentActor(name="local-admin", display_name="Local admin", role="worker",
                       api_key_hash=hash_api_key(ADMIN_KEY), scopes='["admin"]'),
        ])
        await db.commit()
    profile = scenario.profile
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="https://test", headers={"X-Agent-API-Key": WORKER_KEY}) as agent:
        # No project role and no workspace role: every project still reads.
        for key in ("planned", "other_project"):
            assert (await agent.get(f"/api/tasks/{scenario.tasks[key]}/detail")).status_code == 200
        assert (await agent.get(f"/api/team-member-profiles/{profile}/availability")).status_code == 200
        for method, path, body in (
            ("PUT", f"/api/team-member-profiles/{profile}/availability", {"calendar_id": 1, "expected_version": 0}),
            ("POST", f"/api/team-member-profiles/{profile}/absences", {"start_date": "2026-01-12", "end_date": "2026-01-13"}),
        ):
            refused = await agent.request(method, path, json=body)
            assert refused.status_code == 403, refused.text
            assert refused.json()["detail"]["code"] == "profile_owner_required"
        assert (await agent.get("/api/tasks/migration-diagnostics")).status_code == 403
    async with httpx.AsyncClient(transport=transport, base_url="https://test", headers={"X-Agent-API-Key": ADMIN_KEY}) as admin:
        assert (await admin.get("/api/tasks/migration-diagnostics")).status_code == 200
    async with httpx.AsyncClient(transport=transport, base_url="https://test") as person:
        created = await person.post(f"/api/team-member-profiles/{profile}/absences",
                                    json={"start_date": "2026-01-12", "end_date": "2026-01-13"})
        assert created.status_code == 201, created.text


# Every bare ``.local`` read in the application, by enclosing function. Each one admits
# trusted-local agent keys on purpose: a workspace-wide read, the project scope an
# agent's own scopes still gate, an operator power the PM role uses, or the operator
# rule itself. A check that stands in for the local person uses ``is_local_person``.
BARE_LOCAL_ALLOWED = {
    ("app/authority.py", "Authority.is_local_person"): 1,  # the definition
    ("app/authority.py", "Authority.operator"): 1,  # an admin-scoped local agent is an operator
    ("app/authority.py", "Authority.allows_project_role"): 1,  # every project, gated by the agent's scopes
    ("app/authority.py", "Authority.no_membership"): 1,  # a local agent reads every project, so it needs no role
    ("app/authority.py", "scope_orm_operation"): 2,  # unscoped reads and the bulk-write shortcut
    ("app/authority.py", "_check_bulk_write"): 1,
    ("app/authority.py", "authorize_domain_writes"): 1,  # calendars and team profiles (PM team:write)
    ("app/commands.py", "lock_iterations"): 1,  # the read graph of a scheduling command
    ("app/http_authority.py", "enforce_http_authority"): 2,  # health and metrics reads; authoring helpers
    ("app/routers/llm.py", "_writes_some_project"): 1,
    ("app/routers/task_domain.py", "task_owner_options"): 1,
    ("app/routers/task_domain.py", "task_review_queue"): 1,
    ("app/services/capacity_service.py", "CapacityService._commitment_holders"): 1,  # names other iterations' commitments: a workspace-wide read
    ("app/services/capacity_service.py", "CapacityService._overallocation_context"): 1,
    ("app/services/capacity_service.py", "CapacityService._projection"): 2,
    ("app/services/capacity_service.py", "CapacityService.require_owner"): 1,  # reading availability only
    ("app/services/capacity_service.py", "CapacityService.require_visible"): 1,
    ("app/services/execution_usage_service.py", "ExecutionUsageService._scope"): 1,
    ("app/services/iteration_date_move.py", "IterationDateMoveService._row_hours.readable"): 1,
    ("app/services/planning_input_context.py", "affected_iteration_ids"): 2,  # calendars and profiles (PM)
    ("app/services/project_github_repository_service.py", "ProjectGitHubRepositoryService.replace_for_project"): 1,
    ("app/services/quota_planning.py", "QuotaPlanner._shared_issue"): 1,
    ("app/services/runtime_observation_service.py", "RuntimeObservationService._references"): 2,
    ("app/services/snapshot_service.py", "SnapshotService._payload_visible"): 1,
    ("app/services/task_domain_service.py", "require_owner"): 1,  # a local workspace has no memberships
    ("app/services/work_metrics.py", "aggregate_metrics"): 1,
    ("app/settings_read.py", "settings_reader"): 1,
}


def bare_local_reads(root):
    found = Counter()
    for path in sorted(root.rglob("*.py")):
        name = path.relative_to(root.parent).as_posix()

        def visit(node, scope):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    visit(child, [*scope, child.name])
                    continue
                key = (name, ".".join(scope) or "<module>")
                if isinstance(child, ast.Attribute) and child.attr == "local":
                    found[key] += 1
                elif (isinstance(child, ast.Call) and isinstance(child.func, ast.Name)
                      and child.func.id in {"getattr", "hasattr"} and len(child.args) > 1
                      and isinstance(child.args[1], ast.Constant) and child.args[1].value == "local"):
                    found[key] += 1
                visit(child, scope)

        visit(ast.parse(path.read_text(encoding="utf-8")), [])
    return found


def test_a_new_bare_local_check_fails():
    found = bare_local_reads(Path(__file__).resolve().parents[1] / "app")
    unexpected = {key: count for key, count in found.items() if count > BARE_LOCAL_ALLOWED.get(key, 0)}
    assert not unexpected, (
        f"New bare authority.local checks: {unexpected}. Trusted-local agent keys are local too: "
        "use authority.is_local_person for a check about the person at the machine, or add the "
        "site to BARE_LOCAL_ALLOWED with the reason agents may pass it.")
    stale = {key: count for key, count in BARE_LOCAL_ALLOWED.items() if found.get(key, 0) < count}
    assert not stale, f"Allowed bare authority.local checks that no longer exist: {stale}"


def test_the_guard_sees_a_bare_local_check(tmp_path):
    package = tmp_path / "app"
    package.mkdir()
    (package / "probe.py").write_text("def probe(authority):\n    return authority.local or getattr(authority, 'local', False)\n")
    assert bare_local_reads(package) == Counter({("app/probe.py", "probe"): 2})
