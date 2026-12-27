"""What ends a wait, what a restart keeps, and how refused and unreachable reads are paced and reported."""

import asyncio
from contextlib import suppress
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

import httpx
import pytest

from app.cli import iteration_publish as cli
from app.cli import iteration_profiles, iteration_wait_state, iteration_watch
from app.cli.iteration_ci import Hold
from app.cli.iteration_profiles import ProfileError
from app.cli.iteration_throttle import ReadThrottle
from tests.support.wait_world import (
    EPOCH, Killed, World, changes, gh_refused, quota, refused, task, unreachable,
)

FIRST_READS = [0, 30, 75, 142, 244, 364]


@pytest.fixture
def world(tmp_path, monkeypatch):
    world = World(tmp_path, monkeypatch)
    world.tasks[5] = task(5)
    return world


def owner_notices(result):
    return {row["watch"]: row for row in result.get("needs_owner", [])}


async def _post_async():
    async with httpx.AsyncClient() as client:
        await client.post("http://127.0.0.1:1/api/x")


@pytest.mark.parametrize("write", [
    lambda: httpx.post("http://127.0.0.1:1/api/x"), lambda: asyncio.run(_post_async()),
    lambda: iteration_profiles.build_opener(), lambda: subprocess.run(["true"])], ids=["httpx", "async httpx", "urllib", "program"])
def test_this_host_notices_a_write_whose_failure_is_swallowed(world, capsys, monkeypatch, write):
    def swallow(value):
        with suppress(BaseException):
            write()
        print(json.dumps(value))
    monkeypatch.setattr(iteration_watch, "_emit", swallow)
    with pytest.raises(AssertionError):
        world.call(capsys, "--task", 5, timeout=1)


# ---------------------------------------------------------------- what ends a wait

def gates(*tasks):
    return {"owner_approval_wait": {"total": len(tasks), "gates": [{"task_id": item} for item in tasks]}}


def codes(*names):
    return {"agent_readiness": {"blocker_codes": list(names)}}


def evidence(review, assignment=None, merge="open"):
    return {"delivery_evidence": {"review": {"state": review, "reviewer_name": "Reviewer", **(
        {"assignment_id": assignment} if assignment else {})}, "merge": {"state": merge}}}


def claimed(ends):
    return {"claim_expires_at": datetime.fromtimestamp(EPOCH + ends, timezone.utc).isoformat()}


DONE = {"status": "resolved", "displayed_state": "resolved", "is_implemented": True}
CHANGES = [
    ("approval recorded", gates(9), {}, {"approval": None}),
    ("gate added", gates(9), gates(9, 10), {"approval": {"missing": 2, "tasks": [9, 10]}}),
    ("dependency done", codes("dependencies"), codes(), {"blockers": []}),
    ("prerequisite reopened", codes(), codes("dependencies"), {"blockers": ["dependencies"]}),
    ("dependency added to other blockers", codes("schedule"), codes("schedule", "dependencies"),
     {"blockers": ["dependencies", "schedule"]}),
    ("other reviewer", {**DONE, **evidence("assigned", 4)}, {**DONE, **evidence("assigned", 6)},
     {"review": {"state": "assigned", "assignment_id": 6}}),
    ("review stale", {**DONE, **evidence("assigned", 4)}, {**DONE, **evidence("stale", 4)},
     {"review": {"state": "stale", "assignment_id": 4}}),
    ("review passed", {**DONE, **evidence("assigned", 4)}, {**DONE, "accepted_awaiting_merge": True, **evidence("approved", 4)},
     {"review": {"state": "approved", "assignment_id": 4}, "awaiting_merge": True}),
    ("review failed", {**DONE, **evidence("assigned", 4)}, {"status": "active", "displayed_state": "active"},
     {"review": None, "merge": None, "status": "active", "displayed_state": "active", "is_implemented": False}),
    ("merged", {**DONE, **evidence("approved", 4)}, {**DONE, **evidence("approved", 4, "merged")}, {"merge": "merged"}),
    ("claim begins", codes(), {**codes("claim"), **claimed(9000)}, {"claim": "live"}),
]


@pytest.mark.parametrize("watch", ["task", "iteration"])
@pytest.mark.parametrize(("before", "after", "expected"), [row[1:] for row in CHANGES], ids=[row[0] for row in CHANGES])
def test_a_change_of_the_task_ends_the_wait_and_names_only_what_changed(world, capsys, watch, before, after, expected):
    def show(**facts):
        world.tasks[5] = task(5, **facts)
        world.iterations[9] = [task(4, children=[world.tasks[5]])]

    show(**before)
    world.at(100, lambda: show(**after))
    result = world.call(capsys, f"--{watch}", 5 if watch == "task" else 9)
    name = "task:5" if watch == "task" else "iteration:9/task:5"
    assert result["changed"] and changes(result) == {name: expected}
    # The new facts cost no request: one for each time of the timer.
    assert {key: world.seconds(key) for key in world.reads} == {"task:5" if watch == "task" else "iteration:9": [0, 30, 75, 142]}


def test_a_claim_that_lapses_ends_the_wait_although_the_task_shows_the_same(world, capsys):
    world.tasks[5] = task(5, **codes("claim"), **claimed(100))
    result = world.call(capsys, "--task", 5)
    assert changes(result) == {"task:5": {"claim": "lapsed"}} and result["events"][0]["before"] == {"claim": "live"}


@pytest.mark.parametrize("after", [
    {**codes("claim"), **claimed(9000)},
    {**codes("claim"), **claimed(5000), "title": "Another title", "version": 8},
    {**codes("claim"), **claimed(5000), "updated_at": "2026-12-27T00:00:00Z", "version": 9},
], ids=["renewed", "title", "version"])
def test_a_renewed_claim_a_title_and_a_version_are_no_news(world, capsys, after):
    world.tasks[5] = task(5, title="A title", version=7, **codes("claim"), **claimed(5000))
    world.at(100, lambda: world.tasks.update({5: task(5, **after)}))
    result = world.call(capsys, "--task", 5)
    assert (result["changed"], result["waited_s"]) == (False, 1500)


