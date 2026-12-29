"""Delivery times computed from stored facts and reports, on both databases."""

from datetime import timedelta
from itertools import permutations

import pytest
from sqlalchemy import event

from app.models.task_postponement import TaskPostponement
from app.models.task_replacement import TaskReplacement
from app.query_limits import CollectionLimitExceededError
from app.schemas.delivery_time import DeliveryStagesWrite
from app.schemas.task_brief import TaskReviewWrite
from app.schemas.task_domain import TaskActionRequest
from app.services import delivery_time_service
from app.services.delivery_time_service import DeliveryTimeService
from app.services.task_brief_service import TaskBriefService
from app.services.task_domain_service import TaskDomainService
from tests.support.both_databases import both_databases, both_databases_session_factory  # noqa: F401
from tests.support.delivery_time_world import (
    DAY, MERGE, R1, REPO, FakeActions, World, at, codes, hold, job, local, parts, ranked_waits, seconds, stage, waits, z,
)
from tests.support.transactions import reload_session_fixture

pytestmark = both_databases
LOCAL = "local_qualification"


@pytest.fixture
def world(db_session):
    return World(db_session)


@pytest.fixture
def github(monkeypatch):
    return FakeActions().install(monkeypatch)


@pytest.mark.parametrize(("jobs", "expected"), [
    ([(1, "10:00", "10:30"), (2, "10:20", "10:50")], (3000, 3600)),
    ([(1, "10:00", "11:00"), (2, "10:10", "10:20")], (3600, 4200)),
    # Reported jobs with the same times are two jobs: only GitHub repeats a job under another id.
    ([(1, "10:00", "10:30"), (2, "10:00", "10:30")], (1800, 3600)),
], ids=["partial", "nested", "same-times"])
async def test_overlapping_jobs_count_once_in_elapsed_and_in_full_in_job_time(world, jobs, expected):
    task = await world.task()
    await world.report(task, *(local(*item) for item in jobs))
    assert seconds(await world.read(task), LOCAL) == expected


def said(read):
    """The read without who reported and when it arrived."""
    left_out = {"task_id", "reported_by", "received_at"}
    return {**{name: value for name, value in read.items() if name not in {"task_id", "entries"}},
            "entries": [{name: value for name, value in item.items() if name not in left_out} for item in read["entries"]]}


async def test_the_order_of_reports_does_not_matter(world):
    facts = [local(1, "10:00"), local(1, None, "10:30"), local(2, "10:20"), local(2, None, "10:50"),
             local(3, "11:00"), local(3, None, "11:10")]
    reads = []
    for order in ((0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0), (3, 0, 5, 2, 1, 4)):
        task = await world.task()
        for index in order:
            await world.report(task, facts[index])
        reads.append(said(await world.read(task)))
    assert reads[0] == reads[1] == reads[2]
    assert seconds(reads[0], LOCAL) == (3600, 4200)
    assert (stage(reads[0], LOCAL)["timed"], stage(reads[0], LOCAL)["unfinished"]) == (3, 0)


async def test_a_repeated_report_records_nothing(world):
    task = await world.task()
    jobs = [local(1, "10:00", "10:30"), local(2, "10:00", "10:30")]
    first = await world.report(task, *jobs)
    before = await world.read(task)
    again = await world.report(task, *jobs)
    assert (first.recorded, first.unchanged, again.recorded, again.unchanged) == (2, 0, 0, 2)
    assert len(await world.stage_events(task)) == 1
    assert await world.read(task) == before


async def test_an_end_reported_after_acceptance_completes_the_job_and_changes_no_task(world):
    task = await world.delivered(accepted="11:00")
    await world.report(task, local(1, "10:00"))
    read = await world.read(task)
    assert (stage(read, LOCAL)["unfinished"], stage(read, LOCAL)["elapsed_seconds"]) == (1, None)
    kept = (task.status, task.version, task.accepted_at, task.accepted_version, task.updated_at)
    await world.report(task, local(1, None, "10:30"))
    read = await world.read(task)
    assert (stage(read, LOCAL)["unfinished"], stage(read, LOCAL)["elapsed_seconds"]) == (0, 1800)
    assert (task.status, task.version, task.accepted_at, task.accepted_version, task.updated_at) == kept
    assert read["first_commit_to_acceptance"]["finished_at"] == z("11:00")


