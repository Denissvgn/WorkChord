"""Project the current review and delivery evidence of submitted work, in batches.

A read only: it reuses the submitted runs, verification assignments, merge
approvals, linked pull request observations, what catch-up stored about merge
commits and recorded release deployments, and never calls GitHub. The number of
queries does not depend on the number of tasks. A fact is shown only when it is
bound to the task's current evidence, the submitted commit and the intended
target; everything else stays unknown.
"""

import json
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Iterable, Optional

from sqlalchemy import and_, func, or_, select

from app.authority import AGENT_TASK_READ_SCOPES
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.release import Release, ReleaseDeployment, release_tasks
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord
from app.models.task_status_log import TaskStatusLog
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.schemas.delivery_evidence import (
    DeliveryChecks, DeliveryDeployment, DeliveryEnvironment, DeliveryEvidence, DeliveryMerge, DeliveryPostMergeChecks,
    DeliveryReview, DeliverySubmission,
)
from app.services.accepted_prerequisites import awaiting_merge_approvals
from app.services.delivery_checks import UNFINISHED_AFTER, stored_state
from app.services.delivery_deployment import Deployment, Work, environment_states, uncompared_own
from app.services.delivery_merge_gate import evaluate_delivery, submitted_commit, target_branches_by_project
from app.services.delivery_time import STAGES_RECORDED, Compared
from app.services.execution_planning_window import assignment_matches
from app.services.external_link_service import current_link_observation
from app.services.github_reconciliation_service import pull_state
from app.services.github_status_service import parse_github_time
from app.utils.github_links import GitHubLinkError, full_commit_sha, parse_github_url, pull_request_key
from app.utils.time import as_utc, utc_now

_REFRESH, _WEBHOOK = "github_status_refresh", "github_webhook_update"


@dataclass
class _PullFact:
    """What the stored facts say about one submitted task's pull requests."""

    merge: DeliveryMerge = field(default_factory=DeliveryMerge)
    checks: Optional[DeliveryChecks] = None
    post_merge: Optional[DeliveryPostMergeChecks] = None
    linked: int = 0
    other: int = 0
    compared: Compared = field(default_factory=Compared)


def has_delivery_state(task: Task) -> bool:
    """Only Implemented and closed leaf work that was not withdrawn has delivery evidence."""
    return task.status in {"resolved", "closed"} and not task.is_summary and task.canceled_at is None


async def annotate(db, responses: Iterable) -> None:
    """Fill ``delivery_evidence`` on task responses of submitted work that the caller may read."""
    nodes = [node for node in responses if node.status in {"resolved", "closed"}]
    authority = db.info.get("authority")
    # Agent credentials without task read access get no actor names or artifacts through a write response.
    if not nodes or (authority is not None and authority.kind == "agent" and not authority.admin_read
                     and not authority.scopes.intersection(AGENT_TASK_READ_SCOPES)):
        return
    tasks = (await db.scalars(select(Task).where(Task.id.in_({node.id for node in nodes})))).all()
    evidence = await delivery_evidence(db, [task for task in tasks if has_delivery_state(task)], keep_accepted_merge=True)
    for node in nodes:
        node.delivery_evidence = evidence.get(node.id)


async def delivery_evidence(db, tasks: list[Task], *, keep_accepted_merge: bool = False) -> dict[int, DeliveryEvidence]:
    """The evidence per task.

    With ``keep_accepted_merge`` a verified merge of accepted work stays merged, whatever target branch the
    project names today. That is how task reads say it; no decision is taken from it.
    """
    if not tasks:
        return {}
    ids = [task.id for task in tasks]
    submissions = await _submissions(db, tasks, ids)
    assignments = {row.task_id: row for row in (await db.scalars(select(AgentTaskAssignment).where(
        AgentTaskAssignment.task_id.in_(ids), AgentTaskAssignment.purpose == "verification",
        AgentTaskAssignment.state.in_(("queued", "accepted"))))).all()}
    approvals = await awaiting_merge_approvals(db, tasks)
    actors = await _actors(db, {row.actor_id for row in assignments.values()}
                           | {row.actor_id for row in approvals.values() if row.actor_id is not None})
    reviews = {task.id: _review(task, assignments.get(task.id), approvals.get(task.id), actors) for task in tasks}
    accepted = {task_id for task_id, review in reviews.items() if review.state == "accepted"} if keep_accepted_merge else set()
    pulls = await _pull_facts(db, tasks, submissions, accepted)
    deployments, deployed_at = await _deployments(db, tasks, submissions, pulls)

    result = {}
    for task in tasks:
        run, sha, _ = submissions.get(task.id, (None, None, None))
        review = reviews[task.id]
        pull = pulls.get(task.id) or _PullFact()
        merge = pull.merge
        check = pull.checks or DeliveryChecks()
        deployment = deployments.get(task.id) or DeliveryDeployment()
        approval = approvals.get(task.id)
        assignment = assignments.get(task.id)
        times = [
            run.ended_at if run else None,
            assignment.updated_at if assignment and review.state in {"assigned", "stale"} else None,
            approval.created_at if approval and review.state == "approved" else None,
            merge.merged_at, deployed_at.get(task.id),
            task.accepted_at if review.state == "accepted" else None,
        ]
        result[task.id] = DeliveryEvidence(
            artifact_revision=task.artifact_revision,
            submission=None if run is None else DeliverySubmission(
                actor_id=run.actor_id, assignment_id=run.assignment_id, run_id=run.id, commit_sha=sha,
                pull_request=_pull_url(run.pr_url), submitted_at=run.ended_at),
            review=review, checks=check, merge=merge, deployment=deployment, post_merge_checks=pull.post_merge,
            other_pull_requests=pull.other or None,
            next_owner=_next_owner(task, review, merge, check),
            last_activity_at=max((as_utc(value) for value in times if value is not None), default=None),
        )
    return result


