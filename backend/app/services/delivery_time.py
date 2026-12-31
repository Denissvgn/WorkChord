"""Interval arithmetic for elapsed delivery time.

Pure functions over recorded facts: no database, no clock, no provider. Overlapping
work counts once in elapsed time and in full in job time. An interval without a
recorded end adds nothing, and the current time never stands in for one. Nothing here
says how much effort, cost or model usage a delivery took.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from statistics import median
from typing import Any, Optional

from app.utils.time import as_utc

# The task event that keeps what catch-up read and what was reported.
STAGES_RECORDED = "delivery.stages_recorded"
STAGES = ("preparation", "local_qualification", "ci", "review", "main_checks")
# What a complete history needs, in delivery order.
HISTORY_STAGES = ("first_commit", "preparation", "local_qualification", "ci", "review", "merge", "main_checks", "deployment")
PULL_REQUEST_STAGES = ("ci", "merge", "main_checks", "deployment")
FAILED_OUTCOMES = frozenset({"failed", "timed_out"})
LARGEST_WAITS = 10

CONCLUSIONS = {
    "success": "passed", "neutral": "passed",
    "failure": "failed", "startup_failure": "failed", "action_required": "failed",
    "timed_out": "timed_out",
    "cancelled": "cancelled", "stale": "cancelled",
}

Interval = tuple[datetime, datetime]


@dataclass(frozen=True)
class Entry:
    """One stage interval, moment or wait, with what it belongs to and who stated it."""

    stage: str
    task_id: Optional[int] = None
    # timed, unfinished, unknown, released, voided, or moment (an instant such as a merge)
    state: str = "timed"
    code: Optional[str] = None
    reason: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    queued_at: Optional[datetime] = None
    outcome: Optional[str] = None
    pull_request: Optional[str] = None
    attempt: Optional[int] = None
    source: str = "workchord"
    instance: Optional[str] = None
    external_id: Optional[str] = None
    name: Optional[str] = None
    target: Optional[str] = None
    revision: Optional[str] = None
    run_id: Optional[int] = None
    assignment_id: Optional[int] = None
    workflow_run: Optional[int] = None
    origin: str = "workchord"
    evidence_url: Optional[str] = None
    reported_by: Optional[dict[str, Any]] = None
    received_at: Optional[datetime] = None
    voided_by: Optional[dict[str, Any]] = None
    voided_at: Optional[datetime] = None
    superseded: bool = False
    # For the wait of a job that never got a runner: the stage in whose queue it stood.
    queue_stage: Optional[str] = None
    alone_seconds: Optional[int] = None
    # Where several tasks read one workflow run, the newest answer counts.
    rank: tuple = field(default=(), compare=False)

    @property
    def interval(self) -> Optional[Interval]:
        if self.state != "timed" or self.started_at is None or self.finished_at is None:
            return None
        return self.started_at, self.finished_at

    @property
    def queue(self) -> Optional[Interval]:
        if self.state in {"voided", "unknown"} or self.queued_at is None or self.started_at is None:
            return None
        return (self.queued_at, self.started_at) if self.queued_at < self.started_at else None

    @property
    def seconds(self) -> Optional[int]:
        return None if self.interval is None else length(self.interval)


@dataclass(frozen=True)
class Current:
    """What the task's current submission is, as the history is judged against it."""

    submitted: bool = False
    revision: Optional[str] = None
    merge_revision: Optional[str] = None
    has_pull_request: bool = False
    review_recorded: bool = False


@dataclass(frozen=True)
class Unread:
    """A stage whose provider facts could not be read, and how many workflow runs that leaves."""

    stage: str
    code: str
    runs: Optional[int] = None


def length(interval: Interval) -> int:
    return int((interval[1] - interval[0]).total_seconds())


def union(intervals: Iterable[Interval]) -> list[Interval]:
    """The covered time as disjoint intervals in order; adjacent ones are joined."""
    merged: list[Interval] = []
    for start, end in sorted(item for item in intervals if item[0] < item[1]):
        if merged and start <= merged[-1][1]:
            if end > merged[-1][1]:
                merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return merged


def total(intervals: Iterable[Interval]) -> int:
    return sum(length(item) for item in intervals)


def subtract(intervals: Iterable[Interval], covered: Iterable[Interval]) -> list[Interval]:
    """The part of ``intervals`` that ``covered`` leaves open."""
    rest = []
    cover = union(covered)
    for start, end in union(intervals):
        for other_start, other_end in cover:
            if other_end <= start or other_start >= end:
                continue
            if other_start > start:
                rest.append((start, other_start))
            start = max(start, other_end)
            if start >= end:
                break
        if start < end:
            rest.append((start, end))
    return rest