def test_a_pull_request_reports_each_outcome_once(world, capsys):
    def checks(*states):
        return [{"__typename": "CheckRun", "status": "COMPLETED" if state else "IN_PROGRESS", "conclusion": state}
                for state in states]

    steps = [{"statusCheckRollup": checks(None, None)}, {"statusCheckRollup": checks("SUCCESS", None)},
             {"statusCheckRollup": checks("SUCCESS", "SUCCESS")},
             {"statusCheckRollup": checks(None, None), "headRefOid": "b" * 40},
             {"statusCheckRollup": checks("FAILURE", None), "headRefOid": "b" * 40},
             {"statusCheckRollup": checks("FAILURE", None), "headRefOid": "b" * 40, "reviewDecision": "APPROVED"},
             {"statusCheckRollup": checks("FAILURE", None), "headRefOid": "b" * 40, "reviewDecision": "APPROVED",
              "state": "MERGED"}]
    seen = []
    for step in steps:
        world.pulls[7] = step
        seen.append(changes(world.call(capsys, "--pr", 7, timeout=20)).get("pr:7"))
    assert seen == [None, None, {"checks": "passed"}, {"checks": "pending", "head": "b" * 40}, {"checks": "failed"},
                    {"review": "APPROVED"}, {"state": "MERGED"}]


@pytest.mark.parametrize("kind", ["file", "process"])
def test_a_file_or_process_of_the_host_ends_the_wait_within_a_second(world, capsys, kind):
    world.alive.add(4242)
    world.write("result.json")
    world.at(1000.4, (lambda: world.write("result.json", "done")) if kind == "file" else (lambda: world.alive.remove(4242)))
    argv = ["--task", 5, "--file", world.folder / "result.json", "--pid", 4242]
    result = world.call(capsys, *argv)
    assert 1000.4 < result["at"][1] <= 1001.4 and len(result["events"]) == 1
    assert result["events"][0]["watch"] == (f"file:{world.folder / 'result.json'}" if kind == "file" else "pid:4242")
    # The task is left to the next call, which reads it at once.
    assert world.seconds("task:5")[-1] == 964
    world.call(capsys, *argv, timeout=10)
    assert world.reads["task:5"][-2:] == [result["at"][1], result["at"][1] + 10]


@pytest.mark.parametrize("second", [1, 29, 31, 100, 200, 363, 365, 700, 1499, 1501])
def test_a_change_that_nobody_notifies_is_reported_within_two_minutes(world, capsys, second):
    world.at(second, lambda: world.tasks.update({5: task(5, "active")}))
    while not (result := world.call(capsys, "--task", 5, "--file", world.folder / "never-written.json"))["changed"]:
        pass
    assert changes(result) == {"task:5": {"status": "active", "displayed_state": "active"}}
    assert 0 <= result["at"][1] - second <= 120


# ---------------------------------------------------------------- restart, sets of watches, state files

@pytest.mark.parametrize("fault", ["before the print", "after the print", "between two calls"])
def test_a_change_survives_the_end_of_the_process(world, capsys, monkeypatch, fault):
    report = world.folder / "result.json"
    argv = ["--task", 5, "--file", report]
    world.call(capsys, *argv, timeout=5)
    world.tasks[5] = task(5, "active")
    world.write("result.json")
    if fault != "between two calls":
        target, name = ((iteration_watch, "_emit") if fault == "before the print"
                        else (iteration_wait_state.WaitState, "reported"))
        with monkeypatch.context() as patched, pytest.raises(Killed):
            patched.setattr(target, name, lambda *args: (_ for _ in ()).throw(Killed()))
            world.call(capsys, *argv, timeout=5)
        assert world.stored()["sample"]["task:5"]["status"] == "planned"
    result = world.call(capsys, *argv, timeout=5)
    assert result["at"][0] == result["at"][1] and set(changes(result)) == {"task:5", f"file:{report}"}
    assert not world.call(capsys, *argv, timeout=5)["changed"]


def _child(tmp_path, *argv, timeout):
    """The command as its own process, on its real clock. Only a process of this test is watched."""
    return [sys.executable, "-m", "app.cli.iteration_publish", "wait", "--state", str(tmp_path / "wait.json"),
            "--timeout", str(timeout), *map(str, argv)]


def _run_child(command):
    return subprocess.run(command, capture_output=True, text=True, timeout=120, cwd=Path(cli.__file__).parents[2])


def test_a_killed_process_leaves_its_change_for_the_next_one(tmp_path):
    report = tmp_path / "result.json"
    baseline = _run_child(_child(tmp_path, "--file", report, timeout=1))
    assert json.loads(baseline.stdout)["changed"] is False
    report.write_text("done")
    # The process ends itself at the moment it would print.
    killed = _run_child([sys.executable, "-c", (
        "import os, signal, sys\nfrom app.cli import iteration_publish, iteration_watch\n"
        "iteration_watch._emit = lambda value: os.kill(os.getpid(), signal.SIGKILL)\n"
        "iteration_publish.main(sys.argv[1:])"), *_child(tmp_path, "--file", report, timeout=1)[3:]])
    assert (killed.returncode, killed.stdout) == (-signal.SIGKILL, "")
    result = json.loads(_run_child(_child(tmp_path, "--file", report, timeout=1)).stdout)
    assert [event["watch"] for event in result["events"]] == [f"file:{report}"]


def test_one_process_waits_on_a_state_file_until_it_ends(tmp_path):
    held = (
        "import sys\nfrom app.cli import iteration_publish, iteration_watch\nread = iteration_watch._WaitLoop._sleep_until_due\n"
        "def sleep(loop):\n    print('ready', flush=True)\n    sys.stdin.read()\n    return read(loop)\n"
        "iteration_watch._WaitLoop._sleep_until_due = sleep\niteration_publish.main(sys.argv[1:])")
    command = _child(tmp_path, "--pid", os.getpid(), timeout=1)
    first = subprocess.Popen([sys.executable, "-c", held, *command[3:]], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             text=True, cwd=Path(cli.__file__).parents[2])
    try:
        assert first.stdout.readline() == "ready\n"
        before = (tmp_path / "wait.json").read_bytes()
        second = _run_child(command)
        assert (second.returncode, second.stdout) == (2, "") and "Another wait uses this state file" in second.stderr
        assert (tmp_path / "wait.json").read_bytes() == before
    finally:
        first.kill()
        first.communicate(timeout=60)
    after = _run_child(command)
    assert after.returncode == 0 and json.loads(after.stdout)["changed"] is False