async def test_a_job_without_an_end_never_grows_with_the_clock(world, monkeypatch):
    task = await world.task()
    await world.report(task, local(1, "10:00"))
    now = await world.read(task)
    import app.utils.time as clock
    monkeypatch.setattr(clock, "utc_now", lambda: DAY + timedelta(days=10))
    monkeypatch.setattr(delivery_time_service, "utc_now", lambda: DAY + timedelta(days=10))
    assert await world.read(task) == now
    assert (stage(now, LOCAL)["elapsed_seconds"], stage(now, LOCAL)["unfinished"]) == (None, 1)
    assert now["history"] == "incomplete" and codes(now, LOCAL) == {("unfinished", None)}
    assert next(item for item in now["entries"] if item["stage"] == LOCAL)["started_at"] == z("10:00")


async def test_an_end_without_a_usable_start_stays_unknown(world):
    task = await world.task()
    await world.report(task, local("x", None, "10:30"))
    await world.report(task, local("y", "10:30"))
    await world.report(task, local("y", None, "10:00"))
    read = await world.read(task)
    row = stage(read, LOCAL)
    assert (row["timed"], row["unknown"], row["elapsed_seconds"]) == (0, 2, None)
    assert {item["external_id"]: item["code"] for item in read["entries"]} == {"x": "no_start", "y": "finish_before_start"}
    with pytest.raises(ValueError):
        DeliveryStagesWrite.model_validate({"entries": [local("z", "10:30", "10:00")]})


async def test_contradicting_times_count_only_after_an_editor_voids_them(world):
    for first, second in permutations(["10:30", "10:40"]):
        task = await world.task()
        await world.report(task, local(1, "10:00", first))
        await world.report(task, local(1, "10:00", second))
        read = await world.read(task)
        assert (stage(read, LOCAL)["unknown"], stage(read, LOCAL)["elapsed_seconds"]) == (1, None)
        assert read["entries"][0]["code"] == "conflicting_times"
        key = {name: value for name, value in local(1, "10:00").items() if name in {"source", "instance", "external_id"}}
        await world.report(task, local("1-corrected", "10:00", "10:30"), void=[key])
        read = await world.read(task)
        row = stage(read, LOCAL)
        assert (row["elapsed_seconds"], row["voided"], row["unknown"]) == (1800, 1, 0)

    task = await world.task()
    await world.report(task, local(2, "10:00", "10:30", outcome="passed"))
    await world.report(task, local(2, "10:00", "10:30", outcome="failed"))
    read = await world.read(task)
    assert seconds(read, LOCAL) == (1800, 1800) and read["entries"][0]["outcome"] == "unknown"


async def test_a_failed_attempt_stays_visible_after_its_retry(world):
    task = await world.task()
    await world.report(task, local(1, "10:00", "10:20", outcome="timed_out"),
                       local(1, "10:30", "10:50", outcome="passed", attempt=2))
    read = await world.read(task)
    row = stage(read, LOCAL)
    assert (*seconds(read, LOCAL), row["failed"], row["failed_seconds"]) == (2400, 2400, 1, 1200)
    assert [(item["attempt"], item["outcome"]) for item in read["entries"]] == [(1, "timed_out"), (2, "passed")]


@pytest.mark.parametrize("scope", ["source", "instance"])
async def test_the_same_external_id_from_two_systems_is_two_jobs(world, scope):
    task = await world.task()
    await world.report(task, local(77, "10:00", "10:30", **{scope: "a"}))
    await world.report(task, local(77, "10:10", "10:40", **{scope: "b"}))
    read = await world.read(task)
    assert seconds(read, LOCAL) == (2400, 3600) and len(read["entries"]) == 2


async def test_a_run_without_duration_telemetry_keeps_its_qualification_unknown(world):
    task = await world.task()
    run = await world.run(task, "10:00", "10:50", revision=R1)
    await world.report(task, local(1, "10:05", run_id=run.id))
    read = await world.read(task)
    assert stage(read, "preparation")["elapsed_seconds"] == 3000
    assert (stage(read, LOCAL)["elapsed_seconds"], stage(read, LOCAL)["unfinished"]) == (None, 1)