def clip(intervals: Iterable[Interval], span: Interval) -> list[Interval]:
    cut = ((max(start, span[0]), min(end, span[1])) for start, end in intervals)
    return [item for item in cut if item[0] < item[1]]


def _work(entries: Iterable[Entry]) -> list[Interval]:
    return union(entry.interval for entry in entries if entry.stage != "wait" and entry.interval)


def _waits(entries: Iterable[Entry]) -> list[Interval]:
    found = [entry.interval for entry in entries if entry.stage == "wait" and entry.interval]
    found += [entry.queue for entry in entries if entry.stage != "wait" and entry.queue]
    return union(found)


def stage_times(entries: Sequence[Entry]) -> list[dict[str, Any]]:
    """Elapsed and job time per stage. A stage without a finished interval has null, never 0."""
    rows = []
    for stage in STAGES:
        found = [entry for entry in entries if entry.stage == stage]
        timed = [entry for entry in found if entry.interval]
        queues = [entry.queue for entry in found if entry.queue]
        queues += [entry.interval for entry in entries if entry.queue_stage == stage and entry.interval]
        failed = [entry for entry in timed if entry.outcome in FAILED_OUTCOMES]
        superseded = [entry for entry in timed if entry.superseded]

        def count(state):
            return sum(entry.state == state for entry in found)

        rows.append({
            "stage": stage,
            "elapsed_seconds": total(union(entry.interval for entry in timed)) if timed else None,
            "job_seconds": total(entry.interval for entry in timed) if timed else None,
            "queue_elapsed_seconds": total(union(queues)) if queues else None,
            "queue_seconds": total(queues) if queues else None,
            "timed": len(timed), "unfinished": count("unfinished"), "unknown": count("unknown"),
            "failed": len(failed), "failed_seconds": total(entry.interval for entry in failed),
            "superseded": len(superseded), "superseded_seconds": total(entry.interval for entry in superseded),
            "released": count("released"), "voided": count("voided"),
        })
    return rows


def span(start: Optional[datetime], end: Optional[datetime], entries: Sequence[Entry], *,
         reached: bool = True, code: Optional[str] = None) -> dict[str, Any]:
    """Split the time between two moments into working, waiting only and unexplained.

    Everything is cut to the span first, so the three parts always add up to its seconds.
    ``reached`` says whether the end has happened; a missing moment keeps its ``code``.
    """
    result: dict[str, Any] = {
        "state": "open" if not reached else "unknown", "code": None if not reached else code,
        "started_at": start, "finished_at": end, "seconds": None, "working_seconds": None,
        "waiting_only_seconds": None, "unexplained_seconds": None, "largest_unexplained_seconds": None}
    if not reached or start is None or end is None or code is not None:
        return result
    if end < start:
        return {**result, "code": "clock_order"}
    whole = (start, end)
    working = clip(_work(entries), whole)
    waiting = subtract(clip(_waits(entries), whole), working)
    unexplained = subtract([whole], [*working, *waiting])
    return {**result, "state": "complete", "seconds": length(whole), "working_seconds": total(working),
            "waiting_only_seconds": total(waiting), "unexplained_seconds": total(unexplained),
            "largest_unexplained_seconds": max((length(item) for item in unexplained), default=0)}


def queue_waits(entries: Iterable[Entry]) -> list[Entry]:
    """The time each job waited for a runner, as waits of their own."""
    return [replace(entry, stage="wait", reason="queue", state="timed", code=None, outcome=None, queued_at=None,
                    started_at=entry.queue[0], finished_at=entry.queue[1])
            for entry in entries if entry.stage != "wait" and entry.queue]


def rated_waits(entries: Sequence[Entry]) -> list[Entry]:
    """Every finished wait with the part of it during which no stage ran."""
    work = _work(entries)
    found = [entry for entry in entries if entry.stage == "wait" and entry.interval] + queue_waits(entries)
    return [replace(entry, alone_seconds=total(subtract([entry.interval], work))) for entry in found]


def largest(waits: Iterable[Entry]) -> list[Entry]:
    """The longest waits, first by the time in which nothing else happened, then by their full length."""
    return sorted(waits, key=lambda entry: (-(entry.alone_seconds or 0), -(entry.seconds or 0), entry.started_at,
                                            entry.task_id or 0, entry.reason or ""))[:LARGEST_WAITS]


def open_waits(entries: Iterable[Entry]) -> list[Entry]:
    return sorted((entry for entry in entries if entry.stage == "wait" and entry.state == "unfinished"),
                  key=lambda entry: (entry.started_at, entry.task_id or 0, entry.reason or ""))


def sample(values: Sequence[int]) -> dict[str, Any]:
    return {"count": len(values), "median_seconds": int(median(values)) if values else None,
            "longest_seconds": max(values, default=None)}


