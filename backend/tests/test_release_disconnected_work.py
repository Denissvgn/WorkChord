"""A PM takes work away from a stale or disabled team actor without postponing the task.

Readiness is required to receive work, never to lose it: cancelling, releasing and
draining need only that the owner belongs to the caller's team.
"""

from datetime import timedelta
import json

import httpx
import pytest
from sqlalchemy import select

from app import database
from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, AgentTeamTopologyMember, TaskEvent
from app.models.task import Task
from app.services.agent_service import hash_api_key
from app.services.identity_service import initialize_control_plane
from app.services.agent_team_setup_service import AgentTeamSetupConflictError, AgentTeamSetupService
from app.utils.time import utc_now
from tests.test_agent_team_setup_qualification import provision_ready_topology, routing_base
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401
from tests.test_team_pm_recovery import DATABASES, recovery_api

pytestmark = pytest.mark.usefixtures("deployed_agent_skill_release")

STALE = timedelta(days=2)


def members(team):
    return [*team.manifest.workers, *team.manifest.verifiers]


async def make_stale(db, team, *keys):
    """Leave the named members, or every non-PM member, without a recent poll."""
    for key in keys or [member.actor_key for member in members(team)]:
        (await db.get(AgentActor, team.actors[key].id)).last_seen_at = utc_now() - STALE


async def disable_owner(db, team, key, how):
    actor = await db.get(AgentActor, team.actors[key].id)
    if how == "stale":
        actor.last_seen_at = utc_now() - STALE
        return
    actor.enabled, actor.lifecycle_state = False, "disabled"
    if how == "member_disabled":
        # Team setup disables the member record too, which drops it from the active roster.
        member = await db.scalar(select(AgentTeamTopologyMember).where(AgentTeamTopologyMember.actor_id == actor.id))
        member.lifecycle_state = "disabled"


async def queue_revision(factory, actor_id):
    async with factory() as db:
        return (await db.get(AgentActor, actor_id)).queue_revision


async def stale_execution(db, task, worker, *, lease=-timedelta(hours=1)):
    """Give an active task an accepted assignment, a running run and a claim of one worker."""
    task.status, task.effort_hours = "active", 8
    task.claimed_by, task.claim_id, task.claim_generation = worker.id, "c" * 48, 3
    task.claim_expires_at = utc_now() + lease
    assignment = AgentTaskAssignment(task_id=task.id, actor_id=worker.id, task_version=task.version,
                                     state="accepted", purpose="execution")
    db.add(assignment)
    await db.flush()
    run = AgentRun(task_id=task.id, actor_id=worker.id, assignment_id=assignment.id, claim_generation=3)
    db.add(run)
    db.add(TaskEvent(task_id=task.id, actor_id=worker.id, actor_type="agent",
                     event_type="agent.work_began", payload="{}"))
    await db.flush()
    return assignment, run


def tuple_of(item):
    return dict(expected_task_version=item["task"]["version"], expected_claim_generation=item["claim_generation"],
                expected_live_assignment_ids=[row["id"] for row in item["live_assignments"]],
                expected_running_run_ids=item["running_run_ids"])