def test_a_second_wait_sends_no_request(world, capsys):
    inner = []

    def second_wait(name):
        if not inner:
            inner.append(True)
            with pytest.raises(Hold, match="Another wait uses this state file"):
                world.call(capsys, "--task", 5)
    world.on_read = second_wait
    world.call(capsys, "--task", 5, timeout=10)
    assert inner and world.seconds("task:5") == [0, 10]


def test_a_watch_keeps_its_baseline_when_others_come_and_go(world, capsys):
    world.tasks[6], world.quotas["61"] = task(6), quota(61)
    many = ["--task", 6, "--pr", 7, "--quota", 61]
    calls = [([], None), (["--task", 6], "a"), (many, "b"), ([], "c")]
    for extra, status in calls:
        if status:
            world.tasks[5] = task(5, status)
        result = world.call(capsys, "--task", 5, *extra, timeout=1)
        assert changes(result) == ({"task:5": {"status": status, "displayed_state": status}} if status else {})
    # Nobody watches task 5 in this call, so what it did meanwhile is not reported afterwards.
    world.call(capsys, "--pr", 7, timeout=1)
    world.tasks[5] = task(5, "d")
    assert not world.call(capsys, "--task", 5, timeout=1)["changed"]


@pytest.mark.parametrize("other", ["instance", "repository"])
def test_another_instance_or_repository_is_never_compared(world, capsys, other):
    argv = ["--task", 5, "--pr", 7]
    world.call(capsys, *argv, timeout=1)
    world.tasks[5], world.pulls[7] = task(5, "active"), {"state": "CLOSED"}
    if other == "instance":
        world.connect("http://127.0.0.1:8001")
    result = world.call(capsys, *argv, timeout=1, repository="example/other" if other == "repository" else "example/project")
    # What is still the same resource keeps its baseline.
    assert set(changes(result)) == ({"pr:7"} if other == "instance" else {"task:5"})


def version_one(**changes):
    """A state as the previous version of the command wrote it: six task fields, and counts for each refused service."""
    fields = {key: task(5)[key] for key in iteration_watch.TASK_FIELDS}
    return {"identity": {"watches": ["iteration:9", "task:5", "task:6"], "instance": "http://127.0.0.1:8000", "repository": None},
            "sample": {"task:5": fields, "iteration:9": {"8": dict(fields)}}, **changes}


def test_an_older_file_keeps_its_values_and_its_missing_fields_are_no_change(world, capsys):
    world.state.write_text(json.dumps(version_one()))
    world.tasks[5] = task(5, **gates(9), **codes("dependencies"))
    world.iterations[9] = [task(8, **gates(9))]
    argv = ["--task", 5, "--iteration", 9]
    assert not world.call(capsys, *argv, timeout=1)["changed"]
    # From then on they count like the others.
    world.tasks[5], world.iterations[9] = task(5, **codes("dependencies")), [task(8)]
    assert changes(world.call(capsys, *argv, timeout=1)) == {
        "task:5": {"approval": None}, "iteration:9/task:8": {"approval": None}}


def test_an_older_file_keeps_its_cooldown_its_counts_and_its_stopped_watch(world, capsys):
    pauses = {"workchord": {"attempts": 4, "counts": {"task:6": 4, "task:5": 1}, "until": EPOCH + 500}}
    world.state.write_text(json.dumps(version_one(pauses=pauses)))
    world.tasks[5] = task(5)
    first = world.call(capsys, "--task", 5, "--task", 6)
    # The owner of the watch that the older version stopped is told once.
    assert first["at"] == (0, 0) and [*owner_notices(first)] == ["task:6"] and not owner_notices(first)["task:6"]["still_read"]
    assert first["paused"] == {"workchord": {"recheck_at": EPOCH + 500, "needs_review": True}}
    second = world.call(capsys, "--task", 5, "--task", 6)
    assert second["at"] == (0, 1500) and world.seconds("task:5")[0] == 500 and "task:6" not in world.reads


@pytest.mark.parametrize(("content", "reason"), [
    ({"version": 3, "identity": {}, "sample": {}, "watches": {}}, "newer version"),
    ({"version": "2", "identity": {}, "sample": {}}, "not a wait baseline"),
    ({"version": 2, "identity": {}, "sample": {}, "watches": []}, "not a wait baseline"),
    ({"version": 3}, "not a wait baseline"),
    ({"notes": "of somebody"}, "not a wait baseline"),
])
def test_a_newer_or_foreign_file_is_refused_and_left_alone(world, capsys, content, reason):
    world.state.write_text(json.dumps(content))
    before = world.state.read_bytes()
    with pytest.raises(Hold, match=reason):
        world.call(capsys, "--task", 5)
    assert world.state.read_bytes() == before and not world.reads


# ---------------------------------------------------------------- refused, unreachable, stopped

