"""Plan readiness names agent capacity rows that no agent can be dispatched for, from one shared rule."""

import json
from datetime import date

from app.authority import Authority
from app.config import get_settings
from app.models.agent import (
    AgentActor,
    AgentModelBinding,
    AgentModelCatalogEntry,
    AgentTeamTopology,
    AgentTeamTopologyMember,
)
from app.models.identity import ProjectMembership, Principal
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberProfile
from app.services.agent_dispatchability import (
    ANY_TEAM,
    DispatchTeam,
    agent_row_dispatchability,
    profile_dispatchability,
)
from app.services.agent_service import hash_api_key
from app.services.iteration_service import IterationService
from app.services.task_routing_service import routing_check_on_read
from tests.test_delivery_scenarios import delivery_store  # noqa: F401 - fixture used by managed_store
from tests.test_managed_authority import client, managed_store  # noqa: F401 - fixture
from tests.test_profile_capacity import allocation, db_session  # noqa: F401 - fixture

WORKER_SCOPES = json.dumps(["tasks:read", "work:execute"])
PM_SCOPES = json.dumps(["tasks:read", "planning:read", "planning:write", "assignments:write"])


def _topology(key: str) -> AgentTeamTopology:
    return AgentTeamTopology(topology_key=key, manifest_digest="0" * 64, manifest_payload="{}", state="runtime_ready")


def _membership(topology: AgentTeamTopology, actor: AgentActor, role: str = "worker", **fields) -> AgentTeamTopologyMember:
    values = dict(
        topology=topology, actor=actor, actor_key=actor.name, actor_name=actor.name, role=role,
        lifecycle_state="runtime_ready", desired_member_digest="1" * 64, desired_member_payload="{}",
        scope_preset=role, profile_key=f"profile-{actor.name}", skill_package_name="workchord-worker",
        skill_package_version="1.0.0", skill_package_checksum="2" * 64, model_binding_keys="[]",
        default_model_binding_key="default", assignment_modes='["execution"]',
        runtime_ref=f"runtime://{actor.name}", credential_ref=f"credential://{actor.name}",
    )
    values.update(fields)
    return AgentTeamTopologyMember(**values)


def _actor(name: str, profile: TeamMemberProfile | None, **fields) -> AgentActor:
    values = dict(name=name, display_name=name.title(), role="worker", api_key_hash=hash_api_key(f"{name}-secret-key"),
                  scopes=WORKER_SCOPES, profile=profile)
    values.update(fields)
    return AgentActor(**values)


def _row(iteration_id: int, name: str, profile: TeamMemberProfile) -> TeamMember:
    return TeamMember(name=name, position="Agent", iteration_id=iteration_id, profile=profile, availability_percent=100,
                      operational_utilization=20, professionalism_coefficient=1)


def _work(member: TeamMember, title: str, **fields) -> Task:
    values = dict(title=title, status="planned", priority=3, effort_days=1, effort_hours=6, nominal_day_hours=6,
                  iteration_id=member.iteration_id, assignee=member,
                  start_date=date(2026, 9, 28), end_date=date(2026, 9, 28))
    values.update(fields)
    return Task(**values)


