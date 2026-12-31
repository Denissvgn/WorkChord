"""Record and read the elapsed delivery time of tasks.

Most moments of a delivery are stored already: attempts, review assignments, approvals,
merges, acceptance and deployments. They are computed when read. What is stored nowhere
else goes into the task event ledger as ``delivery.stages_recorded``: what GitHub catch-up
read about workflow runs, commits and containment, and what an adapter or agent reported.
Neither changes the task, its version, its status or its plan.
"""

import asyncio
import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from functools import cached_property
from typing import Any, Optional

from sqlalchemy import select, update

from app.authority import AuthorityError, require_project
from app.commands import PlanningConflict, atomic_command
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.iteration import Iteration
from app.models.release import Release, ReleaseDeployment, release_tasks
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.models.task_merge_approval import TaskMergeApproval
from app.models.task_postponement import TaskPostponement
from app.models.task_status_log import TaskStatusLog
from app.query_limits import MAX_BOUNDED_LIST_ITEMS, MAX_ITERATION_TREE_TASKS, CollectionLimitExceededError
from app.schemas.delivery_time import (
    DeliveryStagesReceipt, DeliveryStagesWrite, DeliveryTimeResponse, IterationDeliveryTimeResponse,
)
from app.services import delivery_time as times
from app.services.delivery_evidence import delivery_evidence, has_delivery_state
from app.services.delivery_time import STAGES_RECORDED, Compared, Current, Entry, Unread, parse_time
from app.services.external_link_service import current_link_observation
from app.utils.github_links import commit_url_sha, full_commit_sha, pull_request_key
from app.utils.time import as_utc, utc_now

MAX_RECORDS = 20_000
MAX_TASK_REPORT_ENTRIES = 2_000
CLOCK_ALLOWANCE = timedelta(minutes=5)
_CANCELED_EVENTS = ("task_cancel", "execution_canceled", "task_replaced", "task_superseded")
_FACT_EVENTS = ("task_block", "task_unblock", "agent.blocker", "agent.verification_approval",
                "agent.verification_verdict", *_CANCELED_EVENTS)
# What a repeated report of one key may add but never change.
_FIXED = ("stage", "run_id", "revision", "reason", "evidence_url")
_STATED = ("started_at", "finished_at", "outcome")


@dataclass
class Reported:
    """Everything stated about one reported key. The order of the statements does not matter."""

    fixed: dict[str, Any] = field(default_factory=dict)
    stated: dict[str, set] = field(default_factory=lambda: {name: set() for name in _STATED})
    reported_by: Optional[dict[str, Any]] = None
    received_at: Optional[datetime] = None
    voided_by: Optional[dict[str, Any]] = None
    voided_at: Optional[datetime] = None

    def news(self, item: dict[str, Any]) -> bool:
        return (any(item.get(name) is not None and self.fixed.get(name) is None for name in _FIXED)
                or any(item.get(name) is not None and item[name] not in self.stated[name] for name in _STATED))

    def contradicts(self, item: dict[str, Any]) -> bool:
        return any(None not in (item.get(name), self.fixed.get(name)) and item[name] != self.fixed[name]
                   for name in _FIXED)

    def add(self, item: dict[str, Any]) -> None:
        for name in _FIXED:
            if self.fixed.get(name) is None and item.get(name) is not None:
                self.fixed[name] = item[name]
        for name in _STATED:
            if item.get(name) is not None:
                self.stated[name].add(item[name])