@pytest.mark.parametrize("service", ["github", "workchord"])
def test_a_refused_watch_is_read_four_times_and_holds_back_no_other(world, capsys, service):
    world.tasks.update({7: task(7), 8: task(8)})
    world.iterations[9] = [task(4)]
    kind, option, other = ("pr", "--pr", "--iteration 9") if service == "github" else ("task", "--task", "--pr 1")
    bad, healthy, elsewhere = f"{kind}:7", f"{kind}:8", "iteration:9" if service == "github" else "pr:1"
    world.fail[bad] = gh_refused if service == "github" else refused
    merged = (lambda: world.pulls.update({8: {"state": "MERGED"}})) if service == "github" else (
        lambda: world.tasks.update({8: task(8, "active")}))
    world.at(1000, merged)
    order = []
    world.on_read = order.append
    argv = [option, 7, option, 8, *other.split()]
    first = world.call(capsys, *argv)
    assert first["at"] == (0, 420) and not first["changed"]
    assert first["paused"] == {service: {"recheck_at": EPOCH + 900, "needs_review": True}}
    assert first["needs_owner"] == [{
        "watch": bad, "reason": "rate_limited", "failed_reads": 4, "last_read_at": None, "still_read": False,
        "next_owner": "operator", "next_step": "Check the rate limit of the service, then add "
        f"--retry {bad} to one wait call with the same watches"}]
    second = world.call(capsys, *argv)
    assert [*changes(second)] == [healthy] and 1000 < second["at"][1] <= 1120
    assert world.call(capsys, *argv)["at"][1] - second["at"][1] == 1500
    assert world.seconds(bad) == [0, 60, 180, 420]
    assert world.seconds(healthy)[:5] == [60, 180, 420, 900, 904]
    assert world.seconds(elsewhere)[:6] == FIRST_READS
    assert [name for name in order if name in (bad, healthy)][:7] == [bad, healthy, bad, healthy, bad, healthy, bad]
    assert world.stored()["watches"][healthy].get("failed_reads") is None


@pytest.mark.parametrize("neighbour", ["healthy", "refused every other time"])
def test_a_neighbour_gives_no_read_back_and_loses_none(world, capsys, neighbour):
    world.tasks[6] = task(6)
    world.fail["task:6"] = refused
    if neighbour != "healthy":
        turns = iter(range(1000))
        world.fail["task:5"] = lambda at: refused(at) if next(turns) % 2 and at < 86400 else None
    argv = ["--task", 5, "--task", 6]
    while "task:6" not in owner_notices(result := world.call(capsys, *argv)):
        assert world.now < 86400
    assert len(world.reads["task:6"]) == 4 and "task:5" not in owner_notices(result)
    world.advance(30 * 86400)
    world.tasks[5] = task(5, "active")
    later = world.call(capsys, *argv)
    assert "task:5" in changes(later) and [*owner_notices(later)] == ["task:6"]
    assert len(world.reads["task:6"]) == 4


def test_only_refusals_stop_a_watch_and_one_count_serves_both(world, capsys):
    def script(*errors):
        """A readable baseline first, then these errors in turn; None is a success. The last one repeats."""
        turns, world.now = iter([None, *errors]), 0.0

        def fail(at):
            error = next(turns, errors[-1])
            return error(at) if error else None
        world.fail["task:5"], world.reads = fail, {}
        world.state.unlink(missing_ok=True)

    def told(result):
        return {key: owner_notices(result)["task:5"][key] for key in ("reason", "failed_reads", "still_read")}

    script(unreachable, unreachable, unreachable, refused)
    assert told(world.call(capsys, "--task", 5)) == {"reason": "rate_limited", "failed_reads": 4, "still_read": False}
    world.call(capsys, "--task", 5)
    assert len(world.reads["task:5"]) == 5

    script(unreachable, unreachable, unreachable, unreachable, refused)
    assert told(world.call(capsys, "--task", 5)) == {"reason": "unreachable", "failed_reads": 4, "still_read": True}
    assert told(world.call(capsys, "--task", 5)) == {"reason": "rate_limited", "failed_reads": 5, "still_read": False}
    assert world.call(capsys, "--task", 5)["waited_s"] == 1500 and len(world.reads["task:5"]) == 6

    script(refused, unreachable, refused, None, *[unreachable] * 6, None, *[unreachable] * 9)
    notices = [world.call(capsys, "--task", 5) for _ in range(3)]
    # Four failures after the first success, and again four after the second. In between nobody is told twice.
    assert [told(item)["failed_reads"] for item in notices[:2]] == [4, 4]
    assert [item["waited_s"] == 1500 for item in notices] == [False, False, True]


@pytest.mark.parametrize("case", ["killed", "added", "left"])
def test_a_named_cooldown_holds_across_calls_and_sets(world, capsys, case):
    world.fail["pr:7"] = lambda at: ReadThrottle(EPOCH + 120) if at < 120 else gh_refused(at) if at < 121 else None
    if case == "killed":
        world.at(60, lambda: (_ for _ in ()).throw(Killed()))
        with pytest.raises(Killed):
            world.call(capsys, "--pr", 7, "--task", 5)
    else:
        world.call(capsys, "--pr", 7, "--task", 5, timeout=60)
    if case == "left":
        assert "paused" not in world.call(capsys, "--task", 5, timeout=30)
    assert world.now == (90 if case == "left" else 60)
    extra = ["--pr", 8] if case == "added" else []
    world.call(capsys, "--pr", 7, *extra, "--task", 5, timeout=65)
    assert world.seconds("pr:7") == [0, 120] and world.seconds("pr:8") == ([120] if extra else [])
    # The refusal at 120 is the second one, or the first of a new watch.
    assert world.stored()["watches"]["pr:7"]["failed_reads"] == (1 if case == "left" else 2)


