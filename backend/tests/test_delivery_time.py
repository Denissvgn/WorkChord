"""Elapsed time is a union of intervals, job time their sum, and what is unknown stays unknown."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path

import pytest

from app.services import delivery_time as times
from app.services.delivery_time import Current, Entry, parse_time
from app.services.delivery_time_github import _TASK_LINE

DAY = datetime(2026, 12, 1, tzinfo=UTC)
REVISION, EARLIER, MERGE = "a" * 40, "b" * 40, "c" * 40
JOBS = json.loads((Path(__file__).parent / "fixtures/workflow-run-jobs.json").read_text())


def at(clock):
    hour, minute, *second = (int(part) for part in clock.split(":"))
    return DAY + timedelta(hours=hour, minutes=minute, seconds=second[0] if second else 0)


def entry(stage, start, end, **values):
    return Entry(stage, started_at=start, finished_at=end, **values)


def stage(entries, name):
    return next(row for row in times.stage_times(entries) if row["stage"] == name)


def parts(span):
    return span["seconds"], span["working_seconds"], span["waiting_only_seconds"], span["unexplained_seconds"]


def test_adjacent_jobs_join_and_one_missing_second_stays_unexplained():
    jobs = [entry("ci", at(start), at(end)) for start, end in (
        ("10:00", "10:30"), ("10:30", "11:00"), ("11:00:01", "11:30:01"))]
    assert (stage(jobs, "ci")["elapsed_seconds"], stage(jobs, "ci")["job_seconds"]) == (5400, 5400)
    span = times.span(at("10:00"), at("11:30:01"), jobs)
    assert parts(span) == (5401, 5400, 0, 1)
    assert span["largest_unexplained_seconds"] == 1


def recorded_window(*, checks_ended=True):
    """The totals of a recorded 23 h 35 min window laid end to end, with an hour of review inside local work."""
    def second(offset):
        return DAY + timedelta(seconds=offset)
    checks = entry("ci", second(52_680), second(70_620)) if checks_ended else entry(
        "ci", second(52_680), None, state="unfinished", code="unfinished")
    return second(0), second(84_900), [
        entry("local_qualification", second(0), second(52_680)), checks, entry("main_checks", second(70_620), second(80_340)),
        entry("review", second(3_600), second(7_200))]


def test_the_recorded_window_counts_the_overlapping_review_once():
    start, end, entries = recorded_window()
    span = times.span(start, end, entries)
    assert parts(span) == (84_900, 80_340, 0, 4_560)
    assert span["largest_unexplained_seconds"] == 4_560
    assert stage(entries, "review")["elapsed_seconds"] == 3_600


def test_a_missing_end_leaves_the_recorded_window_incomplete():
    start, end, entries = recorded_window(checks_ended=False)
    assert parts(times.span(start, end, entries)) == (84_900, 62_400, 0, 22_500)
    checks = stage(entries, "ci")
    assert (checks["unfinished"], checks["elapsed_seconds"], checks["job_seconds"]) == (1, None, None)
    missing = times.missing_stages(entries, Current(has_pull_request=True), first_commit=True, deployment=None)
    assert {"stage": "ci", "code": "unfinished", "runs": None} in missing


def test_stages_and_waits_are_cut_to_the_span():
    entries = [entry("preparation", at("09:00"), at("10:30")), entry("ci", at("10:15"), at("10:45")),
               entry("main_checks", at("11:50"), at("12:10")), entry("wait", at("10:20"), at("11:00"), reason="blocked"),
               entry("wait", at("10:40"), at("11:20"), reason="quota")]
    assert parts(times.span(at("10:00"), at("12:00"), entries)) == (7200, 3300, 2100, 1800)
    assert stage(entries, "preparation")["elapsed_seconds"] == 5400
    waits = times.rated_waits(entries)
    assert {wait.reason: wait.alone_seconds for wait in waits} == {"quota": 2100, "blocked": 900}
    assert [wait.reason for wait in times.largest(waits)] == ["quota", "blocked"]


def answer(jobs, *, attempt, updated, read, status="completed"):
    return {"workflow_run": 7, "stage": "ci", "pull_request": "example/project#39", "target": "main", "revision": REVISION,
            "status": status, "attempt": attempt, "created_at": "2026-12-27T01:07:51Z", "updated_at": updated,
            "read_at": read, "jobs": [{**job, "attempt": job["run_attempt"]} for job in jobs]}


def test_the_newest_answer_about_a_run_counts_whatever_arrives_later():
    both = JOBS["partial_rerun"]
    running = [{**job, "status": "in_progress", "conclusion": None, "completed_at": None}
               if job["name"] == "Backend (postgresql, rest)" and job["run_attempt"] == 2 else job for job in both]
    arrived = [
        answer(both, attempt=2, updated="2026-12-27T02:16:03Z", read="2026-12-27T03:00:00Z"),
        answer([job for job in both if job["run_attempt"] == 1], attempt=1, updated="2026-12-27T01:43:20Z",
               read="2026-12-27T04:00:00Z"),
        answer(running, attempt=2, updated="2026-12-27T01:50:00Z", read="2026-12-27T05:00:00Z", status="in_progress"),
    ]
    entries = times.run_entries(times.newest_answers(arrived)[7])
    row = stage(entries, "ci")
    assert (row["elapsed_seconds"], row["job_seconds"], row["timed"], row["unfinished"]) == (4028, 8561, 15, 0)


def listed(number, attempt, conclusion="success", *, created="10:00:00", runner=True):
    """One of several jobs with the same name, start and end, as an answer is stored."""
    return {"id": number, "attempt": attempt, "name": "Backend", "status": "completed", "conclusion": conclusion, "runner": runner,
            "steps": runner, "created_at": f"2026-12-01T{created}Z", "started_at": "2026-12-01T10:00:00Z",
            "completed_at": "2026-12-01T10:30:00Z"}


@pytest.mark.parametrize(("jobs", "expected", "timed", "queue"), [
    ([listed(2, 1, "failure", created="09:59:50"), listed(1, 1), listed(3, 2), listed(4, 2)], {("2", "failed"), ("1", "passed")}, 2, 10),
    ([listed(1, 1), listed(2, 2), listed(3, 2, "failure")], {("2", "passed"), ("3", "failed")}, 2, None),
    ([listed(1, None), listed(2, None)], {("1", "passed"), ("2", "passed")}, 2, None),
    ([listed(number, attempt, "cancelled", runner=False) for number, attempt in ((1, 1), (2, 1), (3, 2))],
     {("1", None), ("2", None)}, 0, 3600),
], ids=["tie", "most-in-the-second", "no-attempt", "never-ran"])
def test_equal_jobs_count_as_often_as_the_attempt_that_has_most_of_them(jobs, expected, timed, queue):
    entries = times.run_entries({**answer([], attempt=2, updated="", read=""), "jobs": jobs})
    assert {(item.external_id, item.outcome) for item in entries} == expected and len(entries) == len(expected)
    row = stage(entries, "ci")
    assert (row["timed"], row["queue_seconds"]) == (timed, queue)


COMPLETE = Current(submitted=True, revision=REVISION, merge_revision=MERGE, has_pull_request=True, review_recorded=True)


def delivered():
    return {
        "preparation": entry("preparation", at("09:00"), at("10:00"), revision=REVISION),
        "local_qualification": entry("local_qualification", at("09:30"), at("09:50"), revision=REVISION),
        "ci": entry("ci", at("10:00"), at("10:30"), revision=REVISION),
        "review": entry("review", at("10:00"), at("10:20"), revision=REVISION),
        "main_checks": entry("main_checks", at("10:40"), at("11:00"), revision=MERGE),
    }


@pytest.mark.parametrize(("change", "expected"), [
    ({}, []),
    ({"first_commit": False}, [("first_commit", "not_recorded")]),
    ({"without": "local_qualification"}, [("local_qualification", "not_recorded")]),
    ({"without": "ci"}, [("ci", "not_recorded")]),
    ({"without": "review", "current": {"review_recorded": False}}, [("review", "not_recorded")]),
    ({"without": "main_checks"}, [("main_checks", "not_recorded")]),
    ({"deployment": "revision_not_confirmed"}, [("deployment", "revision_not_confirmed")]),
    ({"without": "main_checks", "current": {"merge_revision": None}, "deployment": "revision_not_confirmed"},
     [("merge", "not_recorded"), ("main_checks", "not_recorded"), ("deployment", "revision_not_confirmed")]),
], ids=["all", "first-commit", "local", "ci", "review", "main", "deployment", "merge"])
def test_a_history_is_complete_only_with_every_stage(change, expected):
    entries = {name: item for name, item in delivered().items() if name != change.get("without")}
    missing = times.missing_stages(list(entries.values()), replace(COMPLETE, **change.get("current", {})),
                                   first_commit=change.get("first_commit", True), deployment=change.get("deployment"))
    assert [(item["stage"], item["code"]) for item in missing] == expected


def test_a_history_without_its_submitted_attempt_is_incomplete():
    entries = [item for name, item in delivered().items() if name != "preparation"]
    missing = times.missing_stages(entries, Current(has_pull_request=True), first_commit=True, deployment=None)
    assert ("preparation", "not_recorded") in [(item["stage"], item["code"]) for item in missing]


def test_checks_of_an_earlier_revision_do_not_complete_the_history():
    entries = [*delivered().values()]
    entries[2] = replace(entries[2], revision=EARLIER)
    missing = times.missing_stages(entries, COMPLETE, first_commit=True, deployment=None)
    assert [(item["stage"], item["code"]) for item in missing] == [("ci", "not_recorded_for_revision")]


def test_a_commit_s_task_line_does_not_reach_over_the_blank_lines_before_it():
    """Otherwise each of many blank lines is tried up to the end again, and a long commit message holds the server."""
    found = _TASK_LINE.search("Work\n" + "\n" * 100 + " WorkChord-Task: WC-7\nMore")
    assert (found.group(), found.group(1)) == (" WorkChord-Task: WC-7", " WC-7")


@pytest.mark.parametrize("value", ["0001-01-01T00:00:00+01:00", "9999-12-31T23:59:59-01:00", "soon", "", 5, None, ["2026-12-01"]])
def test_a_time_that_no_clock_can_hold_is_no_time(value):
    assert parse_time(value) is None