@dataclass
class Recorded:
    """The recorded stage facts of one task."""

    reports: dict[tuple, Reported] = field(default_factory=dict)
    report_entries: int = 0
    answers: dict[int, dict[str, Any]] = field(default_factory=dict)
    commits: dict[str, dict[str, Any]] = field(default_factory=dict)
    compared: Compared = field(default_factory=Compared)
    unread: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    # Per pull request, the workflow runs whose own read failed last and that are not stored since, each with
    # its turn among all of them.
    failed_runs: dict[str, list[list[int]]] = field(default_factory=dict)
    covered_at: dict[str, tuple] = field(default_factory=dict)

    def add(self, event) -> None:
        payload = json.loads(event.payload)
        if payload.get("origin") == "reported":
            self._add_report(event, payload)
            return
        read_at = payload.get("read_at") or ""
        self.answers = times.newest_answers([*self.answers.values(), *payload.get("runs", [])])
        self.commits = times.newest_answers([*self.commits.values(), *payload.get("commits", [])], key="pull_request")
        self.compared.add(payload)
        for key in payload.get("covered", []):
            if (read_at, event.id) > self.covered_at.get(key, ("", 0)):
                self.covered_at[key] = (read_at, event.id)
                self.unread[key] = [item for item in payload.get("unread", []) if item["pull_request"] == key]
                self.failed_runs[key] = payload.get("failed_runs", {}).get(key, [])

    @property
    def contains(self) -> dict[tuple[int, str], bool]:
        return self.compared.contains

    def _add_report(self, event, payload) -> None:
        party = _party(event, payload)
        entries = payload.get("entries", [])
        self.report_entries += len(entries)
        for item in entries:
            known = self.reports.setdefault(_key(item), Reported(reported_by=party, received_at=parse_time(event.created_at)))
            known.add(item)
        for item in payload.get("void", []):
            known = self.reports.get(_key(item))
            if known is not None and known.voided_at is None:
                known.voided_by, known.voided_at = party, parse_time(event.created_at)


@dataclass
class Verdict:
    recorded_at: datetime
    outcome: str
    # The task versions its events name: a review record of one of them is this verdict, not another person's.
    versions: set[Optional[int]] = field(default_factory=set)

    @property
    def at(self) -> datetime:
        return self.recorded_at.replace(microsecond=0)


@dataclass
class Facts:
    """The stored facts of one task that its times are computed from."""

    task: Task
    recorded: Recorded = field(default_factory=Recorded)
    events: list = field(default_factory=list)
    runs: list[AgentRun] = field(default_factory=list)
    assignments: list[AgentTaskAssignment] = field(default_factory=list)
    reviews: list[TaskReviewRecord] = field(default_factory=list)
    approvals: list[TaskMergeApproval] = field(default_factory=list)
    statuses: list[TaskStatusLog] = field(default_factory=list)
    postponements: list[TaskPostponement] = field(default_factory=list)
    links: list[ExternalLink] = field(default_factory=list)
    deployments: list = field(default_factory=list)
    evidence: Any = None

    @cached_property
    def execution_runs(self) -> list[AgentRun]:
        reviewing = {row.id for row in self.assignments if row.purpose == "verification"}
        return [run for run in self.runs if run.assignment_id is None or run.assignment_id not in reviewing]

    @cached_property
    def submissions(self) -> list[tuple[datetime, AgentRun]]:
        return [(parse_time(run.ended_at), run) for run in self.execution_runs if run.status == "succeeded" and run.ended_at]

    @cached_property
    def verdicts(self) -> dict[int, Verdict]:
        """The first verdict or approval of each review assignment."""
        found: dict[int, Verdict] = {}
        for event in self.events:
            if event.event_type in {"agent.verification_approval", "agent.verification_verdict"}:
                payload = json.loads(event.payload)
                if (assignment := payload.get("assignment_id")) is not None:
                    outcome = "failed" if payload.get("verdict") == "reject" else "passed"
                    known = found.setdefault(assignment, Verdict(as_utc(event.created_at), outcome))
                    known.versions.add(payload.get("task_version"))
        return found

    @cached_property
    def review_assignments(self) -> list[AgentTaskAssignment]:
        """A canceled assignment without a verdict reviewed nothing."""
        return [row for row in self.assignments if row.purpose == "verification"
                and (row.id in self.verdicts or row.state in {"queued", "accepted"})]


@dataclass
class TaskTime:
    """The computed times of one task."""

    task_id: int
    entries: list[Entry]
    waits: list[Entry]
    open_waits: list[Entry]
    missing: list[dict[str, Any]]
    acceptance: dict[str, Any]
    deployment: dict[str, Any]
    has_pull_request: bool
    submitted_at: Optional[datetime]
    merged_at: Optional[datetime]

    @property
    def history(self) -> str:
        return "incomplete" if self.missing else "complete"


def _party(event, payload) -> dict[str, Any]:
    if event.actor_type == "agent":
        return {"kind": "agent", "id": event.actor_id}
    return {"kind": "operator" if event.actor_type == "admin" else "person", "id": payload.get("principal_id")}


def _key(item) -> tuple:
    return item["source"], item["instance"], item["external_id"], item["attempt"]


