"""Keep a begun attempt valid across recorded updates of its linked pull requests.

Every pull request observation that WorkChord records reserves its own task
version, although it leaves what the worker must do unchanged. An accepted
execution assignment stays current across such versions only when the server's
own records prove that nothing else happened. Queued work, reviews and every
other version keep the exact comparison in ``execution_planning_window``.
"""

from __future__ import annotations

from contextlib import aclosing
import json
from typing import Any, NamedTuple, Optional

from sqlalchemy import select

from app.authority import internal_authority
from app.models.agent import AgentIdempotencyRecord, TaskEvent
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.services.execution_planning_window import (
    assignment_matches, require_window_authority, window_authority_matches,
)
from app.utils.github_links import GitHubLinkError, parse_github_url, pull_request_key

# The two server commands that store what GitHub reported on a linked pull request.
_OBSERVATIONS = {"github_status_refresh", "github_webhook_update"}
# The most updates one check reads. A renewal starts a new count.
MAX_ATTEMPT_UPDATES = MAX_BOUNDED_LIST_ITEMS

# What the worker was given at begin or at its last renewal. A command that records
# an observation and also changes one of these gives both the same version. The
# blocked reason is left out: a worker's own blocker sets it without a new version.
_SCOPE_FIELDS = (
    "title", "description", "brief", "brief_revision", "artifact_revision", "progress", "status", "priority",
    "project_id", "iteration_id", "parent_id", "milestone_id", "owner_profile_id", "execution_mode",
    "effort_hours", "start_date", "end_date", "min_start_date", "max_end_date", "is_optional", "is_deferred",
    "canceled_at", "tags", "external_key", "source", "source_url",
)


class _ContextChange(NamedTuple):
    version: int
    # Every link the event names, and those that store what it read. Both are empty for any other
    # change, and for a refresh in which a read failed.
    links: frozenset[int]
    applied: frozenset[int]


def _link_ids(values: Any) -> frozenset[int]:
    """The distinct link IDs of a list, or none when any entry is not one."""
    if not isinstance(values, list) or any(type(value) is not int for value in values):
        return frozenset()
    return frozenset(values)


def _context_change(payload: str) -> Optional[_ContextChange]:
    """Read one recorded context change; None when it does not say which version it reserved."""
    try:
        change = json.loads(payload)
    except (TypeError, ValueError):
        return None
    if not isinstance(change, dict) or type(change.get("version")) is not int:
        return None
    details, links, applied = change.get("details"), frozenset(), frozenset()
    if change.get("context_kind") == "external_link" and change.get("action") in _OBSERVATIONS and isinstance(details, dict):
        links = _link_ids(details.get("external_link_ids", [details.get("external_link_id")]))
        entries = details.get("applied")
        applied = _link_ids([entry.get("external_link_id") if isinstance(entry, dict) else None for entry in entries]
                            if isinstance(entries, list) else None)
        # A read older than the stored state changed nothing. A failed read, or one without a recorded
        # result, leaves the pull request unknown, also when the same refresh read another one.
        reads = details.get("reads")
        stale = _link_ids([read.get("external_link_id") for read in reads if isinstance(read, dict)
                           and read.get("result") == "stale"] if isinstance(reads, list) else None)
        if not applied or applied | stale != links:
            links = applied = frozenset()
    return _ContextChange(change["version"], links, applied)


async def _context_changes(db, task_id: int, limit: int) -> list[Optional[_ContextChange]]:
    """The task's newest context changes. Only the server writes these events as the system."""
    with internal_authority(db):
        payloads = (await db.scalars(select(TaskEvent.payload).where(
            TaskEvent.task_id == task_id, TaskEvent.event_type == "task_context_changed",
            TaskEvent.actor_type == "system", TaskEvent.actor_id.is_(None),
        ).order_by(TaskEvent.id.desc()).limit(limit))).all()
    return [_context_change(payload) for payload in payloads]