async def test_times_need_a_zone_and_are_not_in_the_future(world):
    task = await world.task()
    entry = {**local(1), "started_at": "2026-10-25T02:30:00+02:00", "finished_at": "2026-10-25T02:30:00+01:00"}
    await world.report(task, entry)
    read = await world.read(task)
    assert seconds(read, LOCAL) == (3600, 3600)
    assert (read["entries"][0]["started_at"], read["entries"][0]["finished_at"]) == (
        "2026-10-25T00:30:00Z", "2026-10-25T01:30:00Z")
    with pytest.raises(ValueError):
        DeliveryStagesWrite.model_validate({"entries": [{**local(2), "started_at": "2026-12-01T10:00:00"}]})
    await world.report(task, local(3, "09:00", "10:04"), now=at("10:00"))
    with pytest.raises(ValueError):
        await world.report(task, local(4, "09:00", "10:10"), now=at("10:00"))
    await world.db.rollback()
    await reload_session_fixture(world.db)
    assert len(await world.stage_events(task)) == 2


async def test_a_merge_before_its_approval_is_a_clock_order_and_no_wait(world, github):
    task = await world.delivered()
    github.pull(merged="10:00:00")
    await world.catch_up(task)
    await world.review(task, "09:55", "10:00:20", pull=39, revision=R1)
    read = await world.read(task)
    assert not waits(read, "awaiting_merge") and codes(read, "wait") == {("clock_order", None)}
    assert not [value for item in read["entries"] + read["largest_waits"] for value in item.values()
                if isinstance(value, int) and value < 0]


async def test_a_released_attempt_is_listed_and_not_counted_as_work(world):
    task = await world.task()
    first = await world.run(task, "10:00", "10:20", status="canceled")
    second = await world.run(task, "10:50", "11:20", revision=R1, generation=2)
    read = await world.read(task)
    row = stage(read, "preparation")
    assert (row["elapsed_seconds"], row["timed"], row["released"]) == (1800, 1, 1)
    assert [(item["run_id"], item["state"]) for item in read["entries"] if item["stage"] == "preparation"] == [
        (first.id, "released"), (second.id, "timed")]
    assert waits(read, "awaiting_worker") == [(1800, 1800)]


async def test_iteration_samples_leave_out_what_was_not_measured(world, github):
    for index, (first, accepted, deployed) in enumerate((
            ("10:00", "11:00", "11:10"), ("10:00", "12:00", "12:20"), ("10:00", "15:00", None), (None, "11:00", None),
            ("10:00", None, None))):
        number, merge = 50 + index, f"{index + 1:040x}"
        task = await world.delivered(pull=number)
        github.pull(number, merged="10:30", merge=merge)
        github.commits[number] = [github.commit(R1, first or "10:00", message="" if first else "WorkChord-Task: WC-999999")]
        await world.catch_up(task)
        if accepted:
            await world.accept(task, accepted)
        if deployed:
            await world.deploy(await world.release(task), merge, deployed)
    # A summary task with facts of its own is not work of the iteration.
    summary = await world.delivered(pull=70, is_summary=True)
    github.pull(70, merged="10:30", merge="7" * 40)
    await world.catch_up(summary)
    await world.accept(summary, "16:00")
    await world.report(summary, local(1, "08:00", "09:00"))
    canceled, superseded = await world.task(), await world.task()
    canceled.canceled_at = at("10:00")
    await world.db.commit()
    superseded.canceled_at = at("10:00")
    world.db.add(TaskReplacement(project_id=world.project.id, original_task_id=superseded.id, replacement_task_id=task.id,
                                 disposition="supersession", reason="Delivered elsewhere"))
    read = await world.read_iteration()
    assert read["first_commit_to_acceptance"] == {
        "count": 3, "median_seconds": 7200, "longest_seconds": 18000, "unknown": 1, "open": 1}
    assert read["acceptance_to_deployment"] == {
        "count": 2, "median_seconds": 900, "longest_seconds": 1200, "unknown": 2, "open": 1}
    assert (read["canceled_tasks"], read["superseded_tasks"], read["tasks_counted"]) == (1, 1, 5)
    assert stage(read, LOCAL)["elapsed_seconds"] is None