def _text(value: datetime) -> str:
    return as_utc(value).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class DeliveryTimeService:
    def __init__(self, db):
        self.db = db

    # Writing

    @atomic_command
    async def record(self, task_id: int, data: DeliveryStagesWrite, *, now: Optional[datetime] = None) -> DeliveryStagesReceipt:
        """Record what an adapter or agent knows about a task's stages, or void reported entries.

        A repeated report adds nothing. The key names the system that did the work, so another
        client that reports the same job adds nothing either.
        """
        task = await self.db.scalar(select(Task).where(Task.id == task_id))
        if task is None:
            raise LookupError("Task not found or inaccessible")
        await self._require_reporter(task, voids=bool(data.void))
        latest = as_utc(now or utc_now()) + CLOCK_ALLOWANCE
        entries = [self._normalized(entry) for entry in data.entries]
        if any(as_utc(at) > latest for entry in data.entries for at in (entry.started_at, entry.finished_at) if at):
            raise ValueError("A reported time is in the future.")
        await self._lock(task_id)
        run_ids = {entry["run_id"] for entry in entries if entry.get("run_id")}
        if run_ids:
            own = set((await self.db.scalars(select(AgentRun.id).where(
                AgentRun.id.in_(run_ids), AgentRun.task_id == task_id))).all())
            if own != run_ids:
                raise ValueError("run_id must name an attempt of this task.")
        known = (await self._recorded([task_id]))[task_id]
        news = []
        for item in entries:
            held = known.reports.get(_key(item))
            if held is not None and held.voided_at is not None:
                raise PlanningConflict("delivery_report_voided", "A reported entry was voided. Report the corrected one under a new id.")
            if held is not None and held.contradicts(item):
                raise PlanningConflict("delivery_report_contradicts",
                                       "An entry with this id was reported for another stage, attempt, commit or reason.")
            if held is None or held.news(item):
                known.reports.setdefault(_key(item), Reported()).add(item)
                news.append(item)
        if news and known.report_entries + len(news) > MAX_TASK_REPORT_ENTRIES:
            raise PlanningConflict("delivery_report_limit",
                                   f"With this report the task would hold more than {MAX_TASK_REPORT_ENTRIES} reported entries.")
        voided = []
        for item in data.void:
            held = known.reports.get(item.key)
            if held is None:
                raise ValueError("Only a reported entry of this task can be voided.")
            if held.voided_at is None:
                held.voided_at = latest
                voided.append(item.model_dump())
        if news or voided:
            from app.services.task_service import TaskService
            await TaskService(self.db).record_task_event(task_id, STAGES_RECORDED, {
                "origin": "reported", "count": len(news), "voided": len(voided), "entries": news, "void": voided})
            await self.db.flush()
        return DeliveryStagesReceipt(task_id=task_id, recorded=len(news), unchanged=len(entries) - len(news),
                                     voided=len(voided))

    @staticmethod
    def _normalized(entry) -> dict[str, Any]:
        item = entry.model_dump(exclude_none=True)
        for name in ("started_at", "finished_at"):
            if name in item:
                item[name] = _text(item[name])
        return item

    async def _require_reporter(self, task: Task, *, voids: bool) -> None:
        """Whoever may edit the project, and an agent that has or had an assignment on this task."""
        authority = self.db.info.get("authority")
        if authority is None or self.db.info.get("authority_internal"):
            return
        if voids or authority.allows_project_role(task.project_id, "edit"):
            require_project(self.db, task.project_id, "edit")
            return
        working = any(authority.allows(task.project_id, action) for action in ("execute", "review"))
        if authority.actor_id is None or not working or await self.db.scalar(select(AgentTaskAssignment.id).where(
                AgentTaskAssignment.task_id == task.id, AgentTaskAssignment.actor_id == authority.actor_id).limit(1)) is None:
            raise AuthorityError()

    async def _lock(self, task_id: int) -> None:
        """Serialize the writers of one task's records without changing the task."""
        if self.db.get_bind().dialect.name == "sqlite":
            await self.db.execute(update(Task).where(Task.id == task_id)
                                  .values(version=Task.version, updated_at=Task.updated_at)
                                  .execution_options(synchronize_session=False))
        await self.db.execute(select(Task.id).where(Task.id == task_id).with_for_update(key_share=True))

    async def recorded(self, task_id: int) -> Recorded:
        return (await self._recorded([task_id]))[task_id]

    async def record_github(self, task_id: int, facts: dict[str, Any]) -> None:
        """Record what a catch-up read, when it adds or replaces something. The caller holds the task's lock."""
        known = await self.recorded(task_id)
        runs = [answer for answer in facts["runs"] if (held := known.answers.get(answer["workflow_run"])) is None
                or times.answer_rank(answer) > times.answer_rank(held) and _without_read(answer) != _without_read(held)]
        commits = [item for item in facts["commits"]
                   if (held := known.commits.get(item["pull_request"])) is None or _without_read(item) != _without_read(held)]
        contains = [item for item in facts["contains"]
                    if known.contains.get((item["deployment_id"], item["merge_commit"])) is None]
        # A verdict of checks that still run is stored again at every read, so that its age is known.
        verdicts = [item for item in facts.get("post_merge", [])
                    if (held := known.compared.post_merge.get(item["pull_request"])) is None
                    or times.answer_rank(item) > times.answer_rank(held)
                    and (item["state"] == "pending" or _without_read(item) != _without_read(held))]
        not_found = [item for item in facts.get("not_found", [])
                     if (item["merge_commit"], item["revision"]) not in known.compared.not_found]
        failed_runs = facts.get("failed_runs", {})
        changed = any(known.unread.get(key, []) != [item for item in facts["unread"] if item["pull_request"] == key]
                      or known.failed_runs.get(key, []) != failed_runs.get(key, []) for key in facts["covered"])
        if not (runs or commits or contains or verdicts or not_found or changed):
            return
        from app.services.task_service import TaskService
        await TaskService(self.db).record_task_event(task_id, STAGES_RECORDED, {
            "origin": "github", "count": len(runs) + len(commits) + len(contains) + len(verdicts) + len(not_found),
            "voided": 0, "read_at": facts["read_at"], "covered": facts["covered"], "unread": facts["unread"],
            "failed_runs": failed_runs, "runs": runs, "commits": commits, "contains": contains,
            "post_merge": verdicts, "not_found": not_found}, actor_type="github")

    # Reading

    async def for_task(self, task_id: int) -> DeliveryTimeResponse:
        task = await self.db.scalar(select(Task).where(Task.id == task_id))
        if task is None:
            raise LookupError("Task not found or inaccessible")
        found = (await self._times([task]))[0]
        return DeliveryTimeResponse.model_validate({
            "task_id": task_id, "history": found.history, "missing": found.missing,
            "submitted_at": found.submitted_at, "merged_at": found.merged_at,
            "first_commit_to_acceptance": found.acceptance, "acceptance_to_deployment": found.deployment,
            "stages": times.stage_times(found.entries), "largest_waits": times.largest(found.waits),
            "open_waits": found.open_waits, "entries": found.entries[:MAX_BOUNDED_LIST_ITEMS],
            "entries_truncated": len(found.entries) > MAX_BOUNDED_LIST_ITEMS}, from_attributes=True)

    async def for_iteration(self, iteration_id: int) -> IterationDeliveryTimeResponse:
        if await self.db.scalar(select(Iteration.id).where(Iteration.id == iteration_id)) is None:
            raise LookupError("Iteration not found or inaccessible")
        tasks = list((await self.db.scalars(select(Task).where(Task.iteration_id == iteration_id, Task.is_summary.is_(False))
                                            .order_by(Task.id).limit(MAX_ITERATION_TREE_TASKS + 1))).all())
        if len(tasks) > MAX_ITERATION_TREE_TASKS:
            raise CollectionLimitExceededError("iteration tasks", MAX_ITERATION_TREE_TASKS)
        shown = {task.id: task.displayed_state for task in tasks}
        found = await self._times([task for task in tasks if shown[task.id] not in {"canceled", "superseded"}])
        entries = times.shared_once(entry for item in found for entry in item.entries)
        waits = times.shared_once(entry for item in found for entry in item.waits)
        open_waits = [entry for item in found for entry in item.open_waits]
        per_task = [{row["stage"]: row["elapsed_seconds"] for row in times.stage_times(item.entries)} for item in found]
        stages = []
        for row in times.stage_times(entries):
            values = [item[row["stage"]] for item in per_task if item[row["stage"]] is not None]
            stages.append({**row, "tasks": len(values), "median_task_seconds": times.sample(values)["median_seconds"]})
        return IterationDeliveryTimeResponse.model_validate({
            "iteration_id": iteration_id, "tasks_counted": len(found),
            "canceled_tasks": sum(state == "canceled" for state in shown.values()),
            "superseded_tasks": sum(state == "superseded" for state in shown.values()),
            "complete_histories": sum(item.history == "complete" for item in found),
            "tasks_without_pull_request": sum(not item.has_pull_request for item in found),
            "first_commit_to_acceptance": times.span_samples([item.acceptance for item in found]),
            "acceptance_to_deployment": times.span_samples([item.deployment for item in found]),
            "stages": stages, "waits": times.wait_samples(waits, open_waits), "largest_waits": times.largest(waits),
            "open_waits": times.open_waits(open_waits)[:MAX_BOUNDED_LIST_ITEMS],
            "tasks": [{"task_id": item.task_id, "history": item.history, "first_commit_to_acceptance": item.acceptance,
                       "acceptance_to_deployment": item.deployment,
                       "largest_wait": next(iter(times.largest(item.waits)), None)} for item in found]}, from_attributes=True)

    async def _recorded(self, ids: Sequence[int]) -> dict[int, Recorded]:
        rows = (await self.db.execute(select(
            TaskEvent.id, TaskEvent.task_id, TaskEvent.created_at, TaskEvent.payload, TaskEvent.actor_type, TaskEvent.actor_id
        ).where(TaskEvent.task_id.in_(ids), TaskEvent.event_type == STAGES_RECORDED)
            .order_by(TaskEvent.id).limit(MAX_RECORDS + 1))).all()
        if len(rows) > MAX_RECORDS:
            raise CollectionLimitExceededError("delivery stage records", MAX_RECORDS)
        found = {task_id: Recorded() for task_id in ids}
        async for row in _in_turns(rows):
            found[row.task_id].add(row)
        return found

    async def _times(self, tasks: list[Task]) -> list[TaskTime]:
        """The times of each task. The number of queries does not depend on how many there are."""
        if not tasks:
            return []
        ids = [task.id for task in tasks]
        facts = {task.id: Facts(task) for task in tasks}
        for task_id, recorded in (await self._recorded(ids)).items():
            facts[task_id].recorded = recorded
        events = await self.db.execute(select(TaskEvent.id, TaskEvent.task_id, TaskEvent.created_at, TaskEvent.event_type,
                                              TaskEvent.payload, TaskEvent.actor_id)
                                       .where(TaskEvent.task_id.in_(ids), TaskEvent.event_type.in_(_FACT_EVENTS))
                                       .order_by(TaskEvent.created_at, TaskEvent.id))
        for row in events:
            facts[row.task_id].events.append(row)
        for name, model, at in (("runs", AgentRun, AgentRun.id), ("assignments", AgentTaskAssignment, AgentTaskAssignment.id),
                                ("reviews", TaskReviewRecord, TaskReviewRecord.id),
                                ("approvals", TaskMergeApproval, TaskMergeApproval.id),
                                ("statuses", TaskStatusLog, TaskStatusLog.id),
                                ("postponements", TaskPostponement, TaskPostponement.id)):
            for row in (await self.db.scalars(select(model).where(model.task_id.in_(ids)).order_by(at))).all():
                getattr(facts[row.task_id], name).append(row)
        for link in (await self.db.scalars(select(ExternalLink).where(
                ExternalLink.entity_type == "task", ExternalLink.entity_id.in_(ids), ExternalLink.provider == "github",
                ExternalLink.url.is_not(None)).order_by(ExternalLink.id))).all():
            if pull_request_key(link.url) is not None:
                facts[link.entity_id].links.append(link)
        for row in await self._deployments(ids):
            facts[row.task_id].deployments.append(row)
        evidence = await delivery_evidence(self.db, [task for task in tasks if has_delivery_state(task)])
        for task_id, item in evidence.items():
            facts[task_id].evidence = item
        return [task_time(facts[task.id]) async for task in _in_turns(tasks)]

    async def _deployments(self, ids):
        return (await self.db.execute(
            select(release_tasks.c.task_id, Release.environment.label("target"), ReleaseDeployment.id,
                   ReleaseDeployment.environment, ReleaseDeployment.source_revision, ReleaseDeployment.deployed_at)
            .select_from(release_tasks).join(Task, Task.id == release_tasks.c.task_id)
            .join(Release, Release.id == release_tasks.c.release_id)
            .join(ReleaseDeployment, ReleaseDeployment.release_id == Release.id)
            .where(release_tasks.c.task_id.in_(ids), ReleaseDeployment.acceptance_decision == "accepted",
                   Release.project_id == Task.project_id, ReleaseDeployment.project_id == Release.project_id)
            .order_by(ReleaseDeployment.deployed_at, ReleaseDeployment.id))).all()

    async def deployments_to_ask(self, task_id: int) -> list:
        return [row for row in await self._deployments([task_id]) if not row.target or row.target == row.environment]