def _pull_url(url: Optional[str]) -> Optional[str]:
    try:
        parsed = parse_github_url(url) if url else None
    except GitHubLinkError:
        return None
    return parsed.url if parsed is not None and parsed.github_type == "pull_request" else None


async def _submissions(db, tasks, ids) -> dict[int, tuple[AgentRun, Optional[str], Optional[str]]]:
    """Each task's submitted run that still delivers its current evidence, with its commit and pull request key.

    A run stops being current once the task went back to work after it, or once a
    later evidence revision did not come from it.
    """
    newest = (select(func.max(AgentRun.id)).where(AgentRun.task_id.in_(ids), AgentRun.status == "succeeded")
              .group_by(AgentRun.task_id))
    runs = (await db.scalars(select(AgentRun).where(AgentRun.id.in_(newest)))).all()
    if not runs:
        return {}
    resumed = dict((await db.execute(select(TaskStatusLog.task_id, func.max(TaskStatusLog.changed_at)).where(
        TaskStatusLog.task_id.in_(ids), TaskStatusLog.to_status.in_(("active", "planned"))
    ).group_by(TaskStatusLog.task_id))).all())
    evidence = {row.original_task_id: row for row in (await db.execute(
        select(TaskProgressRecord.original_task_id, TaskProgressRecord.created_at, TaskProgressRecord.payload)
        .join(Task, and_(Task.id == TaskProgressRecord.original_task_id,
                         Task.artifact_revision == TaskProgressRecord.artifact_revision))
        .where(Task.id.in_(ids)))).all()}
    current = {}
    for run in runs:
        ended = as_utc(run.ended_at or run.started_at)  # A run reported finished may carry no end time.
        back = resumed.get(run.task_id)
        if back is not None and as_utc(back) >= ended:
            continue
        record = evidence.get(run.task_id)
        if (record is not None and as_utc(record.created_at) > ended
                and ((record.payload or {}).get("candidate") or {}).get("run_id") != run.id):
            continue
        current[run.task_id] = (run, submitted_commit(run), pull_request_key(run.pr_url))
    return current


async def _actors(db, actor_ids) -> dict[int, AgentActor]:
    if not actor_ids:
        return {}
    return {row.id: row for row in (await db.scalars(select(AgentActor).where(AgentActor.id.in_(actor_ids)))).all()}


def _eligible_verifier(actor: Optional[AgentActor]) -> bool:
    from app.services.agent_work_service import AgentWorkService
    if actor is None:
        return False
    try:
        AgentWorkService._validate_assignment_actor(actor, "verification")
    except ValueError:
        return False
    return True


def _review(task, assignment, approval, actors) -> DeliveryReview:
    if task.status == "closed":
        recorded = (task.accepted_at is not None and task.accepted_by_principal_id is not None
                    and task.accepted_version == task.version)
        return DeliveryReview(state="accepted" if recorded else "unknown")
    # An agent's approval closes only through its own live assignment; a canceled review counts for nothing.
    if approval is not None and (approval.approver_kind != "agent" or (
            assignment is not None and assignment.id == approval.assignment_id
            and _eligible_verifier(actors.get(assignment.actor_id)))):
        agent = actors.get(approval.actor_id) if approval.approver_kind == "agent" else None
        return DeliveryReview(
            state="approved", approval_id=approval.id, approver_kind=approval.approver_kind,
            assignment_id=approval.assignment_id, actor_id=approval.actor_id,
            reviewer_name=(agent.display_name or agent.name) if agent else None)
    if assignment is None:
        return DeliveryReview(state="unassigned")
    actor = actors.get(assignment.actor_id)
    live = assignment_matches(task, assignment) and _eligible_verifier(actor)
    return DeliveryReview(
        state="assigned" if live else "stale", assignment_id=assignment.id, actor_id=assignment.actor_id,
        reviewer_name=(actor.display_name or actor.name) if actor else None)