async def _receipt_task(db, assignment, *operations: str) -> Optional[dict]:
    """The task as the server's newest receipt of these commands returned it to the worker."""
    with internal_authority(db):
        payload = await db.scalar(select(AgentIdempotencyRecord.response_payload).where(
            AgentIdempotencyRecord.actor_id == assignment.actor_id,
            AgentIdempotencyRecord.operation.in_(operations),
            AgentIdempotencyRecord.target_type == "assignment",
            AgentIdempotencyRecord.target_id == assignment.id,
        ).order_by(AgentIdempotencyRecord.id.desc()).limit(1))
    try:
        task = json.loads(payload)["response_without_claim_id"]["task"]
    except (KeyError, TypeError, ValueError):
        return None
    return task if isinstance(task, dict) and type(task.get("version")) is int else None


async def _same_scope(db, task, received: dict) -> bool:
    from sqlalchemy import inspect
    from app.services.task_service import TaskService

    service = TaskService(db)
    if {"dependencies", "assignee"} & inspect(task).unloaded:
        task = await service.get_by_id(task.id)
    current = service.task_to_response(task).model_dump(mode="json")
    return (all(name in received and received[name] == current[name] for name in _SCOPE_FIELDS)
            and (received.get("assignee") or {}).get("id") == task.assignee_id
            and sorted(received.get("dependencies") or []) == sorted(current["dependencies"]))


async def only_observed_updates(db, task, assignment) -> bool:
    """Whether recorded updates of already linked pull requests are all that happened to a begun attempt.

    Each version since the worker's last receipt must have exactly one recorded
    cause, a stored observation of pull requests that the receipt already lists,
    and the scope in that receipt must be unchanged. A missing, repeated or
    unreadable event, or more than ``MAX_ATTEMPT_UPDATES`` versions, proves nothing.
    """
    if (assignment.task_id != task.id or assignment.purpose != "execution" or assignment.state != "accepted"
            or not 0 < task.version - assignment.task_version <= MAX_ATTEMPT_UPDATES):
        return False
    versions = range(assignment.task_version + 1, task.version + 1)
    received = await _receipt_task(db, assignment, "work.begin", "work.renew")
    if received is None or received["version"] != assignment.task_version:
        return False
    pulls = {link.get("id") for link in received.get("external_links") or ()
             if link.get("provider") == "github" and pull_request_key(link.get("url"))}
    # One more than the versions to explain, so a second cause of one of them shows.
    changes = await _context_changes(db, task.id, len(versions) + 1)
    if None in changes:
        return False
    updates, earlier = changes[:len(versions)], changes[len(versions):]
    return (sorted(change.version for change in updates) == list(versions)
            and all(change.version <= assignment.task_version for change in earlier)
            and all(change.links and change.links <= pulls for change in updates)
            and await _same_scope(db, task, received))


async def live_attempt_matches(db, task, assignment, *, lock=False) -> bool:
    """Whether an assignment is current for its task, for reads that report on live work."""
    return (await window_authority_matches(db, task, assignment, lock=lock)
            or await only_observed_updates(db, task, assignment))


async def live_task_versions(db, task, assignment) -> range:
    """The expected task versions a worker command may name for its locked, live attempt.

    Normally that is the current version alone. After recorded pull request
    updates it is also each version since the worker's last receipt, so a worker
    needs no extra read; the command returns the version it creates.
    """
    from app.services.agent_service import AgentConflictError

    if assignment_matches(task, assignment):
        await require_window_authority(db, task, assignment)
        return range(task.version, task.version + 1)
    if await only_observed_updates(db, task, assignment):
        return range(assignment.task_version, task.version + 1)
    raise AgentConflictError("Assignment scope changed during execution; recovery and redispatch are required")


def submitted_commit(data) -> Optional[str]:
    """The one head commit a submission names, read the same way as for its review candidate."""
    urls = [data.commit_url] if data.commit_url else {*data.commit_urls, *data.artifact_links}
    commits = {}
    for url in urls:
        try:
            parsed = parse_github_url(url)
        except GitHubLinkError:
            continue
        if parsed.github_type == "commit":
            commits[parsed.url] = parsed.sha
    return next(iter(commits.values())) if len(commits) == 1 else None


