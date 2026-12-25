"""Exercise which accepted work counts as deployed, over several releases, tasks and passes of one host."""

import fcntl
import hashlib
import json
import subprocess

import httpx
import pytest

from app.cli import iteration_publish, iteration_release
from app.cli.iteration_ci import Hold, load_json
from tests.support.host_names import REVIEWS
from tests.test_iteration_delivery import DONE, fleet
from tests.test_iteration_release import closed_task, commit, git
from tests.test_iteration_release_target import SECRET, Killed, now

__all__ = ["fleet", "tmp_path"]

ALL_HOOKS = ["maintenance", "deploy", "acceptance"]


def step(row):
    return row.get("next_action"), (row.get("next_owner") or {}).get("role")


def releases(result):
    return {row["release_id"]: row for row in result["releases"]}


def deliveries(result):
    return {row["journal"].removesuffix(".json"): row for row in result["deliveries"]}


def ship(fleet, host=None):
    host = host or fleet.first
    code, result = host.run(*fleet.authorize_deployment(host))
    assert code == 0 and deliveries(result)["task-1"]["stage"] == "deployed", result
    return result


def count_reads(fleet, part):
    """Count the server reads of one kind from now on."""
    real, seen = fleet.authority.handler, []

    def handler(request):
        if part in request.url.path:
            seen.append((request.method, request.url.path))
        return real(request)

    fleet.monkeypatch.setattr(fleet.authority, "handler", handler)
    return seen


def refuse(fleet, part, *, after=0):
    """Let the server fail every read of one path, after the first ones answered."""
    real, seen = fleet.authority.handler, []

    def handler(request):
        if request.url.path.endswith(part):
            seen.append(request)
            if len(seen) > after:
                return httpx.Response(503, json={})
        return real(request)

    fleet.monkeypatch.setattr(fleet.authority, "handler", handler)


def journal_of_another_attempt(fleet, host, merge):
    link = fleet.world.server.tasks[1]["external_links"][-1]
    host.task_journal(name="task-1-again", assignment_id=DONE["id"], run_id=52, actor_id=DONE["actor_id"],
                      head=link["metadata_json"]["head_sha"], pr={"url": link["url"], "number": 8})
    path = host.deliveries / "task-1-again.json"
    record = load_json(path)
    for operation in record["supervisor"]["operations"].values():
        operation["receipt"]["merge_head"] = merge
    path.write_text(json.dumps(record))


# -- a new merge after a completed release -------------------------------------------------------


@pytest.mark.parametrize("journaled", [False, True])
def test_work_accepted_after_the_ship_stays_outstanding(fleet, journaled):
    host = fleet.first
    ship(fleet)
    merge = fleet.accept_another_attempt()
    if journaled:
        journal_of_another_attempt(fleet, host, merge)
    for _ in range(2):
        code, result = host.run()
        rows = deliveries(result)
        assert code == 2 and result["action"] == "waiting" and len(rows) == 1 + journaled
        for row in rows.values():
            assert step(row) == ("deliver_release", "coordinator") and row["stage"] != "deployed"
            assert merge in row["blocker"] and "accepted again" in row["blocker"] and "after release 1.2.0" in row["blocker"]
            assert "Deliver it with a later release that lists the task" in row["blocker"]
            assert fleet.world.merges[1] not in row["blocker"]
        assert step(releases(result)[10])[0] is None
    assert fleet.target.effects() == ALL_HOOKS and len(fleet.world.server.puts) == 1


def test_next_release_delivers_the_reworked_task_only_once_it_is_deployed(fleet):
    host = fleet.first
    ship(fleet)
    merge = fleet.accept_another_attempt()
    journal_of_another_attempt(fleet, host, merge)
    fleet.another_release([1])
    decision = host.start(11, merge)
    code, result = host.run()
    assert code == 2 and {step(row) for row in result["deliveries"]} == {("deliver_release", "coordinator")}
    assert all("1.3.0" in row["blocker"] for row in result["deliveries"])
    assert step(releases(result)[11]) == ("authorize_deployment", "release approver")
    code, result = host.run(*decision)
    assert code == 0 and fleet.target.state()["commit"] == merge, result
    assert {name: row["stage"] for name, row in deliveries(result).items()} == {"task-1": "superseded", "task-1-again": "deployed"}
    assert host.run()[0] == 0


# -- several tasks -------------------------------------------------------------------------------


def two_tasks(fleet, host):
    decision = fleet.authorize_deployment(host)
    host.task_journal(2, assignment_id=42, run_id=52)
    return decision


def test_server_that_shows_no_displayed_state_is_understood(fleet):
    host = fleet.first
    for task in fleet.world.server.tasks.values():
        task["displayed_state"] = None
    ship(fleet)
    fleet.world.server.tasks[1].update(status="active", is_accepted=False)
    code, result = host.run()
    assert code == 2 and step(deliveries(result)["task-1"]) == ("reconcile", "pm") and "now active" in deliveries(result)["task-1"]["blocker"]


def test_all_tasks_of_one_release_are_deployed_and_a_repeat_writes_nothing(fleet):
    host = fleet.first
    code, result = host.run(*two_tasks(fleet, host))
    assert code == 0 and {row["stage"] for row in result["deliveries"]} == {"deployed"} and len(result["deliveries"]) == 2
    server, provider = fleet.world.server, fleet.world.provider
    before = len(server.puts), len(server.deployment_posts), dict(provider.created), host.journal.read_bytes()
    fleet.authority.writes.clear()
    reads, identity = count_reads(fleet, "/releases/"), count_reads(fleet, "/auth/me")
    code, again = host.run()
    assert code == 0 and again["deliveries"] == result["deliveries"]
    assert (len(server.puts), len(server.deployment_posts), dict(provider.created), host.journal.read_bytes()) == before
    assert [path for _, path in fleet.authority.writes] == [f"/agent/me/pm-harnesses/{'1' * 32}/activate"]
    assert fleet.target.effects() == ALL_HOOKS and reads == []
    # Only the check of the prerequisites reads the operator's identity.
    assert len(identity) == 1


def test_reopened_task_holds_its_release_and_its_siblings_stay_outstanding(fleet):
    host = fleet.first
    decision = two_tasks(fleet, host)
    fleet.task_state("active")
    code, result = host.run(*decision)
    rows = deliveries(result)
    assert code == 2 and step(releases(result)[10]) == ("reconcile", "pm") and fleet.target.effects() == []
    assert step(rows["task-1"]) == ("reconcile", "pm") and step(rows["task-2"]) == ("deliver_release", "coordinator")
    # The same work is accepted again without a new attempt, so the release commit still holds all of it.
    fleet.task_state("closed", accepted=True)
    fleet.world.server.tasks[1]["accepted_at"] = now()
    code, result = host.run()
    assert code == 0 and {row["stage"] for row in result["deliveries"]} == {"deployed"}, result
    fleet.task_state("active")
    code, result = host.run()
    rows = deliveries(result)
    assert code == 2 and rows["task-2"]["stage"] == "deployed" and rows["task-2"]["next_action"] is None
    assert step(rows["task-1"]) == ("reconcile", "pm") and step(releases(result)[10])[0] is None