@pytest.mark.parametrize("owner", ["stale", "disabled", "member_disabled"])
@pytest.mark.parametrize("transport", ["rest", "mcp"])
@DATABASES
async def test_pm_cancels_queued_work_of_a_stale_or_disabled_owner(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport, owner,
):
    team = await provision_ready_topology(db_session)
    other = await provision_ready_topology(db_session, two_workers=False, prefix="other")
    owner_key, ready_key = (member.actor_key for member in team.manifest.workers)
    worker, ready = team.actors[owner_key], team.actors[ready_key]
    base = await routing_base(db_session, topology=team, actor_key=owner_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Hand over queued work")
    queued = AgentTaskAssignment(task_id=base.task.id, actor_id=worker.id, task_version=base.task.version,
                                 state="queued", purpose="execution")
    spare_task = (await routing_base(db_session, topology=team, actor_key=ready_key,
                                     team_member_factory=team_member_factory, task_factory=task_factory,
                                     title="Ready worker's queued work")).task
    spare = AgentTaskAssignment(task_id=spare_task.id, actor_id=ready.id, task_version=spare_task.version,
                                state="queued", purpose="execution", queue_rank=1)
    db_session.add_all([queued, spare])
    await disable_owner(db_session, team, owner_key, owner)
    await db_session.commit()
    pm_key = team.sink.keys[team.manifest.controller.actor_key]
    outsider_key = other.sink.keys[other.manifest.controller.actor_key]
    before = await queue_revision(db_session_factory, worker.id)
    update = "agent_update_assignment"
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        # Giving the owner work still needs a runtime-ready actor.
        await call(update, f"/api/agent/assignments/{spare.id}", pm_key, assignment_id=spare.id, method="PATCH",
                   payload={"actor_id": worker.id, "expected_queue_revision": ready.queue_revision},
                   receipt="give-to-unready", **(
                       {"error": "agent_team_actor_outside_topology"} if owner == "stale"
                       else {"error": "not runtime active", "error_status": 400}))
        cancel = {"state": "cancelled", "reason": "Owner disconnected", "expected_queue_revision": before}
        # A cancel that also changes routing is not a plain removal, so it keeps the readiness check.
        reviewer = team.actors[team.manifest.verifiers[0].actor_key]
        await call(update, f"/api/agent/assignments/{queued.id}", pm_key, assignment_id=queued.id, method="PATCH",
                   payload={**cancel, "reviewer_profile_id": reviewer.profile_id}, receipt="cancel-and-route",
                   error="agent_team_actor_outside_topology")
        # Another team's PM cannot touch this team's actor.
        await call(update, f"/api/agent/assignments/{queued.id}", outsider_key, assignment_id=queued.id,
                   method="PATCH", payload=cancel, receipt="cancel-outside", error="agent_team_actor_outside_topology")
        cancelled = await call(update, f"/api/agent/assignments/{queued.id}", pm_key, assignment_id=queued.id,
                               method="PATCH", payload=cancel, receipt="cancel-stale-owner")
    assert cancelled["state"] == "cancelled" and cancelled["actor_id"] == worker.id
    assert await queue_revision(db_session_factory, worker.id) == before + 1
    async with db_session_factory() as db:
        assert (await db.get(AgentTaskAssignment, queued.id)).state == "cancelled"
        assert (await db.get(AgentTaskAssignment, spare.id)).actor_id == ready.id


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@DATABASES
async def test_pm_releases_stale_execution_when_no_team_actor_is_ready(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport,
):
    team = await provision_ready_topology(db_session)
    other = await provision_ready_topology(db_session, two_workers=False, prefix="other")
    worker_key = team.manifest.workers[0].actor_key
    worker, pm = team.actors[worker_key], team.actors[team.manifest.controller.actor_key]
    base = await routing_base(db_session, topology=team, actor_key=worker_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Release disconnected work")
    task = base.task
    assignment, run = await stale_execution(db_session, task, worker)
    await make_stale(db_session, team)
    await db_session.commit()
    boundary = await AgentTeamSetupService(db_session).membership_boundary(pm.id)
    assert not boundary.runtime_ready_actor_ids & {team.actors[m.actor_key].id for m in members(team)}
    pm_key = team.sink.keys[team.manifest.controller.actor_key]
    before = await queue_revision(db_session_factory, worker.id)
    release = "agent_release_recovery", f"/api/agent/recovery/{task.id}/release"
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        item, = (await call("agent_list_recovery_tasks", "/api/agent/recovery", pm_key))["items"]
        assert item["task"]["assignee"]["id"] == base.member.id
        assert item["task"]["claimed_by"]["id"] == worker.id
        payload = {**tuple_of(item), "reason": "Worker runtime disconnected"}
        assert payload["expected_live_assignment_ids"] == [assignment.id]
        assert payload["expected_running_run_ids"] == [run.id]
        # A requeue needs a ready target, and none is.
        await call("agent_requeue_recovery", f"/api/agent/recovery/{task.id}/requeue", pm_key, task_id=task.id,
                   payload={**payload, "actor_id": worker.id}, receipt="requeue-to-stale",
                   error="agent_team_actor_outside_topology")
        await call(*release, other.sink.keys[other.manifest.controller.actor_key], task_id=task.id, payload=payload,
                   receipt="release-outside", error="agent_team_actor_outside_topology")
        released = await call(*release, pm_key, task_id=task.id, payload=payload, receipt="release-stale")
        assert released["task"]["claimed_by"] is None
        assert released["task"]["claim_expires_at"] is None
        assert released["task"]["assignee"]["id"] == base.member.id
        assert released["cancelled_assignment_ids"] == [assignment.id]
        assert released["cancelled_run_ids"] == [run.id]
        assert released["released_claim_actor_id"] == worker.id and released["released_actor_ids"] == [worker.id]
        assert released["task"]["status"] == "active" and released["task"]["version"] == task.version + 1
        # An identical retry replays the original result without changing anything.
        assert await call(*release, pm_key, task_id=task.id, payload=payload, receipt="release-stale") == released
        await call(*release, pm_key, task_id=task.id, payload={**payload, "reason": "Different"},
                   receipt="release-stale", error="idempotency_mismatch")
        item, = (await call("agent_list_recovery_tasks", "/api/agent/recovery", pm_key))["items"]
        assert item["task"]["id"] == task.id and item["task"]["status"] == "active"
        assert {"released_without_owner", "pending_recovery_signal"} <= set(item["recovery_codes"])
        assert item["live_assignments"] == [] and item["running_run_ids"] == []
        assert item["claim_actor_id"] is None and item["claim_present"] is False
        # Nothing is left to release.
        await call(*release, pm_key, task_id=task.id, payload={**payload, **tuple_of(item)},
                   receipt="release-again", error="no live execution ownership")
    async with db_session_factory() as db:
        current = await db.get(Task, task.id)
        assert (current.status, current.claimed_by, current.claim_id, current.claim_expires_at) == (
            "active", None, None, None)
        assert (await db.get(AgentTaskAssignment, assignment.id)).state == "cancelled"
        ended = await db.get(AgentRun, run.id)
        assert ended.status == "canceled" and ended.ended_at is not None
        assert len((await db.scalars(select(AgentTaskAssignment))).all()) == 1
        event, = (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == "agent.recovery_released"))).all()
        assert event.actor_id == pm.id and json.loads(event.payload)["cancelled_run_ids"] == [run.id]
    assert await queue_revision(db_session_factory, worker.id) == before + 1