@pytest.mark.parametrize(("refused_first", "later", "case"), [
    (["--pr", 7], ["--pr", 8], "named time"),
    (["--task", 5], ["--task", 6], "named time"),
    (["--task", 5], ["--task", 6], "503 after a good read"),
    (["--pr", 7, "--pr", 8], ["--pr", 7, "--pr", 8], "all left and came back"),
    (["--pr", 7], ["--pr", 7], "other repository"),
    (["--pr", 7], ["--pr", 7], "stopped and retried"),
], ids=["pull request", "task", "503", "all left", "repository", "retried"])
def test_new_watches_in_a_running_cooldown_wait_for_its_end(world, capsys, refused_first, later, case):
    """No watch of the later calls has a value or a counted failure. The cooldown comes from an earlier call."""
    world.tasks[6] = task(6)
    names = [f"{option[2:]}:{number}" for option, number in zip(later[::2], later[1::2], strict=True)]
    bad, service = f"{refused_first[0][2:]}:{refused_first[1]}", "github" if refused_first[0] == "--pr" else "workchord"
    options = {"repository": "example/other"} if case == "other repository" else {}
    if case == "503 after a good read":
        world.call(capsys, *refused_first, timeout=10)
    if case == "stopped and retried":
        world.fail[bad] = gh_refused
        while not owner_notices(world.call(capsys, *refused_first)):
            assert world.now < 2000
    else:
        world.fail[bad] = lambda at: ReadThrottle(EPOCH + 1000, refused=case != "503 after a good read")
        world.call(capsys, *refused_first, timeout=1)
    if case == "all left and came back":
        assert "paused" not in world.call(capsys, "--task", 5, timeout=20)
    until = world.stored()["pauses"][service]["until"] - EPOCH
    world.fail.clear()
    world.reads.clear()

    begun, extra = world.now, ["--retry", "pr:7"] if case == "stopped and retried" else []
    for turn in range(5):
        assert world.call(capsys, *later, *extra, timeout=50, **options) == {
            "changed": False, "waited_s": 50, "at": (begun + turn * 50, begun + turn * 50 + 50), "unavailable": names,
            "watching": names, "paused": {service: {"recheck_at": EPOCH + until, "needs_review": False}}}
    assert not world.reads

    begun = world.now
    result = world.call(capsys, *later, **options)
    # After a refusal the read comes when the cooldown ends, after a 503 at the next time of the timer.
    at = until if case != "503 after a good read" else begun + min(
        second for second in (30, 75, 142.5, 243.75, 363.75, 483.75, 603.75, 723.75, 843.75) if begun + second >= until)
    assert [world.reads[name][0] for name in names] == [at] * len(names)
    # The first value is the baseline and no news. The next change is.
    assert result == {"changed": False, "waited_s": 1500, "at": (begun, begun + 1500), "unavailable": [], "watching": names}
    world.tasks[6] = task(6, "active")
    world.pulls.update({7: {"state": "MERGED"}, 8: {"state": "MERGED"}})
    assert [*changes(world.call(capsys, *later, timeout=1, **options))] == names


def test_a_call_that_ends_when_the_cooldown_does_reads_new_watches_then(world, capsys):
    world.tasks[6] = task(6)
    world.call(capsys, "--task", 5, timeout=1)
    world.fail["task:5"] = lambda at: ReadThrottle(EPOCH + 60, refused=False)
    world.call(capsys, "--task", 5, timeout=1)
    began = world.now
    # The timer comes at 30 and 75 seconds, the end of this call between them.
    assert world.call(capsys, "--task", 6, timeout=70)["unavailable"] == [] and world.seconds("task:6") == [began + 70]


@pytest.mark.parametrize("cooldown", ["none", "over", "of the other service"])
def test_new_watches_that_cannot_be_read_hold_without_a_cooldown_of_their_service(world, capsys, cooldown):
    world.tasks[6] = task(6)
    if cooldown != "none":
        world.fail["pr:7" if cooldown == "of the other service" else "task:5"] = lambda at: ReadThrottle(EPOCH + 500)
    argv = ["--task", 5, "--pr", 7]
    world.call(capsys, *argv, timeout=1)
    if cooldown == "over":
        # The new watch was named while the cooldown ran, but it was never read.
        world.call(capsys, "--task", 6, "--pr", 7, timeout=1)
        world.advance(500)
    before, world.fail["task:6"], world.reads = world.state.read_bytes(), unreachable, {}
    for _ in range(2):
        now = world.now
        with pytest.raises(Hold, match="Nothing watched could be read"):
            world.call(capsys, "--task", 6)
        assert world.now == now and world.state.read_bytes() == before
    assert world.seconds("task:6") == [round(world.now)] * 2


def test_a_wait_on_another_instance_forgets_the_cooldown_of_the_one_before(world, capsys):
    """A file is for one instance. The cooldown of GitHub belongs to this host and stays."""
    world.fail.update({"task:5": lambda at: ReadThrottle(EPOCH + 500), "pr:7": lambda at: ReadThrottle(EPOCH + 500)})
    world.call(capsys, "--task", 5, "--pr", 7, timeout=1)
    world.fail.clear()
    world.connect("http://127.0.0.1:8001")
    assert world.call(capsys, "--task", 5, "--pr", 7, timeout=1)["unavailable"] == ["pr:7"]
    assert [*world.stored()["pauses"]] == ["github"]


def test_a_retry_is_kept_when_its_first_read_does_not_reach_the_service(world, capsys):
    world.fail["task:5"] = refused
    while not owner_notices(world.call(capsys, "--task", 5)):
        assert world.now < 2000
    assert world.stored()["watches"]["task:5"]["stopped"] and world.stored()["sample"] == {}
    world.advance(world.stored()["pauses"]["workchord"]["until"] - EPOCH)
    world.fail["task:5"], world.reads = unreachable, {}
    with pytest.raises(Hold, match="Nothing watched could be read"):
        world.call(capsys, "--task", 5, "--retry", "task:5")
    held = world.stored()
    assert (held["sample"], held["watches"]) == ({}, {"task:5": {"failed_reads": 1, "reason": "unreachable", "stopped": False}})
    world.fail.clear()
    result = world.call(capsys, "--task", 5, timeout=10)
    assert (result["changed"], result["unavailable"], len(world.reads["task:5"])) == (False, [], 3)
    assert world.stored()["sample"]["task:5"]["status"] == "planned" and "needs_owner" not in result


def test_a_retry_that_gives_nothing_back_leaves_no_file(world, capsys):
    world.fail["task:5"] = unreachable
    with pytest.raises(Hold, match="Nothing watched could be read"):
        world.call(capsys, "--task", 5, "--retry", "task:5")
    assert not world.state.exists()


