"""One summary of the checks GitHub lists for a commit, for pull requests and for merge commits alike.

A pure function: no database, no clock, no provider. ``success`` needs its own proof: every listed
check was read, ended, and passed or was skipped, and at least one passed. A failure that is known
wins over a check that still runs.
"""

from collections.abc import Hashable, Iterable
from dataclasses import dataclass
from datetime import timedelta
from typing import Any, Optional

PASSING = frozenset({"success", "neutral", "skipped"})
FAILING = frozenset({"failure", "timed_out", "startup_failure", "action_required", "cancelled", "stale"})
# Only these can be replaced: a newer run of the same check says what they never finished saying.
REPLACEABLE = frozenset({"cancelled", "stale"})
CONCLUSIONS = PASSING | FAILING
# The most check runs one read takes.
PAGE = 100
# Checks that were still running when read are named so only this long; afterwards nobody knows.
UNFINISHED_AFTER = timedelta(hours=2)


@dataclass(frozen=True)
class CheckRun:
    """One run of one check. ``key`` names the check; runs of one key are ordered by ``number``."""

    key: Optional[Hashable]
    number: Optional[int]
    completed: bool
    conclusion: Optional[str] = None


@dataclass(frozen=True)
class CheckSummary:
    state: str  # success, failure, pending, none or unknown
    counts: dict[str, int]


def _replaced(run: CheckRun, newest: dict[Hashable, int]) -> bool:
    return (run.completed and run.conclusion in REPLACEABLE and run.key is not None and run.number is not None
            and newest.get(run.key, run.number) > run.number)


def summarize(runs: Iterable[CheckRun], *, complete: bool = True) -> CheckSummary:
    """The state of one commit's checks and how many ended which way.

    ``complete`` is false when GitHub lists more runs than were read, or a row could not be used.
    A skipped run replaces nothing, because it did not run.
    """
    runs = list(runs)
    newest: dict[Hashable, int] = {}
    for run in runs:
        if run.key is not None and run.number is not None and not (run.completed and run.conclusion == "skipped"):
            newest[run.key] = max(newest.get(run.key, run.number), run.number)
    counts: dict[str, int] = {}
    kept: list[str] = []
    for run in runs:
        if _replaced(run, newest):
            name = "replaced"
        else:
            name = "running" if not run.completed else run.conclusion if run.conclusion in CONCLUSIONS else "other"
            kept.append(name)
        counts[name] = counts.get(name, 0) + 1
    # A newer run of a cancelled or stale one may be among those that were not read.
    failing = FAILING if complete else FAILING - REPLACEABLE
    if any(name in failing for name in kept):
        state = "failure"
    elif "running" in kept:
        state = "pending"
    elif not complete or any(name not in PASSING for name in kept):
        state = "unknown"
    elif "success" in kept or "neutral" in kept:
        state = "success"
    else:
        state = "none"
    return CheckSummary(state, counts)


def _number(value: Any) -> Optional[int]:
    return value if type(value) is int else None


def stored_state(state: Optional[str], total: Any, *, counted: bool) -> Optional[str]:
    """A stored check state as it may be said today.

    A read that stored no counts took one page of at most 100 runs and called it success without knowing
    whether more were listed, so a success with a full page proves nothing.
    """
    if state == "success" and not counted and type(total) is int and total >= PAGE:
        return "unknown"
    return state


def check_run(item: Any) -> Optional[CheckRun]:
    """One row of GitHub's check run list; None when it cannot be used."""
    if not isinstance(item, dict) or not isinstance(item.get("status"), str):
        return None
    app, name = item.get("app"), item.get("name")
    app_id = _number(app.get("id")) if isinstance(app, dict) else None
    conclusion = item.get("conclusion")
    return CheckRun(key=(app_id, name) if isinstance(name, str) else None, number=_number(item.get("id")),
                    completed=item["status"] == "completed", conclusion=conclusion if isinstance(conclusion, str) else None)