@DATABASES
async def test_release_and_drain_refuse_healthy_ownership_and_stale_fences(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch,
):
    team = await provision_ready_topology(db_session)
    worker_key = team.manifest.workers[0].actor_key
    worker = team.actors[worker_key]
    base = await routing_base(db_session, topology=team, actor_key=worker_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Resume and keep healthy work")
    task = base.task
    task.status, task.effort_hours = "active", 8
    db_session.add(AgentTaskAssignment(task_id=task.id, actor_id=worker.id, task_version=task.version,
                                       state="cancelled", purpose="execution"))
    db_session.add(TaskEvent(task_id=task.id, actor_id=worker.id, actor_type="agent",
                             event_type="agent.work_recovery_required", payload="{}"))
    await db_session.commit()
    pm_key, worker_secret = team.sink.keys[team.manifest.controller.actor_key], team.sink.keys[worker_key]
    release = "agent_release_recovery", f"/api/agent/recovery/{task.id}/release"
    drain = "agent_drain_actor", f"/api/agent/actors/{worker.id}/drain"
    async with recovery_api("rest", db_session_factory, monkeypatch) as call:
        item, = (await call("agent_list_recovery_tasks", "/api/agent/recovery", pm_key))["items"]
        queued = await call("agent_requeue_recovery", f"/api/agent/recovery/{task.id}/requeue", pm_key,
                            task_id=task.id, receipt="resume", payload={
                                **tuple_of(item), "actor_id": worker.id, "reason": "Resume interrupted work"})
        # The PM reads the ownership tuple and the worker's queue revision...
        read = dict(expected_task_version=queued["task"]["version"], expected_claim_generation=item["claim_generation"],
                    expected_live_assignment_ids=[queued["assignment"]["id"]], expected_running_run_ids=[],
                    reason="Worker looks disconnected")
        read_revision = await queue_revision(db_session_factory, worker.id)
        # ...and the worker reconnects and begins before the PM acts.
        decision = await call("agent_get_my_work", "/api/agent/me/work", worker_secret)
        begun = await call("agent_begin_my_work", "/api/agent/me/work/begin", worker_secret, receipt="begin",
                           payload=dict(assignment_id=queued["assignment"]["id"],
                                        queue_revision=decision["queue_revision"]))
        await call(*release, pm_key, task_id=task.id, payload=read, receipt="stale-version",
                   error="task_version_conflict")
        current = dict(expected_task_version=begun["task"]["version"],
                       expected_claim_generation=begun["claim_generation"])
        await call(*release, pm_key, task_id=task.id, payload={**read, **current}, receipt="stale-runs",
                   error="Recovery run ownership changed")
        await call(*drain, pm_key, payload={"expected_queue_revision": read_revision, "reason": "Disconnected"},
                   receipt="stale-drain", tool_args={"actor_id": worker.id}, error="Queue revision conflict")
        # The begun work has a fresh lease: it is healthy ownership that neither command may end.
        await call(*release, pm_key, task_id=task.id, receipt="healthy-release", payload={
            **read, **current, "expected_running_run_ids": [begun["run"]["id"]]}, error="healthy accepted assignment")
        await call(*drain, pm_key, receipt="healthy-drain", tool_args={"actor_id": worker.id}, payload={
            "expected_queue_revision": await queue_revision(db_session_factory, worker.id),
            "reason": "Disconnected"}, error="healthy accepted assignment")
    async with db_session_factory() as db:
        assert (await db.get(AgentRun, begun["run"]["id"])).status == "running"
        assert (await db.get(AgentTaskAssignment, queued["assignment"]["id"])).state == "accepted"
        assert (await db.get(Task, task.id)).claimed_by == worker.id
        assert await db.scalar(select(TaskEvent.id).where(TaskEvent.event_type.in_(
            ("agent.recovery_released", "agent.actor_drained")))) is None


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@DATABASES
async def test_drain_takes_every_queued_assignment_and_stale_run_in_one_audited_call(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport,
):
    team = await provision_ready_topology(db_session)
    other = await provision_ready_topology(db_session, two_workers=False, prefix="other")
    worker_key, peer_key = (member.actor_key for member in team.manifest.workers)
    worker, peer = team.actors[worker_key], team.actors[peer_key]
    tasks = [(await routing_base(db_session, topology=team, actor_key=worker_key,
                                 team_member_factory=team_member_factory, task_factory=task_factory,
                                 title=f"Drained work {index}")).task for index in range(5)]
    queued = [AgentTaskAssignment(task_id=task.id, actor_id=worker.id, task_version=task.version, state="queued",
                                  purpose="execution", queue_rank=rank) for rank, task in enumerate(tasks[:3])]
    peer_task = tasks.pop()
    kept = AgentTaskAssignment(task_id=peer_task.id, actor_id=peer.id, task_version=peer_task.version, state="queued",
                               purpose="execution", queue_rank=5)
    db_session.add_all([*queued, kept])
    accepted, run = await stale_execution(db_session, tasks[3], worker)
    await make_stale(db_session, team, worker_key)
    await db_session.commit()
    pm, pm_key = team.actors[team.manifest.controller.actor_key], team.sink.keys[team.manifest.controller.actor_key]
    revision = await queue_revision(db_session_factory, worker.id)
    payload = {"expected_queue_revision": revision, "reason": "Worker runtime is gone"}
    drain = "agent_drain_actor", f"/api/agent/actors/{worker.id}/drain"
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        await call(*drain, other.sink.keys[other.manifest.controller.actor_key], payload=payload,
                   receipt="drain-outside", tool_args={"actor_id": worker.id},
                   error="agent_team_actor_outside_topology")
        drained = await call(*drain, pm_key, payload=payload, receipt="drain-worker", tool_args={"actor_id": worker.id})
        assert drained["actor_id"] == worker.id and drained["queue_revision"] == revision + 1
        assert drained["cancelled_assignment_ids"] == sorted([*(item.id for item in queued), accepted.id])
        assert drained["cancelled_run_ids"] == [run.id]
        assert drained["released_claim_task_ids"] == [tasks[3].id]
        assert drained["task_ids"] == sorted(task.id for task in tasks)
        assert await call(*drain, pm_key, payload=payload, receipt="drain-worker",
                          tool_args={"actor_id": worker.id}) == drained
        await call(*drain, pm_key, payload=payload, receipt="drain-again", tool_args={"actor_id": worker.id},
                   error="Queue revision conflict")
    async with db_session_factory() as db:
        for item in [*queued, accepted]:
            assert (await db.get(AgentTaskAssignment, item.id)).state == "cancelled"
        assert (await db.get(AgentTaskAssignment, kept.id)).state == "queued"
        assert (await db.get(AgentRun, run.id)).status == "canceled"
        released = await db.get(Task, tasks[3].id)
        assert (released.status, released.claimed_by) == ("active", None)
        events = (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == "agent.actor_drained"))).all()
        assert len(events) == 1 and events[0].actor_id == pm.id and events[0].task_id is None
        audit = json.loads(events[0].payload)
        assert audit["cancelled_assignment_ids"] == drained["cancelled_assignment_ids"]
        assert audit["cancelled_run_ids"] == [run.id] and audit["reason"] == "Worker runtime is gone"
    assert await queue_revision(db_session_factory, worker.id) == revision + 1


async def admin_patch(factory, monkeypatch, key, actor_id, payload, *, drain=False):
    monkeypatch.setattr(database, "async_session_maker", factory)
    header = "X-Admin-API-Key" if key == ADMIN_KEY else "X-Agent-API-Key"
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
        return await client.patch(f"/api/agent/actors/{actor_id}" + ("?drain_held_work=true" if drain else ""),
                                  json=payload, headers={header: key})


ADMIN_KEY = "release-test-operator-key"