async def _seed(db):
    """Agent rows covering each case, one person row and one hybrid row, and a PM in the first team."""
    healthy_row = await allocation(db, profile=TeamMemberProfile(display_name="Healthy agent", profile_kind="agent"))
    iteration_id = healthy_row.iteration_id
    profiles = {name: TeamMemberProfile(display_name=f"{name} profile", profile_kind=kind) for name, kind in (
        ("none", "agent"), ("disabled", "agent"), ("elsewhere", "agent"), ("idle", "agent"),
        ("person", "human"), ("hybrid", "hybrid"),
    )}
    profiles["healthy"] = healthy_row.profile
    home, other = _topology("home-team"), _topology("other-team")
    actors = {
        "pm": _actor("home-pm", None, role="pm", scopes=PM_SCOPES),
        "healthy": _actor("healthy-worker", profiles["healthy"]),
        "disabled": _actor("disabled-worker", profiles["disabled"], enabled=False, lifecycle_state="disabled"),
        "elsewhere": _actor("elsewhere-worker", profiles["elsewhere"]),
    }
    rows = {name: _row(iteration_id, f"{name.title()} row", profile)
            for name, profile in profiles.items() if name != "healthy"}
    rows["healthy"] = healthy_row
    db.add_all([*profiles.values(), *actors.values(), *rows.values(), home, other,
                _membership(home, actors["pm"], role="pm"), _membership(home, actors["healthy"]),
                _membership(home, actors["disabled"]), _membership(other, actors["elsewhere"])])
    db.add_all([_work(row, f"{name} work") for name, row in rows.items() if name != "idle"])
    db.add(_work(rows["idle"], "Finished idle work", status="closed"))
    await db.commit()
    return rows, actors, profiles, (home, other)


async def _readiness(db, iteration_id, actor_id=None):
    if actor_id is None:
        db.info.pop("authority", None)
    else:
        db.info["authority"] = Authority(None, "agent", actor_id=actor_id, actor_role="pm", local=True,
                                         scopes=frozenset(json.loads(PM_SCOPES)))
    try:
        return await IterationService(db).get_planning_readiness_summary(iteration_id)
    finally:
        db.info.pop("authority", None)


async def test_rows_without_a_dispatchable_agent_are_named_for_the_reading_team(db_session):  # noqa: F811
    rows, actors, _, (home, _) = await _seed(db_session)
    iteration_id = rows["healthy"].iteration_id

    # Any team: an actor bound in another team can still be dispatched by that team's PM.
    summary = await _readiness(db_session, iteration_id)
    reported = {item.row_name: item.reason for item in summary.undispatchable_agent_rows}
    assert reported == {"None row": "no_agent", "Disabled row": "agent_disabled"}
    assert summary.agent_rows_undispatchable == 2 and summary.dispatch_team_key is None
    first = next(item for item in summary.undispatchable_agent_rows if item.row_name == "None row")
    assert (first.team_member_id, first.profile_id, first.profile_name, first.open_task_count) == (
        rows["none"].id, rows["none"].profile_id, "none profile", 1)

    # The home team's PM cannot dispatch to an actor bound in another team's topology.
    summary = await _readiness(db_session, iteration_id, actor_id=actors["pm"].id)
    reported = {item.row_name: item.reason for item in summary.undispatchable_agent_rows}
    assert reported == {"None row": "no_agent", "Disabled row": "agent_disabled", "Elsewhere row": "agent_outside_team"}
    assert summary.dispatch_team_key == home.topology_key
    # People, hybrid rows, the healthy row and a row with no open work are never reported.
    assert not {"Person row", "Hybrid row", "Sam", "Idle row"} & set(reported)

    checkpoints = {item.id: item for item in summary.checkpoints}
    assert checkpoints["team"].state == "warn"
    assert checkpoints["team"].reason_codes == ["agent_rows_not_dispatchable"]
    assert checkpoints["team"].counts == {"agent_rows_not_dispatchable": 3}
    # Reported, not enforced: the schedule checkpoint does not wait for it.
    assert "complete_earlier_checkpoints" not in checkpoints["schedule"].reason_codes


async def test_a_team_whose_rows_have_bound_active_agents_reports_none(db_session):  # noqa: F811
    rows, actors, _, _ = await _seed(db_session)
    iteration_id = rows["healthy"].iteration_id
    for name in ("none", "disabled", "elsewhere"):
        for task in (await db_session.execute(Task.__table__.select().where(Task.assignee_id == rows[name].id))).all():
            await db_session.delete(await db_session.get(Task, task.id))
    await db_session.commit()

    summary = await _readiness(db_session, iteration_id, actor_id=actors["pm"].id)
    assert summary.undispatchable_agent_rows == [] and summary.agent_rows_undispatchable == 0
    assert {item.id: item.state for item in summary.checkpoints}["team"] == "done"