async def test_iteration_waits_rank_by_the_time_in_which_nothing_ran(world, github):
    owners = await ranked_waits(world, github)
    read = await world.read_iteration()
    ranked = [item for item in read["largest_waits"] if item["reason"] in {"awaiting_merge", "awaiting_worker"}]
    assert [item["alone_seconds"] for item in ranked] == [7200, 3000, 1200, 600, 100]
    assert [item["task_id"] for item in ranked] == [owners[value] for value in (7200, 3000, 1200, 600, 100)]
    samples = {item["reason"]: item for item in read["waits"]}
    assert samples["awaiting_merge"] == {"reason": "awaiting_merge", "count": 4, "median_seconds": 2100,
                                         "longest_seconds": 4000, "open": 0}
    assert (samples["awaiting_worker"]["count"], samples["blocked"]["count"], samples["blocked"]["open"]) == (1, 0, 1)
    held = next(item for item in read["open_waits"] if item["reason"] == "blocked")
    assert (held["task_id"], held["started_at"], held["seconds"]) == (owners["blocked"], z("10:00"), None)


async def test_reported_ids_of_two_tasks_are_two_jobs(world):
    for start, end in (("10:00", "10:30"), ("10:10", "10:40")):
        await world.report(await world.task(), local(1, start, end))
    row = stage(await world.read_iteration(), LOCAL)
    assert (row["elapsed_seconds"], row["job_seconds"], row["timed"], row["tasks"]) == (2400, 3600, 2, 2)


async def test_waits_need_evidence_and_open_ones_have_no_length(world):
    task = await world.task()
    await world.report(task, hold(1, "10:00", "12:00"))
    for refused in ({"evidence_url": None}, {"reason": "waiting_for_luck"}):
        entry = {name: value for name, value in {**hold(2, "10:00", "12:00"), **refused}.items() if value is not None}
        with pytest.raises(ValueError):
            DeliveryStagesWrite.model_validate({"entries": [entry]})
    assert waits(await world.read(task), "publication_hold") == [(7200, 7200)]

    task = await world.task()
    await world.event(task, "task_block", "10:00", {"reason": "Waiting"})
    await world.event(task, "task_unblock", "11:00")
    assert waits(await world.read(task), "blocked") == [(3600, 3600)]

    task = await world.task()
    world.db.add(TaskPostponement(task_id=task.id, from_status="planned", reason="Later", postponed_at=at("10:00"), task_version=1))
    read = await world.read(task)
    assert not read["largest_waits"]
    assert [(item["reason"], item["started_at"], item["seconds"]) for item in read["open_waits"]] == [("postponed", z("10:00"), None)]


async def test_reads_use_a_fixed_number_of_queries_and_never_cut_a_total(world, monkeypatch):
    counts = []
    for size in (10, 60):
        world.iteration = None
        for _ in range(size):
            task = await world.delivered(pull=39)
            await world.review(task, "09:55", "10:05", pull=39, revision=R1)
            await world.report(task, local(1, "09:10", "09:20"))
        engine, seen = world.db.get_bind(), []
        await world.db.refresh(world.iteration)

        def count(*args):
            seen.append(args[2])
        event.listen(engine, "before_cursor_execute", count)
        await world.read_iteration()
        event.remove(engine, "before_cursor_execute", count)
        counts.append(len(seen))
    assert counts[0] == counts[1]

    monkeypatch.setattr(delivery_time_service, "MAX_RECORDS", 5)
    for index in range(5):
        await world.report(task, local(10 + index, "09:10", "09:20"))
    with pytest.raises(CollectionLimitExceededError) as refused:
        await world.read(task)
    assert refused.value.detail()["code"] == "collection_limit_exceeded"