def span_samples(spans: Sequence[dict[str, Any]]) -> dict[str, Any]:
    values = [item["seconds"] for item in spans if item["state"] == "complete"]
    return {**sample(values), "unknown": sum(item["state"] == "unknown" for item in spans),
            "open": sum(item["state"] == "open" for item in spans)}


def wait_samples(waits: Iterable[Entry], still_open: Iterable[Entry]) -> list[dict[str, Any]]:
    """How often each reason occurred, its median and longest, and how many still last."""
    waits, still_open = list(waits), list(still_open)
    return [{"reason": reason, **sample([entry.seconds for entry in waits if entry.reason == reason]),
             "open": sum(entry.reason == reason for entry in still_open)}
            for reason in sorted({entry.reason for entry in [*waits, *still_open]})]


def missing_stages(entries: Sequence[Entry], current: Current, *, first_commit: bool, deployment: Optional[str],
                   unread: Sequence[Unread] = (), wait_codes: Iterable[str] = ()) -> list[dict[str, Any]]:
    """What keeps the history incomplete; an empty list means that it is complete.

    A stage counts only for the current submission: checks and local qualification of its commit,
    main checks of its merge commit. ``deployment`` is null when a deployment contains the work,
    otherwise the reason why none is known.
    """
    found: list[dict[str, Any]] = []

    def add(stage, code, runs=None):
        item = {"stage": stage, "code": code, "runs": runs}
        if item not in found:
            found.append(item)

    unread_stages = {item.stage for item in unread}
    timed = [entry for entry in entries if entry.interval]
    recorded = {
        "first_commit": first_commit,
        "preparation": current.submitted,
        "review": current.review_recorded,
        "merge": current.merge_revision is not None,
        "deployment": deployment is None,
    }
    for stage, revision in (("local_qualification", current.revision), ("ci", current.revision),
                            ("main_checks", current.merge_revision)):
        recorded[stage] = revision is not None and any(
            entry.stage == stage and entry.revision == revision for entry in timed)
    for stage in HISTORY_STAGES:
        if recorded[stage] or stage in unread_stages:
            continue
        if stage in PULL_REQUEST_STAGES and not current.has_pull_request:
            add(stage, "no_pull_request_link")
        elif any(entry.stage == stage and entry.state in {"unfinished", "unknown"} for entry in entries):
            continue  # Named below, with what is wrong about it.
        elif stage in {"local_qualification", "ci", "main_checks"} and any(entry.stage == stage for entry in timed):
            add(stage, "not_recorded_for_revision")
        else:
            add(stage, deployment if stage == "deployment" and deployment else "not_recorded")
    for entry in entries:
        if entry.state in {"unfinished", "unknown"}:
            add(entry.stage, entry.state)
    for item in unread:
        add(item.stage, item.code, item.runs)
    for code in wait_codes:
        add("wait", code)
    order = {stage: index for index, stage in enumerate((*HISTORY_STAGES, "wait"))}
    return sorted(found, key=lambda item: (order[item["stage"]], item["code"]))


def answer_rank(answer: dict[str, Any]) -> tuple:
    """Newer answers about one workflow run rank higher, whatever order they arrived in."""
    return answer.get("attempt") or 0, answer.get("updated_at") or "", answer.get("read_at") or ""


def newest_answers(answers: Iterable[dict[str, Any]], *, key: str = "workflow_run") -> dict[Any, dict[str, Any]]:
    """The newest whole answer per key: it holds every attempt, so it replaces the older one."""
    newest: dict[Any, dict[str, Any]] = {}
    for answer in answers:
        known = newest.get(answer[key])
        if known is None or answer_rank(answer) > answer_rank(known):
            newest[answer[key]] = answer
    return newest


@dataclass
class Compared:
    """What catch-up stored about merge commits: the checks after the merge and comparisons with deployed revisions."""

    # Per pull request, the newest verdict of the checks on its merge commit.
    post_merge: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Per deployment and merge commit, whether the deployed revision contains it.
    contains: dict[tuple[int, str], bool] = field(default_factory=dict)
    # The same per merge commit and revision, where the revision was stored.
    revisions: dict[tuple[str, str], bool] = field(default_factory=dict)
    # Merge commit and revision that GitHub did not know in the repository.
    not_found: set[tuple[str, str]] = field(default_factory=set)

    def add(self, payload: dict[str, Any]) -> None:
        """One record that catch-up wrote."""
        self.post_merge = newest_answers([*self.post_merge.values(), *payload.get("post_merge", [])], key="pull_request")
        for item in payload.get("contains", []):
            self.contains[(item["deployment_id"], item["merge_commit"])] = item["contained"]
            if revision := item.get("revision"):
                self.revisions[(item["merge_commit"], revision)] = item["contained"]
        self.not_found.update((item["merge_commit"], item["revision"]) for item in payload.get("not_found", []))

    def answers(self, merge: str, deployed: Iterable[tuple[int, str]]) -> dict[str, bool]:
        """Per revision whether it contains the merge commit. ``deployed`` gives deployment ids with their revisions,
        for comparisons that were stored per deployment."""
        found = {revision: answer for (commit, revision), answer in self.revisions.items() if commit == merge}
        for number, revision in deployed:
            if (number, merge) in self.contains:
                found.setdefault(revision, self.contains[(number, merge)])
        return found

    def unfound(self, merge: str) -> set[str]:
        return {revision for commit, revision in self.not_found if commit == merge}


