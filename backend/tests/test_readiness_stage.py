"""Readiness names the stage of work that is past planning, and keeps the start rules for planned work."""

from types import SimpleNamespace

import pytest

from app.models.task import Task
from app.schemas.task import TaskAgentReadiness
from app.services.accepted_prerequisites import annotate
from app.services.agent_readiness import evaluate_agent_readiness


def _readiness(**fields):
    task = Task(**{"title": "Work", "status": "planned", "priority": 5, "effort_days": 1, **fields})
    return evaluate_agent_readiness(task, tags=["agent", "cap:code"], children=[], dependencies=[], effective_deferred=False)


@pytest.mark.parametrize(("status", "stage"), [
    ("active", "active"), ("resolved", "in_review"), ("closed", "done"),
])
def test_work_past_planning_reads_as_its_stage_without_a_start_blocker(status, stage):
    readiness = _readiness(status=status)
    assert readiness.stage == stage
    assert readiness.stage_reason
    assert not any("must be planned" in blocker for blocker in readiness.blockers)
    assert "status" not in readiness.blocker_codes
    assert readiness.start_ready is False and readiness.is_ready is False


def test_canceled_work_reads_as_canceled_without_a_start_blocker():
    from app.utils.time import utc_now
    readiness = _readiness(status="active", canceled_at=utc_now())
    assert readiness.stage == "canceled"
    assert not any("must be planned" in blocker for blocker in readiness.blockers)
    assert readiness.start_ready is False


def test_planned_work_keeps_the_start_criteria():
    readiness = _readiness(status="planned")
    assert readiness.stage == "planned"
    status = next(item for item in readiness.criteria if item.key == "status")
    assert status.passed is True
    assert "status" not in readiness.blocker_codes
    assert "schedule" in readiness.blocker_codes
    deferred = evaluate_agent_readiness(Task(title="Work", status="planned", priority=5, effort_days=1),
                                        tags=["agent"], children=[], dependencies=[], effective_deferred=True)
    assert deferred.stage == "planned"
    assert "status" in deferred.blocker_codes
    assert "must be planned and not deferred" in " ".join(deferred.blockers)
    blocked = _readiness(blocked_reason="Waiting on a vendor")
    assert "status" in blocked.blocker_codes


def test_postponed_work_keeps_its_blocker():
    readiness = _readiness(status="postponed")
    assert readiness.stage == "postponed"
    assert "status" in readiness.blocker_codes
    assert any("postponed" in blocker for blocker in readiness.blockers)


async def test_accepted_work_waiting_on_its_merge_reads_as_waiting_on_merge(monkeypatch):
    row = SimpleNamespace(id=7, status="resolved", children=[], agent_readiness=TaskAgentReadiness(stage="in_review", stage_reason="x"))
    other = SimpleNamespace(id=8, status="resolved", children=[], agent_readiness=TaskAgentReadiness(stage="in_review", stage_reason="x"))

    class Scalars(list):
        def all(self):
            return self

    class Db:
        async def scalars(self, _query):
            return Scalars()

    async def approvals(_db, _tasks):
        return {7: object()}

    async def records(_db, _ids):
        return {}

    async def flags(_db, _tasks, approvals=None):
        return {}

    monkeypatch.setattr("app.services.accepted_prerequisites.awaiting_merge_approvals", approvals)
    monkeypatch.setattr("app.services.accepted_prerequisites._latest_start_records", records)
    monkeypatch.setattr("app.services.accepted_prerequisites.acceptance_flags", flags)
    await annotate(Db(), [row, other])
    assert row.agent_readiness.stage == "waiting_on_merge"
    assert other.agent_readiness.stage == "in_review"
