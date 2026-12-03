"""Plan reports planned agent work that fails the agent definition check, from the task's own readiness rules."""

import json
from datetime import date

from app.models.task import Task, TaskDependency
from app.models.team_member import TeamMember, TeamMemberProfile
from app.services.agent_definition_gaps import MAX_AGENT_DEFINITION_BLOCKERS
from app.services.agent_readiness import evaluate_agent_readiness
from app.services.iteration_service import IterationService
from tests.test_profile_capacity import allocation, db_session  # noqa: F401  (fixture)

BRIEF = {
    "schema_version": 1, "goal": "Ship it", "context": "", "scope": "The change", "exclusions": "",
    "acceptance_criteria": [{"id": "a" * 32, "revision": 1, "text": "Works", "verification": "Run the tests"}],
    "verification": "Run the tests", "artifact_expectations": "",
}


def _task(member: TeamMember, title: str, **fields) -> Task:
    values = dict(title=title, status="planned", priority=5, effort_days=1, effort_hours=6, nominal_day_hours=6,
                  iteration_id=member.iteration_id, assignee_id=member.id, brief=BRIEF,
                  tags=json.dumps(["agent", "cap:code"]), start_date=date(2026, 9, 28), end_date=date(2026, 9, 28))
    values.update(fields)
    return Task(**values)


async def _agent_row(db) -> TeamMember:
    return await allocation(db, profile=TeamMemberProfile(display_name="Agent row", profile_kind="agent"))


async def _readiness(db, iteration_id):
    return await IterationService(db).get_planning_readiness_summary(iteration_id)


async def test_missing_agent_label_is_reported_and_clears_when_labeled(db_session):  # noqa: F811
    member = await _agent_row(db_session)
    unlabeled = _task(member, "Unlabeled", tags=json.dumps(["cap:code"]))
    labeled = _task(member, "Labeled")
    db_session.add_all([unlabeled, labeled])
    await db_session.commit()

    summary = await _readiness(db_session, member.iteration_id)
    assert summary.tasks_agent_definition_gaps == 1
    [blocker] = summary.agent_definition_blockers
    assert blocker.task_id == unlabeled.id and blocker.task_title == "Unlabeled"
    assert [(item.key, item.reason) for item in blocker.criteria] == [("labels", "Task needs the agent label.")]
    checkpoints = {item.id: item for item in summary.checkpoints}
    assert checkpoints["blockers"].state == "warn"
    assert checkpoints["blockers"].counts["agent_definition_incomplete"] == 1
    assert summary.checkpoints_done < summary.checkpoints_total
    # The same reason the task's own readiness reports.
    own = evaluate_agent_readiness(unlabeled, tags=["cap:code"], children=[], dependencies=[])
    assert own.definition_ready is False and "Task needs the agent label." in own.blockers

    unlabeled.tags = json.dumps(["agent", "cap:code"])
    await db_session.commit()
    summary = await _readiness(db_session, member.iteration_id)
    assert summary.tasks_agent_definition_gaps == 0 and summary.agent_definition_blockers == []
    assert {item.id: item.state for item in summary.checkpoints}["blockers"] == "done"


async def test_missing_brief_field_is_named(db_session):  # noqa: F811
    member = await _agent_row(db_session)
    task = _task(member, "No verification", brief={**BRIEF, "scope": "", "verification": "",
        "acceptance_criteria": [{"id": "b" * 32, "revision": 1, "text": "Works", "verification": ""}]})
    db_session.add(task)
    await db_session.commit()
    summary = await _readiness(db_session, member.iteration_id)
    [blocker] = summary.agent_definition_blockers
    assert [item.key for item in blocker.criteria] == ["description"]
    assert "brief_scope" in blocker.criteria[0].reason and "brief_verification" in blocker.criteria[0].reason


async def test_only_real_agent_definition_gaps_count(db_session):  # noqa: F811
    agent = await _agent_row(db_session)
    human = TeamMember(name="Person", position="Dev", iteration_id=agent.iteration_id,
                       profile=TeamMemberProfile(display_name="Person"), availability_percent=100,
                       operational_utilization=20, professionalism_coefficient=1.25)
    db_session.add(human)
    await db_session.flush()
    predecessor = _task(agent, "Predecessor", status="active")
    waiting = _task(agent, "Waits for predecessor")
    unscheduled = _task(agent, "Not yet dated", start_date=None, end_date=None)
    deferred = _task(agent, "Deferred", tags="[]", is_deferred=True)
    blocked = _task(agent, "Blocked", tags="[]", blocked_reason="Waiting on a decision")
    human_unlabeled = _task(human, "Human work", tags="[]", brief=None, description="x")
    db_session.add_all([predecessor, waiting, unscheduled, deferred, blocked, human_unlabeled])
    await db_session.flush()
    db_session.add(TaskDependency(task_id=waiting.id, depends_on_id=predecessor.id))
    await db_session.commit()

    summary = await _readiness(db_session, agent.iteration_id)
    assert summary.tasks_agent_definition_gaps == 0
    assert summary.agent_definition_blockers == []
    assert "agent_definition_incomplete" not in {
        code for item in summary.checkpoints for code in item.reason_codes}


async def test_complete_agent_task_with_unavailable_runtime_is_not_a_definition_gap(db_session):  # noqa: F811
    from app.models.agent import AgentActor, AgentTaskAssignment
    member = await _agent_row(db_session)
    task = _task(member, "Complete but runtime unavailable")
    actor = AgentActor(name="offline-worker", display_name="Offline", api_key_hash="offline-hash",
                       enabled=False, role="worker", scopes='["work:execute"]')
    db_session.add_all([task, actor])
    await db_session.flush()
    # The runtime is disabled and the assignment is queued behind it: dispatch status is a later stage, not a definition gap.
    db_session.add(AgentTaskAssignment(task_id=task.id, actor_id=actor.id, purpose="execution", state="queued", task_version=task.version))
    await db_session.commit()
    summary = await _readiness(db_session, member.iteration_id)
    assert summary.tasks_agent_definition_gaps == 0
    assert summary.agent_definition_blockers == []


async def test_summary_stays_bounded_with_a_complete_count(db_session):  # noqa: F811
    member = await _agent_row(db_session)
    total = MAX_AGENT_DEFINITION_BLOCKERS + 5
    db_session.add_all([_task(member, f"Task {index}", tags="[]") for index in range(total)])
    await db_session.commit()
    summary = await _readiness(db_session, member.iteration_id)
    assert summary.tasks_agent_definition_gaps == total
    assert len(summary.agent_definition_blockers) == MAX_AGENT_DEFINITION_BLOCKERS
    ids = [item.task_id for item in summary.agent_definition_blockers]
    assert ids == sorted(ids)


async def test_agent_surface_returns_the_same_blockers(db_session):  # noqa: F811
    from app import mcp_agent_tools
    member = await _agent_row(db_session)
    db_session.add(_task(member, "Unlabeled", tags="[]"))
    await db_session.commit()
    summary = await _readiness(db_session, member.iteration_id)
    mcp = await mcp_agent_tools.get_iteration_plan_readiness(db_session, member.iteration_id)
    assert mcp["tasks_agent_definition_gaps"] == summary.tasks_agent_definition_gaps == 1
    assert mcp["agent_definition_blockers"] == [item.model_dump(mode="json") for item in summary.agent_definition_blockers]