@pytest.mark.parametrize("credential", ["admin_actor", "admin_key"])
@DATABASES
async def test_disabling_an_actor_never_silently_leaves_it_holding_work(
    db_session, db_session_factory, team_member_factory, task_factory, actor_factory, monkeypatch, credential,
):
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", ADMIN_KEY)
    get_settings.cache_clear()
    if credential == "admin_key":
        await initialize_control_plane(db_session)
        await db_session.commit()
    team = await provision_ready_topology(db_session)
    worker_key = team.manifest.workers[0].actor_key
    worker = team.actors[worker_key]
    first, second = [(await routing_base(db_session, topology=team, actor_key=worker_key,
                                         team_member_factory=team_member_factory, task_factory=task_factory,
                                         title=f"Held work {index}")).task for index in range(2)]
    queued = AgentTaskAssignment(task_id=first.id, actor_id=worker.id, task_version=first.version, state="queued",
                                 purpose="execution")
    db_session.add(queued)
    # A live lease does not protect the work of an actor that is being disabled.
    accepted, run = await stale_execution(db_session, second, worker, lease=timedelta(hours=1))
    admin_key = ADMIN_KEY if credential == "admin_key" else "release-test-admin-actor-key"
    if credential == "admin_actor":
        await actor_factory(role="pm", api_key_hash=hash_api_key(admin_key), scopes=json.dumps(["admin"]))
    await db_session.commit()
    refused = await admin_patch(db_session_factory, monkeypatch, admin_key, worker.id,
                                {"enabled": False, "display_name": "Retired worker"})
    assert refused.status_code == 409, refused.text
    detail = refused.json()["detail"]
    assert detail["code"] == "agent_actor_holds_work" and detail["actor_id"] == worker.id
    assert detail["assignment_ids"] == sorted([queued.id, accepted.id])
    assert detail["running_run_ids"] == [run.id] and detail["claimed_task_ids"] == [second.id]
    async with db_session_factory() as db:
        # The refusal leaves the whole update unapplied.
        unchanged = await db.get(AgentActor, worker.id)
        assert unchanged.enabled is True and unchanged.display_name != "Retired worker"
        assert (await db.get(AgentTaskAssignment, queued.id)).state == "queued"
    disabled = await admin_patch(db_session_factory, monkeypatch, admin_key, worker.id,
                                 {"enabled": False, "display_name": "Retired worker"}, drain=True)
    assert disabled.status_code == 200, disabled.text
    assert disabled.json()["enabled"] is False and disabled.json()["lifecycle_state"] == "disabled"
    assert disabled.json()["display_name"] == "Retired worker"
    async with db_session_factory() as db:
        actor = await db.get(AgentActor, worker.id)
        assert (actor.enabled, actor.lifecycle_state) == (False, "disabled")
        assert await db.scalar(select(AgentTaskAssignment.id).where(
            AgentTaskAssignment.actor_id == worker.id, AgentTaskAssignment.state.in_(("queued", "accepted")))) is None
        assert await db.scalar(select(AgentRun.id).where(
            AgentRun.actor_id == worker.id, AgentRun.status == "running")) is None
        assert await db.scalar(select(Task.id).where(Task.claimed_by == worker.id)) is None
        event, = (await db.scalars(select(TaskEvent).where(TaskEvent.event_type == "agent.actor_drained"))).all()
        assert json.loads(event.payload)["disabled"] is True
    # An actor that is already disabled but still holds work is refused, then drained, the same way.
    async with db_session_factory() as db:
        third = await db.get(Task, first.id)
        leftover = AgentTaskAssignment(task_id=third.id, actor_id=worker.id, task_version=third.version,
                                       state="queued", purpose="execution")
        db.add(leftover)
        await db.commit()
        leftover_id = leftover.id
    again = await admin_patch(db_session_factory, monkeypatch, admin_key, worker.id, {"enabled": False})
    assert again.status_code == 409 and again.json()["detail"]["assignment_ids"] == [leftover_id], again.text
    drained = await admin_patch(db_session_factory, monkeypatch, admin_key, worker.id, {}, drain=True)
    assert drained.status_code == 200 and drained.json()["enabled"] is False, drained.text
    async with db_session_factory() as db:
        assert (await db.get(AgentTaskAssignment, leftover_id)).state == "cancelled"
    # An actor without work is disabled directly.
    idle = team.actors[team.manifest.workers[1].actor_key]
    plain = await admin_patch(db_session_factory, monkeypatch, admin_key, idle.id, {"enabled": False})
    assert plain.status_code == 200 and plain.json()["enabled"] is False, plain.text


@pytest.mark.sqlite
async def test_team_setup_refuses_to_disable_a_member_that_holds_work(
    db_session, team_member_factory, task_factory,
):
    from app.schemas.agent_team_setup import AgentTeamMaster
    from tests.test_agent_team_setup_qualification import apply_manifest

    team = await provision_ready_topology(db_session)
    removed = team.manifest.workers[0]
    worker = team.actors[removed.actor_key]
    base = await routing_base(db_session, topology=team, actor_key=removed.actor_key,
                              team_member_factory=team_member_factory, task_factory=task_factory, title="Held by member")
    queued = AgentTaskAssignment(task_id=base.task.id, actor_id=worker.id, task_version=base.task.version,
                                 state="queued", purpose="execution")
    db_session.add(queued)
    await db_session.commit()
    queued_id, worker_id = queued.id, worker.id
    payload = team.manifest.model_dump(mode="json")
    payload["workers"] = [item for item in payload["workers"] if item["actor_key"] != removed.actor_key]
    payload["readiness_policy"]["minimum_execution_workers"] = 1
    with pytest.raises(AgentTeamSetupConflictError) as refused:
        await apply_manifest(team.service, AgentTeamMaster.model_validate(payload), expected_revision=1,
                             key="disable-holding-member", confirm_required=True)
    assert refused.value.code == "agent_team_member_holds_work"
    assert refused.value.context["assignment_ids"] == [queued_id]
    await db_session.rollback()
    assert await db_session.scalar(select(AgentActor.enabled).where(AgentActor.id == worker_id)) is True


def without_first_worker(team):
    """The team's manifest with its first worker removed, which team setup applies as a disable."""
    from app.schemas.agent_team_setup import AgentTeamMaster

    removed = team.manifest.workers[0]
    payload = team.manifest.model_dump(mode="json")
    payload["workers"] = [item for item in payload["workers"] if item["actor_key"] != removed.actor_key]
    payload["readiness_policy"]["minimum_execution_workers"] = 1
    return removed, AgentTeamMaster.model_validate(payload)


