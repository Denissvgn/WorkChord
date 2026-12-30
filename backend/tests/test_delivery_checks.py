"""The one summary of the checks GitHub lists for a commit."""

import collections
import itertools
import random

import pytest

from app.services.delivery_checks import CheckRun, check_run, stored_state, summarize
from app.services.github_status_service import GitHubStatusService


def runs(*outcomes):
    """Runs in id order; "name:outcome" names the check, and "running" has not ended."""
    found = []
    for number, text in enumerate(outcomes, 1):
        name, _, outcome = text.rpartition(":")
        found.append(CheckRun(name or "tests", number, outcome != "running",
                              None if outcome in ("running", "null") else outcome))
    return found


@pytest.mark.parametrize(("listed", "state", "counts"), [
    ((), "none", {}),
    (("success", "lint:skipped"), "success", {"success": 1, "skipped": 1}),
    (("neutral",), "success", {"neutral": 1}),
    (("skipped", "lint:skipped"), "none", {"skipped": 2}),
    (("lint:null",), "unknown", {"other": 1}),
    (("something_new",), "unknown", {"other": 1}),
    (("running", "lint:success"), "pending", {"running": 1, "success": 1}),
    # A failure that is known wins over a check that still runs.
    (("failure", "lint:running"), "failure", {"failure": 1, "running": 1}),
    (("lint:timed_out",), "failure", {"timed_out": 1}),
    (("lint:startup_failure",), "failure", {"startup_failure": 1}),
    (("lint:action_required",), "failure", {"action_required": 1}),
    (("stale",), "failure", {"stale": 1}),
    (("cancelled",), "failure", {"cancelled": 1}),
    (("cancelled", "running"), "pending", {"replaced": 1, "running": 1}),
    (("cancelled", "success"), "success", {"replaced": 1, "success": 1}),
    (("stale", "success"), "success", {"replaced": 1, "success": 1}),
    (("cancelled", "failure"), "failure", {"replaced": 1, "failure": 1}),
    # A skipped run did not run, so it takes over nothing.
    (("cancelled", "skipped", "lint:success"), "failure", {"cancelled": 1, "skipped": 1, "success": 1}),
    # Only cancelled and stale runs are replaced; a failure stays a failure.
    (("failure", "success"), "failure", {"failure": 1, "success": 1}),
    (("success", "cancelled"), "failure", {"success": 1, "cancelled": 1}),
    (("build:cancelled", "lint:success"), "failure", {"cancelled": 1, "success": 1}),
])
def test_the_state_of_a_commits_checks(listed, state, counts):
    found = summarize(runs(*listed))
    assert (found.state, found.counts) == (state, counts)


@pytest.mark.parametrize(("listed", "state"), [
    (("success",), "unknown"),
    (("skipped",), "unknown"),
    ((), "unknown"),
    (("running",), "pending"),
    (("failure", "lint:success"), "failure"),
    # The run that took a cancelled one over may be among those that were not read.
    (("cancelled",), "unknown"),
    (("stale", "lint:running"), "pending"),
])
def test_a_list_that_was_not_read_whole_proves_no_success(listed, state):
    assert summarize(runs(*listed), complete=False).state == state


def row(status="completed", conclusion="success", **values):
    return {"status": status, "conclusion": conclusion, **values}


@pytest.mark.parametrize(("answer", "state", "total"), [
    ({"total_count": 101, "check_runs": [row()] * 100}, "unknown", 100),
    ({"total_count": 1, "check_runs": [row(conclusion="skipped")]}, "none", 1),
    ({"total_count": 1, "check_runs": [row(conclusion=None)]}, "unknown", 1),
    ({"total_count": 2, "check_runs": [row(), "no row"]}, "unknown", 2),
    ({"total_count": 2, "check_runs": [row(), {"conclusion": "success"}]}, "unknown", 2),
    ({"total_count": 0, "check_runs": []}, "none", 0),
    ({"total_count": 3, "check_runs": []}, "unknown", 0),
    ({"check_runs": [row()]}, "success", 1),
    ({"total_count": 2, "check_runs": [row(conclusion="cancelled", id=1, name="Tests", app={"id": 7}),
                                       row(id=2, name="Tests", app={"id": 7})]}, "success", 2),
    # The same name from another application is another check.
    ({"total_count": 2, "check_runs": [row(conclusion="cancelled", id=1, name="Tests", app={"id": 7}),
                                       row(id=2, name="Tests", app={"id": 8})]}, "failure", 2),
])
def test_githubs_list_of_check_runs(answer, state, total):
    found = GitHubStatusService.checks_from_runs(answer)
    assert (found["checks_state"], found["checks_total"]) == (state, total)


def test_an_answer_without_a_list_counts_nothing():
    assert GitHubStatusService.checks_from_runs({"message": "no"}) == {"checks_state": "unknown", "checks_total": None}
    assert check_run(None) is None


@pytest.mark.parametrize(("state", "total", "counted", "said"), [
    ("success", 100, False, "unknown"),
    ("success", 99, False, "success"),
    ("success", 100, True, "success"),
    ("failure", 100, False, "failure"),
    ("success", None, False, "success"),
])
def test_an_old_success_of_a_full_page_proves_nothing(state, total, counted, said):
    assert stored_state(state, total, counted=counted) == said


OUTCOMES = ["running", "success", "neutral", "skipped", "failure", "timed_out", "cancelled", "stale", "null"]


def truth(history):
    """What happened, with each run's workflow known: a cancelled check is over only once it has run again."""
    by_check = collections.defaultdict(list)
    for check, outcome in history:
        by_check[check].append(outcome)
    standing = []
    for outcomes in by_check.values():
        for place, outcome in enumerate(outcomes):
            ran_again = any(later != "skipped" for later in outcomes[place + 1:])
            if not (outcome in ("cancelled", "stale") and ran_again):
                standing.append(outcome)
    if set(standing) & {"failure", "timed_out", "cancelled", "stale"}:
        return "failure"
    if "running" in standing:
        return "pending"
    if "null" in standing:
        return "unknown"
    return "success" if {"success", "neutral"} & set(standing) else "none"


def test_a_sample_of_histories_says_nothing_false():
    """Runs of up to two names from two workflows, some lists cut. Two workflows can share a check name, which
    the pull request's list cannot tell apart, and a cut list can hide a failure behind a run that still runs."""
    units = list(itertools.product(("build", "test"), ("w1", "w2"), OUTCOMES))
    chance = random.Random(1378)
    for _ in range(20_000):
        history = [chance.choice(units) for _ in range(chance.randint(0, 4))]
        cut = chance.randrange(len(history)) if history and chance.random() < 0.4 else None
        listed = [(number, name, outcome) for number, (name, _, outcome) in enumerate(history) if number != cut]
        said = summarize([CheckRun(name, number, outcome != "running", None if outcome in ("running", "null") else outcome)
                          for number, name, outcome in listed], complete=cut is None).state
        real = truth([((name, workflow), outcome) for name, workflow, outcome in history])
        if said in (real, "unknown"):
            continue
        shared_name = len({(n, w) for n, w, _ in history}) > len({n for n, _, _ in history})
        assert shared_name or (said == "pending" and cut is not None and real == "failure"), (history, cut, said, real)
