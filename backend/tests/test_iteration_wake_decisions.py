"""A wake-up is a reason to read again. What the coordinator then does follows from WorkChord alone."""

from dataclasses import replace

import httpx
import pytest

from app.cli.iteration_coordinator import Connection, Pause, activate, host, tick
from app.services.pm_harness_service import INSTALLATION_PREFIX
from tests.support.wait_world import World, changes, quota
from tests.test_iteration_coordinator import coordinator_args, workspace


CREDENTIAL = INSTALLATION_PREFIX + "c" * 64


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A wait on the same task, iteration and quota that the coordinator reads."""
    world = World(tmp_path / "wait", monkeypatch)
    world.scope, world.views, world.capacity, world.dispatched, world.respond = workspace()
    world.tasks[31], world.iterations[9] = world.views["/tasks/31"], world.views["/iterations/9/tasks"]
    world.quotas["16"] = quota(16)
    return world


async def poll(writer):
    """One poll of the running coordinator: its result, or why it holds and for whom."""
    try:
        return (await tick(writer))["action"]
    except Pause as hold:
        return str(hold), hold.owner


def client(world):
    return httpx.AsyncClient(base_url="http://localhost", transport=httpx.MockTransport(world.respond))


def change_nothing(world):
    pass


def add_approval_gate(world):
    world.views["/tasks/31/approvals"]["waiting_on"] = [{"task_id": 12}]


def move_version(world):
    world.views["/tasks/31"] = dict(world.views["/tasks/31"], version=6)


def keep_attempt_running(world):
    # The claim has lapsed, and WorkChord still counts the attempt as running until the PM recovers it.
    world.views["/agent/actors"][1]["running_runs"] = 1
    world.tasks[31]["claim_expires_at"] = "2020-01-01T00:00:00Z"


def disable_reviewer(world):
    world.views["/agent/actors"][2]["enabled"] = False


@pytest.mark.parametrize("woken", [True, False], ids=["after a wake-up", "without one"])
@pytest.mark.parametrize(("change", "expected"), [
    (change_nothing, ("assigned", None)),
    (add_approval_gate, ("await_owner_approval", "owner")),
    (move_version, ("refresh_task", "pm")),
    (keep_attempt_running, ("finish_current_work", "worker")),
    (disable_reviewer, ("check_role_access", "verifier")),
], ids=["nothing", "approval gate", "version", "lapsed claim", "reviewer"])
async def test_what_changed_after_the_wake_up_decides(world, tmp_path, monkeypatch, capsys, woken, change, expected):
    import json

    if woken:
        world.at(50, lambda: world.write("result.json", "task 31 is ready"))
        assert world.call(capsys, "--task", 31, "--file", world.folder / "result.json")["changed"]
    change(world)
    args = coordinator_args(tmp_path, monkeypatch, world.scope, CREDENTIAL)
    args.once = True
    original = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient",
                        lambda **options: original(transport=httpx.MockTransport(world.respond), **options))
    code = await host(args)
    line = json.loads(capsys.readouterr().out)
    assert (line.get("reason", line["action"]), line.get("owner")) == expected
    assert code == (0 if expected[0] == "assigned" else 2)
    assert len(world.dispatched) == (expected[0] == "assigned")


async def test_one_change_that_wakes_two_coordinators_makes_one_assignment(world, capsys):
    async with client(world) as http:
        current = await activate(world.scope, Connection(http, CREDENTIAL), 0)
        older = replace(current, generation=0)
        for name in ("first.json", "second.json"):
            world.call(capsys, "--task", 31, state=world.folder / name, timeout=1)
        world.tasks[31]["priority"], world.tasks[31]["agent_readiness"] = 1, {"start_ready": True, "blocker_codes": ["labels"]}
        for name in ("first.json", "second.json"):
            assert world.call(capsys, "--task", 31, state=world.folder / name, timeout=1)["changed"]
        assert [await poll(older), await poll(current)] == [("writer_changed", "operator"), "assigned"]
        world.views["/agent/actors"][1]["queued_assignments"] = 1
        assert await poll(current) == ("finish_current_work", "worker")
    assert [command["task_id"] for command in world.dispatched] == [31]


async def test_a_repeated_notification_wakes_at_most_once_for_each_call_and_assigns_nothing(world, capsys):
    report = world.folder / "result.json"
    add_approval_gate(world)
    for number, second in enumerate((10.2, 10.4, 10.9, 11.5, 12.5)):
        world.at(second, lambda number=number: world.write("result.json", f"ready {number}"))
    ends = []
    async with client(world) as http:
        writer = await activate(world.scope, Connection(http, CREDENTIAL), 0)
        while (result := world.call(capsys, "--task", 31, "--file", report, timeout=30))["changed"]:
            assert [*changes(result)] == [f"file:{report}"]
            ends.append(result["at"][1])
            assert await poll(writer) == ("await_owner_approval", "owner")
    assert ends == [11, 12, 13] and not world.dispatched


def reject_the_review(world):
    """The task is back with its worker, as WorkChord shows it after a rejection."""
    world.tasks[31].update(status="active", agent_working=True)


@pytest.mark.parametrize(("change", "expected"), [
    (reject_the_review, "waiting"), (add_approval_gate, ("await_owner_approval", "owner"))], ids=["rejected", "gate"])
async def test_a_late_or_reordered_notification_decides_nothing(world, capsys, change, expected):
    """One file tells late of a passed review, then another one of the older submission. WorkChord shows what counts."""
    change(world)
    argv = ["--task", 31, "--file", world.folder / "review.json", "--file", world.folder / "submission.json"]
    async with client(world) as http:
        writer = await activate(world.scope, Connection(http, CREDENTIAL), 0)
        assert await poll(writer) == expected  # Without any file.
        for at, name, text in ((40, "review.json", "verdict-pass"), (80, "submission.json", "older-submission")):
            world.at(at, lambda name=name, text=text: world.write(name, text))
            result = world.call(capsys, *argv)
            event, = result["events"]
            assert event["watch"] == f"file:{world.folder / name}" and set(event["after"]) == {"size", "mtime_ns"}
            assert text not in str(result) and text not in world.state.read_text()
            assert await poll(writer) == expected
    assert not world.dispatched


async def test_a_capture_that_shows_free_quota_does_not_free_a_used_up_one(world, capsys):
    used_up = {"state": "exhausted", "reason": "supplier_quota_exhausted", "next_action": "wait_for_reset"}
    world.quotas["16"]["observation"] = used_up
    world.capacity[16]["observation"] = used_up
    capture = world.folder / "capture.json"
    argv = ["--quota", 16, "--file", capture]
    async with client(world) as http:
        writer = await activate(world.scope, Connection(http, CREDENTIAL), 0)
        for number, text in enumerate(("used 0 percent", "another account was reset"), 1):
            world.at(world.now + 20, lambda text=text: world.write("capture.json", text))
            assert [*changes(world.call(capsys, *argv))] == [f"file:{capture}"]
            assert await poll(writer) == ("wait_quota_hold", "worker")
    assert world.stored()["sample"]["quota:16"]["state"] == "exhausted" and not world.dispatched