async def _in_turns(items):
    """Yield to other requests between items, so that a large iteration does not hold the server."""
    for item in items:
        yield item
        await asyncio.sleep(0)


def _without_read(answer):
    return {name: value for name, value in answer.items() if name != "read_at"}


# Computing


def task_time(facts: Facts) -> TaskTime:
    """The stages, waits and spans of one task from its stored facts."""
    evidence = facts.evidence
    submission = evidence.submission if evidence else None
    merge = evidence.merge if evidence and evidence.merge.state == "merged" else None
    keys = {pull_request_key(link.url) for link in facts.links}
    current = Current(submitted=submission is not None, revision=submission.commit_sha if submission else None,
                      merge_revision=merge.merge_commit_sha if merge else None,
                      has_pull_request=bool(keys) or bool(submission and submission.pull_request))
    merges = _merges(facts)
    entries = [*_preparation(facts), *_reported(facts), *_reviews(facts), *merges]
    submitted_by = {}
    for run in facts.runs:
        if run.status == "succeeded" and commit_url_sha(run.commit_url):
            submitted_by[commit_url_sha(run.commit_url)] = run.id
    for answer in facts.recorded.answers.values():
        if answer.get("pull_request") in keys:
            entries += times.run_entries(answer, run_id=submitted_by.get(answer["revision"]))
    waits, wait_codes = _waits(facts, merges)
    entries += waits
    own = {current.revision, current.merge_revision}
    entries = [replace(entry, task_id=facts.task.id, superseded=bool(
        current.submitted and entry.revision and entry.revision not in own)) for entry in entries]

    submitted_at = parse_time(submission.submitted_at) if submission else None
    current = replace(current, review_recorded=submitted_at is not None and any(
        entry.stage == "review" and entry.interval and entry.finished_at >= submitted_at for entry in entries))
    first_commit = min((at for key, item in facts.recorded.commits.items() if key in keys
                        and (at := parse_time(item.get("first_commit_at")))), default=None)
    accepted_at = parse_time(facts.task.accepted_at) if evidence and evidence.review.state == "accepted" else None
    reached = facts.task.status == "closed" and facts.task.canceled_at is None
    deployment, deployment_code = _deployment(facts, current)
    acceptance = times.span(first_commit, accepted_at, entries, reached=reached,
                            code=None if first_commit and accepted_at else "not_recorded")
    if deployment is not None:
        deployed_at = parse_time(deployment.deployed_at)
        entries.append(Entry("deployment", task_id=facts.task.id, state="moment", finished_at=deployed_at,
                             target=deployment.environment, revision=deployment.source_revision,
                             external_id=str(deployment.id)))
        delivered = times.span(accepted_at, deployed_at, entries, reached=reached, code=(
            "not_recorded" if accepted_at is None else "deployed_before_acceptance" if deployed_at < accepted_at else None))
    else:
        delivered = times.span(accepted_at, None, entries, reached=reached, code=deployment_code)
    unread = [Unread(item["stage"], item["code"], item.get("runs"))
              for key, items in facts.recorded.unread.items() if key in keys for item in items]
    entries.sort(key=lambda entry: (entry.started_at or entry.finished_at or entry.voided_at, entry.stage, entry.external_id or ""))
    return TaskTime(
        task_id=facts.task.id, entries=entries, waits=times.rated_waits(entries), open_waits=times.open_waits(entries),
        missing=times.missing_stages(entries, current, first_commit=first_commit is not None, deployment=deployment_code,
                                     unread=unread, wait_codes=wait_codes),
        acceptance=acceptance, deployment=delivered, has_pull_request=current.has_pull_request,
        submitted_at=submitted_at, merged_at=parse_time(merge.merged_at) if merge else None)


