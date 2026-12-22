"""Project live assignments into actionable work without changing closure ownership."""

from dataclasses import replace
import json

from sqlalchemy import LargeBinary, case, cast, func, select
from sqlalchemy.orm import selectinload

from app.authority import internal_authority
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentModelBinding, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.task import Task
from app.models.task_merge_approval import TaskMergeApproval
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.schemas.agent import MAX_AGENT_JSON_BYTES
from app.services.agent_model_catalog_service import assignment_binding_stale_reasons
from app.services.agent_routing_policy import canonical_routing_json_bytes
from app.services.delivery_merge_gate import MERGE_HOLD_CODE, merge_hold
from app.services.merge_approval_service import (
    approval_assignment_identity, approval_authorization_digest, latest_for_assignment, latest_for_task, stale_reasons,
)
from app.utils.github_links import parse_github_url, pull_request_key


# Events include bounded verdict evidence; the saved response additionally
# includes a full task response. These limits apply only to capacity proof.
_MAX_APPROVAL_EVENT_BYTES = 4 * MAX_AGENT_JSON_BYTES
_MAX_APPROVAL_RESPONSE_BYTES = 32 * MAX_AGENT_JSON_BYTES


def _bounded_payload(db, column, limit):
    """Apply the byte bound in the database before transferring the proof."""
    if db.get_bind().dialect.name == "sqlite":
        size = func.length(cast(column, LargeBinary))
    else:
        size = func.octet_length(column)
    return case((size <= limit, column), else_=None)


def _proof_record(raw, limit):
    if not isinstance(raw, str) or len(raw.encode("utf-8")) > limit:
        raise ValueError("Invalid approval proof length")

    def unique_fields(items):
        fields = dict(items)
        if len(fields) != len(items):
            raise ValueError("Duplicate approval proof field")
        return fields

    def invalid_constant(value):
        raise ValueError("Non-finite approval proof value")

    record = json.loads(raw, object_pairs_hook=unique_fields, parse_constant=invalid_constant)
    if not isinstance(record, dict):
        raise ValueError("Invalid approval proof object")
    return record


def _matches_fields(record, expected):
    # JSON's booleans, integers and nested identities must remain distinct.
    actual = {key: record[key] for key in expected}
    return canonical_routing_json_bytes(actual) == canonical_routing_json_bytes(expected)


def _matches_original_delivery(approval, event_hold, receipt_hold, task_hold):
    expected = {
        "code": MERGE_HOLD_CODE, "reason": approval.hold_reason,
        "external_key": pull_request_key(approval.pr_url), "submitted_sha": approval.commit_sha,
    }
    unlinked = event_hold["pull_request"] is None
    for hold in (event_hold, receipt_hold, task_hold):
        if not _matches_fields(hold, expected):
            return False
        url = hold["pull_request"]
        if (url is None) != unlinked or (url is not None and pull_request_key(url) != expected["external_key"]):
            return False
    return True


