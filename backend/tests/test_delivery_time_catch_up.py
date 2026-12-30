"""What catch-up reads from GitHub for the elapsed times: whole answers, a bound, and a name for what stays unread."""

import json
import logging

import httpx
import pytest

from app.models.project import Project
from app.models.release import Release
from app.services import delivery_time_github, delivery_time_service
from app.services.delivery_evidence import delivery_evidence
from app.services.delivery_time_service import DeliveryTimeService
from app.services.github_status_service import GitHubReadsDisabled
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.support.delivery_time_world import (
    ACCEPTANCE, JOBS, MERGE, MERGE_2, R0, R1, R2, FakeActions, World, at, broken, codes, hold, job, local, parts, rate_limited,
    real_shapes, recorded_delivery, seconds, stage, waits, z,
)

pytestmark = both_databases
RUNS = "/actions/runs"
TODAY = ["/pulls/39", f"/commits/{R1}/check-runs"]


@pytest.fixture
def world(db_session):
    return World(db_session)


@pytest.fixture
def github(monkeypatch):
    return FakeActions().install(monkeypatch)


async def test_a_review_that_overlaps_two_concurrent_jobs_keeps_its_own_time(world, github):
    task = await world.delivered(start="09:40", end="09:50")
    await world.review(task, "10:20", "10:40", pull=39, revision=R1)
    github.pull(merged="10:50")
    github.commits[39] = [github.commit(R1, "10:00")]
    github.run(1, job(1, "10:00", "10:30"), job(2, "10:00", "10:30", name="Frontend"))
    await world.catch_up(task)
    await world.accept(task, "11:00")
    read = await world.read(task)
    assert (*seconds(read, "ci"), stage(read, "ci")["timed"]) == (1800, 3600, 2)
    assert stage(read, "review")["elapsed_seconds"] == 1200
    assert parts(read["first_commit_to_acceptance"]) == (3600, 2400, 600, 600)


async def test_waiting_for_a_runner_is_apart_from_running(world, github):
    task = await world.delivered()
    github.pull()
    github.run(1, job(1, "10:05", "10:35", created="10:00"), job(2, "10:10", "10:40", name="Frontend", created="10:00"))
    await world.catch_up(task)
    row = stage(await world.read(task), "ci")
    assert (row["queue_elapsed_seconds"], row["queue_seconds"]) == (600, 900)
    assert (row["elapsed_seconds"], row["job_seconds"]) == (2100, 3600)


async def test_local_and_hosted_checks_count_their_overlap_once(world, github):
    task = await world.delivered(start="09:40", end="09:50")
    github.pull(merged="11:00")
    github.commits[39] = [github.commit(R1, "10:00")]
    github.run(1, job(1, "10:30", "11:00"))
    await world.report(task, local(1, "10:00", "10:45"))
    await world.catch_up(task)
    await world.accept(task, "11:00")
    read = await world.read(task)
    assert (stage(read, "local_qualification")["elapsed_seconds"], stage(read, "ci")["elapsed_seconds"]) == (2700, 1800)
    assert read["first_commit_to_acceptance"]["working_seconds"] == 3600


async def test_a_catch_up_without_news_writes_and_asks_nothing_more(world, github):
    task = await world.delivered()
    github.pull()
    github.run(1, job(1, "10:00", "10:30"))
    await world.catch_up(task)
    read, events = await world.read(task), await world.stage_events(task)
    github.sent()
    await world.catch_up(task)
    assert github.sent("/jobs") == []
    assert await world.stage_events(task) == events and len(events) == 1
    assert await world.read(task) == read


async def test_a_partial_rerun_replaces_the_answer_and_keeps_the_failure(world, github):
    jobs = JOBS["partial_rerun"]
    task = await world.delivered()
    github.pull()
    github.run(1, *(item for item in jobs if item["run_attempt"] == 1), conclusion="failure", updated="12:00")
    view = await world.catch_up(task)
    row = stage(await world.read(task), "ci")
    assert (row["timed"], row["elapsed_seconds"], row["job_seconds"]) == (12, 2116, 6649)
    assert (row["queue_elapsed_seconds"], row["queue_seconds"], row["failed"], row["failed_seconds"]) == (16, 38, 3, 2103)
    github.run(1, *jobs, attempt=2, updated="13:00")
    view = await world.catch_up(task)
    row = stage(await world.read(task), "ci")
    assert (row["timed"], row["elapsed_seconds"], row["job_seconds"]) == (15, 4028, 8561)
    assert (row["queue_elapsed_seconds"], row["queue_seconds"], row["failed"], row["failed_seconds"]) == (25, 47, 3, 2103)
    assert view["pull_requests"][0]["checks"]["state"] == "success"


async def test_every_head_of_the_pull_request_is_found_submitted_or_not(world, github):
    task = await world.delivered(start="09:20", end="09:50", revision=R1)
    await world.review(task, "10:35", "10:45", verdict="reject")
    await world.run(task, "10:46", "10:55", revision=R2, pull=39, generation=2)
    github.pull(head=R2)
    github.run(1, job(1, "09:00", "09:10"), revision=R0)
    github.run(2, job(2, "10:00", "10:30", conclusion="failure"), revision=R1, conclusion="failure")
    github.run(3, job(3, "11:00", "11:30"), revision=R2)
    await world.catch_up(task)
    read = await world.read(task)
    row = stage(read, "ci")
    assert (*seconds(read, "ci"), row["timed"], row["failed"], row["failed_seconds"]) == (4200, 4200, 3, 1, 1800)
    assert (row["superseded"], row["superseded_seconds"]) == (2, 2400)
    assert [(item["revision"], item["superseded"]) for item in read["entries"] if item["stage"] == "ci"] == [
        (R0, True), (R1, True), (R2, False)]


