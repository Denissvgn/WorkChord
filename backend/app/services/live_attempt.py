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
    # Every link the event names, and those that store what it read. Both are empty for any other change.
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
        if not applied or not applied <= links:
            # A read that stored nothing, such as a failed one, observed no pull request.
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


def _submitted_commit(data) -> Optional[str]:
    """The one commit a submission delivers, read the same way as for its review candidate."""
    for urls in ([data.commit_url], {*data.commit_urls, *data.artifact_links}):
        found = set()
        for url in urls:
            try:
                parsed = parse_github_url(url) if url else None
            except GitHubLinkError:
                continue
            if parsed is not None and parsed.github_type == "commit":
                found.add(parsed.sha.casefold())
        if found:
            return found.pop() if len(found) == 1 else None
    return None


async def require_observed_head(db, task, assignment, data) -> None:
    """Refuse a submission whose commit is not the head of a pull request updated during the attempt.

    A pull request without an update recorded since begin is not checked here: its stored
    head can be older than the worker's own push. Its head is checked at review.
    """
    from app.services.agent_routing_service import AgentRoutingConflictError
    from app.services.external_link_service import ExternalLinkService, current_link_observation

    async with aclosing(ExternalLinkService(db).iter_task_pull_links(task_id=task.id)) as rows:
        pulls = [(link, key) async for link, key in rows]
    begun = await _receipt_task(db, assignment, "work.begin") if pulls else None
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
            # Too many updates to read back to begin: check every linked pull request.
            updated = {link.id for link, _ in pulls}
    named = {pull_request_key(data.pr_url)} - {None} or {pull_request_key(url) for url in data.artifact_links} - {None}
    heads: dict[str, set] = {}
    for link, key in pulls:
        if link.id in updated and (not named or key in named):
            head = current_link_observation(link)[1].get("head_sha")
            heads.setdefault(key, set()).add(head.casefold() if isinstance(head, str) else None)
    commit = _submitted_commit(data)
    if not heads or commit is not None and {commit} in heads.values():
        return
    raise AgentRoutingConflictError(
        "submission_head_stale",
        "WorkChord recorded an update of the linked pull request during this attempt, and the submission does not name "
        "its recorded head commit. Submit the pull request's current head. If you pushed it after the recorded update, "
        "have the pull request read from GitHub again, then submit.",
        submitted_commit_sha=commit,
        pull_requests=[{"external_key": key, "recorded_head_sha": next(iter(values)) if len(values) == 1 else None}
                       for key, values in sorted(heads.items())],
    )