async def test_the_shared_rule_names_the_dispatchable_actors_and_each_reason(db_session):  # noqa: F811
    rows, actors, profiles, (home, other) = await _seed(db_session)
    ids = [profiles[name].id for name in ("healthy", "none", "disabled", "elsewhere")]
    home_team = DispatchTeam(topology_id=home.id, topology_key=home.topology_key)

    judged = await profile_dispatchability(db_session, ids, team=home_team)
    assert judged[profiles["healthy"].id].actor_ids == (actors["healthy"].id,)
    assert judged[profiles["healthy"].id].dispatchable and judged[profiles["healthy"].id].reason is None
    assert {name: judged[profiles[name].id].reason for name in ("none", "disabled", "elsewhere")} == {
        "none": "no_agent", "disabled": "agent_disabled", "elsewhere": "agent_outside_team"}
    assert (await profile_dispatchability(db_session, ids))[profiles["elsewhere"].id].actor_ids == (actors["elsewhere"].id,)

    # Only agent rows are judged: people and hybrid rows can be worked by a person.
    judged_rows = await agent_row_dispatchability(db_session, rows["healthy"].iteration_id, team=ANY_TEAM)
    assert rows["person"].id not in judged_rows and rows["hybrid"].id not in judged_rows
    assert judged_rows[rows["healthy"].id].dispatchable

    # A disabled team membership, an onboarding actor and missing execution scope each block the row.
    member = (await db_session.execute(AgentTeamTopologyMember.__table__.select().where(
        AgentTeamTopologyMember.actor_id == actors["healthy"].id))).one()
    (await db_session.get(AgentTeamTopologyMember, member.id)).lifecycle_state = "disabled"
    await db_session.commit()
    assert (await profile_dispatchability(db_session, ids, team=home_team))[profiles["healthy"].id].reason == "agent_team_disabled"
    other.state = "disabled"
    actors["elsewhere"].lifecycle_state = "onboarding"
    await db_session.commit()
    assert (await profile_dispatchability(db_session, ids))[profiles["elsewhere"].id].reason == "agent_not_active"
    actors["elsewhere"].lifecycle_state = "active"
    await db_session.commit()
    assert (await profile_dispatchability(db_session, ids))[profiles["elsewhere"].id].reason == "agent_team_disabled"
    actors["disabled"].enabled, actors["disabled"].lifecycle_state = True, "active"
    actors["disabled"].scopes = '["tasks:read"]'
    await db_session.commit()
    assert (await profile_dispatchability(db_session, ids, team=home_team))[profiles["disabled"].id].reason == "agent_not_authorized"


async def _routed_task(factory, scenario):
    """A PM in a team and a task on the scenario's row, readable by that PM's key."""
    pm_key = "home-team-pm-secret-key"
    async with factory() as db:
        pm = _actor("routing-pm", None, role="pm", scopes=PM_SCOPES, api_key_hash=hash_api_key(pm_key))
        team = _topology("routing-team")
        db.add_all([pm, team, _membership(team, pm, role="pm")])
        await db.flush()
        principal = Principal(kind="agent", display_name="Routing PM", agent_actor_id=pm.id)
        db.add(principal)
        await db.flush()
        db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role="manager"))
        agent = TeamMemberProfile(display_name="Unbound agent", profile_kind="agent")
        row = TeamMember(name="Unbound agent row", position="Agent", profile=agent, iteration_id=scenario.iterations[0])
        tasks = {
            name: Task(title=f"{name} leaf", status="planned", priority=3, effort_hours=4, iteration_id=scenario.iterations[0],
                       project_id=scenario.projects[0], assignee=row, brief=brief)
            for name, brief in (
                ("routed", {"goal": "Ship it", "routing": {"notes": "The builder takes it first."}}),
                ("plain", None),
            )
        }
        db.add_all([agent, row, *tasks.values()])
        await db.commit()
        return {name: task.id for name, task in tasks.items()}, pm_key


