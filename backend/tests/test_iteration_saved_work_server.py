"""Resume saved work on the real application, on SQLite and PostgreSQL."""

import pytest

from tests.support.live_saved_work import KIND, URL, live_world
from tests.support.saved_work import said
from tests.test_pm_harnesses_and_ownership import DATABASES
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401

pytestmark = [pytest.mark.usefixtures("deployed_agent_skill_release"), pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)]
ALL = ["requeue", "routing-assessment", "routing-preview"]


@pytest.fixture
async def world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys):  # noqa: F811
    async with live_world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys) as world:
        yield world


async def test_a_decision_resumes_the_attempt_once(world):
    run, head = await world.save()
    code, _, row = await world.deliver()
    assert code == 2 and said(row) == ("authorize_recovery", "pm"), row
    assert row["proposal"]["commit"] == head and row["proposal"]["run_id"] == run and world.sent() == []
    decision = await world.decide()
    row = await world.step(*decision)
    assert said(row) == ("begin_attempt", "worker") and world.sent() == ALL, row