async def test_work_without_a_pull_request_link_names_what_it_cannot_show(world):
    task = await world.task()
    await world.run(task, "09:00", "09:50", revision=R1)
    await world.status(task, "09:50", "resolved")
    await world.accept(task, "11:00")
    read = await world.read(task)
    assert read["history"] == "incomplete"
    for name in ("ci", "merge", "main_checks", "deployment"):
        assert codes(read, name) == {("no_pull_request_link", None)}
    assert (await world.read_iteration())["tasks_without_pull_request"] == 1


@pytest.mark.parametrize("linked", [False, True])
async def test_only_work_without_a_pull_request_is_delivered_by_its_submitted_commit(world, github, linked):
    task = await world.task()
    if linked:
        await world.link(task, 40)
        github.pull(40)
    await world.run(task, "09:00", "09:50", revision=R1)
    await world.status(task, "09:50", "resolved")
    await world.accept(task, "11:05")
    release = await world.release(task)
    await world.deploy(release, "4" * 40, "12:00")
    await world.deploy(release, R1, "13:00")
    await world.catch_up(task)
    assert github.sent("/compare/") == []
    read = await world.read(task)
    span = read["acceptance_to_deployment"]
    if linked:
        assert (span["seconds"], span["code"]) == (None, "revision_not_confirmed")
        assert codes(read, "deployment") == {("revision_not_confirmed", None)}
        return
    assert (span["seconds"], codes(read, "deployment")) == (6900, set())
    for name in ("ci", "merge", "main_checks"):
        assert codes(read, name) == {("no_pull_request_link", None)}


async def test_a_reopened_task_waited_while_it_was_closed(world, github):
    """Accepted by a review and reopened by the command, as people do it; the times are set afterwards."""
    from sqlalchemy import select
    from app.models.task_status_log import TaskStatusLog
    task = await world.delivered(start="09:50", end="10:00")
    github.pull(merged="10:00")
    github.commits[39] = [github.commit(R1, "10:00")]
    await world.catch_up(task)

    async def review():
        await TaskBriefService(world.db).review(task.id, TaskReviewWrite(
            expected_version=task.version, brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
            verdict="accept", reason="Checked"))
        await world.db.commit()
        await world.db.refresh(task)
    await review()
    await TaskDomainService(world.db).command(task.id, TaskActionRequest(action="reopen", expected_version=task.version, reason="Again"))
    await world.db.commit()
    await world.db.refresh(task)
    assert task.accepted_at is None
    await world.status(task, "13:00", "resolved")
    await review()
    closings = (await world.db.scalars(select(TaskStatusLog).where(TaskStatusLog.task_id == task.id).order_by(TaskStatusLog.id))).all()
    for row, clock in zip(closings[-4:], ("11:00", "13:00", "13:00", "14:00"), strict=True):
        row.changed_at = at(clock)
    task.accepted_at, task.accepted_by_principal_id, task.accepted_version = at("14:00"), world.reviewer.id, task.version
    # The two reviews of a person have no start; their time of recording is not what this test is about.
    from app.models.task_brief import TaskReviewRecord
    await world.db.execute(TaskReviewRecord.__table__.update().where(TaskReviewRecord.task_id == task.id).values(created_at=at("10:00")))
    read = await world.read(task)
    assert parts(read["first_commit_to_acceptance"]) == (14400, 0, 7200, 7200)
    assert waits(read, "closed_before_reopen") == [(7200, 7200)]

    early = await world.delivered(pull=40)
    github.pull(40, merged="13:00", merge="9" * 40)
    github.commits[40] = [github.commit(R1, "15:00")]
    await world.catch_up(early)
    await world.accept(early, "14:00")
    span = (await world.read(early))["first_commit_to_acceptance"]
    assert (span["seconds"], span["code"]) == (None, "clock_order")


async def test_a_review_starts_with_the_submission_and_a_canceled_one_is_none(world):
    task = await world.delivered(end="10:30")
    await world.review(task, "10:00", "11:00", pull=39, revision=R1)
    read = await world.read(task)
    assert stage(read, "review")["elapsed_seconds"] == 1800
    assert not waits(read, "awaiting_review_assignment") and ("clock_order", None) not in codes(read, "wait")

    task = await world.delivered(end="10:30")
    await world.review(task, "10:40", state="cancelled")
    await world.review(task, "11:00", "11:20", pull=39, revision=R1)
    read = await world.read(task)
    row = stage(read, "review")
    assert (row["elapsed_seconds"], row["timed"], row["unfinished"]) == (1200, 1, 0)
    assert waits(read, "awaiting_review_assignment") == [(1800, 1800)]