def run_entries(answer: dict[str, Any], **shared: Any) -> list[Entry]:
    """The jobs of one workflow run, and the waits of those that never got a runner.

    A job that was skipped, or that did not end after its start, is left out. A run that is
    still going is one unfinished entry of its own.
    """
    base = {**shared, "stage": answer["stage"], "source": "github", "instance": "github.com", "origin": "github",
            "workflow_run": answer["workflow_run"], "revision": answer["revision"], "target": answer.get("target"),
            "pull_request": answer.get("pull_request"), "rank": answer_rank(answer)}
    ran: list[tuple] = []
    waited: list[tuple] = []
    for job in answer["jobs"]:
        created, start, end = (parse_time(job.get(name)) for name in ("created_at", "started_at", "completed_at"))
        if job.get("status") != "completed" or job.get("conclusion") == "skipped" or end is None:
            continue
        if _never_ran(job):
            if created is not None and created < end:
                waited.append((job, created, end))
        elif start is not None and start < end:
            ran.append((job, start, end, created if created is not None and created < start else None))
    entries = [Entry(
        **base, external_id=str(job["id"]), attempt=job.get("attempt"), name=job["name"],
        queued_at=queued, started_at=start, finished_at=end,
        outcome=CONCLUSIONS.get(job.get("conclusion"), "unknown")) for job, start, end, queued in _without_copies(ran)]
    entries += [Entry(
        **{**base, "stage": "wait"}, reason="queue", queue_stage=answer["stage"], external_id=str(job["id"]),
        attempt=job.get("attempt"), name=job["name"], started_at=start, finished_at=end)
        for job, start, end in _without_copies(waited)]
    if answer.get("status") != "completed":
        entries.append(Entry(
            **base, state="unfinished", code="unfinished", external_id=f"run-{answer['workflow_run']}",
            attempt=answer.get("attempt"), started_at=parse_time(answer.get("created_at"))))
    return entries


def _never_ran(job: dict[str, Any]) -> bool:
    """Whether no runner took this completed job. GitHub gives such a job a start all the same: its creation.

    ``runner`` is null where the answer did not say, and then the times decide.
    """
    return job.get("runner") is False and not job.get("steps")


def _without_copies(jobs: list[tuple]) -> list[tuple]:
    """Each job once.

    A rerun lists the jobs that it does not repeat again, under new ids with their old start and end.
    Within one attempt two equal jobs are two, so the attempt that has most of them says how many there are.
    """
    groups: dict[tuple, dict[int, list[tuple]]] = {}
    for item in jobs:
        job = item[0]
        copies = groups.setdefault((job["name"], job.get("started_at"), job.get("completed_at")), {})
        copies.setdefault(job.get("attempt") or 0, []).append(item)
    kept: list[tuple] = []
    for copies in groups.values():
        kept += min(copies.items(), key=lambda attempt: (-len(attempt[1]), attempt[0]))[1]
    return kept


def parse_time(value: Any) -> Optional[datetime]:
    """A recorded or provider time in UTC, cut to the second; None when absent or malformed."""
    try:
        if isinstance(value, str) and value:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return as_utc(value).replace(microsecond=0) if isinstance(value, datetime) else None
    except (ValueError, OverflowError):  # The first and the last day can lie outside the calendar in UTC.
        return None


def shared_once(entries: Iterable[Entry]) -> list[Entry]:
    """Entries of several tasks, with each job of a shared workflow run once, from its newest answer.

    Only provider ids name the same job for every task; a reported id is its reporter's own.
    """
    entries = list(entries)
    newest: dict[int, tuple] = {}
    for entry in entries:
        if entry.workflow_run is not None:
            newest[entry.workflow_run] = max(newest.get(entry.workflow_run, ()), entry.rank)
    kept, seen = [], set()
    for entry in entries:
        if entry.workflow_run is not None:
            key = (entry.workflow_run, entry.external_id, entry.stage, entry.reason)
            if entry.rank != newest[entry.workflow_run] or key in seen:
                continue
            seen.add(key)
        kept.append(entry)
    return kept