async def _original_authorization(db, assignment, approval):
    """Match immutable original approval attribution to the exact verdict response."""
    events = (await db.execute(select(
        TaskEvent.actor_type, TaskEvent.actor_id, TaskEvent.idempotency_key,
        _bounded_payload(db, TaskEvent.payload, _MAX_APPROVAL_EVENT_BYTES),
    ).where(
        TaskEvent.task_id == approval.task_id, TaskEvent.event_type == "agent.verification_approval",
    ).order_by(TaskEvent.id).limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(events) > MAX_BOUNDED_LIST_ITEMS:
        return False
    try:
        # Never skip a malformed first record or treat a later verdict as the
        # original authorization just because it returned the same approval.
        for actor_type, actor_id, key, payload in events:
            event = _proof_record(payload, _MAX_APPROVAL_EVENT_BYTES)
            if type(event["approval_id"]) is not int:
                return False
            if event["approval_id"] == approval.id:
                break
        else:
            return False
        event_fields = {key: getattr(approval, key) for key in (
            "assignment_id", "approver_kind", "principal_id", "override_reason", "reviewed_task_version",
            "brief_revision", "artifact_revision", "commit_sha", "pr_url", "run_id", "evidence", "reason", "observed_model",
        )}
        event_fields.update(verdict="pass", reviewed_candidate_digest=approval.candidate_digest,
                            task_version=approval.reviewed_task_version)
        if (actor_type != "agent" or actor_id != approval.actor_id or not key
                or not _matches_fields(event, event_fields)):
            return False
        if "authorization_digest" in event:
            if event["authorization_digest"] != approval_authorization_digest(approval, assignment):
                return False
        elif (assignment.review_selection is not None or assignment.model_binding_id is not None
              or assignment.model_binding_revision is not None):
            # Older ordinary unbound approvals can be attributed by their
            # existing independent event, receipt and immutable owner. A
            # historical scoped or selected binding needs original proof.
            return False
        raw = await db.scalar(select(
            _bounded_payload(db, AgentIdempotencyRecord.response_payload, _MAX_APPROVAL_RESPONSE_BYTES),
        ).where(
            AgentIdempotencyRecord.actor_id == actor_id, AgentIdempotencyRecord.operation == "verification.verdict",
            AgentIdempotencyRecord.target_type == "assignment", AgentIdempotencyRecord.target_id == assignment.id,
            AgentIdempotencyRecord.idempotency_key == key,
        ))
        response = _proof_record(raw, _MAX_APPROVAL_RESPONSE_BYTES)["response"]
        original = response["merge_approval"]
        receipt_fields = {key: getattr(approval, key) for key in (
            "id", "task_id", "actor_id", "assignment_id", "approver_kind", "principal_id", "override_reason",
            "state", "run_id", "candidate_digest", "commit_sha", "pr_url", "brief_revision", "artifact_revision",
            "reviewed_task_version", "hold_reason", "closed_task_version",
        )}
        return (_matches_fields(original, receipt_fields)
                and _matches_fields(original, {"stale_reasons": [], "close_ready": False, "closed_at": None})
                and _matches_original_delivery(approval, event["merge_hold"], original["merge_hold"],
                                               response["task"]["merge_hold"])
                and _matches_fields(response["review_assignment"], approval_assignment_identity(assignment))
                and _matches_fields(response["task"], {
                    "id": approval.task_id, "status": "resolved", "version": approval.reviewed_task_version,
                    "brief_revision": approval.brief_revision, "artifact_revision": approval.artifact_revision,
                }))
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
    if assignment.model_binding_id is not None:
        binding = await db.scalar(select(AgentModelBinding).where(
            AgentModelBinding.id == assignment.model_binding_id,
        ).options(selectinload(AgentModelBinding.model_catalog)).execution_options(populate_existing=True))
        if assignment_binding_stale_reasons(assignment, binding):
            return False
    elif assignment.model_binding_revision is not None:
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


async def _closure_candidates(db, actor_ids, *, verdict_queue):
    # Apply caller visibility before reading the task's private submission proof.
    query = select(AgentTaskAssignment).where(
        AgentTaskAssignment.actor_id.in_(actor_ids),
        AgentTaskAssignment.state.in_(("queued", "accepted") if verdict_queue else ("queued",)),
        AgentTaskAssignment.purpose == "verification",
        select(TaskMergeApproval.id).where(TaskMergeApproval.assignment_id == AgentTaskAssignment.id,
                                          TaskMergeApproval.state == "pending").exists(),
    ).order_by(AgentTaskAssignment.id)
    if not verdict_queue:
        rows = (await db.scalars(query.limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
        # A collection that exceeds the capacity proof bound releases no
        # slots. The ordinary grouped counts still include every assignment.
        if len(rows) <= MAX_BOUNDED_LIST_ITEMS:
            for assignment in rows:
                yield assignment
        return

    # Actionable review selection cannot depend on the capacity proof bound.
    # Read each bounded batch before the caller sorts and pages its queue.
    page = query
    while True:
        rows = (await db.scalars(page.limit(MAX_BOUNDED_LIST_ITEMS))).all()
        for assignment in rows:
            yield assignment
        if len(rows) < MAX_BOUNDED_LIST_ITEMS:
            return
        page = query.where(AgentTaskAssignment.id > rows[-1].id)


async def closure_assignments(db, actor_ids, *, verdict_queue=False):
    """Only unmerged passes release capacity. Ready closures still need their owner, never a new verdict."""
    from app.services.external_link_service import current_link_observation
    from app.services.github_reconciliation_service import GitHubReconciliationService

    result = set()
    async for assignment in _closure_candidates(db, actor_ids, verdict_queue=verdict_queue):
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


async def workload_counts(db, actor_ids, *, reviewer_actor_ids=None):
    """Keep accepted work and every ordinary queued assignment in roster and routing counts."""
    reviewers = actor_ids if reviewer_actor_ids is None else reviewer_actor_ids
    # Non-verifiers can never release capacity for an approval. Callers with
    # already loaded actor roles can omit the approval read for worker-only sets.
    held = await closure_assignments(db, reviewers) if reviewers else set()
    query = select(AgentTaskAssignment.actor_id, AgentTaskAssignment.state, func.count(AgentTaskAssignment.id)).where(
        AgentTaskAssignment.actor_id.in_(actor_ids), AgentTaskAssignment.state.in_(("queued", "accepted")),
    )
    if held:
        query = query.where((AgentTaskAssignment.state != "queued") | AgentTaskAssignment.id.not_in(held))
    return (await db.execute(query.group_by(AgentTaskAssignment.actor_id, AgentTaskAssignment.state))).all()