async def test_a_wait_for_a_worker_ends_and_only_the_worker_blocks(world):
    task = await world.delivered(start="09:00", end="09:30")
    await world.review(task, "09:30", "10:00", verdict="reject")
    await world.status(task, "10:00", "active")
    await world.run(task, "10:40", "11:00", revision=R1, generation=2)
    assert waits(await world.read(task), "awaiting_worker") == [(2400, 2400)]

    task = await world.task()
    await world.run(task, "09:00", "10:00", status="failed")
    await world.event(task, "task_cancel", "10:30")
    task.canceled_at = at("10:30")
    assert waits(await world.read(task), "awaiting_worker") == [(1800, 1800)]

    task = await world.task()
    await world.run(task, "09:00", "10:00", revision=R1)
    await world.event(task, "agent.blocker", "09:30", {"blocker": "Not mine"}, actor=await world.actor())
    read = await world.read(task)
    assert not [item for item in read["largest_waits"] + read["open_waits"] if item["reason"] == "blocked"]

    task = await world.task()
    assignment = await world.review(task, "09:00", state="accepted")
    await world.run(task, "09:00", "10:00", assignment=assignment.id)
    assert stage(await world.read(task), "preparation")["timed"] == 0


async def test_both_merges_of_a_task_with_two_pull_requests_are_listed(world, github):
    task = await world.delivered(start="09:00", end="09:50")
    github.pull(merged="10:30", merge="9" * 40)
    github.run(1, job(1, "10:00", "10:10"))
    await world.catch_up(task)
    await world.accept(task, "10:40")
    await world.status(task, "11:00", "active")
    task.accepted_at = None
    await world.link(task, 40)
    await world.run(task, "11:00", "12:00", revision="2" * 40, pull=40, generation=2)
    await world.status(task, "12:00", "resolved")
    github.pull(40, head="2" * 40, branch="second", merged="13:30", merge=MERGE)
    github.run(2, job(2, "12:10", "12:20"), revision="2" * 40, branch="second")
    await world.catch_up(task)
    read = await world.read(task)
    assert [(item["pull_request"], item["target"], item["revision"]) for item in read["entries"] if item["stage"] == "merge"] == [
        ("example/project#39", "main", "9" * 40), ("example/project#40", "main", MERGE)]
    row = stage(read, "ci")
    assert (*seconds(read, "ci"), row["superseded"], row["superseded_seconds"]) == (1200, 1200, 1, 600)


async def test_an_editor_voids_a_false_wait_and_reports_stay_bounded(world):
    task = await world.task()
    await world.report(task, {**hold(1), "started_at": "2026-11-30T00:00:00Z", "finished_at": "2026-11-30T20:00:00Z"})
    key = {"source": "local-ci", "instance": "host-1", "external_id": "1"}
    await world.report(task, void=[key])
    read = await world.read(task)
    assert not read["largest_waits"] and not (await world.read_iteration())["waits"]
    listed = next(item for item in read["entries"] if item["reason"] == "publication_hold")
    assert listed["state"] == "voided" and listed["received_at"] and listed["voided_at"]
    assert listed["reported_by"]["kind"] == listed["voided_by"]["kind"] == "person"


def test_a_link_to_evidence_stays_a_plain_link(db_session_factory):
    for link in ("javascript:alert(1)", f"{REPO}/issues/7?token=1", f"{REPO}/issues/7#note"):
        with pytest.raises(ValueError):
            DeliveryStagesWrite.model_validate({"entries": [{**hold(1, "10:00", "11:00"), "evidence_url": link}]})


async def test_another_task_of_the_iteration_is_never_read_into_a_task(world):
    first, second = await world.task(), await world.task()
    await world.report(first, local(1, "10:00", "10:30"))
    assert stage(await world.read(second), LOCAL)["timed"] == 0
    with pytest.raises(LookupError):
        await DeliveryTimeService(world.db).for_task(10_000)