def _preparation(facts: Facts) -> Iterable[Entry]:
    for run in facts.execution_runs:
        started, ended = parse_time(run.started_at), parse_time(run.ended_at)
        # Recovery ends a run when somebody notices, so its end says nothing about when work stopped.
        state = "released" if run.status == "canceled" else "unfinished" if ended is None or run.status == "running" else "timed"
        yield Entry("preparation", state=state, code=None if state == "timed" else state, started_at=started,
                    finished_at=None if state == "unfinished" else ended,
                    outcome={"succeeded": "passed", "failed": "failed"}.get(run.status), run_id=run.id,
                    assignment_id=run.assignment_id, attempt=run.claim_generation, pull_request=pull_request_key(run.pr_url),
                    revision=commit_url_sha(run.commit_url), external_id=str(run.id))


def _reported(facts: Facts) -> Iterable[Entry]:
    pulls = {run.id: pull_request_key(run.pr_url) for run in facts.runs}
    for (source, instance, external_id, attempt), item in facts.recorded.reports.items():
        starts, ends, outcomes = (item.stated[name] for name in _STATED)
        started = parse_time(min(starts)) if starts else None
        finished = parse_time(min(ends)) if ends else None
        state = code = "unknown"
        if item.voided_at is not None:
            state, code = "voided", None
        elif len(starts) > 1 or len(ends) > 1:
            code = "conflicting_times"
        elif started is None:
            code = "no_start"
        elif finished is None:
            state = code = "unfinished"
        elif finished < started:
            code = "finish_before_start"
        else:
            state, code = "timed", None
        yield Entry(item.fixed["stage"], state=state, code=code, started_at=started, finished_at=finished,
                    outcome=None if not outcomes else next(iter(outcomes)) if len(outcomes) == 1 else "unknown",
                    source=source, instance=instance, external_id=external_id, attempt=attempt, origin="reported",
                    run_id=item.fixed.get("run_id"), pull_request=pulls.get(item.fixed.get("run_id")),
                    revision=item.fixed.get("revision"), reason=item.fixed.get("reason"),
                    evidence_url=item.fixed.get("evidence_url"), reported_by=item.reported_by,
                    received_at=item.received_at, voided_by=item.voided_by, voided_at=item.voided_at)