@pytest.mark.sqlite
async def test_team_setup_locks_the_member_actor_before_reading_its_held_work(db_session, monkeypatch):
    from app.services.agent_work_service import AgentWorkService
    from tests.test_agent_team_setup_qualification import apply_manifest

    team = await provision_ready_topology(db_session)
    removed, manifest = without_first_worker(team)
    worker_id = team.actors[removed.actor_key].id
    await db_session.commit()
    steps = []
    lock_actors, held_work = AgentWorkService._lock_actors, AgentWorkService.held_work

    async def recording_lock(self, actor_ids):
        steps.append(("lock", sorted(actor_ids)))
        return await lock_actors(self, actor_ids)

    async def recording_read(self, actor_id):
        steps.append(("read", actor_id))
        return await held_work(self, actor_id)

    monkeypatch.setattr(AgentWorkService, "_lock_actors", recording_lock)
    monkeypatch.setattr(AgentWorkService, "held_work", recording_read)
    await apply_manifest(team.service, manifest, expected_revision=1, key="disable-idle-member", confirm_required=True)
    assert steps == [("lock", [worker_id]), ("read", worker_id)]
    actor = await db_session.get(AgentActor, worker_id, populate_existing=True)
    assert (actor.enabled, actor.lifecycle_state) == (False, "disabled")


@pytest.mark.parametrize("db_session_factory", [
    pytest.param("postgresql", marks=[pytest.mark.postgresql, pytest.mark.allow_network]),
], indirect=True)
async def test_team_setup_disable_waits_for_an_uncommitted_assignment_and_then_refuses(
    db_session, db_session_factory, team_member_factory, task_factory,
):
    import asyncio

    from tests.test_agent_team_setup_qualification import apply_manifest

    team = await provision_ready_topology(db_session)
    removed, manifest = without_first_worker(team)
    worker_id = team.actors[removed.actor_key].id
    task = (await routing_base(db_session, topology=team, actor_key=removed.actor_key,
                               team_member_factory=team_member_factory, task_factory=task_factory,
                               title="Assigned while disabling")).task
    task_id, task_version = task.id, task.version
    await db_session.commit()
    async with db_session_factory() as dispatch:
        # An assignment in flight holds its task and then its actor, and is not yet visible to others.
        await dispatch.execute(select(Task.id).where(Task.id == task_id).with_for_update())
        await dispatch.execute(select(AgentActor.id).where(AgentActor.id == worker_id).with_for_update())
        queued = AgentTaskAssignment(task_id=task_id, actor_id=worker_id, task_version=task_version, state="queued",
                                     purpose="execution")
        dispatch.add(queued)
        await dispatch.flush()
        disable = asyncio.create_task(apply_manifest(
            team.service, manifest, expected_revision=1, key="disable-during-assignment", confirm_required=True))
        finished, _ = await asyncio.wait({disable}, timeout=1)
        assert not finished
        await dispatch.commit()
    with pytest.raises(AgentTeamSetupConflictError) as refused:
        await disable
    assert refused.value.code == "agent_team_member_holds_work"
    assert refused.value.context["assignment_ids"] == [queued.id]
    await db_session.rollback()
    async with db_session_factory() as db:
        assert await db.scalar(select(AgentActor.enabled).where(AgentActor.id == worker_id)) is True


@DATABASES
async def test_assignee_change_refuses_a_queued_assignment_of_another_profile(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch,
):
    from app.models.iteration import Iteration

    team = await provision_ready_topology(db_session)
    worker_key = team.manifest.workers[0].actor_key
    worker = team.actors[worker_key]
    verifier = team.actors[team.manifest.verifiers[0].actor_key]
    base = await routing_base(db_session, topology=team, actor_key=worker_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Reassign capacity")
    task = base.task
    iteration = await db_session.get(Iteration, task.iteration_id)
    foreign = await team_member_factory(profile=verifier.profile, iteration=iteration)
    queued = AgentTaskAssignment(task_id=task.id, actor_id=worker.id, task_version=task.version, state="queued",
                                 purpose="execution", team_member_id=base.member.id)
    db_session.add(queued)
    await db_session.commit()
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        refused = await client.put(f"/api/tasks/{task.id}",
                                   json={"assignee_id": foreign.id, "expected_version": task.version})
    assert refused.status_code == 409, refused.text
    detail = refused.json()["detail"]
    assert detail["code"] == "assignee_profile_mismatches_queued_assignment"
    assert detail["assignment_ids"] == [queued.id] and detail["actor_ids"] == [worker.id]
    assert detail["assignee_profile_id"] == verifier.profile_id
    async with db_session_factory() as db:
        current = await db.get(Task, task.id)
        assert (current.assignee_id, current.version) == (base.member.id, task.version)
        assert (await db.get(AgentTaskAssignment, queued.id)).state == "queued"


@DATABASES
async def test_bulk_assignee_preview_refuses_a_queued_assignment_of_another_profile_as_the_apply_does(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch,
):
    from app.models.iteration import Iteration

    team = await provision_ready_topology(db_session)
    worker_key = team.manifest.workers[0].actor_key
    worker = team.actors[worker_key]
    verifier = team.actors[team.manifest.verifiers[0].actor_key]
    base = await routing_base(db_session, topology=team, actor_key=worker_key, team_member_factory=team_member_factory,
                              task_factory=task_factory, title="Reassign capacity in bulk")
    task = base.task
    iteration = await db_session.get(Iteration, task.iteration_id)
    foreign = await team_member_factory(profile=verifier.profile, iteration=iteration)
    same_profile = await team_member_factory(profile=worker.profile, iteration=iteration)
    queued = AgentTaskAssignment(task_id=task.id, actor_id=worker.id, task_version=task.version, state="queued",
                                 purpose="execution", team_member_id=base.member.id)
    db_session.add(queued)
    await db_session.commit()
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)

    def reassign(assignee_id, dry_run):
        return {"task_ids": [task.id], "action": "set_assignee", "payload": {"assignee_id": assignee_id},
                "dry_run": dry_run, "expected_versions": {str(task.id): task.version},
                "expected_revisions": {str(iteration.id): iteration.revision}}

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        for dry_run in (True, False):
            response = await client.post("/api/tasks/bulk-operations", json=reassign(foreign.id, dry_run))
            assert response.status_code == (200 if dry_run else 400), response.text
            result, = (response.json() if dry_run else response.json()["detail"])["results"]
            assert result["outcome"] == "failed" and "Cancel the listed assignments" in result["error"]
            refusal = result["refusal"]
            assert refusal["code"] == "assignee_profile_mismatches_queued_assignment"
            assert refusal["assignment_ids"] == [queued.id] and refusal["actor_ids"] == [worker.id]
        # A new assignee of the queued actor's own profile still previews as a change.
        allowed = await client.post("/api/tasks/bulk-operations", json=reassign(same_profile.id, True))
        assert allowed.status_code == 200, allowed.text
        result, = allowed.json()["results"]
        assert result["outcome"] == "would_update" and result["refusal"] is None
    async with db_session_factory() as db:
        current = await db.get(Task, task.id)
        assert (current.assignee_id, current.version) == (base.member.id, task.version)
        assert (await db.get(AgentTaskAssignment, queued.id)).state == "queued"


