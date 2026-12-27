"""A dispatcher starts nothing for an agent whose session limit has only been ended by the clock."""

from datetime import timedelta

import pytest
from sqlalchemy import select, update

from app.models.agent import AgentActor, AgentRun
from app.services import supplier_capacity_service
from tests.test_iteration_dispatch import delivery_store, dispatch_fixture, frozen_working_day  # noqa: F401


@pytest.fixture
def tmp_path(tmp_path_factory):
    """A plain directory: the profiles of the fixture name it without quoting. A dispatch writes no task journal."""
    return tmp_path_factory.mktemp("dispatch")


async def test_a_dispatcher_begins_nothing_after_the_limit(dispatch_fixture):  # noqa: F811
    host, factory, _, lanes, *_ = dispatch_fixture
    blocked, now = "delivery_prerequisite_unavailable", supplier_capacity_service.utc_now()

    async def limit(until):
        async with factory() as db:
            await db.execute(update(AgentActor).where(AgentActor.id == lanes[0][1]).values(session_limited_until=until))
            await db.commit()

    async def runs():
        async with factory() as db:
            return (await db.scalars(select(AgentRun.id))).all()

    before = await runs()
    await limit(now - timedelta(hours=1))
    held = await host.dispatch("supplier_reading_required", blocked, "start_assigned")
    assert (held["lanes"][0]["next_owner"], held["lanes"][0]["quota_observation"]["reason"]) == ("worker", "session_limited")
    assert "quota-check --report" in held["lanes"][0]["corrective_action"] and await runs() == before
    await limit(None)
    await host.dispatch("start_assigned", blocked, "start_assigned")