class _LinkedPull(NamedTuple):
    # The recorded head commits: one, unless the task links the pull request twice and the records differ.
    heads: frozenset[Optional[str]]
    open: bool
    updated: bool


def _linked_pulls(rows, updated: set[int]) -> dict[str, _LinkedPull]:
    from app.services.external_link_service import current_link_observation

    pulls: dict[str, _LinkedPull] = {}
    for link, key in rows:
        record = current_link_observation(link)[1]
        head = record.get("head_sha")
        pull = pulls.get(key, _LinkedPull(frozenset(), False, False))
        # GitHub also reports a merged pull request as closed. The link status can say draft for a closed one.
        pulls[key] = _LinkedPull(pull.heads | {head.casefold() if isinstance(head, str) else None},
                                 pull.open or record.get("github_state") != "closed",
                                 pull.updated or link.id in updated)
    return pulls


def _delivers_current_head(data, commit: Optional[str], pulls: dict[str, _LinkedPull]) -> bool:
    """Whether a submission delivers the current head, after an update of a linked pull request."""
    if commit is None:
        return False
    named = {pull_request_key(url) for url in data.artifact_links} - {None}
    # As for the review candidate: the named pull request, else the only one among the artifacts.
    delivered = pull_request_key(data.pr_url) or (next(iter(named)) if len(named) == 1 else None)
    matching = {key for key, pull in pulls.items() if pull.heads == {commit}}
    if any(key == delivered or key in named and pulls[key].open for key in pulls.keys() - matching):
        return False
    if delivered in pulls:
        return True
    if delivered is not None:
        # A new pull request can replace updated ones that are merged or closed, not one that is still open.
        return not any(pull.open for pull in pulls.values() if pull.updated)
    return any(pulls[key].updated for key in matching)


async def require_observed_head(db, task, assignment, data) -> None:
    """After an update recorded since begin, refuse a submission that does not deliver the current head.

    Without such an update nothing is checked here: a stored head can be older than the worker's
    own push. The review compares it.
    """
    from app.services.agent_routing_service import AgentRoutingConflictError
    from app.services.external_link_service import ExternalLinkService

    async with aclosing(ExternalLinkService(db).iter_task_pull_links(task_id=task.id)) as links:
        rows = [(link, key) async for link, key in links]
    begun = await _receipt_task(db, assignment, "work.begin") if rows else None
    if begun is None:
        return
    updated: set[int] = set()
    changes = await _context_changes(db, task.id, MAX_ATTEMPT_UPDATES + 1)
    for change in changes:
        if change is None or change.version <= begun["version"]:
            break
        updated |= change.applied
    else:
        if len(changes) > MAX_ATTEMPT_UPDATES:
            # Too many updates to read back to begin: treat every linked pull request as updated.
            updated = {link.id for link, _ in rows}
    pulls, commit = _linked_pulls(rows, updated), submitted_commit(data)
    if not any(pull.updated for pull in pulls.values()) or _delivers_current_head(data, commit, pulls):
        return
    raise AgentRoutingConflictError(
        "submission_head_stale",
        "WorkChord recorded an update of a linked pull request during this attempt, and this submission does not deliver "
        "the current head. Name the pull request in pr_url and its recorded head as commit_url. If the recorded head is "
        "missing or older than your last push, the pull request has to be read from GitHub first: a webhook does that by "
        "itself, otherwise the PM or a person with edit rights runs the task's GitHub catch-up. The attempt goes on.",
        submitted_commit_sha=commit,
        pull_requests=[{"external_key": key, "state": "open" if pull.open else "closed",
                        "recorded_head_sha": next(iter(pull.heads)) if len(pull.heads) == 1 else None}
                       for key, pull in sorted(pulls.items())],
    )