async def _link_events(db, links: dict[int, list[ExternalLink]], *, comparisons: bool = True
                       ) -> tuple[dict[tuple[int, int], Optional[dict]], dict[int, Compared]]:
    """What the task events say about linked pull requests, in one statement.

    First the (task, link) pairs that store what GitHub reported, each with its latest applied refresh.
    Link metadata can be written when a link is created, so it proves nothing until an
    event says that a refresh or webhook stored an observation on that link. A read
    that failed, was older than the stored observation or met a changed link stored
    nothing, and an event that does not say what it applied proves nothing either.
    Only a refresh reads check runs, so webhooks alone leave the value ``None``.

    Second, per task, what catch-up stored about merge commits. Only GitHub's own records count.
    """
    created = {(task_id, link.id): as_utc(link.created_at) for task_id, rows in links.items() for link in rows}
    wanted = and_(TaskEvent.event_type == "task_context_changed", TaskEvent.actor_type == "system",
                  TaskEvent.payload.contains('"applied"'))
    if comparisons:
        wanted = or_(wanted, and_(
            TaskEvent.event_type == STAGES_RECORDED, TaskEvent.actor_type == "github",
            or_(*(TaskEvent.payload.contains(f'"{name}": [{{') for name in ("post_merge", "contains", "not_found")))))
    rows = (await db.execute(select(TaskEvent.task_id, TaskEvent.created_at, TaskEvent.event_type, TaskEvent.payload).where(
        TaskEvent.task_id.in_(list(links)), wanted).order_by(TaskEvent.id))).all()
    observed: dict[tuple[int, int], Optional[dict]] = {}
    compared: dict[int, Compared] = {}
    for task_id, recorded_at, event_type, payload in rows:
        try:
            event = json.loads(payload)
        except (TypeError, ValueError):
            continue
        if event_type == STAGES_RECORDED:
            compared.setdefault(task_id, Compared()).add(event)
            continue
        action = event.get("action")
        if action not in {_REFRESH, _WEBHOOK}:
            continue
        for entry in (event.get("details") or {}).get("applied") or []:
            pair = (task_id, entry.get("external_link_id"))
            # A new link can take a deleted link's ID, but none of the events recorded before it existed.
            if pair not in created or as_utc(recorded_at) < created[pair]:
                continue
            if action == _REFRESH:
                observed[pair] = entry
            else:
                observed.setdefault(pair, None)
    return observed, compared


async def counted_links(db, task_id: int, links: list[ExternalLink]) -> set[int]:
    """The links whose latest applied refresh stored how its check runs ended."""
    if not links:
        return set()
    observed, _ = await _link_events(db, {task_id: links}, comparisons=False)
    return {link_id for (_, link_id), entry in observed.items() if entry and entry.get("checks_counts") is not None}


def _unfinished_long_ago(state: Optional[str], observed_at) -> Optional[bool]:
    """True where checks were still running when last read, and that is too long ago to call them running."""
    if state != "pending" or observed_at is None:
        return None
    return True if utc_now() - as_utc(observed_at) > UNFINISHED_AFTER else None