def test_the_owner_gives_one_watch_its_reads_back(world, capsys):
    world.fail.update({"pr:7": lambda at: gh_refused(at) if at < 1300 else None, "pr:8": gh_refused})
    argv = ["--pr", 7, "--pr", 8, "--task", 5]
    while len(owner_notices(result := world.call(capsys, *argv))) < 2:
        assert world.now < 5000
    assert world.now == 1320 and result["paused"]["github"]["recheck_at"] == EPOCH + 1800
    assert (world.seconds("pr:7"), world.seconds("pr:8")) == ([0, 120, 360, 840], [60, 240, 600, 1320])

    before = world.state.read_bytes()
    with pytest.raises(Hold, match="does not watch: pr:9"):
        world.call(capsys, *argv, "--retry", "pr:9")
    assert world.state.read_bytes() == before

    def retry_beside(name):
        world.on_read = lambda name: None
        stored = world.state.read_bytes()
        with pytest.raises(Hold, match="Another wait"):
            world.call(capsys, *argv, "--retry", "pr:8")
        assert world.state.read_bytes() == stored
    world.on_read = retry_beside
    result = world.call(capsys, *argv, "--retry", "pr:7", timeout=600)
    assert world.seconds("pr:7", 1320)[0] == 1800 and [*owner_notices(result)] == ["pr:8"]
    assert "failed_reads" not in world.stored()["watches"]["pr:7"] and world.seconds("pr:8", 1321) == []

    world.call(capsys, "--pr", 7, "--task", 5, timeout=1)
    world.call(capsys, *argv, timeout=1)
    assert world.stored()["watches"]["pr:8"]["failed_reads"] == 1  # A new watch, read and refused again.


def test_a_paused_or_stopped_wait_lasts_until_its_timeout(world, capsys):
    world.fail["pr:7"] = lambda at: ReadThrottle(EPOCH + 7600) if at < 7600 else gh_refused(at)
    results = [world.call(capsys, "--pr", 7) for _ in range(5)]
    assert [item["at"] for item in results] == [(at, at + 1500) for at in range(0, 7500, 1500)]
    assert world.seconds("pr:7") == [0]
    assert all(item["paused"]["github"] == {"recheck_at": EPOCH + 7600, "needs_review": False} for item in results)
    while not owner_notices(world.call(capsys, "--pr", 7)):
        assert world.now < 20000
    reads = len(world.reads["pr:7"])
    assert reads == 4
    stopped = [world.call(capsys, "--pr", 7) for _ in range(5)]
    assert all(item["waited_s"] == 1500 and owner_notices(item) for item in stopped) and len(world.reads["pr:7"]) == reads


def test_an_unreachable_host_is_named_once_and_read_on(world, capsys):
    world.call(capsys, "--task", 5, "--file", world.folder / "result.json", timeout=100)
    world.fail["task:5"] = lambda at: unreachable(at) if at < 86500 else None
    world.at(20000, lambda: world.tasks.update({5: task(5, "active")}))
    world.at(30000.5, lambda: world.write("result.json"))
    results = []
    while world.now < 86500:
        results.append(world.call(capsys, "--task", 5, "--file", world.folder / "result.json"))
    notice = owner_notices(results[0])["task:5"]
    assert (results[0]["at"], notice["reason"], notice["failed_reads"], notice["still_read"]) == (
        (100, 242.5), "unreachable", 4, True)
    assert notice["last_read_at"] == EPOCH + 100 and results[0]["unavailable"] == ["task:5"]
    # Later calls end at their timeout, except for the file, although they still list the watch.
    early = [item for item in results[1:-1] if item["waited_s"] < 1500]
    assert len(early) == 1 and 30000.5 < early[0]["at"][1] <= 30001.5 and all(owner_notices(item) for item in results[:-1])
    assert set(changes(results[-1])) == {"task:5"} and results[-1]["at"][1] - 86500 <= 120
    # Never more often than the timer, which starts again with each call.
    for item in results[1:]:
        offsets = [round(at - item["at"][0], 1) for at in world.reads["task:5"] if item["at"][0] < at < item["at"][1]]
        assert offsets == [30, 75, 142.5, 243.8, 363.8, 483.8, 603.8, 723.8, 843.8, 963.8, 1083.8, 1203.8, 1323.8,
                           1443.8][:len(offsets)]


def test_a_service_that_names_a_time_is_unreachable_and_not_refused(world, capsys):
    world.tasks[6] = task(6)
    world.fail["task:5"] = lambda at: ReadThrottle(EPOCH + int(at) + 1, refused=False) if at < 600 else None
    first = world.call(capsys, "--task", 5, "--pr", 7)
    assert world.seconds("task:5") == [0, 30, 75, 142] and first["at"][1] == 142.5
    assert owner_notices(first)["task:5"]["still_read"] and owner_notices(first)["task:5"]["reason"] == "unreachable"
    assert not owner_notices(world.call(capsys, "--task", 5, "--pr", 7))


def test_a_long_named_time_is_waited_out_by_the_whole_service(world, capsys):
    world.tasks[6] = task(6)
    world.fail["task:5"] = lambda at: ReadThrottle(EPOCH + 300, refused=False) if at < 300 else None
    result = world.call(capsys, "--task", 5, "--task", 6, "--pr", 7, timeout=280)
    assert result["unavailable"] == ["task:5", "task:6"] and "needs_owner" not in result
    assert world.stored()["watches"]["task:6"].get("failed_reads") is None
    world.call(capsys, "--task", 5, "--task", 6, "--pr", 7, timeout=100)
    assert world.reads["task:5"][0] == 0 and min(world.reads["task:5"][1:] + world.reads["task:6"]) >= 300


def test_a_cooldown_that_ends_during_a_slow_read_is_followed_at_once(world, capsys):
    world.tasks[6] = task(6)
    world.fail.update({"pr:7": lambda at: ReadThrottle(EPOCH + 120) if at < 120 else None, "task:6": unreachable})
    # At 75 the pull request still rests. The read of the other watch, which failed more often, then lasts until 125.
    world.on_read = lambda name: world.advance(125) if name == "task:6" and world.now == 75 else None
    world.call(capsys, "--task", 5, "--task", 6, "--pr", 7, timeout=180)
    assert world.seconds("pr:7")[:2] == [0, 125]


def test_a_clock_that_runs_on_while_the_sleep_is_worked_out_gives_no_negative_sleep(world, capsys):
    def look():
        """Each look at a clock takes more than half a second here, so that a short rest is over before it begins."""
        world.now += 0.6
        return world.now

    def sleep(seconds):
        assert seconds >= 0
        slept.append(seconds)
        world.advance(world.now + seconds)
    slept = []
    world.clock, world.wall, world.sleep = look, lambda: EPOCH + look(), sleep
    result = world.call(capsys, "--file", world.folder / "never-written.json", "--interval", 1, timeout=30)
    assert not result["changed"] and min(slept) == 0