def many_jobs():
    return [job(100 + index, at("10:00").replace(minute=index // 6, second=index % 6 * 10),
                at("10:00").replace(minute=(index + 1) // 6, second=(index + 1) % 6 * 10), name=f"Job {index}") for index in range(101)]


@pytest.mark.parametrize(("case", "found"), [
    ("page", {("server_error", 1)}), ("limit", {("rate_limited", None)}), ("no_token", {("not_recorded", None)}), ("all", set())])
async def test_a_read_that_fails_is_named_and_leaves_the_catch_up_as_it_was(world, github, case, found):
    task = await world.delivered()
    github.pull()
    github.run(1, *many_jobs())
    if case == "page":
        github.failing[f"{RUNS}/1/jobs#2"] = broken()
    if case == "limit":
        github.failing[RUNS] = rate_limited()
    if case == "no_token":
        github.token = ""  # Public repositories may still be read, as the test server's setting allows.
    view = await world.catch_up(task)
    sent = github.sent()
    pull = view["pull_requests"][0]
    assert (pull["state"], pull["observed_head_sha"], pull["checks"]["state"], pull["observation_error"]) == ("open", R1, "success", None)
    read = await world.read(task)
    row = stage(read, "ci")
    if case == "all":
        assert (row["timed"], *seconds(read, "ci")) == (101, 1010, 1010)
        assert not codes(read, "ci")
        return
    assert (row["timed"], row["elapsed_seconds"]) == (0, None) and codes(read, "ci") == found
    assert sent[:2] == TODAY
    assert sent[2:] == {"page": ["/pulls/39/commits", RUNS, f"{RUNS}/1/jobs", f"{RUNS}/1/jobs"],
                        "limit": ["/pulls/39/commits", RUNS], "no_token": []}[case]


async def test_switched_off_reads_stay_refused_and_send_nothing(world, github, monkeypatch):
    from app.services import github_status_service
    task = await world.delivered()
    github.pull()
    monkeypatch.setattr(github_status_service, "github_reads_state", lambda *_: "off")
    with pytest.raises(GitHubReadsDisabled):
        await world.catch_up(task)
    assert github.sent() == []


async def test_a_run_in_progress_is_unfinished_until_it_ends(world, github):
    task = await world.delivered()
    github.pull()
    scope = job(1, "10:00:08", "10:00:30", name="Change scope")
    github.run(1, scope, {**job(2, "10:00:30", None, status="queued"), "completed_at": None}, status="in_progress", updated="10:00:31")
    await world.catch_up(task)
    read = await world.read(task)
    row = stage(read, "ci")
    assert (row["elapsed_seconds"], row["unfinished"], read["history"]) == (22, 1, "incomplete")
    github.sent()
    await world.catch_up(task)  # GitHub lists the run unchanged; a job may have ended all the same.
    assert github.sent("/jobs") == [f"{RUNS}/1/jobs"]
    github.run(1, scope, job(2, "10:01:00", "10:31:00", created="10:00:30"), updated="10:31:05")
    await world.catch_up(task)
    row = stage(await world.read(task), "ci")
    assert (row["timed"], row["job_seconds"], row["unfinished"], row["unknown"]) == (2, 1822, 0, 0)


async def test_only_the_checks_of_this_pull_request_and_this_merge_count(world, github):
    task = await world.delivered()
    github.pull(merged="10:50", opened="07:00")
    github.run(1, job(1, "10:00", "10:30"))
    github.run(2, job(2, "09:00", "09:30"), event="workflow_dispatch")
    github.run(3, job(3, "08:00", "08:30"), repository="elsewhere/project")
    github.run(4, job(4, "11:00", "11:30"), event="push", branch="main", revision=MERGE)
    github.run(5, job(5, "13:00", "13:20"), event="workflow_dispatch", branch="main", revision=MERGE, workflow=ACCEPTANCE)
    github.run(6, job(6, "12:00", "12:30"), event="push", branch="release", revision=MERGE)
    await world.catch_up(task)
    read = await world.read(task)
    assert seconds(read, "main_checks") == (1800, 1800)
    assert seconds(read, "ci") == (3600, 3600)


async def test_equal_jobs_of_two_workflows_are_two_and_jobs_that_never_ran_are_none(world, github):
    """The last two have a runner and steps, which GitHub was never seen to give such jobs."""
    task = await world.delivered()
    github.pull()
    github.run(1, job(1, "10:00", "10:30"), job(3, "10:00:01", "10:00:00", conclusion="cancelled", name="Late"),
               job(4, "09:00", "09:20", conclusion="skipped", name="Docs"), real=False)
    github.run(2, job(2, "10:00", "10:30"), workflow=(13, ".github/workflows/other.yml"))
    await world.catch_up(task)
    read = await world.read(task)
    row = stage(read, "ci")
    assert (*seconds(read, "ci"), row["timed"], row["unknown"], row["unfinished"]) == (1800, 3600, 2, 0, 0)


async def test_every_conclusion_becomes_one_of_the_recorded_outcomes(world, github):
    task = await world.delivered()
    github.pull()
    words = ["success", "neutral", "failure", "startup_failure", "action_required", "timed_out", "cancelled", "stale", "unheard_of"]
    github.run(1, *(job(index, f"10:{index:02}", f"10:{index + 1:02}", conclusion=word, name=word) for index, word in enumerate(words, 1)))
    await world.catch_up(task)
    read = await world.read(task)
    outcomes = [item["outcome"] for item in read["entries"] if item["stage"] == "ci"]
    assert {word: outcomes.count(word) for word in set(outcomes)} == {
        "passed": 2, "failed": 3, "timed_out": 1, "cancelled": 2, "unknown": 1}
    row = stage(read, "ci")
    assert (row["failed"], row["failed_seconds"], row["timed"]) == (4, 240, 9)


async def test_the_bound_leaves_the_oldest_runs_for_the_next_catch_up(world, github):
    task = await world.delivered()
    github.pull()
    for number in range(1, 26):
        github.run(number, job(number, f"10:{number:02}", f"10:{number + 1:02}"))
    await world.catch_up(task)
    assert len(github.sent()) == 22
    read = await world.read(task)
    assert {item["workflow_run"] for item in read["entries"] if item["stage"] == "ci"} == set(range(8, 26))
    assert codes(read, "ci") == {("truncated", 7)}
    assert (await DeliveryTimeService(world.db).recorded(task.id)).failed_runs == {"example/project#39": []}
    await world.catch_up(task)
    assert len(github.sent()) == 10
    read = await world.read(task)
    assert stage(read, "ci")["timed"] == 25 and not codes(read, "ci")


@pytest.mark.parametrize("second_page", ["answers", "fails"])
async def test_the_list_of_runs_is_read_whole_or_not_at_all(world, github, second_page):
    task = await world.delivered()
    github.pull()
    github.run(1, job(1, "10:00", "10:30"))
    for number in range(2, 102):
        github.run(number, job(number, "10:00", "10:10"), repository="elsewhere/project")
    if second_page == "fails":
        github.failing[f"{RUNS}#2"] = broken()
    await world.catch_up(task)
    read = await world.read(task)
    if second_page == "answers":
        assert seconds(read, "ci") == (1800, 1800)
    else:
        assert github.sent("/jobs") == [] and codes(read, "ci") == {("server_error", None)}


async def test_no_further_read_starts_after_thirty_seconds(world, github):
    task = await world.delivered()
    github.pull()
    for number in range(1, 6):
        github.run(number, job(number, f"10:{number:02}", f"10:{number + 1:02}"))
    github.seconds_per_answer = 5
    await world.catch_up(task)
    assert github.sent() == [*TODAY, "/pulls/39/commits", RUNS, *(f"{RUNS}/{number}/jobs" for number in (5, 4, 3))]
    assert codes(await world.read(task), "ci") == {("truncated", 2)}
    github.seconds_per_answer = 0
    await world.catch_up(task)
    assert len(github.sent()) == 5
    read = await world.read(task)
    assert stage(read, "ci")["timed"] == 5 and not codes(read, "ci")


async def shipped(world, github, *, accepted="11:05", **pull):
    """Merged and accepted work in a release."""
    task = await world.delivered(start="09:40", end="09:50")
    github.pull(**{"merged": "10:20", **pull})
    github.commits[39] = [github.commit(R1, "09:30")]
    await world.catch_up(task)
    await world.accept(task, accepted)
    return task, await world.release(task)


async def test_only_a_deployment_that_contains_the_merge_ends_the_second_span(world, github):
    task, release = await shipped(world, github)
    await world.deploy(release, MERGE, "11:30", "blocked")
    behind, ahead = "3" * 40, "4" * 40

    async def second():
        await world.catch_up(task)
        span = (await world.read(task))["acceptance_to_deployment"]
        return span["seconds"], span["code"]

    github.compare[behind] = "behind"
    await world.deploy(release, behind, "12:00")
    assert await second() == (None, "revision_not_confirmed")
    github.failing[f"/compare/{MERGE}...{ahead}"] = broken()
    await world.deploy(release, ahead, "13:00")
    assert await second() == (None, "revision_not_confirmed")
    assert codes(await world.read(task), "deployment") == {("server_error", None)}
    github.failing.clear()
    github.compare[ahead] = "ahead"
    assert await second() == (6900, None)
    github.sent()
    assert await second() == (6900, None) and github.sent("/compare/") == []


async def test_the_merged_revision_itself_needs_no_comparison(world, github):
    task, release = await shipped(world, github)
    await world.deploy(release, MERGE, "14:00")
    github.sent()
    await world.catch_up(task)
    assert github.sent("/compare/") == []
    assert (await world.read(task))["acceptance_to_deployment"]["seconds"] == 10500


async def test_a_deployment_that_does_not_end_the_span_says_why(world, github):
    task, release = await shipped(world, github)
    await world.deploy(release, MERGE, "10:30")
    span = (await world.read(task))["acceptance_to_deployment"]
    assert (span["seconds"], span["code"]) == (None, "deployed_before_acceptance")


async def test_a_release_for_another_environment_does_not_end_the_span(world, github):
    task, _ = await shipped(world, github)
    from app.models.release import release_tasks
    await world.db.execute(release_tasks.delete())
    release = await world.release(task, environment="A")
    await world.deploy(release, MERGE, "12:00", environment="B")
    span = (await world.read(task))["acceptance_to_deployment"]
    assert (span["seconds"], span["code"]) == (None, "other_environment")
    assert (await delivery_evidence(world.db, [task]))[task.id].deployment.state == "unknown"


async def test_a_release_of_another_project_does_not_end_the_span(world, github):
    task = await world.delivered(start="09:40", end="09:50")
    github.pull(merged="10:20")
    await world.catch_up(task)
    await world.accept(task, "11:05")
    elsewhere = Project(name="Elsewhere")
    world.db.add(elsewhere)
    await world.db.flush()
    release = Release(name="Not ours", project_id=elsewhere.id, tasks=[task])
    world.db.add(release)
    await world.db.commit()
    await world.deploy(release, MERGE, "12:00")
    span = (await world.read(task))["acceptance_to_deployment"]
    assert (span["seconds"], span["code"]) == (None, "revision_not_confirmed")


async def test_only_the_merge_ends_the_second_span_of_a_pull_request(world, github):
    task = await world.delivered(start="09:40", end="09:50")
    release = await world.release(task)
    github.pull()
    github.compare[R1] = "behind"

    async def second():
        await world.catch_up(task)
        read = await world.read(task)
        return read["acceptance_to_deployment"]["seconds"], read["acceptance_to_deployment"]["code"], codes(read, "deployment")

    await world.deploy(release, R1, "10:30")
    assert await second() == (None, None, {("revision_not_confirmed", None)})  # Not accepted yet, so the span is open.
    assert github.sent("/compare/") == []
    github.pull(merged="11:00")
    await world.accept(task, "11:30")
    await world.deploy(release, R1, "12:00")
    assert await second() == (None, "revision_not_confirmed", {("revision_not_confirmed", None)})
    assert len(github.sent("/compare/")) == 1
    await world.deploy(release, MERGE, "14:00")
    assert await second() == (9000, None, set())
    assert github.sent("/compare/") == []


async def test_an_answer_about_an_earlier_merge_does_not_count_for_the_next(world, github):
    task, release = await shipped(world, github)
    ahead = "4" * 40
    github.compare[ahead] = "ahead"
    await world.deploy(release, ahead, "13:00")
    await world.catch_up(task)
    assert (await world.read(task))["acceptance_to_deployment"]["seconds"] == 6900
    await world.status(task, "14:00", "active")
    task.accepted_at = None
    await world.link(task, 40)
    await world.run(task, "14:00", "14:30", revision=R2, pull=40, generation=2)
    await world.status(task, "14:30", "resolved")
    github.pull(40, head=R2, branch="second", merged="15:00", merge=MERGE_2)
    await world.catch_up(task)
    await world.accept(task, "15:10")
    span = (await world.read(task))["acceptance_to_deployment"]
    assert (span["seconds"], span["code"]) == (None, "revision_not_confirmed")


async def test_a_deployment_github_does_not_know_does_not_hide_the_next(world, github):
    task, release = await shipped(world, github)
    gone, ahead = "3" * 40, "4" * 40
    github.failing[f"/compare/{MERGE}...{gone}"] = broken(404)
    github.compare[ahead] = "ahead"
    unknown = await world.deploy(release, gone, "12:00")
    await world.deploy(release, ahead, "13:00")
    github.sent()
    await world.catch_up(task)
    assert len(github.sent("/compare/")) == 2
    read = await world.read(task)
    assert read["acceptance_to_deployment"]["seconds"] == 6900 and not codes(read, "deployment")
    answers = [item for event in await world.stage_events(task) for item in event.get("contains", [])]
    assert [item["contained"] for item in answers] == [True] and unknown.id not in {item["deployment_id"] for item in answers}


async def test_a_cleared_failure_does_not_keep_a_history_incomplete(world, github):
    task, release = await shipped(world, github)
    await world.review(task, "09:52", "10:00", pull=39, revision=R1)
    await world.report(task, local(1, "09:42", "09:48"))
    github.run(1, job(1, "09:52", "10:05"))
    github.run(2, job(2, "10:21", "10:41"), event="push", branch="main", revision=MERGE)
    await world.deploy(release, MERGE, "12:00")
    await world.catch_up(task)
    read = await world.read(task)
    assert (read["history"], read["missing"]) == ("complete", [])
    github.failing[RUNS] = rate_limited()
    await world.catch_up(task)
    read = await world.read(task)
    assert read["history"] == "incomplete" and codes(read, "ci") == {("rate_limited", None)}
    github.failing.clear()
    await world.catch_up(task)
    read = await world.read(task)
    assert (read["history"], read["missing"]) == ("complete", [])
    assert (await world.read_iteration())["complete_histories"] == 1
    # A catch-up that began before the good one met the limit, and is recorded after it.
    key = "example/project#39"
    await DeliveryTimeService(world.db).record_github(task.id, {
        "read_at": "2026-12-01T00:00:00Z", "covered": [key], "failed_runs": {key: [[1, 1]]}, "runs": [], "commits": [], "contains": [],
        "unread": [{"pull_request": key, "stage": "ci", "code": "rate_limited", "runs": None}]})
    read = await world.read(task)
    assert (read["history"], read["missing"]) == ("complete", [])
    assert (await DeliveryTimeService(world.db).recorded(task.id)).failed_runs == {key: []}


@pytest.mark.parametrize(("runner", "end", "queue", "waited"), [
    (0, "13:16", 8160, [8160]), (None, "10:59:59", None, []),
], ids=["cancelled-in-the-queue", "cancelled-at-once"])
async def test_main_checks_that_never_began_are_not_recorded(world, github, runner, end, queue, waited):
    task, release = await shipped(world, github)
    await world.review(task, "09:52", "10:00", pull=39, revision=R1)
    await world.report(task, local(1, "09:42", "09:48"))
    github.run(1, job(1, "09:52", "10:05"))
    github.run(2, job(2, "11:00", end, conclusion="cancelled", runner=runner, steps=0), event="push", branch="main",
               revision=MERGE, conclusion="cancelled")
    await world.deploy(release, MERGE, "12:00")
    await world.catch_up(task)
    read = await world.read(task)
    assert read["history"] == "incomplete" and read["missing"] == [{"stage": "main_checks", "code": "not_recorded", "runs": None}]
    row = stage(read, "main_checks")
    assert (row["elapsed_seconds"], row["timed"], row["unknown"]) == (None, 0, 0)
    assert (row["queue_elapsed_seconds"], row["queue_seconds"]) == (queue, queue)
    assert [item[0] for item in waits(read, "queue")] == waited


def outcomes(read, name):
    """How many listed jobs of a stage ended in each way."""
    found = [item["outcome"] for item in read["entries"] if item["stage"] == name]
    return {outcome: found.count(outcome) for outcome in set(found)}


def queue(read, name):
    row = stage(read, name)
    return row["queue_elapsed_seconds"], row["queue_seconds"]


async def test_each_shape_of_a_real_job_counts_for_what_it_was(world, github):
    """Three jobs ran, one waited for a runner until it was cancelled, three never began and one is a copy."""
    task = await world.delivered()
    github.pull(merged="10:40")
    github.run(1, *real_shapes(10), attempt=2, conclusion="cancelled")
    github.run(2, *real_shapes(20), attempt=2, conclusion="cancelled", event="push", branch="main", revision=MERGE)
    await world.catch_up(task)
    read = await world.read(task)
    for name, waiting in (("ci", "14"), ("main_checks", "24")):
        row = stage(read, name)
        assert (*seconds(read, name), row["timed"], row["unknown"], row["failed"], row["failed_seconds"]) == (600, 1080, 3, 0, 1, 300)
        assert queue(read, name) == (1200, 1230)
        assert outcomes(read, name) == {"passed": 1, "failed": 1, "cancelled": 1}
        assert waiting not in {item["external_id"] for item in read["entries"] if item["stage"] == name}
    listed = [item for item in read["entries"] if item["reason"] == "queue"]
    assert [(item["stage"], item["seconds"], item["name"], item["attempt"], item["workflow_run"], item["external_id"],
             item["revision"], item["pull_request"], item["origin"]) for item in listed] == [
        ("wait", 1200, "D", 1, 1, "14", R1, "example/project#39", "github"),
        ("wait", 1200, "D", 1, 2, "24", MERGE, "example/project#39", "github")]
    assert sorted(item[0] for item in waits(read, "queue")) == [10] * 6 + [1200, 1200]
    shared = await world.read_iteration()
    assert (queue(shared, "ci"), queue(shared, "main_checks")) == ((1200, 1230), (1200, 1230))
    assert [(row["count"], row["longest_seconds"]) for row in shared["waits"] if row["reason"] == "queue"] == [(8, 1200)]


async def test_two_equal_jobs_of_one_attempt_are_two_and_a_rerun_lists_them_again(world, github):
    task = await world.delivered()
    github.pull()
    names = ["n" * 120 + end for end in ("first-size", "other-size")]
    first = [job(number, "10:00", "10:10", created="09:59:50", name=name) for number, name in enumerate(names, 1)]
    again = [job(number, "10:00", "10:10", created="10:30", name=name, attempt=2) for number, name in enumerate(names, 3)]
    github.run(1, *first, updated="10:11")
    for _ in range(2):
        await world.catch_up(task)
        read = await world.read(task)
        assert (*seconds(read, "ci"), stage(read, "ci")["timed"], *queue(read, "ci")) == (600, 1200, 2, 10, 20)
        github.run(1, *first, *again, attempt=2, updated="10:31")
    assert len(github.sent("/jobs")) == 2


def without(item, *names):
    return {name: value for name, value in item.items() if name not in names}


HALF_HOUR = job(1, "10:00", "10:30")
WAITED = job(1, "10:00", "10:30", conclusion="cancelled", runner=0, steps=0)


@pytest.mark.parametrize(("listed", "expected"), [
    ({**HALF_HOUR, "runner_id": "x"}, "unusable"),
    ({**HALF_HOUR, "steps": 5}, "unusable"),
    (without(HALF_HOUR, "runner_id", "steps"), "ran"),
    ({**HALF_HOUR, "steps": []}, "ran"),
    ({**HALF_HOUR, "runner_id": 0, "steps": [{}]}, "ran"),
    (without(WAITED, "runner_id"), "ran"),
    (without(WAITED, "steps"), "waited"),
], ids=["runner-text", "steps-number", "neither", "runner-only", "step-only", "no-runner-field", "no-steps-field"])
async def test_only_a_job_without_a_runner_and_without_a_step_never_ran(world, github, listed, expected):
    """Shapes that no real answer had, apart from what GitHub's description of a job allows."""
    task = await world.delivered()
    github.pull()
    github.run(1)
    github.jobs[1] = [listed]
    await world.catch_up(task)
    read = await world.read(task)
    if expected == "unusable":
        assert unusable(read) == [("ci", 1)] and await recorded_answers(world, task) == (set(), [])
    elif expected == "ran":
        assert (*seconds(read, "ci"), stage(read, "ci")["timed"], *queue(read, "ci")) == (1800, 1800, 1, None, None)
        assert not codes(read, "ci")
    else:
        assert (*seconds(read, "ci"), stage(read, "ci")["timed"], *queue(read, "ci")) == (None, None, 0, 1800, 1800)
        assert codes(read, "ci") == {("not_recorded", None)}


@pytest.mark.parametrize(("name", "attempt", "conclusion", "expected"), [
    ("cancelled_in_the_queue", 1, "cancelled", (7465, 9868, 9, 13183, 41389, {"passed": 7, "failed": 2})),
    ("one_job_rerun", 2, "success", (4224, 25705, 18, 9, 54, {"passed": 17, "failed": 1})),
])
async def test_the_answers_of_two_real_runs_read_as_counted_independently(world, github, name, attempt, conclusion, expected):
    task = await world.delivered()
    github.pull(opened=at("00:00"))
    github.run(1, *JOBS[name], attempt=attempt, conclusion=conclusion)
    await world.catch_up(task)
    read = await world.read(task)
    assert (*seconds(read, "ci"), stage(read, "ci")["timed"], *queue(read, "ci"), outcomes(read, "ci")) == expected


async def test_a_wait_for_a_runner_that_never_came_is_a_wait_and_no_work(world, github):
    task = await world.delivered(start="11:00", end="11:00")
    github.pull(merged="11:00")
    github.commits[39] = [github.commit(R1, "10:00")]
    github.run(1, job(1, "10:10", "10:20"), job(2, "10:20", "10:50", name="Browser", conclusion="cancelled", runner=0, steps=0),
               conclusion="cancelled")
    await world.catch_up(task)
    await world.accept(task, "11:00")
    read = await world.read(task)
    assert parts(read["first_commit_to_acceptance"]) == (3600, 600, 1800, 1200)
    first = read["largest_waits"][0]
    assert (first["reason"], first["seconds"], first["alone_seconds"]) == ("queue", 1800, 1800)


@pytest.mark.parametrize("case", ["alone", "named", "unnamed"])
async def test_the_first_commit_of_a_task_is_its_own_by_author_time(world, github, case):
    tasks = [await world.delivered(start="08:30", end="09:50") for _ in range({"alone": 1, "named": 3, "unnamed": 2}[case])]
    lines = [f"Secret detail\n\nWorkChord-Task: WC-{task.id}" if case == "named" else "Secret detail" for task in tasks[:2]] * 2
    github.pull(merged="10:50")
    github.commits[39] = [github.commit(R2, "09:40", committed="10:20", message=lines[1]),
                          github.commit(R1, "09:10", committed="10:20", message=lines[0])]
    github.run(1, job(1, "10:00", "10:30"))
    found = []
    for task in tasks:
        await world.catch_up(task)
        await world.accept(task, "11:00")
        read = await world.read(task)
        found.append(read["first_commit_to_acceptance"]["seconds"])
        assert "Secret detail" not in json.dumps([read, await world.stage_events(task)])
    assert found == {"alone": [6600], "named": [6600, 4800, None], "unnamed": [None, None]}[case]
    if case != "alone":
        assert codes(read, "first_commit") == {("not_recorded", None)}
    assert stage(read, "ci")["elapsed_seconds"] == 1800


@pytest.mark.parametrize("early", [False, True])
async def test_a_job_shared_by_two_tasks_counts_once_from_its_newest_answer(world, github, early):
    first, second = await world.delivered(), await world.delivered()
    github.pull()
    if early:
        github.run(1, {**job(1, "10:00", None, status="in_progress"), "completed_at": None}, status="in_progress", updated="10:10")
        await world.catch_up(first)
    github.run(1, job(1, "10:00", "10:30"), updated="10:31")
    if not early:
        await world.catch_up(first)
        assert seconds(await world.read(first), "ci") == (1800, 1800)
    await world.catch_up(second)
    assert seconds(await world.read(second), "ci") == (1800, 1800)
    row = stage(await world.read_iteration(), "ci")
    assert (row["elapsed_seconds"], row["job_seconds"], row["timed"], row["unfinished"]) == (1800, 1800, 1, 0)
    assert row["tasks"] == (1 if early else 2)


async def test_a_job_that_never_ran_in_a_shared_run_waited_once(world, github):
    tasks = [await world.delivered(), await world.delivered()]
    github.pull()
    github.run(1, job(1, "10:00", "10:20", conclusion="cancelled", runner=0, steps=0), conclusion="cancelled")
    for task in tasks:
        await world.catch_up(task)
        read = await world.read(task)
        assert queue(read, "ci") == (1200, 1200) and waits(read, "queue") == [(1200, 1200)]
    read = await world.read_iteration()
    assert queue(read, "ci") == (1200, 1200) and waits(read, "queue") == [(1200, 1200)]
    assert [(row["count"], row["longest_seconds"]) for row in read["waits"] if row["reason"] == "queue"] == [(1, 1200)]
    assert (stage(read, "ci")["timed"], stage(read, "ci")["tasks"]) == (0, 0)


async def test_a_wait_for_a_runner_names_an_earlier_revision_as_superseded(world, github):
    """Whether the job then ran or not; a wait that names no commit never is."""
    task = await world.delivered(start="09:20", end="09:50")
    await world.run(task, "10:46", "10:55", revision=R2, pull=39, generation=2)
    await world.report(task, hold(1, "08:00", "08:10"))
    github.pull(head=R2)
    github.run(1, job(1, "10:01", "10:05", created="10:00"),
               job(2, "10:00", "10:20", name="Browser", conclusion="cancelled", runner=0, steps=0), conclusion="cancelled")
    github.run(2, job(3, "11:01", "11:05", created="11:00"), revision=R2)
    await world.catch_up(task)
    read = await world.read(task)
    assert {item["external_id"]: item["superseded"] for item in read["largest_waits"] if item["reason"] == "queue"} == {
        "1": True, "2": True, "3": False}
    others = [item for item in [*read["largest_waits"], *read["open_waits"], *read["entries"]]
              if item["stage"] == "wait" and item["reason"] != "queue"]
    assert {item["reason"] for item in others} >= {"publication_hold", "awaiting_review_assignment"}
    assert not any(item["superseded"] or item["revision"] for item in others)
    assert (stage(read, "ci")["superseded"], stage(read, "ci")["superseded_seconds"]) == (1, 240)


async def test_every_entry_says_what_it_belongs_to(world, github):
    task, release = await shipped(world, github)
    run = next(item for item in (await world.read(task))["entries"] if item["stage"] == "preparation")["run_id"]
    await world.review(task, "09:52", "10:00", pull=39, revision=R1)
    await world.report(task, local(1, "09:42", "09:48", run_id=run), hold(2, "11:10", "11:20"))
    github.run(1, job(7, "09:53", "10:05", created="09:52"), attempt=1)
    github.run(2, job(8, "10:21", "10:41"), event="push", branch="main", revision=MERGE)
    await world.deploy(release, MERGE, "12:00")
    await world.catch_up(task)
    read = await world.read(task)
    pull = "example/project#39"
    expected = {  # pull request, attempt, source, target, revision, origin
        "preparation": (pull, 1, "workchord", None, R1, "workchord"),
        "review": (pull, None, "workchord", None, R1, "workchord"),
        "merge": (pull, None, "github", "main", MERGE, "workchord"),
        "ci": (pull, 1, "github", "main", R1, "github"),
        "main_checks": (pull, 1, "github", "main", MERGE, "github"),
        "deployment": (None, None, "workchord", "production", MERGE, "workchord"),
        "local_qualification": (pull, 1, "local-ci", None, R1, "reported"),
    }

    def belongs(item):
        return tuple(item[name] for name in ("pull_request", "attempt", "source", "target", "revision", "origin"))
    listed = {item["stage"]: item for item in read["entries"] if item["stage"] != "wait"}
    assert {name: belongs(item) for name, item in listed.items()} == expected
    assert all(item["task_id"] == task.id for item in [*read["entries"], *read["largest_waits"]])
    assert (listed["ci"]["run_id"], listed["main_checks"]["run_id"]) == (run, None)
    rated = {item["reason"]: item for item in read["largest_waits"]}
    assert belongs(rated["queue"]) == expected["ci"] and rated["queue"]["seconds"] == 60
    assert belongs(rated["awaiting_merge"]) == (None, None, "workchord", None, None, "workchord")
    assert belongs(rated["publication_hold"]) == (None, 1, "local-ci", None, None, "reported")
    for item in (listed["local_qualification"], rated["publication_hold"]):
        assert item["reported_by"] and item["received_at"]
    assert not any(item["reported_by"] or item["received_at"] for name, item in listed.items() if name != "local_qualification")


async def test_a_recorded_delivery_reads_the_seconds_counted_by_hand(world, github):
    task = await recorded_delivery(world, github)
    read = await world.read(task)
    assert parts(read["first_commit_to_acceptance"]) == (289_062, 4_073, 284_986, 3)
    assert parts(read["acceptance_to_deployment"]) == (5_169, 4_917, 5, 247)
    for name, elapsed, jobs, queue, queues in (("ci", 3_939, 13_898, 14, 31), ("main_checks", 4_932, 14_995, 15, 36)):
        row = stage(read, name)
        assert (row["elapsed_seconds"], row["job_seconds"], row["queue_elapsed_seconds"], row["queue_seconds"]) == (
            elapsed, jobs, queue, queues)
    assert stage(read, "review")["elapsed_seconds"] == 46 and stage(read, "preparation")["released"] == 1
    assert (read["largest_waits"][0]["reason"], read["largest_waits"][0]["seconds"]) == ("awaiting_worker", 286_027)
    assert waits(read, "awaiting_merge") == [(3_942, 94)]


@pytest.mark.parametrize("status", [404, 422])
async def test_a_link_github_does_not_answer_for_does_not_block_the_others(world, github, status):
    task = await world.delivered(pull=39)
    await world.link(task, 40)
    github.pull(39, opened="08:00")
    github.pull(40, head=R2, branch="second")
    github.run(1, job(1, "10:00", "10:30"))
    # The newest link is read first; its list of commits and its list of runs are not there.
    github.failing["/pulls/40/commits"] = broken(status)
    github.failing[f"{RUNS}?branch=second"] = broken(status)
    await world.catch_up(task)
    read = await world.read(task)
    code = {404: "not_found", 422: "rejected"}[status]
    assert seconds(read, "ci") == (1800, 1800)
    assert codes(read, "ci") == codes(read, "first_commit") == {(code, None)}
    assert github.sent("/jobs") == [f"{RUNS}/1/jobs"]


async def test_a_timeout_ends_the_further_reads_only(world, github):
    task = await world.delivered()
    github.pull()
    github.failing["/pulls/39/commits"] = httpx.ReadTimeout("slow")
    view = await world.catch_up(task)
    assert github.sent() == [*TODAY, "/pulls/39/commits"]
    assert view["pull_requests"][0]["observation_error"] is None
    read = await world.read(task)
    assert codes(read, "first_commit") == codes(read, "ci") == {("timeout", None)}
    assert z("09:50") == read["submitted_at"]


OTHER = "4" * 40  # A deployed revision that is neither the submitted commit nor the merge.
PULL = "example/project#39"


async def merged_with_three_runs(world, github):
    """One commit, merged at 10:55; two runs of the branch, one of the merge, and a deployment of another revision."""
    task = await world.delivered()
    github.pull(merged="10:55")
    github.run(1, job(1, "10:00", "10:30"))
    github.run(2, job(7, "10:40", "10:50"))
    github.run(3, job(3, "11:10", "11:20"), event="push", branch="main", revision=MERGE)
    github.compare[OTHER] = "ahead"
    await world.deploy(await world.release(task), OTHER, "12:00")
    return task


def unusable(read):
    """What the read names as an answer that could not be used."""
    return [(item["stage"], item["runs"]) for item in read["missing"] if item["code"] == "invalid_answer"]


async def recorded_answers(world, task):
    """The runs and comparisons that are stored."""
    events = await world.stage_events(task)
    return ({run["workflow_run"] for event in events for run in event.get("runs", [])},
            [item for event in events for item in event.get("contains", [])])


async def merge_is_recorded(world, task):
    evidence = (await delivery_evidence(world.db, [task]))[task.id]
    return evidence.merge.state == "merged" and evidence.merge.merge_commit_sha == MERGE


@pytest.mark.parametrize(("wrong", "named", "ci"), [
    (lambda fake: fake.pulls[39]["head"].update(ref=5), ("ci", None), None),
    (lambda fake: fake.pulls[39]["head"].update(repo="x"), ("ci", None), None),
    (lambda fake: fake.commits[39][0]["commit"].update(author="x"), ("first_commit", None), 2400),
    (lambda fake: fake.commits[39][0]["commit"].update(message=5), ("first_commit", None), 2400),
    (lambda fake: fake.shown.update({2: {**fake.runs[1], "head_repository": "x"}}), ("ci", 1), 1800),
    (lambda fake: fake.shown.update({2: {**fake.runs[1], "workflow_id": [1]}}), ("ci", 1), 1800),
    (lambda fake: fake.shown.update({2: {**fake.runs[1], "created_at": None}}), ("ci", 1), 1800),
    (lambda fake: fake.compare.update({OTHER: ["ahead"]}), ("deployment", None), 2400),
    # In UTC this time lies before the first year, so no clock can hold it.
    (lambda fake: fake.shown.update({2: {**fake.runs[1], "updated_at": "0001-01-01T00:00:00+01:00"}}), ("ci", 1), 1800),
    (lambda fake: fake.shown.update({2: "x"}), ("ci", 1), 1800),
    (lambda fake: fake.shown.update({2: {}}), ("ci", 1), 1800),
    (lambda fake: fake.pulls[39]["head"].update(ref=""), ("ci", None), None),
    (lambda fake: fake.compare.update({OTHER: "sideways"}), ("deployment", None), 2400),
], ids=["head.ref", "head.repo", "commit.author", "commit.message", "run.head_repository", "run.workflow_id", "run.created_at",
        "compare.status", "run.updated_at", "run", "run.empty", "head.ref.empty", "compare.word"])
async def test_a_wrong_value_fails_its_own_item_and_is_named(world, github, wrong, named, ci):
    task = await merged_with_three_runs(world, github)
    wrong(github)
    await world.catch_up(task)
    assert await merge_is_recorded(world, task)
    read = await world.read(task)
    assert unusable(read) == [named]
    assert (stage(read, "ci")["elapsed_seconds"], stage(read, "main_checks")["elapsed_seconds"]) == (ci, 600)
    assert (await world.read_iteration())["tasks_counted"] == 1


async def test_what_github_may_leave_empty_is_no_wrong_value(world, github):
    task = await merged_with_three_runs(world, github)
    github.commits[39][0]["commit"]["author"] = None
    github.pulls[39]["head"]["repo"] = None
    github.run(4, job(4, "09:00", "09:30"))
    github.shown[4] = {**github.runs[-1], "head_repository": None}
    await world.catch_up(task)
    read = await world.read(task)
    assert unusable(read) == [] and await merge_is_recorded(world, task)
    assert (stage(read, "ci")["elapsed_seconds"], stage(read, "main_checks")["elapsed_seconds"]) == (2400, 600)


@pytest.mark.parametrize("wrong", [
    {"run_attempt": "one"}, {"conclusion": ["success"]}, {"started_at": "soon"}, {"id": "7"}, {"name": "Backend \ud800"},
    # PostgreSQL stores this text, and then no JSON read of the event succeeds.
    {"name": "Backend \0"}, {"run_attempt": True},
], ids=["run_attempt", "conclusion", "started_at", "id", "surrogate", "nul", "boolean"])
async def test_a_wrong_answer_is_not_stored_and_is_asked_again(world, github, wrong):
    task = await merged_with_three_runs(world, github)
    await world.accept(task, "11:00")
    good = github.jobs[2][0]
    github.jobs[2] = [{**good, **wrong}]
    github.compare[OTHER] = None
    await world.catch_up(task)
    assert await merge_is_recorded(world, task)
    read = await world.read(task)
    assert (await world.read_iteration())["tasks_counted"] == 1
    assert (seconds(read, "ci"), stage(read, "main_checks")["elapsed_seconds"]) == ((1800, 1800), 600)
    assert unusable(read) == [("ci", 1), ("deployment", None)]
    assert await recorded_answers(world, task) == ({1, 3}, [])
    github.jobs[2], github.compare[OTHER] = [good], "ahead"
    github.sent()
    await world.catch_up(task)
    sent = github.sent()
    assert f"{RUNS}/1/jobs" not in sent
    assert sent[-2:] == [f"/compare/{MERGE}...{OTHER}", f"{RUNS}/2/jobs"]  # The run that failed waits for the comparison too.
    read = await world.read(task)
    assert (seconds(read, "ci"), read["acceptance_to_deployment"]["seconds"], unusable(read)) == ((2400, 2400), 3600, [])


async def test_runs_that_fail_again_and_again_do_not_keep_the_others_from_being_read(world, github):
    task = await world.delivered()
    github.pull()
    github.run(1, job(1, "10:00", "10:10"))
    for number in range(2, 21):
        github.run(number)
        github.failing[f"{RUNS}/{number}/jobs"] = broken(404)
    await world.catch_up(task)
    sent = github.sent()
    assert len(sent) == 22 and f"{RUNS}/1/jobs" not in sent
    await world.catch_up(task)
    sent = github.sent()
    assert len(sent) == 22 and sent[3:5] == [f"{RUNS}/2/jobs", f"{RUNS}/1/jobs"]
    read = await world.read(task)
    assert seconds(read, "ci") == (600, 600)
    assert codes(read, "ci") == {("not_found", 18), ("truncated", 1)}


async def test_failing_runs_of_one_pull_request_wait_behind_the_runs_of_another(world, github):
    task = await world.delivered(pull=39)
    await world.link(task, 40)
    github.pull(39)
    github.pull(40, branch="second")
    github.run(1, job(1, "10:00", "10:10"))
    for number in range(2, 24):
        github.run(number, branch="second")
        github.failing[f"{RUNS}/{number}/jobs"] = broken(404)
    for _ in range(2):  # The newer link's runs fill the first catch-up, and their failures stay behind in the second.
        await world.catch_up(task)
    read = await world.read(task)
    assert seconds(read, "ci") == (600, 600)
    # A list that cannot be read says nothing about the runs, so they keep their place.
    behind = (await DeliveryTimeService(world.db).recorded(task.id)).failed_runs["example/project#40"]
    github.failing[f"{RUNS}?branch=second"] = broken(404)
    await world.catch_up(task)
    assert (await DeliveryTimeService(world.db).recorded(task.id)).failed_runs["example/project#40"] == behind != []


@pytest.mark.parametrize(("case", "code"), [("gone", "not_found"), ("another", "invalid_answer")])
async def test_a_pull_request_that_cannot_be_read_does_not_block_an_older_link(world, github, case, code):
    task = await world.delivered(pull=39)
    await world.link(task, 40)
    github.pull(39)
    github.pull(40, branch="second")
    github.run(1, job(1, "10:00", "10:30"))
    if case == "gone":
        github.failing["/pulls/40"] = broken(404)
    else:
        github.pulls[40]["number"] = 41
    await world.catch_up(task)
    read = await world.read(task)
    assert seconds(read, "ci") == (1800, 1800) and codes(read, "ci") == {(code, None)}


async def test_an_unforeseen_error_fails_its_item_and_leaves_a_line_without_its_text(world, github, monkeypatch, caplog):
    secret = "pmag_abcdefgh12345678"
    task = await merged_with_three_runs(world, github)
    pages = delivery_time_github.FurtherReads.pages

    async def broken_pages(self, path, name):
        if "/runs/2/jobs" in path:
            raise RuntimeError(secret)
        return await pages(self, path, name)
    monkeypatch.setattr(delivery_time_github.FurtherReads, "pages", broken_pages)
    with caplog.at_level(logging.DEBUG):
        view = await world.catch_up(task)
    assert await merge_is_recorded(world, task)
    read = await world.read(task)
    assert codes(read, "ci") == {("failed", 1)}
    assert (stage(read, "ci")["elapsed_seconds"], stage(read, "main_checks")["elapsed_seconds"]) == (1800, 600)
    stored, compared = await recorded_answers(world, task)
    assert stored == {1, 3} and [item["contained"] for item in compared] == [True]
    lines = [record.getMessage() for record in caplog.records if record.name == delivery_time_github.__name__]
    assert len(lines) == 1 and "RuntimeError" in lines[0] and PULL in lines[0]
    assert secret not in caplog.text and secret not in json.dumps([view, read, await world.read_iteration()], default=str)


async def test_a_task_past_the_record_limit_still_records_its_merge(world, github, monkeypatch):
    task = await world.delivered()
    for number in range(3):
        await world.report(task, local(number, "10:00", "10:10"))
    monkeypatch.setattr(delivery_time_service, "MAX_RECORDS", 2)
    github.pull(merged="10:55")
    await world.catch_up(task)
    assert await merge_is_recorded(world, task) and github.sent() == TODAY


@pytest.mark.parametrize("wrong", [
    lambda pull: pull.update(merged_at="0001-01-01T00:00:00+01:00"), lambda pull: pull["base"].update(ref="main \ud800"),
], ids=["merged_at", "base.ref"])
async def test_a_wrong_value_stored_with_the_merge_breaks_no_read(world, github, wrong):
    """The pull request itself is stored as GitHub states it; the reads take from it what they can show."""
    task = await merged_with_three_runs(world, github)
    wrong(github.pulls[39])
    await world.catch_up(task)
    for read in (await world.read(task), await world.read_iteration()):
        json.dumps(read, ensure_ascii=False).encode()


async def test_the_names_of_a_repository_do_not_matter(world, github):
    """Another target branch, and workflows and jobs of any name."""
    task = await world.delivered()
    build, nightly = (71, "ci/Сборка.yaml"), (72, "ci/nightly.yaml")
    github.pull(base="trunk/2027", branch="topic/ünïcode", merged="10:55")
    github.run(1, job(1, "10:00", "10:30", name="prüfen (α)"), branch="topic/ünïcode", workflow=build)
    github.run(2, job(2, "11:10", "11:20", name="x"), event="push", branch="trunk/2027", revision=MERGE, workflow=nightly)
    github.run(3, job(3, "11:10", "11:50", name="x"), event="push", branch="main", revision=MERGE, workflow=nightly)
    await world.catch_up(task)
    await world.accept(task, "11:30")
    await world.deploy(await world.release(task), MERGE, "12:00")
    read = await world.read(task)
    assert (seconds(read, "ci"), seconds(read, "main_checks")) == ((1800, 1800), (600, 600))
    assert {item["target"] for item in read["entries"] if item["stage"] in {"ci", "main_checks", "merge"}} == {"trunk/2027"}
    assert read["acceptance_to_deployment"]["seconds"] == 1800


async def test_a_repository_without_checks_still_reads_both_spans(world, github):
    task = await world.delivered()
    github.pull(merged="10:55")
    await world.catch_up(task)
    await world.accept(task, "11:30")
    await world.deploy(await world.release(task), MERGE, "12:00")
    read = await world.read(task)
    assert (read["first_commit_to_acceptance"]["seconds"], read["acceptance_to_deployment"]["seconds"]) == (12600, 1800)
    for name in ("ci", "main_checks"):
        assert stage(read, name)["elapsed_seconds"] is None and codes(read, name) == {("not_recorded", None)}


NOT_JSON = {"html": b"<html>Try again</html>", "bad-utf-8": b'{"jobs": "\xff"}'}


async def three_runs(world, github):
    task = await world.delivered()
    github.pull()
    for number in (1, 2, 3):
        github.run(number, job(number, f"10:{number}0", f"10:{number}5"))
    return task


@pytest.mark.parametrize("body", NOT_JSON.values(), ids=list(NOT_JSON))
async def test_an_answer_that_is_no_json_fails_its_run_alone(world, github, body):
    task = await three_runs(world, github)
    github.failing[f"{RUNS}/3/jobs"] = httpx.Response(200, content=body)
    await world.catch_up(task)
    assert github.sent("/jobs") == [f"{RUNS}/{number}/jobs" for number in (3, 2, 1)]
    read = await world.read(task)
    assert seconds(read, "ci") == (600, 600) and codes(read, "ci") == {("invalid_answer", 1)}
    github.failing.clear()
    await world.catch_up(task)
    assert github.sent("/jobs") == [f"{RUNS}/3/jobs"]
    read = await world.read(task)
    assert seconds(read, "ci") == (900, 900) and not codes(read, "ci")


@pytest.mark.parametrize("body", NOT_JSON.values(), ids=list(NOT_JSON))
async def test_a_pull_request_answer_that_is_no_json_does_not_block_an_older_link(world, github, body):
    task = await world.delivered(pull=39)
    await world.link(task, 40)
    github.pull(39)
    github.pull(40, branch="second")
    github.run(1, job(1, "10:00", "10:30"))
    github.failing["/pulls/40"] = httpx.Response(200, content=body)
    await world.catch_up(task)
    read = await world.read(task)
    assert seconds(read, "ci") == (1800, 1800) and codes(read, "ci") == {("invalid_answer", None)}


@pytest.mark.parametrize(("trouble", "code"), [(broken(502), "server_error"), (httpx.ReadTimeout("slow"), "timeout")],
                         ids=["502", "timeout"])
async def test_a_run_that_ends_the_reads_each_time_is_asked_after_the_others(world, github, trouble, code):
    task = await three_runs(world, github)
    github.failing[f"{RUNS}/3/jobs"] = trouble
    await world.catch_up(task)
    assert github.sent("/jobs") == [f"{RUNS}/3/jobs"]
    assert codes(await world.read(task), "ci") == {(code, 3)}  # The two behind it were not asked, and are not marked.
    assert (await DeliveryTimeService(world.db).recorded(task.id)).failed_runs == {PULL: [[3, 1]]}
    await world.catch_up(task)
    assert github.sent("/jobs") == [f"{RUNS}/{number}/jobs" for number in (2, 1, 3)]
    read = await world.read(task)
    assert seconds(read, "ci") == (600, 600) and codes(read, "ci") == {(code, 1)}


async def test_a_failing_run_of_one_pull_request_does_not_hold_back_a_failed_one_of_another(world, github):
    """Run 1 timed out once. Run 2 belongs to the newer link and never answers."""
    task = await world.delivered(pull=39)
    await world.link(task, 40)
    github.pull(39)
    github.pull(40, branch="second")
    github.run(1, job(1, "10:00", "10:30"))
    github.failing[f"{RUNS}/1/jobs"] = httpx.ReadTimeout("slow")
    await world.catch_up(task)
    github.run(2, branch="second")
    github.failing = {f"{RUNS}/2/jobs": broken(502)}
    await world.catch_up(task)
    github.sent()
    await world.catch_up(task)
    assert github.sent("/jobs") == [f"{RUNS}/1/jobs", f"{RUNS}/2/jobs"]
    assert seconds(await world.read(task), "ci") == (1800, 1800)
    events = await world.stage_events(task)
    await world.catch_up(task)
    assert await world.stage_events(task) == events  # The same failure again is no news.


async def test_of_the_failed_runs_the_one_that_failed_last_is_asked_last(world, github):
    task = await three_runs(world, github)
    github.failing[f"{RUNS}/3/jobs"] = github.failing[f"{RUNS}/2/jobs"] = broken(502)
    for asked in ((3,), (2,), (1, 3), (2, 3)):  # Run 3 never recovers, and still run 2 gets its turn.
        await world.catch_up(task)
        assert github.sent("/jobs") == [f"{RUNS}/{number}/jobs" for number in asked]
        if asked == (2,):
            del github.failing[f"{RUNS}/2/jobs"]
    assert seconds(await world.read(task), "ci") == (600, 600)


@pytest.mark.parametrize("refusal", [rate_limited(), broken(401), broken(403), httpx.ConnectError("no route")],
                         ids=["limit", "credentials", "forbidden", "connection"])
async def test_a_limit_or_a_refusal_says_nothing_about_the_run_it_meets(world, github, refusal):
    task = await three_runs(world, github)
    github.failing[f"{RUNS}/3/jobs"] = refusal
    await world.catch_up(task)
    assert github.sent("/jobs") == [f"{RUNS}/3/jobs"]
    assert (await DeliveryTimeService(world.db).recorded(task.id)).failed_runs == {PULL: []}