async def test_routing_check_and_readiness_are_readable_by_the_admin_and_the_team_pm(managed_store):  # noqa: F811
    factory, scenario, _, _ = managed_store
    task_ids, pm_key = await _routed_task(factory, scenario)
    task_id = task_ids["routed"]
    readers = {"admin": client(**{"X-Admin-API-Key": "managed-operator-fixture"}),
               "pm": client(**{"X-Agent-API-Key": pm_key})}
    for name, reader in readers.items():
        async with reader as caller:
            check = await caller.get(f"/api/tasks/{task_id}/routing/check")
            assert check.status_code == 200, (name, check.text)
            assert check.json()["task_id"] == task_id
            # The single-task read and the task detail carry the same check without updating the task.
            task = await caller.get(f"/api/tasks/{task_id}")
            assert task.status_code == 200, (name, task.text)
            assert task.json()["routing_check"] == check.json()
            detail = await caller.get(f"/api/tasks/{task_id}/detail")
            assert detail.status_code == 200, (name, detail.text)
            assert detail.json()["task"]["routing_check"] == check.json()
            assert task.json()["version"] == detail.json()["task"]["version"]
            assert check.json()["structured"] is True and check.json()["consistent"] is True

            # Without stored routing the read carries no check.
            plain = await caller.get(f"/api/tasks/{task_ids['plain']}")
            assert plain.status_code == 200, (name, plain.text)
            assert plain.json()["routing_check"] is None

            readiness = await caller.get(f"/api/iterations/{scenario.iterations[0]}/planning-readiness")
            assert readiness.status_code == 200, (name, readiness.text)
            body = readiness.json()
            assert [row["row_name"] for row in body["undispatchable_agent_rows"]] == ["Unbound agent row"]
            assert body["undispatchable_agent_rows"][0]["reason"] == "no_agent"
            # A project-scoped PM reads the row, not the profile behind it.
            assert body["undispatchable_agent_rows"][0]["profile_name"] == ("Unbound agent" if name == "admin" else None)
            assert body["dispatch_team_key"] == ("routing-team" if name == "pm" else None)
            # Both readers count the same agent row; the PM still gets no profile name from it.
            assert body["team_agent_count"] == 1, name
            assert ('"Unbound agent"' in json.dumps(body)) == (name == "admin")


async def test_routing_check_on_read_needs_stored_routing_and_read_authority(db_session):  # noqa: F811
    class NoDatabase:
        """Any attribute access fails: a task without routing must not touch the session."""
        def __getattr__(self, name):
            raise AssertionError(f"database used: {name}")

    plain = Task(id=1, title="Plain", brief={"goal": "Ship it"}, project_id=None, assignee_id=None)
    assert await routing_check_on_read(NoDatabase(), plain) is None
    assert await routing_check_on_read(NoDatabase(), Task(id=2, title="No brief", brief=None)) is None

    routed = Task(id=3, title="Routed", brief={"routing": {"notes": "First the builder."}}, project_id=7, assignee_id=None)
    db_session.info["authority"] = Authority(11, "human", workspace_role=None, projects={})
    try:
        # A reader who could not read the routing check gets none on the task read either.
        assert await routing_check_on_read(db_session, routed) is None
        db_session.info["authority"] = Authority(11, "human", workspace_role=None, projects={7: "viewer"})
        check = await routing_check_on_read(db_session, routed)
        assert check is not None and check.structured and check.consistent
    finally:
        db_session.info.pop("authority", None)