def test_a_file_that_cannot_be_looked_at_is_unavailable_and_no_change(world, capsys, monkeypatch):
    report = world.folder / "result.json"
    world.write("result.json")
    world.call(capsys, "--file", report, timeout=1)
    monkeypatch.setattr(iteration_watch, "_file", lambda path: (_ for _ in ()).throw(PermissionError(str(path))))
    result = world.call(capsys, "--file", report)
    assert not result["changed"] and result["unavailable"] == [f"file:{report}"]
    assert owner_notices(result)[f"file:{report}"]["reason"] == "unreachable" and world.seconds("task:5") == []


@pytest.mark.parametrize(("status", "retry_after", "is_refused"), [(429, None, True), (429, "60", True), (503, "1", False)])
def test_the_status_says_whether_a_service_refused_the_rate(monkeypatch, status, retry_after, is_refused):
    from email.message import Message
    from urllib.error import HTTPError

    from app.cli import iteration_profiles as profiles
    methods, headers = [], Message()
    if retry_after:
        headers["Retry-After"] = retry_after

    class Opener:
        def open(self, request, timeout):
            methods.append(request.get_method())
            raise HTTPError(request.full_url, status, "no", headers, None)
    monkeypatch.setattr(profiles, "build_opener", lambda *args: Opener())
    with pytest.raises(ReadThrottle) as caught:
        profiles._get_json("http://127.0.0.1:8000", "/tasks/5", "key")
    assert (caught.value.refused, caught.value.until is None, methods) == (is_refused, retry_after is None, ["GET"])


def test_the_file_holds_what_a_restart_needs(world, capsys):
    world.call(capsys, "--pr", 7, "--task", 5, timeout=1)
    world.tasks[5] = task(5, "active")
    world.call(capsys, "--pr", 7, "--task", 5, timeout=1)
    world.fail["pr:7"] = gh_refused
    start = world.now
    world.at(start + 142, lambda: (_ for _ in ()).throw(Killed()))
    with pytest.raises(Killed):
        world.call(capsys, "--pr", 7, "--task", 5)
    held = world.stored()
    base = EPOCH + round(start)
    assert (held["version"], held["sample"]["task:5"]["status"], held["sample"]["pr:7"]["state"]) == (2, "active", "OPEN")
    assert held["watches"]["task:5"] == {"changed_at": base, "read_at": base + 75, "next_read_at": round(EPOCH + start + 142.5)}
    assert held["watches"]["pr:7"] == {"failed_reads": 2, "reason": "rate_limited", "stopped": False, "read_at": base,
                                       "next_read_at": base + 180}
    assert held["pauses"] == {"github": {"until": base + 180, "refused": True}}
    world.now = start + 150
    result = world.call(capsys, "--pr", 7, "--task", 5)
    assert world.seconds("pr:7", start) [-4:] == [round(start) + at for at in (0, 60, 180, 420)]
    assert not owner_notices(result)["pr:7"]["still_read"] and world.stored()["watches"]["pr:7"]["next_read_at"] is None


def test_a_first_read_that_fails_holds_and_one_that_is_refused_is_counted(world, capsys):
    for error in (unreachable, lambda at: ReadThrottle(EPOCH + 60, refused=False)):
        world.fail["task:5"] = error
        with pytest.raises(Hold, match="Nothing watched could be read"):
            world.call(capsys, "--task", 5)
        assert not world.state.exists()
    world.fail["task:5"] = refused
    assert not world.call(capsys, "--task", 5, timeout=10)["changed"]
    held = world.stored()
    assert held["sample"] == {} and held["watches"]["task:5"]["failed_reads"] == 1
    assert held["pauses"]["workchord"]["until"] == EPOCH + 60


def test_everything_together(world, capsys):
    report = world.folder / "ci.json"
    world.iterations[9], world.quotas["57"] = [task(5), task(6)], quota(57)
    world.fail["pr:7"] = lambda at: gh_refused(at) if 500 <= at < 4000 else None
    world.at(1000.4, lambda: world.write("ci.json"))
    world.at(1500, lambda: world.iterations.update({9: [task(5, "active"), task(6)]}))
    world.at(1700, lambda: world.pulls.update({8: {"state": "MERGED"}}))
    world.at(2000, lambda: (_ for _ in ()).throw(Killed()))
    world.at(2050, lambda: world.quotas.update({"57": quota(57, "exhausted", "supplier_quota_exhausted", "wait_for_reset")}))
    world.at(3000, lambda: world.write("ci.json", "again"))
    argv, news = ["--iteration", 9, "--pr", 7, "--pr", 8, "--quota", 57, "--file", report], []

    def follow(*extra):
        result = world.call(capsys, *argv, *extra)
        news.append((round(result["at"][1]), sorted(changes(result))))
        return result
    with pytest.raises(Killed):
        while True:
            follow()
    world.advance(2100)
    while round(world.now) < 4501:
        follow()
    assert round(world.now) == 4501
    follow("--retry", "pr:7")
    assert world.seconds("pr:7", 500, world.now - 1510) == [604, 664, 784, 1024]
    assert news == [(1001, [f"file:{report}"]), (1024, []), (1508, ["iteration:9/task:5"]), (1752, ["pr:8"]),
                    (2100, ["quota:57"]), (3001, [f"file:{report}"]), (4501, []), (6001, [])]
    assert world.seconds("pr:7", 1025)[:4] == [4501, 4531, 4576, 4643]


# ---------------------------------------------------------------- quota