def _merges(facts: Facts) -> list[Entry]:
    found = []
    for link in facts.links:
        status, metadata = current_link_observation(link)
        merged_at = parse_time(metadata.get("merged_at"))
        if status == "merged" and link.github_merge_observation and merged_at:
            target = link.github_merge_observation["base_ref"]
            found.append(Entry("merge", state="moment", finished_at=merged_at, source="github",
                               pull_request=pull_request_key(link.url),
                               # Stored as GitHub stated it, so it can hold a character that no answer can carry.
                               target=target if target.isprintable() else None,
                               revision=full_commit_sha(link.github_merge_observation["merge_commit_sha"])))
    return found


def _reviews(facts: Facts) -> list[Entry]:
    """Each review from the later of assignment and submission to its verdict, waiting for the reviewer included."""
    found = []
    for row in facts.review_assignments:
        verdict = facts.verdicts.get(row.id)
        finished, outcome = (verdict.at, verdict.outcome) if verdict else (None, None)
        # Compared to the microsecond, because a resubmission may follow a rejection within its second.
        before = [(at, run) for at, run in facts.submissions if verdict is None or as_utc(run.ended_at) <= verdict.recorded_at]
        if not before:
            continue
        submitted, run = before[-1]
        candidate = (row.review_selection or {}).get("candidate") or {}
        found.append(Entry(
            "review", state="timed" if finished else "unfinished", code=None if finished else "unfinished",
            started_at=max(parse_time(row.created_at), submitted), finished_at=finished, outcome=outcome,
            assignment_id=row.id, external_id=str(row.id), run_id=run.id,
            pull_request=pull_request_key(candidate.get("pr_url") or run.pr_url),
            revision=commit_url_sha(candidate.get("commit_url") or run.commit_url)))
    by_agents = {version for verdict in facts.verdicts.values() for version in verdict.versions}
    for review in facts.reviews:
        if review.task_version not in by_agents:
            # A person's review records its decision only.
            found.append(Entry("review", state="unknown", code="no_start", finished_at=parse_time(review.created_at),
                               outcome="passed" if review.verdict == "accept" else "failed", external_id=f"record-{review.id}"))
    return found