async def _pull_facts(db, tasks, submissions, accepted: set[int]) -> dict[int, _PullFact]:
    """The merge and check facts of each submitted pull request, from the links and events already stored."""
    pulls = {task_id: (sha, key) for task_id, (_, sha, key) in submissions.items()}
    if not pulls:
        return {}
    links: dict[int, list[ExternalLink]] = {}
    for link in (await db.scalars(select(ExternalLink).where(
            ExternalLink.entity_type == "task", ExternalLink.entity_id.in_(list(pulls)),
            ExternalLink.provider == "github", ExternalLink.url.is_not(None)).order_by(ExternalLink.id))).all():
        if pull_request_key(link.url) is not None:
            links.setdefault(link.entity_id, []).append(link)
    observed, compared = await _link_events(db, links) if links else ({}, {})
    branches = await target_branches_by_project(db, {task.project_id for task in tasks if task.id in pulls})
    facts = {}
    for task in tasks:
        if task.id not in pulls:
            continue
        sha, key = pulls[task.id]
        task_links = links.get(task.id, [])
        keys = {pull_request_key(link.url) for link in task_links}
        fact = facts[task.id] = _PullFact(linked=len(keys), other=len(keys - {key}), compared=compared.get(task.id) or Compared())
        rows = [link for link in task_links if pull_request_key(link.url) == key]
        if key is None or sha is None or not rows or len(task_links) > MAX_BOUNDED_LIST_ITEMS:
            continue
        # A failed latest read leaves the stored state and checks unconfirmed; a proven merge never reverts.
        metadata = [current_link_observation(link)[1] for link in rows]
        confirmed = all((task.id, link.id) in observed for link in rows) and not any(
            item.get("status_refresh_error") for item in metadata)
        # Metadata no observation has confirmed can hold any JSON value, so it is not collected.
        heads = {full_commit_sha(item.get("head_sha")) for item in metadata} if confirmed else set()
        head = heads.pop() if len(heads) == 1 else None
        targets = set() if task.id in accepted else branches.get(task.project_id, set())
        fact.merge = _merge(task.id, key, sha, task_links, rows, targets, head=head, confirmed=confirmed)
        # Stored checks count when the latest applied refresh of each link read them for the submitted commit.
        reads = [observed.get((task.id, link.id)) or {} for link in rows]
        if confirmed and head == sha and all(item.get("checks_sha") == sha for item in (*metadata, *reads)):
            results = {(item.get("checks_state"), item.get("checks_total")) for item in metadata}
            state, total = results.pop() if len(results) == 1 else (None, None)
            counts = reads[0].get("checks_counts")
            if any(read.get("checks_counts") != counts for read in reads):
                counts = None
            state = stored_state(state, total, counted=counts is not None)
            if state in {"none", "pending", "success", "failure", "unknown"}:
                observed_at = min(filter(None, (parse_github_time(read.get("read_at")) for read in reads)), default=None)
                fact.checks = DeliveryChecks(state=state, total=total, observed_at=observed_at, counts=counts or None,
                                             unfinished_long_ago=_unfinished_long_ago(state, observed_at))
        if fact.merge.state == "merged":
            fact.post_merge = _post_merge(fact, key, confirmed)
    return facts


def _post_merge(fact: _PullFact, key: str, confirmed: bool) -> DeliveryPostMergeChecks:
    """The checks on the merge commit: not read, read without a result, or what GitHub listed."""
    record = fact.compared.post_merge.get(key)
    if not confirmed:
        return DeliveryPostMergeChecks(state="unknown")
    if record is None or record.get("merge_commit") != fact.merge.merge_commit_sha:
        return DeliveryPostMergeChecks(state="not_read")
    state, observed_at = record.get("state"), parse_github_time(record.get("read_at"))
    if state not in {"none", "pending", "success", "failure"}:
        state = "unknown"
    return DeliveryPostMergeChecks(state=state, counts=record.get("counts") or None, observed_at=observed_at,
                                   unfinished_long_ago=_unfinished_long_ago(state, observed_at))


def _merge(task_id, key, sha, task_links, rows, targets, *, head, confirmed) -> DeliveryMerge:
    """Read the merge state from the same evaluation that gates acceptance."""
    hold = evaluate_delivery(task_id, key, sha, task_links, targets)
    metadata = current_link_observation(rows[0])[1]
    if hold is None or hold["reason"] in {"wrong_target", "stale_head"}:
        proof = rows[0].github_merge_observation
        base, merged_head = proof["base_ref"], full_commit_sha(metadata.get("head_sha"))
        state = "merged" if hold is None else "wrong_target"
        delivered = merged_head == sha
        return DeliveryMerge(state=state if delivered else "head_changed", target_branch=base, head_sha=merged_head,
                             merge_commit_sha=proof["merge_commit_sha"],
                             merged_at=parse_github_time(metadata.get("merged_at")) if delivered else None,
                             observed_at=parse_github_time(metadata.get("observed_at")))
    states = {pull_state(current_link_observation(link)[0]) for link in rows}
    if not confirmed or head is None or hold["reason"] not in {"open", "draft", "closed_unmerged"} or len(states) != 1:
        return DeliveryMerge()
    return DeliveryMerge(state=hold["reason"] if head == sha else "head_changed",
                         target_branch=metadata.get("base_ref"), head_sha=head,
                         observed_at=parse_github_time(metadata.get("observed_at")))


async def task_releases(db, task_ids) -> dict[int, set[int]]:
    """The releases that hold each task."""
    found: dict[int, set[int]] = {}
    for task_id, release_id in await db.execute(
            select(release_tasks.c.task_id, release_tasks.c.release_id).where(release_tasks.c.task_id.in_(list(task_ids)))):
        found.setdefault(task_id, set()).add(release_id)
    return found