@pytest.mark.parametrize("item", ["57", "57:model-b"])
def test_a_quota_is_read_for_the_named_binding_only(world, capsys, item):
    world.quotas.update({"57": quota(57), "57:model-b": quota(57, catalog_key="model-b")})
    argv = ["--quota", "57", "--quota", "57:model-b"]
    world.call(capsys, *argv, timeout=1)
    model = "model-b" if ":" in item else "model-a"
    world.quotas[item] = quota(57, "exhausted", "supplier_quota_exhausted", "wait_for_reset", catalog_key=model)
    event, = world.call(capsys, *argv, timeout=1)["events"]
    about = {"account_id": 8, "account_kind": "subscription", "model": model}
    assert (event["watch"], event["before"], event["after"]) == (
        f"quota:{item}", {**about, "state": "current", "reason": "newer_reading_unknown", "next_action": "none"},
        {**about, "state": "exhausted", "reason": "supplier_quota_exhausted", "next_action": "wait_for_reset"})


@pytest.mark.parametrize(("after", "changed"), [
    (quota(57, available_units="11.5"), None),
    (quota(57, account_id=9), {"account_id": 9}),
    (quota(57, catalog_key="model-b"), {"model": "model-b"}),
    (quota(57, "unavailable", "supplier_account_unlinked", "link_account", account_id=None, account_kind=None),
     {"account_id": None, "account_kind": None, "state": "unavailable", "reason": "supplier_account_unlinked",
      "next_action": "link_account"}),
], ids=["figure", "account", "model", "unlinked"])
def test_a_quota_reports_a_moved_actor_and_no_figure(world, capsys, after, changed):
    world.quotas["57"] = quota(57)
    world.call(capsys, "--quota", 57, timeout=1)
    before = world.stored()["sample"]["quota:57"]
    world.quotas["57"] = after
    result = world.call(capsys, "--quota", 57, timeout=1)
    assert result["unavailable"] == [] and result.get("events", []) == ([] if changed is None else [
        {"watch": "quota:57", "before": before, "after": {**before, **changed}}])


@pytest.mark.parametrize("answer", ["forbidden", "other actor", "other model", "older server"])
def test_a_quota_that_cannot_be_read_is_unavailable_and_no_change(world, capsys, answer):
    item = "57:model-a"
    world.quotas[item] = quota(57)
    argv = ["--quota", item, "--task", 5]
    world.call(capsys, *argv, timeout=1)
    if answer == "forbidden":
        world.fail[f"quota:{item}"] = lambda at: ProfileError("WorkChord read unavailable (HTTPError)")
    world.quotas[item] = {"other actor": quota(58, "exhausted"), "other model": quota(57, "exhausted", catalog_key="model-b"),
                          "older server": {**quota(57), "observation": None}}.get(answer, quota(57))
    result = world.call(capsys, *argv, timeout=1)
    assert not result["changed"] and result["unavailable"] == [f"quota:{item}"]
    assert "failed_reads" not in world.stored()["watches"]["task:5"]


def test_a_provider_without_notifications_is_seen_by_the_timer(world, capsys):
    world.quotas.update({"57": quota(57, "reset", "quota_window_reset", "report_reading"),
                         "58": quota(58, "unavailable", "quota_not_measured", "report_reading")})
    world.at(700, lambda: world.quotas.update({"57": quota(57)}))
    result = world.call(capsys, "--quota", 57, "--quota", 58)
    assert changes(result)["quota:57"]["state"] == "current" and len(result["events"]) == 1
    assert result["at"][1] - 700 <= 120
    assert world.stored()["sample"]["quota:58"]["state"] == "unavailable"


@pytest.mark.parametrize("item", ["0", "x", "57:", "-3"])
def test_a_quota_needs_an_actor(world, capsys, item):
    world.quotas["57"] = quota(57)
    with pytest.raises((Hold, SystemExit)):
        world.call(capsys, f"--quota={item}")
    assert not world.reads


# ---------------------------------------------------------------- one day beside a read every 30 minutes

def test_one_day_with_refusals_beside_a_read_every_thirty_minutes(world, capsys, record_property):
    moments = [3000, 9100, 15777, 22222, 30001, 38000, 41000, 50000, 56789, 63333, 71000, 80001]
    # A poll that assigns work sends 37 requests. Each is taken to last 50 ms, for the wait and for the schedule alike.
    refusal, day, pass_seconds = (40000, 43600), 86400, 37 * 0.05
    world.fail["pr:7"] = lambda at: gh_refused(at) if refusal[0] <= at < refusal[1] else None
    seen = {}
    for index, at in enumerate(moments):
        status = f"step-{index}"
        world.at(at, (lambda status=status: world.pulls.update({7: {"state": status}})) if index % 2 else (
            lambda status=status: world.tasks.update({5: task(5, status)})))
    stopped = retried = False
    while world.now < day:
        retry = stopped and not retried and world.now >= refusal[1]
        result = world.call(capsys, "--task", 5, "--pr", 7, *(["--retry", "pr:7"] if retry else []))
        retried, stopped = retried or retry, stopped or bool(owner_notices(result))
        for watch, after in changes(result).items():
            status = after.get("status") or after["state"]
            seen[int(status.removeprefix("step-"))] = result["at"][1] - moments[int(status.removeprefix("step-"))]
    schedule = {index: -at % 1800 for index, at in enumerate(moments)}
    passes = len(range(0, day, 1800))
    assert sorted(seen) == [*range(12)] and stopped and retried
    # Each change of the pull request falls outside the refused hour, so all twelve have the same bound.
    assert max(seen.values()) <= 120 and max(schedule.values()) <= 1800
    table = {"passes_every_30_minutes": passes, "single_reads": {name: len(reads) for name, reads in world.reads.items()},
             "seconds_to_wake_up": {index: round(seconds) for index, seconds in sorted(seen.items())},
             "seconds_to_the_end_of_the_poll": {
                 index: round(seconds + pass_seconds, 1) for index, seconds in sorted(seen.items())},
             "schedule_seconds": schedule, "schedule_seconds_to_the_end_of_the_pass": {
                 index: round(seconds + pass_seconds, 1) for index, seconds in schedule.items()},
             "mean_and_longest": [round(sum(seen.values()) / 12), round(max(seen.values()))],
             "schedule_mean_and_longest": [round(sum(schedule.values()) / 12), max(schedule.values())]}
    record_property("wake_up_table", json.dumps(table))
    print(json.dumps(table))
    assert all(count > passes for count in table["single_reads"].values())  # The price: more, but single, reads.