def _waits(facts: Facts, merges: Sequence[Entry]) -> tuple[list[Entry], list[str]]:
    """The waits that stored facts bound on both sides, or that still last."""
    found: list[Entry] = []
    codes: list[str] = []
    runs = [(parse_time(run.started_at), run) for run in facts.execution_runs]
    rejected = [parse_time(row.created_at) for row in facts.reviews if row.verdict == "reject"]
    changes = [(parse_time(row.changed_at), row.from_status, row.to_status) for row in facts.statuses]
    canceled = [parse_time(event.created_at) for event in facts.events if event.event_type in _CANCELED_EVENTS]
    closed = [at for at, _, new in changes if new == "closed"]
    resolved = [at for at, _, new in changes if new == "resolved"]
    postponed = [parse_time(row.postponed_at) for row in facts.postponements]
    # However it was meant to end, a wait is over once the task is canceled, postponed or accepted.
    stops = [*canceled, *closed, *postponed]

    def add(reason, start, ends):
        end = min((at for at in ends if at is not None and at >= start), default=None)
        if end != start:
            found.append(Entry("wait", reason=reason, state="timed" if end else "unfinished", started_at=start,
                               finished_at=end, code=None if end else "unfinished"))
        return end or datetime.max.replace(tzinfo=start.tzinfo)

    def next_run(start, after=None):
        return [at for at, run in runs if (run.id > after.id if after is not None else at >= start)]

    until = None
    starts = [(parse_time(run.ended_at), run) for _, run in runs if run.status in {"failed", "canceled"} and run.ended_at]
    for start, run in sorted([*starts, *((at, None) for at in rejected)], key=lambda item: item[0]):
        if until is None or start >= until:
            until = add("awaiting_worker", start, [*next_run(start, run), *resolved, *stops])

    counted = [(parse_time(row.created_at), facts.verdicts.get(row.id)) for row in facts.review_assignments]
    decided = [parse_time(row.created_at) for row in facts.reviews] + [parse_time(row.created_at) for row in facts.approvals]
    for submitted, run in facts.submissions:
        if not any(assigned <= submitted and (verdict is None or verdict.at >= submitted) for assigned, verdict in counted):
            add("awaiting_review_assignment", submitted,
                [*(assigned for assigned, _ in counted), *decided, *next_run(submitted, run), *stops])

    merged = {entry.pull_request: entry.finished_at for entry in merges}
    waiting: dict[str, datetime] = {}
    for approval in facts.approvals:
        key, start = pull_request_key(approval.pr_url), parse_time(approval.created_at)
        if key is None or key in waiting and start < waiting[key]:
            continue
        if key in merged and merged[key] < start:
            codes.append("clock_order")
            continue
        waiting[key] = add("awaiting_merge", start, [merged.get(key), *next_run(start), *stops])

    blocked = None
    for event in facts.events:
        at = parse_time(event.created_at)
        if event.event_type == "task_unblock":
            if blocked is not None:
                add("blocked", blocked, [at, *stops])
            blocked = None
        elif event.event_type in {"task_block", "agent.blocker"} and blocked is None:
            # Only the agent that holds the work can block it; another agent's note changes nothing.
            if event.event_type == "task_block" or any(
                    run.actor_id == event.actor_id and started <= at and (run.ended_at is None or at <= parse_time(run.ended_at))
                    for started, run in runs):
                blocked = at
    if blocked is not None:
        add("blocked", blocked, stops)

    for row in facts.postponements:
        add("postponed", parse_time(row.postponed_at), [parse_time(row.reactivated_at), *canceled, *closed])

    accepted = None
    for at, old, new in changes:
        if new == "closed":
            accepted = at
        elif old == "closed" and accepted is not None:
            add("closed_before_reopen", accepted, [at, *canceled])
            accepted = None
    return found, codes


def _deployment(facts: Facts, current: Current):
    """The first accepted deployment that contains the current work, or why none is known.

    Work with a pull request is delivered by its confirmed merge commit alone: a deployment of the
    branch, before the merge or after it, says nothing about that. Only work that has no pull request
    at all is delivered by its submitted commit.
    """
    own = current.merge_revision if current.has_pull_request else current.revision
    elsewhere = False
    for row in facts.deployments:
        if own is None or row.source_revision != own and not (
                current.has_pull_request and facts.recorded.contains.get((row.id, own))):
            continue
        if not row.target or row.target == row.environment:
            return row, None
        elsewhere = True
    return None, "other_environment" if elsewhere else "revision_not_confirmed"