async def project_deployments(db, project_ids) -> dict[int, list[Deployment]]:
    """Every recorded deployment of these projects, as far as the caller may read them, in order of time."""
    ids = [project_id for project_id in project_ids if project_id is not None]
    if not ids:
        return {}
    rows = await db.execute(
        select(Release.project_id.label("project_id"), Release.environment.label("target"), ReleaseDeployment.id,
               ReleaseDeployment.release_id, ReleaseDeployment.environment, ReleaseDeployment.source_revision,
               ReleaseDeployment.acceptance_decision, ReleaseDeployment.deployed_at)
        .select_from(ReleaseDeployment)
        .join(Release, and_(Release.id == ReleaseDeployment.release_id, ReleaseDeployment.project_id == Release.project_id))
        .where(Release.project_id.in_(ids))
        .order_by(ReleaseDeployment.deployed_at, ReleaseDeployment.id))
    found: dict[int, list[Deployment]] = {}
    for row in rows:
        found.setdefault(row.project_id, []).append(Deployment(
            environment=row.environment, revision=row.source_revision, decision=row.acceptance_decision,
            at=as_utc(row.deployed_at), number=row.id, release_id=row.release_id, release_environment=row.target))
    return found


async def _deployments(db, tasks, submissions, pulls) -> tuple[dict[int, DeliveryDeployment], dict[int, datetime]]:
    """Where each task's delivery is deployed, and when the newest deployment that says so happened."""
    works = {}
    for task in tasks:
        run, sha, _ = submissions.get(task.id, (None, None, None))
        if run is None:
            continue
        pull = pulls.get(task.id) or _PullFact()
        # Work with a pull request is delivered by its merge alone, also when only a link names the pull request.
        if _pull_url(run.pr_url) is None and not pull.linked:
            works[task.id] = Work(False, submitted=sha)
        elif pull.merge.state == "merged":
            works[task.id] = Work(True, merge=pull.merge.merge_commit_sha, merged_at=_aware(pull.merge.merged_at))
    works = {task_id: work for task_id, work in works.items() if work.revision is not None}
    if not works:
        return {}, {}
    holding = await task_releases(db, works)
    projects = {task.id: task.project_id for task in tasks}
    by_project = await project_deployments(db, {projects[task_id] for task_id in holding})
    result, when = {}, {}
    for task_id, work in works.items():
        own = holding.get(task_id, set())
        deployments = by_project.get(projects[task_id], [])
        if not any(item.release_id in own for item in deployments):
            continue
        deployments = [replace(item, own=True) if item.release_id in own else item for item in deployments]
        if work.has_pull_request:
            compared = (pulls.get(task_id) or _PullFact()).compared
            work = replace(work, answers=compared.answers(work.merge, ((item.number, item.revision) for item in deployments)),
                           not_found=compared.unfound(work.merge))
        states = environment_states(work, deployments)
        worst = states[0] if states else None
        environments = [DeliveryEnvironment(
            environment=state.environment, status=state.status, reason=state.reason,
            later_not_compared=state.later_not_compared or None,
            acceptance_decision=state.deployment.decision, source_revision=state.deployment.revision,
            release_id=state.deployment.release_id, deployed_at=state.deployment.at) for state in states]
        shown = DeliveryDeployment(environments=environments,
                                   own_not_compared=uncompared_own(work, deployments, states) or None)
        # The fields of one deployment are filled only where it is verified, so that they never say more than that.
        if worst is not None and worst.status == "deployed":
            shown = shown.model_copy(update={
                "state": "deployed", "acceptance_decision": worst.deployment.decision,
                "environment": worst.environment, "source_revision": worst.deployment.revision,
                "release_id": worst.deployment.release_id, "deployed_at": worst.deployment.at})
        result[task_id] = shown
        if states:
            when[task_id] = max(state.deployment.at for state in states)
    return result, when


def _aware(value: Optional[datetime]) -> Optional[datetime]:
    return None if value is None else as_utc(value)


def _next_owner(task, review, merge, checks) -> str:
    if task.status == "closed":
        return "none"
    if merge.state in {"closed_unmerged", "head_changed", "wrong_target"}:
        return "pm"
    if review.state == "approved":
        return "reviewer" if merge.state == "merged" and review.approver_kind == "agent" else "pm"
    if merge.state == "draft" or checks.state == "failure" and merge.state != "merged":
        return "worker"
    return "reviewer" if review.state == "assigned" else "pm"
