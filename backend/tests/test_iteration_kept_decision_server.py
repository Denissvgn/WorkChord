"""What a used decision says beside the journals of a resumed task, on the real application, on SQLite and PostgreSQL."""

import pytest

from tests.support.live_saved_work import live_world
from tests.support.saved_work import said
from tests.test_iteration_publish import qualification_store  # noqa: F401
from tests.test_iteration_release import commit, git
from tests.test_pm_harnesses_and_ownership import DATABASES
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401

pytestmark = [pytest.mark.usefixtures("deployed_agent_skill_release"), pytest.mark.parametrize("db_session_factory", DATABASES, indirect=True)]
STEP = ("next_owner", "next_action", "blocker", "journal_action", "retry_at", "retry_when")
WAITS_FOR_REVIEW, WAITS_FOR_MERGE = ("review", "reviewer"), ("complete_acceptance", "coordinator")
GOES_ON, DROP = ("continue_newer_attempt", "worker"), ("drop_decision", "pm")


@pytest.fixture
async def world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys):  # noqa: F811
    async with live_world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys) as world:
        yield world


def step_of(entry):
    return {name: entry.get(name) for name in STEP}


async def seen(world, *extra):
    """One pass over the journals as they are: its exit code, the step of each journal, and the row of the task."""
    place = world.root / "first" / "state" / "deliveries"
    before = {path: path.read_bytes() for path in place.glob("*.json")}
    code, result, row = await world.deliver(*extra)
    for path, data in before.items():
        path.write_bytes(data)
    assert world.sent() == []
    return code, {entry["journal"].removesuffix(".json"): step_of(entry) for entry in result["deliveries"]}, row


async def compared(world, decision):
    """The same pass without the decision and with it."""
    world.quiet = True
    code, alone, row = await seen(world)
    kept_code, kept, kept_row = await seen(world, *decision)
    assert code == kept_code
    return code, alone, row, kept, kept_row


def takes(entry, row):
    """Whether an entry says what the row says."""
    return all(entry[name] == row[name] for name in ("next_owner", "next_action", "blocker", "retry_at", "retry_when"))


async def resumed(world):
    """An ended attempt with its journal, the decision, and the pass that used it."""
    await world.save(published="request")
    _, entries, row = await seen(world)
    assert said(row) == ("authorize_recovery", "pm") and takes(entries["first"], row)
    decision = await world.decide()
    _, result, row = await world.deliver(*decision)
    entry, = result["deliveries"]
    assert said(row) == ("begin_attempt", "worker") and takes(step_of(entry), row)
    return decision


async def test_a_kept_decision_changes_nothing_that_the_new_journal_says(world):
    """From the requeue to the closure, with the used decision in each pass."""
    decision = await resumed(world)

    async def stage(line, *, first, alone_first=GOES_ON, second=None, code=2):
        found, alone, no_row, kept, row = await compared(world, decision)
        assert (found, no_row, said(row)) == (code, None, line), (found, no_row, row)
        assert said(alone["first"]) == alone_first and said(kept["first"]) == first, (alone, kept)
        assert row["next_action"] is None or takes(kept["first"], row)
        assert kept.get("second") == alone.get("second") and ("second" in kept) is (second is not None)
        assert second is None or said(kept["second"]) == second, kept
        return kept, row

    await stage(("begin_attempt", "worker"), first=("begin_attempt", "worker"))
    begun = await world.begin()
    await stage(GOES_ON, first=GOES_ON)
    world.move_target()
    git(world.tree, "merge", "-q", "--no-edit", "main")
    world.github.lose_push = "answer"
    await world.publish_run(begun, world.tree)
    world.keep(begun, "second")
    kept, _ = await stage(GOES_ON, first=GOES_ON, second=("requeue_for_new_attempt", "pm"))
    assert kept["second"]["journal_action"] == "reconcile_push" and kept["second"]["retry_at"]
    held, _ = await world.publish_run(begun, world.tree, resume=True)
    assert "Worker fulfillment verified" in str(held), held
    world.keep(begun, "second")
    merges = ("authorize_merge", "coordinator")
    await stage(WAITS_FOR_REVIEW, first=WAITS_FOR_REVIEW, alone_first=WAITS_FOR_REVIEW, second=merges)
    world.show_commits(world.github.ref("work"))
    await world.ask_review()
    await stage(WAITS_FOR_REVIEW, first=WAITS_FOR_REVIEW, alone_first=WAITS_FOR_REVIEW, second=merges)
    approval = (await world.judge())["merge_approval"]
    for moment in ("passed", "merged"):
        if moment == "merged":
            await world.merge()
        _, row = await stage(WAITS_FOR_MERGE, first=WAITS_FOR_MERGE, alone_first=WAITS_FOR_REVIEW, second=merges)
        assert "passed its review" in row["blocker"] and row["retry_when"] == "After the merge and the closure", row
    await world.close(approval)
    _, alone, _, kept, row = await compared(world, decision)
    assert said(row) == (None, None) and kept == alone and set(kept) == {"first", "second"}


async def test_a_kept_decision_leaves_the_rework_alone(world):
    decision = await resumed(world)
    begun = await world.begin()
    held, _ = await world.publish_run(begun, world.tree)
    assert "Worker fulfillment verified" in str(held), held
    world.keep(begun, "second")
    world.show_commits(world.github.ref("work"))
    await world.ask_review()
    returned = await world.judge("reject", rework_actor_id=world.actors["worker"].id)
    rework = returned["rework_assignment"]["id"]
    for moment in ("queued", "begun"):
        if moment == "begun":
            begun = await world.begin()
        code, alone, no_row, kept, row = await compared(world, decision)
        assert (code, no_row, said(row)) == (2, None, DROP), (moment, row)
        assert kept == alone and {said(entry) for entry in kept.values()} == {GOES_ON}, kept
        assert all(f"Assignment {rework} " in entry["blocker"] for entry in kept.values())
    # The rework is rejected too, and nobody may try a third time without the PM.
    head = commit(world.tree, "again.md", "again\n")
    world.publish("work", head)
    world.show_commits(*git(world.tree, "rev-list", "--reverse", "main..HEAD").split())
    await world.submit(begun, head, number=world.github.pulls[0]["number"])
    await world.ask_review()
    await world.judge("reject", rework_actor_id=world.actors["worker"].id)
    code, alone, row, kept, kept_row = await compared(world, decision)
    assert code == 2 and said(row) == ("follow_rework", "pm") and kept_row == row and "rework_retry_budget_exhausted" in row["blocker"], row
    assert kept == alone and set(kept) == {"first", "second"} and all(takes(entry, row) for entry in kept.values()), kept