def test_second_pull_request_merged_after_the_cut_stops_the_release(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    accepted_at = fleet.world.server.tasks[1]["accepted_at"]
    merge = fleet.accept_another_attempt()
    # Only the link is new: the task was never reopened.
    fleet.authority.assignments.remove(DONE)
    fleet.world.server.tasks[1]["accepted_at"] = accepted_at
    code, result = host.run(*decision)
    release = releases(result)[10]
    assert code == 2 and merge in release["blocker"] and "accepted again" not in release["blocker"]
    assert step(deliveries(result)["task-1"]) == ("deliver_release", "coordinator") and fleet.target.effects() == []


# -- what counts as delivered --------------------------------------------------------------------


def unlink(fleet):
    fleet.world.server.tasks[1]["external_links"] = []


def foreign_pull_request(fleet):
    link = closed_task(77, "d" * 40, "e" * 40, "elsewhere")["external_links"][0]
    link["metadata_json"]["repo_full_name"] = "acme/other"
    fleet.world.server.tasks[1]["external_links"].append({**link, "url": "https://github.com/acme/other/pull/77"})


def other_merge(fleet):
    """The supervisor state of a delivery that was merged elsewhere."""
    supervisor = load_json(fleet.first.deliveries / "task-1.json")["supervisor"]
    supervisor["operations"]["merge"]["receipt"]["merge_head"] = "e" * 40
    return supervisor


def other_link(fleet, provider="github", **facts):
    """A link that is no merged pull request."""
    link = closed_task(77, "d" * 40, "e" * 40, "other")["external_links"][0]
    fleet.world.server.tasks[1]["external_links"].append({
        **link, "url": "https://example.test/77", "provider": provider, "metadata_json": {**link["metadata_json"], **facts}})


def pull_request_of_another_branch(fleet):
    link = closed_task(77, "d" * 40, "e" * 40, "backport")["external_links"][0]
    link["metadata_json"]["base_ref"] = "maintenance"
    fleet.world.server.tasks[1]["external_links"].append({**link, "url": "https://github.com/acme/other/pull/77"})


@pytest.mark.parametrize("change", [
    lambda f: f.world.server.releases[10].update(task_ids=[2, 3]),
    lambda f: f.world.server.releases[10].update(version="1.2.1"),
    lambda f: f.world.server.releases[10].update(status="canceled"),
    lambda f: f.world.server.releases[10].update(status="building"),
    lambda f: f.world.server.releases[10].update(shipped_at="2026-12-01T00:00:00Z"),
    lambda f: f.world.server.releases.pop(10),
    lambda f: refuse(f, "/releases/10"),
    lambda f: f.world.server.tasks[1]["external_links"][0]["metadata_json"].update(status_refresh_error="GitHub is unavailable"),
    # The release journal still knows the commit of this pull request.
    lambda f: f.world.server.tasks[1]["external_links"][0]["metadata_json"].update(merge_commit_sha=None),
    # The cut already compared this merge with the release commit.
    lambda f: setattr(f.world.provider, "target_contains", lambda *args: pytest.fail("compared again")),
    foreign_pull_request,
    pull_request_of_another_branch,
    unlink,
    lambda f: f.target.fault(target="garbage"),
    lambda f: f.world.server.tasks[1]["external_links"].append({"provider": "github", "url": "x", "metadata_json": None}),
    lambda f: other_link(f, provider="gitlab"),
    lambda f: other_link(f, github_type="issue"),
    lambda f: other_link(f, merged=False),
    lambda f: f.first.task_journal(name="maintenance", base="maintenance", pr={"url": "https://github.com/acme/other/pull/9", "number": 9},
                                   supervisor=other_merge(f)),
], ids=["task-list", "version", "canceled", "building", "shipped-at", "missing", "outage", "refresh-error",
        "no-merge-commit", "no-comparison", "foreign-pull-request", "other-branch", "links-removed", "unreadable-target",
        "link-without-facts", "another-provider", "another-kind", "not-merged", "journal-of-another-branch"])
def test_completed_release_is_history(fleet, change):
    host = fleet.first
    ship(fleet)
    change(fleet)
    status = dict(fleet.world.server.releases.get(10, {}))
    for _ in range(2):
        code, result = host.run()
        assert code == 0 and deliveries(result)["task-1"]["stage"] == "deployed", result
        named = "https://github.com/acme/other/pull/77" in json.dumps(deliveries(result))
        assert named is (change in {foreign_pull_request, pull_request_of_another_branch})
        assert named is ("pull_requests_not_counted" in deliveries(result)["task-1"])
    assert len(fleet.world.server.puts) == 1 and fleet.target.effects() == ALL_HOOKS
    assert fleet.world.server.releases.get(10, {}) == status


def test_changed_plan_of_a_completed_release_is_refused(fleet):
    host = fleet.first
    ship(fleet)
    fleet.plan.write_text(json.dumps({**load_json(fleet.plan), "tag": "1.2.0-final"}))
    code, result = host.run("--plan", fleet.plan)
    release = releases(result)[10]
    assert code == 2 and "different plan" in release["blocker"] and step(release) == ("reconcile", "coordinator")
    assert deliveries(result)["task-1"]["stage"] == "deployed"


def test_task_that_no_plan_lists_stays_outstanding_until_one_does(fleet):
    host = fleet.first
    # The task is merged before the cut, so the release commit holds its work, but the plan does not name it.
    merge = fleet.another_task(4)
    decision = fleet.authorize_deployment_at(host, merge)
    host.task_journal(4, assignment_id=44, run_id=54)
    code, result = host.run(*decision)
    rows = deliveries(result)
    assert code == 2 and rows["task-1"]["stage"] == "deployed" and fleet.target.state()["commit"] == merge
    assert step(rows["task-4"]) == ("deliver_release", "coordinator")
    assert "no release plan" in rows["task-4"]["blocker"].lower() and "lists" in rows["task-4"]["blocker"]
    # The next release only has to name it. Its merge is already deployed.
    fleet.another_release([5], closeout=[4])
    fleet.another_task(5)
    code, result = host.run("--plan", fleet.plans[11])
    assert deliveries(result)["task-4"]["stage"] == "deployed" and step(releases(result)[11])[0] == "authorize_cut"


def test_outstanding_task_names_the_release_that_waits_for_it(fleet):
    host = fleet.first
    host.task_journal()
    # Planned, cut and tagged: the release that lists the task is known in each state.
    for extra in (("--plan", fleet.plan), host.decision("cut"), host.decision("tag", commit=fleet.world.merges[2])):
        code, result = host.run(*extra)
        row = deliveries(result)["task-1"]
        assert "Accepted; no finished release holds it yet" in row["blocker"]
        assert step(row) == ("deliver_release", "coordinator") and "Release 1.2.0 lists the task and is not finished" in row["blocker"]


def test_task_without_a_known_merge_is_never_deployed(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    # Listed for closeout only, accepted without a pull request, and the journal's own attempt was given up.
    fleet.world.server.tasks[3].update(status="closed", displayed_state="closed", is_accepted=True, accepted_at="2026-12-01T10:00:00Z")
    fleet.world.heads[3], fleet.world.merges[3] = "3" * 40, "4" * 40
    host.task_journal(3, stage="pushing", assignment_id=43, run_id=53)
    fleet.run_state("abandoned")
    fleet.authority.runs[53] = {**fleet.authority.runs[51], "id": 53, "assignment_id": 43, "task_id": 3}
    code, result = host.run(*decision)
    row = deliveries(result)["task-3"]
    assert code == 2 and step(row) == ("deliver_release", "coordinator") and "no merged pull request" in row["blocker"].lower()
    assert deliveries(result)["task-1"]["stage"] == "deployed"


def test_acceptance_after_the_ship_waits_for_a_later_release_that_lists_the_task(fleet):
    host = fleet.first
    ship(fleet)
    # Reworked through a commit link only: WorkChord records no new merge.
    fleet.world.server.tasks[1]["accepted_at"] = now()
    other = fleet.another_task(4)
    fleet.another_release([4])
    code, result = host.run(*host.start(11, other))
    row = deliveries(result)["task-1"]
    # A later release holds the merge too, but only one that lists the task settles a new acceptance.
    assert code == 2 and fleet.target.state()["commit"] == other and step(releases(result)[11])[0] is None
    assert step(row) == ("deliver_release", "coordinator") and "accepted again after" in row["blocker"]
    merge = fleet.another_task(5)
    fleet.another_release([5, 1], release=12, version="1.4.0")
    code, result = host.run(*host.start(12, merge))
    assert code == 0 and deliveries(result)["task-1"]["stage"] == "deployed", result


def test_release_that_shipped_before_the_first_acceptance_does_not_matter(fleet):
    host = fleet.first
    ship(fleet)
    # Task 4 was accepted after that release, which never listed it. The next one holds its merge without listing it.
    fleet.another_task(4)
    host.task_journal(4, assignment_id=44, run_id=54)
    merge = fleet.another_task(5)
    fleet.another_release([5])
    fleet.another_release([4], release=12, version="1.4.0")
    host.run(*host.start(11, merge))
    code, result = host.run("--plan", fleet.plans[12])
    assert deliveries(result)["task-4"]["stage"] == "deployed" and step(releases(result)[12])[0] == "authorize_cut", result


@pytest.mark.parametrize("state", ["canceled", "superseded"])
def test_task_canceled_after_its_deployment_needs_no_delivery(fleet, state):
    host = fleet.first
    ship(fleet)
    if state == "superseded":
        fleet.world.server.tasks[1]["accepted_at"] = None
    fleet.task_state("active", displayed=state)
    code, result = host.run()
    assert code == 0 and deliveries(result)["task-1"]["stage"] == "withdrawn", result


def test_one_finished_release_has_to_hold_every_merge(fleet):
    host = fleet.first
    ship(fleet)
    accepted_at = fleet.world.server.tasks[1]["accepted_at"]
    merge = fleet.accept_another_attempt()
    fleet.world.server.tasks[1]["accepted_at"] = accepted_at
    code, result = host.run()
    row = deliveries(result)["task-1"]
    assert code == 2 and step(row) == ("deliver_release", "coordinator") and merge in row["blocker"]
    assert "No finished release holds" in row["blocker"]
    # A plan lists the task and its acceptance is not newer, so any later release with all of its work settles it.
    other = fleet.another_task(4)
    fleet.another_release([4])
    code, result = host.run(*host.start(11, other))
    assert code == 0 and deliveries(result)["task-1"]["stage"] == "superseded", result


def test_merge_that_only_a_journal_records_still_counts(fleet):
    host = fleet.first
    ship(fleet)
    accepted_at = fleet.world.server.tasks[1]["accepted_at"]
    merge = fleet.accept_another_attempt()
    journal_of_another_attempt(fleet, host, merge)
    fleet.world.server.tasks[1].update(accepted_at=accepted_at, external_links=[])
    code, result = host.run()
    assert code == 2 and {step(row) for row in result["deliveries"]} == {("deliver_release", "coordinator")}
    assert all(merge in row["blocker"] for row in result["deliveries"])


def test_merged_pull_request_without_a_known_commit_keeps_the_task_outstanding(fleet):
    host = fleet.first
    ship(fleet)
    accepted_at = fleet.world.server.tasks[1]["accepted_at"]
    fleet.accept_another_attempt()
    task = fleet.world.server.tasks[1]
    task["accepted_at"] = accepted_at
    task["external_links"][-1]["metadata_json"]["merge_commit_sha"] = None
    code, result = host.run()
    row = deliveries(result)["task-1"]
    assert code == 2 and step(row) == ("deliver_release", "coordinator") and task["external_links"][-1]["url"] in row["blocker"]


def test_unproven_merge_is_not_reported_as_deployed_while_the_provider_is_down(fleet):
    host = fleet.first
    ship(fleet)
    accepted_at = fleet.world.server.tasks[1]["accepted_at"]
    merge = fleet.accept_another_attempt()
    fleet.world.server.tasks[1]["accepted_at"] = accepted_at
    for error in (Hold("gh api failed"), subprocess.TimeoutExpired("gh", 60)):
        def unavailable(*args, error=error):
            raise error
        fleet.monkeypatch.setattr(fleet.world.provider, "target_contains", unavailable)
        code, result = host.run()
        row = deliveries(result)["task-1"]
        assert code == 2 and step(row) == ("deliver_release", "coordinator") and merge in row["blocker"]
        assert "GitHub could not confirm" in row["blocker"]


# -- cleanup after the ship ----------------------------------------------------------------------


def with_cleanup(fleet, host, *more):
    """Task 1 owns a local branch in this host's checkout, still at its merged head."""
    git(host.checkout, "branch", "task-a", fleet.world.heads[1])
    plan = load_json(fleet.plan)
    plan["tasks"][0]["resources"] = [{"kind": "local_branch", "name": name} for name in ("task-a", *more)]
    fleet.plan.write_text(json.dumps({**plan, "cleanup": {}}))
    code, result = host.run(*fleet.authorize_deployment(host))
    assert step(releases(result)[10]) == ("authorize_cleanup", "release approver")
    return code, result


def branches(host):
    return git(host.checkout, "branch", "--format=%(refname:short)").split()


@pytest.mark.parametrize("state", ["active", "closed", "canceled"])
def test_pending_cleanup_does_not_make_a_deployed_task_outstanding(fleet, state):
    host = fleet.first
    code, result = with_cleanup(fleet, host)
    assert code == 2 and deliveries(result)["task-1"]["stage"] == "deployed" and deliveries(result)["task-1"]["next_action"] is None
    fleet.world.server.releases[10]["status"] = "canceled"
    # A canceled task can still carry its acceptance.
    fleet.world.server.tasks[1].update(status="closed" if state == "canceled" else state, displayed_state=state,
                                       is_accepted=state == "canceled")
    reads = count_reads(fleet, "/releases/")
    code, result = host.run(*host.decision("cleanup"))
    # The release itself is history already.
    assert reads == []
    # The branch may carry the new work, so it stays until the task is accepted again.
    assert code == 2 and "left active resources in place" in releases(result)[10]["blocker"] and "task-a" in branches(host)
    fleet.accept_another_attempt()
    code, result = host.run()
    assert step(releases(result)[10])[0] is None and "task-a" not in branches(host), result
    assert code == 2 and step(deliveries(result)["task-1"]) == ("deliver_release", "coordinator")


def test_cleanup_after_rework_leaves_a_moved_branch(fleet):
    host = fleet.first
    with_cleanup(fleet, host)
    git(host.checkout, "update-ref", "refs/heads/task-a", fleet.world.merges[2])
    fleet.accept_another_attempt()
    code, result = host.run(*host.decision("cleanup"))
    assert step(releases(result)[10])[0] is None and "task-a" in branches(host), result


def test_replaced_coordinator_removes_nothing(fleet):
    host = fleet.first
    with_cleanup(fleet, host)
    real = iteration_release._inventory

    def replaced(*args):
        fleet.authority.generation, fleet.authority.active = 9, "2" * 32
        return real(*args)

    fleet.monkeypatch.setattr(iteration_release, "_inventory", replaced)
    code, result = host.run(*host.decision("cleanup"))
    assert code == 2 and "no longer the confirmed writer" in releases(result)[10]["blocker"] and "task-a" in branches(host)


# -- the present owner ---------------------------------------------------------------------------


def of_another_pm(fleet, host):
    journal = load_json(host.journal)
    journal["owner"]["actor_id"] = 99
    host.journal.write_text(json.dumps(journal))


def changed_plan(fleet, host):
    fleet.plan.write_text(json.dumps({**load_json(fleet.plan), "tag": "1.2.0-final"}))


def provider_timeout(name):
    def change(fleet, host):
        def unavailable(*args):
            raise subprocess.TimeoutExpired("gh", 60)
        fleet.monkeypatch.setattr(fleet.world.provider, name, unavailable)
    return change


@pytest.mark.parametrize("change,authorized,expected,text", [
    (lambda f, h: refuse(f, "/auth/me", after=1), False, ("reconcile_and_resume", "coordinator"), "HTTP 503"),
    (lambda f, h: refuse(f, "/releases/10"), False, ("reconcile_and_resume", "coordinator"), "HTTP 503"),
    (of_another_pm, False, ("reconcile", "operator"), "PM actor 99"),
    (changed_plan, False, ("reconcile", "coordinator"), "different plan"),
    (provider_timeout("current_base"), True, ("reconcile_and_resume", "coordinator"), "Read unavailable"),
])
def test_hold_names_the_owner_of_its_present_cause(fleet, change, authorized, expected, text):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    assert load_json(host.journal)["next"]["action"] == "authorize_deployment"
    change(fleet, host)
    code, result = host.run(*(("--plan", fleet.plan) if change is changed_plan else decision if authorized else ()))
    release = releases(result)[10]
    assert code == 2 and step(release) == expected and text in release["blocker"], release
    following = load_json(host.journal)["next"]
    if change not in (of_another_pm, changed_plan):
        assert (following["action"], following["owner"]) == expected


@pytest.mark.parametrize("name,stage", [("current_base", "cut"), ("commit_checks", "cut"), ("tag", "tag"),
                                        ("current_base", "tag"), ("target_contains", "tag")])
def test_provider_timeout_at_an_earlier_stage_names_the_coordinator(fleet, name, stage):
    host = fleet.first
    host.task_journal()
    host.run("--plan", fleet.plan, *(host.decision("cut") if stage == "tag" else ()))
    provider_timeout(name)(fleet, host)
    code, result = host.run(*host.decision(stage, **({"commit": fleet.world.merges[2]} if stage == "tag" else {})))
    release = releases(result)[10]
    assert code == 2 and step(release) == ("reconcile_and_resume", "coordinator") and "Read unavailable" in release["blocker"]
    assert "Read unavailable" in load_json(host.journal)["next"]["blocker"]


@pytest.mark.parametrize("error,facts", [
    (lambda path: subprocess.TimeoutExpired(["git", "-C", path, "fetch"], 60), "git -C: no result after 60 seconds"),
    (lambda path: subprocess.CalledProcessError(128, ["gh", "api", path], stderr=f"cannot read {path}"), "gh api: exit code 128"),
    (lambda path: subprocess.CalledProcessError(3, [f"{path}/a tool", path]), "a command: exit code 3"),
    (lambda path: FileNotFoundError(2, "No such file or directory", path), "FileNotFoundError ENOENT"),
    (lambda path: OSError(f"cannot use {path}"), "OSError"),
    (lambda path: httpx.ConnectError(f"no route from {path}"), "ConnectError"),
    (lambda path: httpx.ReadTimeout(path, request=httpx.Request("GET", "http://127.0.0.1:9/api/tasks/1?q=1")), "ReadTimeout at /api/tasks/1"),
])
def test_text_from_outside_is_replaced_by_its_facts(fleet, error, facts):
    host = fleet.first
    decision = fleet.authorize_deployment(host)

    def fails(*args):
        raise error(str(host.checkout))

    with fleet.monkeypatch.context() as patch:
        patch.setattr(fleet.world.provider, "current_base", fails)
        code, result = host.run(*decision)
    expected = f"Read unavailable ({facts}); retry the pass"
    assert code == 2 and releases(result)[10]["blocker"] == expected == load_json(host.journal)["next"]["blocker"]


def test_unreadable_file_is_shown_with_its_path_and_saved_by_its_purpose(fleet):
    host = fleet.first
    fleet.authorize_deployment(host)
    path = host.home / REVIEWS / "approval of (Mona).json"
    path.parent.mkdir()
    path.write_text("[]")
    real = iteration_release.load_json

    def damaged(name, *purpose):
        # The prerequisites read the decision first. It is damaged before the release reads it again.
        if name == path:
            path.write_text("{")
        return real(name, *purpose)

    path.write_text(host.decision("deployment", commit=fleet.world.merges[2], attempt=1)[1].read_text())
    fleet.monkeypatch.setattr(iteration_release, "load_json", damaged)
    code, result = host.run("--decision", path)
    assert code == 2 and releases(result)[10]["blocker"] == f"Cannot read JSON input {path}"
    assert load_json(host.journal)["next"]["blocker"] == "Cannot read a decision (JSONDecodeError)"


@pytest.mark.parametrize("cause", ["server route", "pull request", "branch", "check"])
def test_own_text_is_saved_and_shown_without_a_change(fleet, cause):
    """A route, an address, a branch and a check name can look like a path and are none of this host."""
    host, server = fleet.first, fleet.world.server
    host.task_journal()
    plan = load_json(fleet.plan)
    if cause == "server route":
        refuse(fleet, "/tasks/2")
        expected = "WorkChord GET tasks/2 refused with HTTP 503; reconcile and resume"
    elif cause == "pull request":
        server.tasks[2]["external_links"][0]["metadata_json"]["base_ref"] = "release/(old), 'x'"
        expected = ("Task 2 has a merged pull request WorkChord did not observe on the release target: "
                    "https://github.com/acme/delivery/pull/2. Remove this link from the task and record the task's acceptance again")
    elif cause == "branch":
        plan["tasks"][0]["resources"] = [{"kind": "remote_branch", "name": "feature/(old)/a,b"}]
        plan["cleanup"] = {"remote": "origin"}
        expected = "Remote branch feature/(old)/a,b is not task 1's published branch"
    else:
        plan["required_ci_checks"] = ["CI (sqlite) /opt/checks, part 'a'"]
        expected = (f"Final CI on main at {fleet.world.merges[2]} is pending or missing (CI (sqlite) /opt/checks, part 'a'); "
                    "resume when it passes")
    fleet.plan.write_text(json.dumps(plan))
    code, result = host.run("--plan", fleet.plan, *host.decision("cut"))
    assert code == 2 and releases(result)[10]["blocker"] == expected == load_json(host.journal)["next"]["blocker"], result


@pytest.mark.parametrize("state", ["reopened", "canceled", "accepted again"])
def test_finished_release_does_not_follow_a_task_without_a_journal(fleet, state):
    host, server = fleet.first, fleet.world.server
    ship(fleet)
    # Task 2 is in the plan of the finished release, and no journal of it is on this host.
    if state == "accepted again":
        server.tasks[2]["accepted_at"] = now()
    else:
        status = "active" if state == "reopened" else "canceled"
        server.tasks[2].update(status=status, displayed_state=status, is_accepted=False, accepted_at=None)
    code, result = host.run()
    assert code == 0 and list(deliveries(result)) == ["task-1"] and step(releases(result)[10]) == (None, None)
    assert "task 2" not in json.dumps(result).lower()
    # A later release follows it only when its plan names it in `tasks`.
    merge = fleet.another_task(4)
    fleet.another_release([4], closeout=[2])
    code, result = host.run(*host.start(11, merge))
    assert code == 0 and releases(result)[11]["shipped"], result
    merge = fleet.another_task(5)
    fleet.another_release([5, 2], release=12, version="1.4.0")
    code, result = host.run("--plan", fleet.plans[12], *host.decision("cut", 12))
    held = releases(result)[12]
    assert code == 2
    if state == "accepted again":
        assert step(held) == ("authorize_tag", "release approver")
    else:
        assert step(held) == ("reconcile", "pm") and "task 2" in held["blocker"].lower(), held


@pytest.mark.parametrize("listed", ["tasks", "closeout_tasks"])
def test_unfinished_release_holds_for_a_reopened_task_only_under_tasks(fleet, listed):
    host, server = fleet.first, fleet.world.server
    ship(fleet)
    merge = fleet.another_task(4)
    fleet.another_release([4, 2] if listed == "tasks" else [4], closeout=[] if listed == "tasks" else [2])
    decision = host.start(11, merge)
    server.tasks[2].update(status="active", displayed_state="active", is_accepted=False, accepted_at=None)
    link, = closed_task(77, "7" * 40, "8" * 40, "elsewhere")["external_links"]
    link["metadata_json"]["base_ref"] = "another-branch"
    server.tasks[2]["external_links"].append(link)
    effects = fleet.target.effects()
    code, result = host.run(*decision)
    if listed == "tasks":
        assert code == 2 and step(releases(result)[11]) == ("reconcile", "pm") and fleet.target.effects() == effects
        server.tasks[2].update(status="closed", displayed_state="closed", is_accepted=True, accepted_at=now())
        code, result = host.run()
        assert code == 2 and link["url"] in releases(result)[11]["blocker"] and fleet.target.effects() == effects
    else:
        assert code == 0 and releases(result)[11]["shipped"], result


def test_decision_that_does_not_fit_names_the_release_approver(fleet):
    host = fleet.first
    commit = fleet.world.merges[2]
    decision = fleet.authorize_deployment(host)
    for change in ({"plan_sha256": "0" * 64}, {"commit": "1" * 40}, {"attempt": 2}):
        path = host.home / "unfit.json"
        path.write_text(json.dumps({**load_json(decision[1]), **change}))
        code, result = host.run("--decision", path)
        assert code == 2 and step(releases(result)[10]) == ("authorize_deployment", "release approver"), (change, result)
        assert fleet.target.effects() == []
    code, result = host.run(*decision)
    assert code == 0 and fleet.target.state()["commit"] == commit


@pytest.mark.parametrize("cause", ["failed", "unproven"])
def test_attempt_that_needs_another_decision_names_the_release_approver(fleet, cause):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    if cause == "failed":
        fleet.target.fault(maintenance="corrupt")
        code, result = host.run(*decision)
    else:
        interrupt(fleet, host, "maintenance", decision, before=True)
        fleet.target.set(idle=False)
        code, result = host.run()
    for _ in range(2):
        release = releases(result)[10]
        assert code == 2 and step(release) == ("authorize_deployment", "release approver") and "attempt 2" in release["blocker"]
        code, result = host.run()


# -- reopened, canceled and shipped by somebody else ---------------------------------------------


def interrupt(fleet, host, name, decision, *, before=False):
    real = subprocess.run

    def dies(argv, **kwargs):
        if argv[-1] != name:
            return real(argv, **kwargs)
        if not before:
            real(argv, **kwargs)
        raise Killed

    with fleet.monkeypatch.context() as patch:
        patch.setattr(iteration_release.subprocess, "run", dies)
        with pytest.raises(Killed):
            host.run(*decision)


@pytest.mark.parametrize("packet,action", [
    ({"stage": "unknown"}, "authorize_tag"), ({"plan_sha256": "0" * 64}, "authorize_deployment"), ({"decided_by": " "}, "authorize_deployment")])
def test_decision_that_does_not_belong_to_the_plan_names_the_stage_to_authorize(fleet, packet, action):
    host = fleet.first
    host.task_journal()
    host.run("--plan", fleet.plan, *host.decision("cut"))
    _, path = host.decision("deployment", commit=fleet.world.merges[2], attempt=1)
    path.write_text(json.dumps({**load_json(path), **packet}))
    code, result = host.run("--decision", path)
    assert code == 2 and step(releases(result)[10]) == (action, "release approver"), result


@pytest.mark.parametrize("decided", [False, True])
@pytest.mark.parametrize("change,owner", [
    (lambda f: f.task_state("active"), "pm"),
    (lambda f: f.task_state("active", displayed="canceled"), "pm"),
    (lambda f: f.task_state("closed", displayed="superseded", accepted=True), "pm"),
    (lambda f: f.world.server.releases[10].update(status="canceled"), "pm"),
    (lambda f: f.world.server.tasks[2].update(displayed_state="canceled"), "pm"),
    # Task 2 has no record of an acceptance on this host, so it is unfinished work, not reopened work.
    (lambda f: f.world.server.tasks[2].update(status="active", displayed_state="active", is_accepted=False), "coordinator"),
    (lambda f: f.world.server.tasks[2].update(status="resolved", displayed_state="resolved"), "coordinator"),
    (lambda f: f.world.server.tasks[2].update(accepted_at=None), "coordinator"),
], ids=["reopened", "canceled", "replaced", "release-canceled", "other-task-canceled", "never-accepted", "not-closed", "no-time"])
def test_withdrawn_work_before_the_cut_goes_to_the_pm(fleet, change, owner, decided):
    host = fleet.first
    host.task_journal()
    change(fleet)
    code, result = host.run("--plan", fleet.plan, *(host.decision("cut") if decided else ()))
    release = releases(result)[10]
    expected = ("reconcile", "pm") if owner == "pm" else ("reconcile_and_resume", "coordinator") if decided else (
        "authorize_cut", "release approver")
    assert code == 2 and step(release) == expected and "cut" not in load_json(host.journal)["stages"], release
    assert "reopened" not in release["blocker"] or owner == "pm"


@pytest.mark.parametrize("facts", [{"repo_full_name": "acme/other"}, {"base_ref": "maintenance"},
                                   {"status_refresh_error": "GitHub returned 503"}])
def test_pull_request_that_was_not_observed_on_the_target_holds_the_cut_for_the_pm(fleet, facts):
    host = fleet.first
    links, url = fleet.world.server.tasks[1]["external_links"], "https://github.com/acme/other/pull/77"
    links.append({**links[0], "url": url, "metadata_json": {**links[0]["metadata_json"], **facts}})
    host.task_journal()
    created = dict(fleet.world.provider.created)
    code, result = host.run("--plan", fleet.plan, *host.decision("cut"))
    release = releases(result)[10]
    assert code == 2 and step(release) == ("reconcile", "pm") and url in release["blocker"], release
    assert "cut" not in load_json(host.journal)["stages"] and fleet.world.provider.created == created
    links.pop()
    code, result = host.run()
    assert step(releases(result)[10]) == ("authorize_tag", "release approver")


def test_files_that_prove_no_acceptance_do_not_make_a_task_reopened(fleet):
    host = fleet.first
    host.task_journal()
    host.task_journal(2, name="open", stage="pushing", assignment_id=42, run_id=52)
    fleet.authority.runs[52] = {"id": 52, "task_id": 2, "actor_id": 16, "assignment_id": 42, "status": "running", "model": "m",
                                "tool_name": "desk", "harness_sessions": []}
    for name, content in {"plan": {"plan": None}, "review": {"candidate": {}}, "list": {"plan": {
            "instance": "http://127.0.0.1:9/api", "project_id": 9, "repository": "acme/demo"}, "stages": []}}.items():
        (host.deliveries / f"{name}.json").write_text(json.dumps(content))
    fleet.world.server.tasks[2].update(status="active", displayed_state="active", is_accepted=False)
    code, result = host.run("--plan", fleet.plan, *host.decision("cut"))
    release = releases(result)[10]
    assert code == 2 and step(release) == ("reconcile_and_resume", "coordinator") and "not accepted and closed" in release["blocker"]


def test_next_step_of_a_finished_release_is_empty(fleet):
    host = fleet.first
    ship(fleet)
    # A coordinator that died right after the ship left the step of an earlier pass.
    host.journal.write_text(json.dumps({**load_json(host.journal), "next": {"owner": "coordinator", "action": "x", "blocker": "x"}}))
    assert host.run()[0] == 0 and load_json(host.journal)["next"] is None


def test_acceptance_recorded_by_an_earlier_cut_makes_an_open_task_reopened(fleet):
    host = fleet.first
    ship(fleet)
    fleet.world.server.tasks[2].update(status="active", displayed_state="active", is_accepted=False)
    fleet.another_release([2])
    code, result = host.run("--plan", fleet.plans[11])
    assert step(releases(result)[11]) == ("reconcile", "pm") and "Task 2 was reopened" in releases(result)[11]["blocker"]
    # That cut says nothing about a task it did not list.
    fleet.another_task(4)
    fleet.world.server.tasks[4].update(status="active", displayed_state="active", is_accepted=False)
    fleet.another_release([4], release=12, version="1.4.0")
    code, result = host.run("--plan", fleet.plans[12], *host.decision("cut", 12))
    assert step(releases(result)[12]) == ("reconcile_and_resume", "coordinator")


def test_shipped_status_that_a_person_took_back_is_not_overwritten(fleet):
    host = fleet.first
    fleet.plan.write_text(json.dumps({**load_json(fleet.plan), "ship_at": "tag"}))
    decision = fleet.authorize_deployment(host)
    server = fleet.world.server
    assert server.releases[10]["status"] == "shipped" and len(server.puts) == 1
    server.releases[10]["status"] = "building"
    for _ in range(2):
        code, result = host.run(*decision)
        release = releases(result)[10]
        assert code == 2 and step(release) == ("reconcile", "pm") and "building" in release["blocker"]
        assert server.releases[10]["status"] == "building" and len(server.puts) == 1 and fleet.target.effects() == []
    # The PM ships it again, at another time. That time stays.
    server.releases[10].update(status="shipped", shipped_at="2026-12-01T16:30:00Z")
    code, result = host.run()
    assert code == 0 and len(server.puts) == 1 and fleet.target.effects() == ALL_HOOKS
    assert server.releases[10]["shipped_at"] == "2026-12-01T16:30:00Z"


def test_release_shipped_by_the_github_webhook_holds_until_the_pm_reopens_it(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    server = fleet.world.server
    # What WorkChord stores when GitHub announces the published release.
    server.releases[10].update(status="shipped", shipped_at="2026-12-01T16:30:00Z")
    for _ in range(2):
        code, result = host.run(*decision)
        release = releases(result)[10]
        assert code == 2 and step(release) == ("reconcile", "pm") and "webhook" in release["blocker"], release
        assert release["shipped"] is None and step(deliveries(result)["task-1"]) == ("deliver_release", "coordinator")
        assert fleet.target.effects() == [] and server.puts == []
    # The way out: the PM sets the release back to building.
    server.releases[10]["status"] = "building"
    code, result = host.run()
    assert code == 0 and fleet.target.effects() == ALL_HOOKS and len(server.puts) == 1
    assert server.releases[10]["shipped_at"] != "2026-12-01T16:30:00Z"
    assert host.run()[0] == 0 and fleet.target.effects() == ALL_HOOKS and len(server.puts) == 1


# -- several releases ----------------------------------------------------------------------------


def newer_release_deployed(fleet, host):
    merge = fleet.another_task(4)
    fleet.another_release([4])
    # The plan of one release does not touch another one.
    code, result = host.run("--plan", fleet.plans[11])
    assert "different plan" not in json.dumps(result) and step(releases(result)[10]) == ("authorize_deployment", "release approver")
    host.run(*host.start(11, merge))
    assert fleet.target.state()["commit"] == merge
    return merge


def test_older_release_never_replaces_a_newer_build(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    merge = newer_release_deployed(fleet, host)
    effects = fleet.target.effects()
    for _ in range(2):
        code, result = host.run(*decision)
        release = releases(result)[10]
        assert code == 2 and step(release) == ("reconcile", "release approver"), release
        assert "newer" in release["blocker"] and "withdraw" in release["blocker"].lower() and release["version"] == "1.2.0"
        # The newer release holds the merge, and the older plan lists the task.
        assert deliveries(result)["task-1"]["stage"] == "deployed"
        assert fleet.target.state()["commit"] == merge and fleet.target.effects() == effects
    withdraw(host, 10)
    code, result = host.run()
    row = deliveries(result)["task-1"]
    assert code == 2 and "no release plan" in row["blocker"].lower()


@pytest.mark.parametrize("ended", ["failed", "maintenance", "deploy"])
def test_older_release_that_had_already_started_never_replaces_a_newer_build(fleet, ended):
    host, commit = fleet.first, fleet.world.merges[2]
    decision = fleet.authorize_deployment(host)
    if ended == "failed":
        fleet.target.fault(maintenance="exit")
        host.run(*decision)
        fleet.target.fault()
    else:
        interrupt(fleet, host, ended, decision, before=True)
    # Another coordinator brings a newer build to the target meanwhile.
    merge = fleet.another_task(4)
    fleet.target.set(commit=merge, version="1.3.0", deployment_id="d" * 64)
    effects = fleet.target.effects()
    for extra in ((), host.decision("deployment", commit=commit, attempt=2), ()):
        code, result = host.run(*extra)
        assert code == 2 and step(releases(result)[10])[1] == "release approver", result
        assert fleet.target.state()["commit"] == merge and fleet.target.effects() == effects
    assert "newer" in releases(result)[10]["blocker"]


@pytest.mark.parametrize("answer", ["unknown", "timeout"])
def test_target_commit_that_github_does_not_know_is_uncertain(fleet, answer):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    fleet.target.set(commit="c" * 40, version="0.0.1")
    if answer == "timeout":
        real = fleet.world.provider.target_contains

        def target_contains(repository, commit, other):
            if other == "c" * 40:
                raise subprocess.TimeoutExpired("gh", 60)
            return real(repository, commit, other)

        fleet.monkeypatch.setattr(fleet.world.provider, "target_contains", target_contains)
    code, result = host.run(*decision)
    release = releases(result)[10]
    assert code == 2 and "uncertain" in release["blocker"] and "c" * 40 in release["blocker"] and fleet.target.effects() == []


def test_target_on_another_line_of_development_is_replaced(fleet):
    host, repo = fleet.first, fleet.world.repo
    decision = fleet.authorize_deployment(host)
    git(repo, "checkout", "-q", "-b", "hotfix", fleet.target.old)
    hotfix = commit(repo, "hotfix.txt")
    git(repo, "push", "-q", "origin", "hotfix")
    git(repo, "checkout", "-q", "main")
    fleet.target.set(commit=hotfix, version="1.1.1")
    code, result = host.run(*decision)
    assert code == 0 and fleet.target.effects() == ALL_HOOKS, result
    assert releases(result)[10]["deployment"]["rollback"]["commit"] == hotfix


def test_hook_of_one_release_blocks_every_release_for_the_same_target(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    interrupt(fleet, host, "maintenance", decision, before=True)
    merge = fleet.another_task(4)
    fleet.another_release([4])
    lock, = host.deliveries.glob("*.hooks.lock")
    with lock.open("ab") as orphan:
        fcntl.flock(orphan, fcntl.LOCK_EX)
        code, result = host.run(*host.start(11, merge))
        assert all("still running on this host" in row["blocker"] for row in result["releases"]), result
        assert code == 2 and fleet.target.effects() == [] and fleet.target.state()["idle"] is True


# -- the documented ways out ---------------------------------------------------------------------


def withdraw(host, release):
    """Move the release journal, and its evidence directory when a hook has run, out of the deliveries directory."""
    kept = host.home / f"withdrawn-{release}"
    kept.mkdir()
    for name in (f"release-{release}.json", f"release-{release}.json.evidence"):
        if (host.deliveries / name).exists():
            (host.deliveries / name).rename(kept / name)
    return kept


def test_release_is_cut_again_after_a_hook_has_run(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    interrupt(fleet, host, "maintenance", decision)
    merge = fleet.accept_another_attempt()
    code, result = host.run()
    assert code == 2 and "cut the release again" in releases(result)[10]["blocker"]
    kept = withdraw(host, 10)
    # The old tag exists, so the release gets a new version.
    fleet.world.server.releases[10]["version"] = "1.2.1"
    fleet.plan.write_text(json.dumps({**load_json(fleet.plan), "version": "1.2.1", "tag": "1.2.1"}))
    host.run("--plan", fleet.plan, *host.decision("cut"), *host.decision("tag", commit=merge))
    code, result = host.run(*host.decision("deployment", commit=merge, attempt=1))
    assert code == 0 and fleet.target.state()["commit"] == merge, result
    assert fleet.target.effects() == ["maintenance", *ALL_HOOKS]
    assert (kept / "release-10.json.evidence" / "deployment-1-maintenance.json").exists()


def test_canceled_release_is_withdrawn_and_the_next_one_delivers_its_task(fleet):
    host = fleet.first
    interrupt(fleet, host, "maintenance", fleet.authorize_deployment(host))
    fleet.world.server.releases[10]["status"] = "canceled"
    code, result = host.run()
    assert code == 2 and step(releases(result)[10]) == ("reconcile", "pm")
    withdraw(host, 10)
    merge = fleet.another_task(4)
    fleet.another_release([1, 4])
    code, result = host.run(*host.start(11, merge))
    assert code == 0 and list(releases(result)) == [11] and deliveries(result)["task-1"]["stage"] == "deployed", result


def test_second_release_with_the_same_commit_goes_on_after_a_new_commit(fleet):
    host = fleet.first
    ship(fleet)
    fleet.another_release([2])
    decision = host.start(11, fleet.world.merges[2])
    code, result = host.run(*decision)
    assert code == 2 and "already runs the release commit" in releases(result)[11]["blocker"]
    withdraw(host, 11)
    head = commit(fleet.world.repo, "notes.md")
    git(fleet.world.repo, "push", "-q", "origin", "main")
    fleet.world.provider.checks[head] = fleet.world.provider.checks[fleet.world.merges[2]]
    fleet.world.server.releases[11]["version"] = "1.3.1"
    fleet.plans[11].write_text(json.dumps({**load_json(fleet.plans[11]), "version": "1.3.1", "tag": "1.3.1"}))
    code, result = host.run(*host.start(11, head))
    assert code == 0 and fleet.target.state()["commit"] == head, result


FOREIGN = [{"instance": "https://other.example.test/api"}, {"project_id": 8}, {"repository": "acme/other"}]


@pytest.mark.parametrize("foreign", FOREIGN, ids=lambda value: next(iter(value)))
def test_finished_release_of_another_scope_is_named_and_proves_nothing(fleet, foreign):
    host = fleet.first
    ship(fleet)
    journal = load_json(host.journal)
    journal["plan"].update(foreign)
    host.journal.write_text(json.dumps(journal))
    stored = host.journal.read_bytes()
    code, result = host.run()
    release = releases(result)[10]
    assert code == 2 and "belongs to another project, repository or WorkChord instance" in release["blocker"]
    assert (release["journal"], step(release)) == ("release-10.json", ("reconcile", "operator"))
    assert step(deliveries(result)["task-1"]) == ("deliver_release", "coordinator") and host.journal.read_bytes() == stored
    # Not deployed yet, it is a missing prerequisite of the whole pass.
    host.journal.write_text(json.dumps({**journal, "stages": {}}))
    code, result = host.run()
    blocked, = (row for row in result["checks"] if row["status"] == "blocked")
    assert (code, blocked["check"], blocked["owner"]) == (2, "release-10.json: scope", "operator")
    assert "Move it out of the deliveries directory" in blocked["reason"]
    host.journal.write_bytes(stored)
    # This instance has a release with the same id. The foreign journal neither hides nor replaces it.
    host.journal.rename(host.deliveries / "elsewhere.json")
    fleet.world.server.releases[10].update(status="building", shipped_at=None)
    code, result = host.run("--plan", fleet.plan)
    rows = {row["journal"]: row for row in result["releases"]}
    assert step(rows["release-10.json"]) == ("authorize_cut", "release approver")
    assert step(rows["elsewhere.json"]) == ("reconcile", "operator")
    code, result = host.run()
    assert len(result["releases"]) == 2 and (host.deliveries / "elsewhere.json").read_bytes() == stored


@pytest.mark.parametrize("foreign", FOREIGN, ids=lambda value: next(iter(value)))
def test_delivery_journal_of_another_scope_counts_for_nothing(fleet, foreign):
    host = fleet.first
    host.task_journal(2, name="elsewhere", **foreign)
    record = load_json(host.deliveries / "elsewhere.json")
    record["supervisor"]["operations"]["merge"]["receipt"]["merge_head"] = "e" * 40
    (host.deliveries / "elsewhere.json").write_text(json.dumps(record))
    # Task 2 was never accepted here, so the foreign acceptance does not make it reopened work.
    fleet.world.server.tasks[2].update(status="active", displayed_state="active", is_accepted=False)
    host.task_journal()
    code, result = host.run("--plan", fleet.plan, *host.decision("cut"))
    assert step(releases(result)[10]) == ("reconcile_and_resume", "coordinator") and "reopened" not in releases(result)[10]["blocker"]
    fleet.world.server.tasks[2].update(status="closed", displayed_state="closed", is_accepted=True)
    host.task_journal(2)
    host.run(*host.decision("tag", commit=fleet.world.merges[2]))
    code, result = host.run(*host.decision("deployment", commit=fleet.world.merges[2], attempt=1))
    rows = deliveries(result)
    # Its merge does not keep the delivered task outstanding.
    assert code == 2 and {rows["task-1"]["stage"], rows["task-2"]["stage"]} == {"deployed"}, result
    assert step(rows["elsewhere"]) == ("reconcile", "operator") and "belongs to another" in rows["elsewhere"]["blocker"]


def correct_hook(host):
    """Change the approved hook file, as a correction of the hook itself does."""
    path = host.hook
    approved = path.read_text()
    path.write_text(approved + "# corrected\n")
    return path, approved


@pytest.mark.parametrize("change", ["corrected", "gone", "variable"])
def test_unfinished_release_whose_hooks_are_not_ready_stops_the_whole_pass(fleet, change):
    host = fleet.first
    fleet.target.fault(maintenance="leak")
    decision = fleet.authorize_deployment(host)
    interrupt(fleet, host, "maintenance", decision)
    host.task_journal(2, name="unrelated")
    path, approved = correct_hook(host)
    if change == "gone":
        path.unlink()
    elif change == "variable":
        path.write_text(approved)
        fleet.monkeypatch.delenv("TARGET_PASSWORD")
    files = {name: name.read_bytes() for name in host.deliveries.rglob("*") if name.is_file()}
    fleet.authority.writes.clear()
    for extra in ((), ("--check",)):
        code, result = host.run(*extra)
        blocked = [row for row in result["checks"] if row["status"] == "blocked"]
        # Unrelated deliveries wait as well, and the output of the interrupted hook is not cleaned.
        assert code == 2 and result["reason"] == "missing_prerequisites" and "deliveries" not in result
        assert blocked and all(row["check"].startswith("release-10.json: ") and row["owner"] == "host owner" for row in blocked)
        assert change == "variable" or all("withdraw the release" in row["reason"] for row in blocked)
        assert {name: name.read_bytes() for name in files} == files and fleet.authority.writes == []
    # The first way out: what the plan approved is there again.
    path.write_text(approved)
    path.chmod(0o755)
    fleet.monkeypatch.setenv("TARGET_PASSWORD", SECRET)
    code, result = host.run()
    assert code == 0 and fleet.target.effects() == ALL_HOOKS, result


def test_deployed_release_needs_no_hooks_on_the_host(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    real = fleet.authority.handler
    with fleet.monkeypatch.context() as patch:
        patch.setattr(fleet.authority, "handler", lambda request: httpx.Response(503, json={}) if request.method == "PUT" else real(request))
        code, result = host.run(*decision)
    assert code == 2 and not releases(result)[10]["shipped"]
    path, _ = correct_hook(host)
    path.unlink()
    code, result = host.run()
    assert code == 0 and len(fleet.world.server.puts) == 1 and deliveries(result)["task-1"]["stage"] == "deployed", result


@pytest.mark.parametrize("ship_at", ["deployment", "tag"])
@pytest.mark.parametrize("failed", ["maintenance", "acceptance"])
def test_release_whose_hook_needed_a_correction_is_withdrawn_and_cut_again(fleet, ship_at, failed):
    host, server = fleet.first, fleet.world.server
    fleet.plan.write_text(json.dumps({**load_json(fleet.plan), "ship_at": ship_at}))
    fleet.target.fault(**{failed: "exit"})
    code, result = host.run(*fleet.authorize_deployment(host))
    assert step(releases(result)[10]) == ("authorize_deployment", "release approver")
    assert server.releases[10]["status"] == ("shipped" if ship_at == "tag" else "building")
    path, _ = correct_hook(host)
    fleet.target.fault()
    # A decision for the next attempt does not help: the plan approves the old file.
    commit = fleet.world.merges[2]
    code, result = host.run(*host.decision("deployment", commit=commit, attempt=2))
    assert result["reason"] == "missing_prerequisites"
    # The second way out, without another pass: withdraw, open the release again and cut it with a new plan.
    withdraw(host, 10)
    server.releases[10].update(status="building", version="1.2.1")
    if failed == "acceptance":
        # The target already runs this commit, so the new release needs a new one.
        commit = fleet.another_task(4)
        server.releases[10]["task_ids"] = [1, 2, 3, 4]
    plan = load_json(fleet.plan)
    plan.update(version="1.2.1", tag="1.2.1", tasks=[*plan["tasks"], *([{"task_id": 4}] if failed == "acceptance" else [])])
    for hook in plan["deployment"]["hooks"].values():
        hook["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    fleet.plan.write_text(json.dumps(plan))
    host.run("--plan", fleet.plan, *host.decision("cut"), *host.decision("tag", commit=commit))
    code, result = host.run(*host.decision("deployment", commit=commit, attempt=1))
    assert code == 0 and fleet.target.state()["version"] == "1.2.1" and server.releases[10]["status"] == "shipped", result
    assert deliveries(result)["task-1"]["stage"] == "deployed" and len(server.puts) == (2 if ship_at == "tag" else 1)


def test_copy_of_a_release_journal_of_another_kind_proves_nothing(fleet):
    host = fleet.first
    ship(fleet)
    journal = load_json(host.journal)
    host.journal.rename(host.home / "kept.json")
    (host.deliveries / "copy.json").write_text(json.dumps({**journal, "kind": "release-archive"}))
    code, result = host.run()
    assert code == 2 and result["releases"] == [] and "No release plan" in deliveries(result)["task-1"]["blocker"]


def test_file_that_is_damaged_during_the_pass_does_not_end_it(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    real = subprocess.run

    def run(argv, **kwargs):
        if argv[-1] == "acceptance":
            (host.deliveries / "late.json").write_text("{")
        return real(argv, **kwargs)

    with fleet.monkeypatch.context() as patch:
        patch.setattr(iteration_release.subprocess, "run", run)
        code, result = host.run(*decision)
    assert code == 0 and deliveries(result)["task-1"]["stage"] == "deployed"
    code, result = host.run()
    assert {row["check"] for row in result["checks"] if row["status"] == "blocked"} == {"journal: late.json"}


def test_host_error_at_a_release_journal_is_a_hold_of_that_release(fleet):
    host = fleet.first
    fleet.authorize_deployment(host)
    real = iteration_publish._journal_lock

    def lock(path):
        if path.name == "release-10.json":
            raise OSError("no space")
        return real(path)

    fleet.monkeypatch.setattr(iteration_publish, "_journal_lock", lock)
    code, result = host.run()
    assert code == 2 and step(releases(result)[10]) == ("reconcile_and_resume", "coordinator")
    assert "Read unavailable" in releases(result)[10]["blocker"] and "task-1" in deliveries(result)


def test_host_error_while_a_deployed_task_is_read_again_is_a_hold_of_that_task(fleet):
    host = fleet.first
    ship(fleet)
    real, reads = iteration_release.ReleaseWorkChord.get, []

    def get(client, path, params=None):
        if path == "tasks/1":
            reads.append(path)
            if len(reads) > 1:
                raise OSError("too many open files")
        return real(client, path, params)

    fleet.monkeypatch.setattr(iteration_release.ReleaseWorkChord, "get", get)
    code, result = host.run()
    assert code == 2 and step(deliveries(result)["task-1"]) == ("reconcile", "coordinator"), result


def test_recorded_decision_survives_a_coordinator_that_dies_before_its_first_read(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)

    def dies(ctx):
        raise Killed

    with fleet.monkeypatch.context() as patch:
        patch.setattr(iteration_release, "_capabilities", dies)
        with pytest.raises(Killed):
            host.run(*decision)
    code, result = host.run()
    assert code == 0 and fleet.target.effects() == ALL_HOOKS, result


def test_task_reopened_during_the_cleanup_keeps_its_remaining_resources(fleet):
    host = fleet.first
    git(host.checkout, "branch", "task-a-copy", fleet.world.heads[1])
    with_cleanup(fleet, host, "task-a-copy")
    real = iteration_release.LocalGit.delete_branch

    def delete(git_adapter, name, expected):
        real(git_adapter, name, expected)
        fleet.task_state("active")

    fleet.monkeypatch.setattr(iteration_release.LocalGit, "delete_branch", delete)
    code, result = host.run(*host.decision("cleanup"))
    assert code == 2 and "left active resources in place: local_branch task-a-copy" in releases(result)[10]["blocker"], result
    assert "task-a-copy" in branches(host) and "task-a" not in branches(host)


def test_two_journals_of_one_release_are_not_guessed_between(fleet):
    host = fleet.first
    fleet.authorize_deployment(host)
    (host.deliveries / "old-release.json").write_bytes(host.journal.read_bytes())
    fleet.authority.writes.clear()
    code, result = host.run()
    blocked = [row for row in result["checks"] if row["status"] == "blocked"]
    assert code == 2 and "release-10.json" in json.dumps(blocked) and "old-release.json" in json.dumps(blocked)
    assert fleet.authority.writes == []


@pytest.mark.parametrize("answer,expected", [
    (httpx.Response(503, json={}), ("reconcile", "coordinator")), (httpx.Response(200, json=[]), ("reconcile", "operator"))])
def test_task_that_cannot_be_read_again_is_not_shown_as_deployed(fleet, answer, expected):
    host = fleet.first
    ship(fleet)
    real, reads = fleet.authority.handler, []

    def handler(request):
        if request.url.path.endswith("/tasks/1"):
            reads.append(request)
            # The first read decides the route, the second one the deployment.
            if len(reads) > 1:
                return answer
        return real(request)

    fleet.monkeypatch.setattr(fleet.authority, "handler", handler)
    code, result = host.run()
    assert code == 2 and step(deliveries(result)["task-1"]) == expected and deliveries(result)["task-1"]["stage"] != "deployed"


def test_unconfirmed_merge_of_a_deployed_task_stays_the_next_step(fleet):
    host = fleet.first
    ship(fleet)
    path = host.deliveries / "task-1.json"
    record = load_json(path)
    del record["supervisor"]["operations"]["merge"]
    path.write_text(json.dumps(record))

    def unanswered(*args):
        raise subprocess.TimeoutExpired("gh", 60)

    fleet.world.provider.pull_request_for_merge = unanswered
    code, result = host.run()
    row = deliveries(result)["task-1"]
    assert code == 2 and row["stage"] == "accepted" and step(row) == ("retry_readback", "coordinator"), row


def test_release_answer_of_another_shape_goes_to_the_operator(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    real = fleet.authority.handler
    fleet.monkeypatch.setattr(fleet.authority, "handler", lambda request: httpx.Response(200, json=[])
                              if request.url.path.endswith("/releases/10") else real(request))
    code, result = host.run(*decision)
    assert code == 2 and step(releases(result)[10]) == ("reconcile", "operator") and fleet.target.effects() == []
    # What is known of the release is shown beside the hold.
    assert load_json(host.journal)["next"]["owner"] == "operator" and releases(result)[10]["version"] == "1.2.0"


def test_damaged_part_of_a_release_journal_is_named(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    host.run(*decision)
    journal = load_json(host.journal)
    del journal["operations"]["deployment-1"]["intent"]
    host.journal.write_text(json.dumps(journal))
    code, result = host.run()
    assert code == 2 and step(releases(result)[10]) == ("reconcile", "operator") and "unexpected form" in releases(result)[10]["blocker"]


@pytest.mark.parametrize("status,displayed,accepted", [("active", "active", False), ("closed", "closed", False), ("closed", "canceled", True)])
def test_long_deployment_reports_the_task_as_it_is_afterwards(fleet, status, displayed, accepted):
    host = fleet.first
    decision = two_tasks(fleet, host)
    server = fleet.world.server
    real = server.handler

    def handler(request):
        response = real(request)
        if request.method == "PUT":
            server.tasks[2].update(status=status, displayed_state=displayed, is_accepted=accepted)
        return response

    fleet.monkeypatch.setattr(server, "handler", handler)
    code, result = host.run(*decision)
    rows = deliveries(result)
    assert code == 2 and rows["task-1"]["stage"] == "deployed" and step(rows["task-2"]) == ("reconcile", "pm"), result
