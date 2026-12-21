"""Project live assignments into actionable work without changing closure ownership."""

from dataclasses import replace
import json

from sqlalchemy import func, select

from app.authority import internal_authority
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.task import Task
from app.models.task_merge_approval import TaskMergeApproval
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.services.delivery_merge_gate import merge_hold
from app.services.merge_approval_service import latest_for_assignment, latest_for_task, stale_reasons
from app.utils.github_links import parse_github_url, pull_request_key


async def _original_authorization(db, assignment, approval):
    """Match the first approval event to its exact verdict response, including the original scoped issue."""
    events = (await db.execute(select(TaskEvent.actor_id, TaskEvent.idempotency_key, TaskEvent.payload).where(
        TaskEvent.task_id == approval.task_id, TaskEvent.event_type == "agent.verification_approval",
    ).order_by(TaskEvent.id).limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(events) > MAX_BOUNDED_LIST_ITEMS:
        return False
    try:
        # A later pass may reuse the approval but snapshot a different selection.
        for actor_id, key, payload in events:
            event = json.loads(payload)
            if event["approval_id"] == approval.id:
                break
        else:
            return False
        if not key or actor_id != approval.actor_id or event["assignment_id"] != assignment.id:
            return False
        raw = await db.scalar(select(AgentIdempotencyRecord.response_payload).where(
            AgentIdempotencyRecord.actor_id == actor_id, AgentIdempotencyRecord.operation == "verification.verdict",
            AgentIdempotencyRecord.target_type == "assignment", AgentIdempotencyRecord.target_id == assignment.id,
            AgentIdempotencyRecord.idempotency_key == key,
        ))
        response = json.loads(raw)["response"]
        owner = response["review_assignment"]
        original = response["merge_approval"]
        return (all(original[k] == getattr(approval, k) for k in (
            "id", "task_id", "actor_id", "assignment_id", "approver_kind", "state", "run_id",
            "candidate_digest", "commit_sha", "pr_url", "brief_revision", "artifact_revision", "reviewed_task_version",
        )) and all(owner[k] == getattr(assignment, k) for k in (
            "id", "actor_id", "task_id", "purpose", "reviewer_profile_id", "model_binding_id",
            "model_binding_revision", "review_selection",
        )))
    except (ValueError, KeyError, TypeError, RecursionError):
        return False


async def _releases_capacity(db, assignment, approval, task):
    from app.services.review_provenance import (
        compatibility_submission_candidate, latest_submitted_run, select_reviewer, worker_submission_receipt,
    )

    if (not approval.commit_sha or not pull_request_key(approval.pr_url)
            or not approval.candidate_digest or not approval.run_id or not approval.evidence
            or task.claim_id or task.claimed_by or task.accepted_at):
        return False
    run = await latest_submitted_run(db, task)
    if run is None or run.id != approval.run_id or run.actor_id == assignment.actor_id:
        return False
    newest = await db.scalar(select(AgentRun.id).where(
        AgentRun.task_id == task.id, AgentRun.status.in_(("succeeded", "running"))
    ).order_by(AgentRun.id.desc()).limit(1))
    if newest != run.id:
        return False
    from app.services.agent_service import actor_has_scope
    from app.services.operating_teams import resolve_project_team
    from app.services.team_eligibility import project_actors

    reviewer = await db.get(AgentActor, assignment.actor_id)
    worker = await db.get(AgentActor, run.actor_id)
    if (not reviewer or not reviewer.enabled or reviewer.role != "verifier" or reviewer.lifecycle_state != "active"
            or not actor_has_scope(reviewer, "verification:write") or not reviewer.profile_id
            or assignment.reviewer_profile_id not in (None, reviewer.profile_id)
            or not worker or not worker.profile_id or worker.profile_id == reviewer.profile_id):
        return False
    team = await resolve_project_team(db, task.project_id)
    if (team.required or team.team_id is not None) and reviewer.id not in team.agent_ids:
        return False
    scoped = replace(team, required=True, agent_ids=frozenset({reviewer.id}))
    if reviewer.id not in await project_actors(db, task.project_id, scoped, review=True):
        return False
    receipt = await worker_submission_receipt(db, task, run)
    if not receipt or not await _original_authorization(db, assignment, approval):
        return False
    selection = assignment.review_selection
    from app.services.agent_routing_service import AgentRoutingConflictError

    # Recompute the verdict inputs without taking command locks.
    assignments = (await db.scalars(select(AgentTaskAssignment).where(
        AgentTaskAssignment.task_id == task.id).order_by(AgentTaskAssignment.id)
        .limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(assignments) > MAX_BOUNDED_LIST_ITEMS:
        return False
    if selection is not None:
        try:
            packet = selection.get("review_evidence")
            if (packet or {}).get("packet_sha256") != approval.reviewed_packet_sha256:
                return False
            current = await select_reviewer(
                db, task, assignments, reviewer, binding_id=selection["reviewer"]["binding_id"],
                reviewer_profile_id=assignment.reviewer_profile_id, review_evidence_id=packet["id"] if packet else None,
                lock_reviewer=False,
            )
        except (AgentRoutingConflictError, KeyError, TypeError, AttributeError):
            return False
        if current != selection:
            return False
        candidate = current["candidate"]
    else:
        from app.services.review_provenance import different_publisher_required, require_independent_profile

        if approval.reviewed_packet_sha256 is not None or await different_publisher_required(db, task.project_id):
            return False
        # The profile hint is optional. Recheck the authenticated actor against
        # the same execution history used to accept an ordinary verdict.
        try:
            await require_independent_profile(db, assignments, reviewer, assignment.reviewer_profile_id, task_id=task.id)
        except AgentRoutingConflictError:
            return False
        candidate = await compatibility_submission_candidate(db, task, *receipt)
    # Both the immutable receipt and the current submission resolve a unique
    # artifact commit when the worker omitted the direct commit URL.
    return bool(candidate and candidate.get("digest") == approval.candidate_digest
                and candidate.get("run_id") == run.id and candidate.get("commit_url")
                and parse_github_url(candidate["commit_url"]).sha == approval.commit_sha
                and pull_request_key(candidate.get("pr_url")) == pull_request_key(approval.pr_url))


async def closure_assignments(db, actor_ids, *, verdict_queue=False):
    """Only unmerged passes release capacity. Ready closures still need their owner, never a new verdict."""
    from app.services.external_link_service import current_link_observation
    from app.services.github_reconciliation_service import GitHubReconciliationService

    # Apply caller visibility before reading the task's private submission proof.
    rows = (await db.scalars(select(AgentTaskAssignment).where(
        AgentTaskAssignment.actor_id.in_(actor_ids),
        AgentTaskAssignment.state.in_(("queued", "accepted") if verdict_queue else ("queued",)),
        AgentTaskAssignment.purpose == "verification",
        select(TaskMergeApproval.id).where(TaskMergeApproval.assignment_id == AgentTaskAssignment.id,
                                          TaskMergeApproval.state == "pending").exists(),
    ).limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(rows) > MAX_BOUNDED_LIST_ITEMS:
        raise CollectionLimitExceededError("pending review closures", MAX_BOUNDED_LIST_ITEMS)
    result = set()
    for assignment in rows:
        with internal_authority(db):
            task = await db.get(Task, assignment.task_id)
            approval = await latest_for_assignment(db, assignment.id, assignment.actor_id)
            if (task is None or approval is None or approval.task_id != task.id or approval.approver_kind != "agent"
                    or approval.state != "pending" or approval.assignment_id != assignment.id
                    or approval.actor_id != assignment.actor_id or await stale_reasons(db, task, approval)):
                continue
            # An outstanding receipt belongs to the closure path even if its
            # packet expires or is revoked. Only capacity needs a fresh proof.
            if verdict_queue:
                result.add(assignment.id)
                continue
            latest = await latest_for_task(db, task.id)
            if latest is None or latest.id != approval.id or not await _releases_capacity(db, assignment, approval, task):
                continue
            hold = await merge_hold(db, task)
            if hold is None:
                continue
            if (hold["reason"], hold.get("observed_state")) not in {
                ("open", "open"), ("draft", "draft"), ("unconfirmed", "unobserved"),
            }:
                continue
            links = await GitHubReconciliationService(db)._pull_links(task.id, limit=MAX_BOUNDED_LIST_ITEMS + 1)
            matching = [link for link in links if pull_request_key(link.url) == hold["external_key"]]
            if matching and len(links) <= MAX_BOUNDED_LIST_ITEMS and all(
                not link.github_merge_observation
                and current_link_observation(link)[1].get("head_sha") in (None, approval.commit_sha)
                and (not hold["target_branches"] or not current_link_observation(link)[1].get("base_ref")
                     or current_link_observation(link)[1]["base_ref"] in hold["target_branches"])
                for link in matching
            ):
                result.add(assignment.id)
    return result


async def workload_counts(db, actor_ids):
    """Keep accepted work and every ordinary queued assignment in roster and routing counts."""
    held = await closure_assignments(db, actor_ids)
    query = select(AgentTaskAssignment.actor_id, AgentTaskAssignment.state, func.count(AgentTaskAssignment.id)).where(
        AgentTaskAssignment.actor_id.in_(actor_ids), AgentTaskAssignment.state.in_(("queued", "accepted")),
    )
    if held:
        query = query.where((AgentTaskAssignment.state != "queued") | AgentTaskAssignment.id.not_in(held))
    return (await db.execute(query.group_by(AgentTaskAssignment.actor_id, AgentTaskAssignment.state))).all()