@pytest.mark.parametrize("transport", ["rest", "mcp"])
@DATABASES
async def test_drain_refuses_live_verification_as_release_does(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport,
):
    team = await provision_ready_topology(db_session)
    worker_key = team.manifest.workers[0].actor_key
    verifier = team.actors[team.manifest.verifiers[0].actor_key]
    reviewed, queued_review = [(await routing_base(db_session, topology=team, actor_key=worker_key,
                                                   team_member_factory=team_member_factory, task_factory=task_factory,
                                                   title=f"Reviewed work {index}")).task for index in range(2)]
    reviewed.status = "active"
    live_review = AgentTaskAssignment(task_id=reviewed.id, actor_id=verifier.id, task_version=reviewed.version,
                                      state="accepted", purpose="verification")
    waiting_review = AgentTaskAssignment(task_id=queued_review.id, actor_id=verifier.id,
                                         task_version=queued_review.version, state="queued", purpose="verification")
    db_session.add_all([live_review, waiting_review])
    await make_stale(db_session, team, team.manifest.verifiers[0].actor_key)
    await db_session.commit()
    pm_key = team.sink.keys[team.manifest.controller.actor_key]
    revision = await queue_revision(db_session_factory, verifier.id)
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        await call("agent_release_recovery", f"/api/agent/recovery/{reviewed.id}/release", pm_key,
                   task_id=reviewed.id, receipt="release-review", error="live verification ownership", payload=dict(
                       expected_task_version=reviewed.version, expected_claim_generation=reviewed.claim_generation,
                       expected_live_assignment_ids=[live_review.id], expected_running_run_ids=[],
                       reason="Verifier disconnected"))
        await call("agent_drain_actor", f"/api/agent/actors/{verifier.id}/drain", pm_key,
                   tool_args={"actor_id": verifier.id}, receipt="drain-review",
                   payload={"expected_queue_revision": revision, "reason": "Verifier disconnected"},
                   error="agent_actor_holds_healthy_work")
    if transport == "rest":
        monkeypatch.setattr(database, "async_session_maker", db_session_factory)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost:8001") as client:
            response = await client.post(f"/api/agent/actors/{verifier.id}/drain", json={
                "expected_queue_revision": revision, "reason": "Verifier disconnected"}, headers={
                "X-Agent-API-Key": pm_key, "Idempotency-Key": "drain-review-detail",
                "X-Correlation-ID": "drain-review-detail", "X-Agent-Rationale": "Verifier disconnected"})
        detail = response.json()["detail"]
        assert response.status_code == 409 and detail["task_ids"] == [reviewed.id], response.text
        assert detail["assignment_ids"] == [live_review.id]
    async with db_session_factory() as db:
        assert (await db.get(AgentTaskAssignment, live_review.id)).state == "accepted"
        assert (await db.get(AgentTaskAssignment, waiting_review.id)).state == "queued"
    assert await queue_revision(db_session_factory, verifier.id) == revision