async def test_a_stored_routing_the_check_rejects_is_named_instead_of_failing_the_read(db_session, monkeypatch):  # noqa: F811
    from app.schemas.task_routing import TaskRouting
    from app.services import task_routing_service

    async def rejects(*args, **kwargs):
        TaskRouting.model_validate({"first_rung": {"catalog_key": ""}, "unexpected": True})

    monkeypatch.setattr(task_routing_service, "check_routing", rejects)
    stored = Task(id=4, title="Stored", brief={"routing": {"notes": "Older shape"}}, project_id=None, assignee_id=5)
    check = await routing_check_on_read(db_session, stored)
    assert check.routing is None and check.consistent is False and check.assignee_id == 5
    assert [(issue.code, issue.field) for issue in check.issues] == [("stored_routing_invalid", "routing")]
    # A database failure is not hidden.
    async def fails(*args, **kwargs):
        raise RuntimeError("connection lost")

    monkeypatch.setattr(task_routing_service, "check_routing", fails)
    try:
        await routing_check_on_read(db_session, stored)
    except RuntimeError:
        pass
    else:
        raise AssertionError("expected the failure to propagate")


async def _bind_model(db, actor):
    entry = AgentModelCatalogEntry(key=f"anthropic.{actor.name}.high", provider="anthropic", publisher_key="anthropic",
                                   configured_model_alias=f"{actor.name}-alias", reasoning_tier=2, effort="high",
                                   context_tier="large", modality_tags=["text"], cost_tier="medium", latency_tier="balanced")
    db.add(entry)
    await db.flush()
    binding = AgentModelBinding(actor_id=actor.id, model_catalog_id=entry.id, is_default=True)
    db.add(binding)
    await db.commit()
    return entry, binding


async def test_enforced_routing_requires_an_enabled_model_binding(db_session, monkeypatch):  # noqa: F811
    rows, actors, profiles, (home, _) = await _seed(db_session)
    healthy = profiles["healthy"].id
    home_team = DispatchTeam(topology_id=home.id, topology_key=home.topology_key)

    # Off and shadow: a binding is reported but not required.
    off = (await profile_dispatchability(db_session, [healthy], team=home_team, require_model_binding=False))[healthy]
    assert off.dispatchable and not off.has_enabled_model_binding and not off.model_binding_required
    # Enforced: the same actor would be refused by model-aware assignment validation.
    enforced = (await profile_dispatchability(db_session, [healthy], team=home_team, require_model_binding=True))[healthy]
    assert not enforced.dispatchable and enforced.reason == "no_model_binding" and enforced.model_binding_required

    entry, binding = await _bind_model(db_session, actors["healthy"])
    for required in (False, True):
        judged = (await profile_dispatchability(db_session, [healthy], team=home_team, require_model_binding=required))[healthy]
        assert judged.dispatchable and judged.has_enabled_model_binding
        assert judged.model_bound_actor_ids == (actors["healthy"].id,)
    # A disabled binding or catalog entry does not count.
    binding.enabled, binding.is_default = False, False
    await db_session.commit()
    judged = (await profile_dispatchability(db_session, [healthy], team=home_team, require_model_binding=True))[healthy]
    assert judged.reason == "no_model_binding" and not judged.has_enabled_model_binding
    binding.enabled, entry.enabled = True, False
    await db_session.commit()
    assert (await profile_dispatchability(db_session, [healthy], require_model_binding=True))[healthy].reason == "no_model_binding"

    # Readiness follows the deployment's configured mode.
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "enforced")
    get_settings.cache_clear()
    try:
        summary = await _readiness(db_session, rows["healthy"].iteration_id, actor_id=actors["pm"].id)
        assert {item.row_name: item.reason for item in summary.undispatchable_agent_rows}["Sam"] == "no_model_binding"
    finally:
        monkeypatch.delenv("MODEL_AWARE_ROUTING_MODE")
        get_settings.cache_clear()
    summary = await _readiness(db_session, rows["healthy"].iteration_id, actor_id=actors["pm"].id)
    assert "Sam" not in {item.row_name for item in summary.undispatchable_agent_rows}