@pytest.mark.parametrize("transport", ["rest", "mcp"])
@DATABASES
@pytest.mark.parametrize("managed", [False, True])
async def test_retained_checkpoint_stops_work_before_lease_expiry(
    db_session, db_session_factory, team_member_factory, task_factory, monkeypatch, transport, managed,
):
    if managed:
        monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
        monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
        get_settings.cache_clear()
        await initialize_control_plane(db_session)
        await db_session.commit()
    team = await provision_ready_topology(db_session)
    member = team.manifest.workers[0]
    worker = team.actors[member.actor_key]
    base = await routing_base(db_session, topology=team, actor_key=member.actor_key,
                              team_member_factory=team_member_factory, task_factory=task_factory,
                              title="Retain unfinished work")
    if managed:
        from app.models.identity import ProjectMembership
        from app.models.iteration import Iteration
        from app.models.project import Project
        from app.services.identity_service import IdentityService
        project = Project(name="Shared project")
        db_session.add(project)
        await db_session.flush()
        iteration = await db_session.get(Iteration, base.task.iteration_id)
        iteration.project_id = base.task.project_id = project.id
        # Starting work anchors the task to the project date. Use a day inside the fixture calendar.
        from app.services import work_metrics

        work_day = base.task.start_date
        monkeypatch.setattr(work_metrics, "working_today", lambda *args, **kwargs: work_day)
        reviewer = team.actors[team.manifest.verifiers[0].actor_key]
        await team_member_factory(iteration=iteration, profile=reviewer.profile)
        roles = {"pm": "manager", "worker": "executor", "verifier": "reviewer"}
        for actor in team.actors.values():
            identity = await IdentityService(db_session).actor_context(actor)
            db_session.add(ProjectMembership(principal_id=identity.principal_id, project_id=project.id,
                                             role=roles[actor.role]))
        await db_session.commit()
    pm_key = team.sink.keys[team.manifest.controller.actor_key]
    key = team.sink.keys[member.actor_key]
    work = "agent_get_my_work", "/api/agent/me/work"
    recovery = "agent_list_recovery_tasks", "/api/agent/recovery"
    renew = "agent_renew_my_work", "/api/agent/me/work/renew"
    async with recovery_api(transport, db_session_factory, monkeypatch) as call:
        assigned = await call("agent_create_assignment", "/api/agent/assignments", pm_key, payload={
            "actor_id": worker.id, "task_id": base.task.id, "expected_task_version": base.task.version,
        }, receipt="assign-work")
        decision = await call(*work, key)
        claim = await call("agent_begin_my_work", "/api/agent/me/work/begin", key, payload={
            "assignment_id": assigned["id"], "queue_revision": decision["queue_revision"],
            "model": f"runtime-{member.default_model_binding_key}",
        }, receipt="start-work")
        async def context():
            return await call("agent_get_complete_task_context", f"/api/agent/tasks/{base.task.id}/context", key,
                              task_id=base.task.id)

        active = await context()
        assert active["started"] and not active["start_ready"] and not active["blocker_codes"]
        assert claim["task"]["claimed_by"] == active["task"]["claimed_by"]
        assert claim["task"]["claimed_by"]["id"] == worker.id and claim["task"]["agent_working"]
        data = dict(assignment_id=assigned["id"], run_id=claim["run"]["id"], claim_id=claim["claim_id"],
                    claim_generation=claim["claim_generation"], expected_task_version=claim["task"]["version"])
        renewed = await call(*renew, key, payload=data, receipt="ordinary-renewal")
        assert (await call(*work, key))["state"] == "resume"
        assert not (await call(*recovery, pm_key))["items"]
        data.update(expected_task_version=renewed["task"]["version"], interruption_checkpoint={
            "observed_model": f"runtime-{member.default_model_binding_key}", "output_state": "retained"})
        sealed = await call(*renew, key, payload=data, receipt="retain-output")
        assert sealed == await call(*renew, key, payload=data, receipt="retain-output")
        fence = {k: v for k, v in data.items() if k != "interruption_checkpoint"}
        fence["expected_task_version"] = sealed["task"]["version"]
        await call(*renew, key, payload=fence, receipt="late-renewal", error="already sealed")
        await call("agent_submit_my_work", "/api/agent/me/work/submit", key, payload={
            **fence, "summary": "Attempt to submit after sealing", "evidence": {"tests": "passed"},
            "observed_model": f"runtime-{member.default_model_binding_key}",
        }, receipt="late-submit", error="execution_output_conflict")
        decision = await call(*work, key)
        assert decision["state"] == "attention_required"
        assert decision["recovery_codes"] == ["execution_interrupted"]
        stopped = await context()
        assert not stopped["started"] and not stopped["start_ready"]
        assert "execution_interrupted" in stopped["blocker_codes"]
        item, = (await call(*recovery, pm_key))["items"]
        assert item["claim_present"] and "execution_interrupted" in item["recovery_codes"]
        assert item["running_run_ids"] == [claim["run"]["id"]]
        released = await call("agent_release_recovery", f"/api/agent/recovery/{base.task.id}/release",
                              pm_key, task_id=base.task.id, payload={**tuple_of(item), "reason": "Output retained"},
                              receipt="release-retained")
        assert released["task"]["claimed_by"] is None and released["task"]["status"] == "active"
        assert released["task"]["assignee"]["id"] == base.member.id
        assert (await call(*work, key))["state"] == "no_work"
        pending, = (await call(*recovery, pm_key))["items"]
        assert pending["task"]["assignee"]["id"] == base.member.id
        assert pending["task"]["claimed_by"] is None
        assert pending["recovery_codes"] == ["retained_output_pending_delivery"]
        assert pending["task"]["retained_work"]["run_id"] == claim["run"]["id"]
        assert pending["task"]["retained_work"]["remaining_hours"] is None
        assert pending["task"]["retained_work"]["kind"] == "unclassified"
        assert pending["task"]["retained_work"]["estimate_state"] == "never_reviewed"
        async with db_session_factory() as audit:
            from app.services.quota_planning import QuotaPlanner

            row, = await QuotaPlanner(audit)._open_work([base.member.id], [base.task.iteration_id])
            assert row.unreviewed and row.effort_hours == base.task.effort_hours
        estimate = "agent_estimate_retained_work", f"/api/agent/recovery/{base.task.id}/estimate"
        review = dict(expected_task_version=pending["task"]["version"], run_id=claim["run"]["id"],
                      kind="local_commit", evidence_revision="d" * 40, remaining_hours=1.25)
        await call(*estimate, pm_key, task_id=base.task.id, payload={**review, "run_id": review["run_id"] + 1},
                   receipt="wrong-run", error="Refresh recovery")
        receipt = await call(*estimate, pm_key, task_id=base.task.id, payload=review, receipt="estimate")
        assert receipt == await call(*estimate, pm_key, task_id=base.task.id, payload=review, receipt="estimate")
        pending, = (await call(*recovery, pm_key))["items"]
        assert pending["task"]["version"] == receipt["task_version"] == review["expected_task_version"] + 1
        output = pending["task"]["retained_work"]
        assert output["estimate_state"] == "current" and output["remaining_hours"] == 1.25
        assert output["reviewed_by"] == receipt["reviewed_by"] and output["reviewed_at"]
        assert output.get("previous_hours") is None and output.get("review_reason") is None
        assert "estimate_basis" not in output and "_context" not in output
        assert pending["task"]["effort_hours"] == released["task"]["effort_hours"]
        assert pending["task"]["start_date"] == released["task"]["start_date"]
        assert not pending["claim_present"] and not pending["live_assignments"]
        async with db_session_factory() as audit:
            from app.services.task_service import TaskService
            from app.services.retained_work import planning_hours
            service = TaskService(audit)
            task = await service.get_by_id(base.task.id)
            assert service.task_to_response(task).retained_work.remaining_hours == 1.25
            assert (await planning_hours(audit, [task]))[task.id] == 1.25
        if managed:
            from tests.test_reviewer_feasibility import formal_preview, review_before_recovery

            pending = await review_before_recovery(db_session, call, team, base, worker, pm_key, pending, qualify=True)
        recovered = await call("agent_requeue_recovery", f"/api/agent/recovery/{base.task.id}/requeue",
                               pm_key, task_id=base.task.id, receipt="recover-reviewed",
                               payload={**tuple_of(pending), "actor_id": worker.id, "reason": "Deliver existing output"})
        assert recovered["task"]["retained_work"] is None
        assert recovered["task"]["agent_working"] and not recovered["task"]["claimed_by"]
        # A queued handoff can be released without its new owner ever starting.
        released_again = await call("agent_release_recovery", f"/api/agent/recovery/{base.task.id}/release",
            pm_key, task_id=base.task.id, receipt="release-unstarted", payload={
                "expected_task_version": recovered["task"]["version"],
                "expected_live_assignment_ids": [recovered["assignment"]["id"]],
                "expected_running_run_ids": [], "expected_claim_generation": pending["claim_generation"],
                "reason": "Wait for a new worker window",
            })
        assert released_again["task"]["retained_work"] == pending["task"]["retained_work"]
        assert released_again["task"]["agent_working"] is False
        again, = (await call(*recovery, pm_key))["items"]
        assert again["task"]["retained_work"] == pending["task"]["retained_work"]
        if managed:
            again = await review_before_recovery(db_session, call, team, base, worker, pm_key, again, qualify=False)
        recovered = await call("agent_requeue_recovery", f"/api/agent/recovery/{base.task.id}/requeue",
                               pm_key, task_id=base.task.id, receipt="retry-reviewed",
                               payload={**tuple_of(again), "actor_id": worker.id, "reason": "Retry original handoff"})
        async with db_session_factory() as audit:
            from app.services.retained_work import recovery_hours
            assert (await recovery_hours(audit, [base.task.id]))[base.task.id] == (recovered["assignment"]["id"], 1.25)
            # A queued receipt cannot freeze a stale assessment of the brief.
            changed = await audit.get(Task, base.task.id)
            changed.brief_revision += 1
            await audit.flush()
            assert (await recovery_hours(audit, [base.task.id]))[base.task.id] == (recovered["assignment"]["id"], None)
            await audit.rollback()
        decision = await call(*work, key)
        assert decision["state"] == "start_assigned"
        fresh = await call("agent_begin_my_work", "/api/agent/me/work/begin", key, payload={
            "assignment_id": recovered["assignment"]["id"], "queue_revision": decision["queue_revision"],
            "model": f"runtime-{member.default_model_binding_key}",
        }, receipt="begin-recovered")
        assert fresh["run"]["id"] != claim["run"]["id"] and fresh["claim_generation"] > claim["claim_generation"]
        assert (await context())["started"]
        assert fresh["task"]["claimed_by"]["id"] == worker.id and fresh["task"]["agent_working"]
        async with db_session_factory() as audit:
            from decimal import Decimal
            from types import SimpleNamespace
            from unittest.mock import AsyncMock
            from app.services.supplier_capacity_service import SupplierCapacityService
            from app.services.quota_planning import QuotaPlanner

            rows = await QuotaPlanner(audit)._open_work([base.member.id], [base.task.iteration_id])
            assert {row.id: row.effort_hours for row in rows}[base.task.id] == Decimal("1.25")
            capacity = SupplierCapacityService(audit)
            monkeypatch.setattr(capacity, "weight", AsyncMock(return_value=Decimal("2")))
            account = SimpleNamespace(id=1, kind="subscription", default_run_percent=1)
            charge, basis = await capacity.expected_charge(account, await audit.get(AgentRun, fresh["run"]["id"]), 1)
            assert charge == Decimal("2.50") and Decimal(basis["planned_hours"]) == Decimal("1.25")

        from app.services.github_status_service import GitHubStatusService
        from tests.support.merge import record_verified_merge

        url, revision = "https://github.com/example/project/", review["evidence_revision"]
        def response(request):
            commits = [{"sha": revision, "commit": {"author": {"email": "worker@example.test"}, "message": "Deliver"}}]
            return httpx.Response(200, json=commits if request.url.path.endswith("/commits")
                                  else {"head": {"sha": revision}, "commits": 1})
        async def github(cls, session):
            return GitHubStatusService(session, transport=httpx.MockTransport(response))
        monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(github))
        submission = dict(assignment_id=recovered["assignment"]["id"], run_id=fresh["run"]["id"],
                          claim_id=fresh["claim_id"], claim_generation=fresh["claim_generation"],
                          expected_task_version=fresh["task"]["version"],
                          observed_model=f"runtime-{member.default_model_binding_key}", summary="Retained output verified",
                          evidence={"tests": "passed"}, commit_url=url+"commit/"+revision, pr_url=url+"pull/1",
                          commit_urls=[url+"commit/"+revision])
        submitted = await call("agent_submit_my_work", "/api/agent/me/work/submit", key,
                               payload=submission, receipt="submit-recovery")
        assert submitted["task"]["status"] == "resolved" and not submitted["task"]["claimed_by"]
        assert submitted["task"]["retained_work"] is None and submitted["task"]["agent_working"] is False
        verifier = team.manifest.verifiers[0]
        if managed:
            await formal_preview(db_session, team, base)
        verification = await call("agent_create_assignment", "/api/agent/assignments", pm_key, payload={
            "actor_id": team.actors[verifier.actor_key].id, "task_id": base.task.id, "purpose": "verification",
            "expected_task_version": submitted["task"]["version"],
        }, receipt="verify-recovery")
        queued, = (await call("agent_get_my_reviews", "/api/agent/me/reviews",
                              team.sink.keys[verifier.actor_key]))["items"]
        assert queued["assignment"]["id"] == verification["id"]
        async with db_session_factory() as audit:
            from app.services.review_provenance import compatibility_submission_candidate, worker_submission_receipt

            current = await audit.get(Task, base.task.id)
            run = await audit.get(AgentRun, fresh["run"]["id"])
            record, packet = await worker_submission_receipt(audit, current, run)
            candidate = await compatibility_submission_candidate(audit, current, record, packet)
            assert candidate["commit_url"] == submission["commit_url"]
            await record_verified_merge(audit, base.task.id)
            await audit.commit()
        verdict = await call("agent_submit_review_verdict", "/api/agent/me/reviews/verdict",
                             team.sink.keys[verifier.actor_key], receipt="review-retained", payload={
            "assignment_id": verification["id"], "expected_task_version": submitted["task"]["version"],
            "observed_model": f"runtime-{verifier.default_model_binding_key}",
            "reviewed_candidate_digest": candidate["digest"],
            "evidence": {"tests": "independent check passed", "criteria": "All requirements verified"},
            "verdict": "pass",
        })
        assert verdict["task"]["status"] == "closed"
        assert not (await call(*recovery, pm_key))["items"]
