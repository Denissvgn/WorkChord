"""Read the provenance of an independent verdict against the current task episode."""

from sqlalchemy import String, and_, case, cast, false, func, or_, select

from app.models.agent import AgentIdempotencyRecord, AgentTaskAssignment, TaskEvent
from app.models.delivery_observation import DeliveryObservation
from app.models.identity import LOCAL_PROFILE_ISSUER, IdentitySubject, Principal, PrincipalProfileLink
from app.models.task_brief import TaskProgressRecord, TaskReviewRecord
from app.sql_semantics import json_text_field


def _principal_profile(principal_id, owner):
    """Look up the local subject or signed-in person's linked profile for identity comparison."""
    subject = IdentitySubject.__table__
    profile = PrincipalProfileLink.__table__
    return func.coalesce(
        select(subject.c.subject).where(subject.c.issuer == LOCAL_PROFILE_ISSUER,
            subject.c.principal_id == principal_id).correlate(owner).scalar_subquery(),
        select(cast(profile.c.profile_id, String)).where(profile.c.principal_id == principal_id)
            .correlate(owner).scalar_subquery(),
    )


def reviewer_contributed(task, principal_id, profile_id):
    """Compare current execution and progress, using historical local attribution when needed."""
    event = TaskEvent.__table__
    progress = TaskProgressRecord.__table__
    profile = func.coalesce(json_text_field(event.c.payload, "local_profile_id"),
                            json_text_field(event.c.payload, "executor_profile_id"))
    # Select the most recent resolution before inspecting its identity. An earlier
    # local resolution cannot stand in for a later agent or unattributed resolution.
    resolution_profile = select(case((and_(event.c.actor_type == "user", event.c.actor_id.is_(None)),
                                          cast(profile, String)))).where(
        event.c.task_id == task.c.id,
        or_(event.c.event_type == "task_resolve_manual",
            and_(event.c.event_type == "status_changed",
                 json_text_field(event.c.payload, "from_status") == "active",
                 json_text_field(event.c.payload, "to_status") == "resolved")),
    ).order_by(event.c.id.desc()).limit(1).correlate(task).scalar_subquery()
    profile_id = cast(profile_id, String)
    # The resolver may be a different person from the starter. A reopen starts
    # another episode; changing hands during an episode keeps the original start.
    observation = DeliveryObservation.__table__
    last_reopen = select(func.max(observation.c.task_version)).where(
        observation.c.original_task_id == task.c.id,
        observation.c.kind.in_(("reopened", "reopened_planned")),
    ).correlate(task).scalar_subquery()
    starter = json_text_field(event.c.payload, "principal_id", integer=True)
    own_start = select(event.c.id).where(
        event.c.task_id == task.c.id, event.c.actor_type == "user", event.c.actor_id.is_(None),
        json_text_field(event.c.payload, "version", integer=True) > func.coalesce(last_reopen, 0),
        or_(event.c.event_type == "task_start_manual",
            and_(task.c.execution_mode == "manual", event.c.event_type == "status_changed",
                 json_text_field(event.c.payload, "from_status") == "planned",
                 json_text_field(event.c.payload, "to_status") == "active")),
        or_(starter == principal_id, cast(profile, String) == profile_id,
            _principal_profile(starter, event) == profile_id),
    ).correlate_except(event).exists()
    executor_profile = func.coalesce(resolution_profile, _principal_profile(task.c.executed_by_principal_id, task))
    local_progress = select(event.c.id).where(
        event.c.task_id == progress.c.original_task_id,
        event.c.event_type == "criterion_progress_recorded",
        event.c.actor_type == "user", event.c.actor_id.is_(None),
        json_text_field(event.c.payload, "principal_id").is_(None),
        cast(json_text_field(event.c.payload, "artifact_revision"), String) == cast(progress.c.artifact_revision, String),
        cast(json_text_field(event.c.payload, "version"), String) == cast(progress.c.task_version, String),
        cast(json_text_field(event.c.payload, "local_profile_id"), String) == profile_id,
    ).correlate_except(event).exists()
    own_progress = select(progress.c.id).where(
        progress.c.original_task_id == task.c.id, progress.c.artifact_revision == task.c.artifact_revision,
        or_(progress.c.principal_id == principal_id,
            _principal_profile(progress.c.principal_id, progress) == profile_id,
            and_(progress.c.principal_id.is_(None), local_progress)),
    ).correlate_except(progress).exists()
    assignment, principal = AgentTaskAssignment.__table__, Principal.__table__
    own_execution = select(assignment.c.id).select_from(
        assignment.join(principal, principal.c.agent_actor_id == assignment.c.actor_id)
    ).where(
        assignment.c.task_id == task.c.id, assignment.c.purpose == "execution",
        assignment.c.state == "fulfilled", principal.c.id == principal_id,
    ).correlate_except(assignment, principal).exists()
    return func.coalesce(or_(task.c.executed_by_principal_id == principal_id,
                             own_start, own_execution, own_progress, executor_profile == profile_id), False)


def _independent_verdict(task, review):
    assignment = AgentTaskAssignment.__table__
    receipt = AgentIdempotencyRecord.__table__
    principal = Principal.__table__
    event = TaskEvent.__table__
    # Older status commands could also write "review" rows. Without the reviewed revision,
    # an agent's row needs its actual assigned verdict receipt.
    legacy_verdict = select(receipt.c.id).select_from(receipt.join(
        assignment, assignment.c.id == receipt.c.target_id
    ).join(event, (event.c.task_id == assignment.c.task_id) & (event.c.actor_id == receipt.c.actor_id)
                 & (event.c.idempotency_key == receipt.c.idempotency_key))).where(
        event.c.actor_type == "agent", event.c.event_type == "agent.verification_verdict",
        json_text_field(event.c.payload, "verdict") == "pass",
        json_text_field(event.c.payload, "assignment_id", integer=True) == assignment.c.id,
        json_text_field(event.c.payload, "task_version", integer=True) == review.c.task_version,
        receipt.c.operation == "verification.verdict", receipt.c.target_type == "assignment",
        receipt.c.actor_id == principal.c.agent_actor_id, assignment.c.actor_id == receipt.c.actor_id,
        assignment.c.task_id == review.c.task_id, assignment.c.purpose == "verification",
        assignment.c.state == "fulfilled", assignment.c.task_version == review.c.task_version,
    ).correlate(review, principal).exists()
    # Before the reviewed revision was recorded, a person's acceptance row could come from
    # the review command or from a plain status change. Only the review command could store
    # review evidence on it; a status change always left the evidence empty.
    legacy_human_review = and_(principal.c.kind == "human", review.c.evidence.is_not(None), review.c.evidence != "")
    reviewer_profile = _principal_profile(review.c.principal_id, review)
    reviewer = select(principal.c.id).where(
        principal.c.id == review.c.principal_id, principal.c.kind.in_(("agent", "human")),
        or_(review.c.reviewed_task_version.is_not(None), legacy_verdict, legacy_human_review),
    ).correlate(review).exists()
    return and_(review.c.kind == "review", reviewer,
                ~reviewer_contributed(task, review.c.principal_id, reviewer_profile))


def _accepted_episode(task, review):
    return and_(task.c.status == "closed", task.c.accepted_version == task.c.version,
                review.c.task_id == task.c.id, review.c.verdict == "accept",
                review.c.principal_id == task.c.accepted_by_principal_id,
                review.c.brief_revision == task.c.brief_revision, review.c.artifact_revision == task.c.artifact_revision,
                review.c.task_version <= task.c.accepted_version, review.c.created_at >= task.c.accepted_at)


def qualifying_acceptance(task, review, *, independent_only):
    evidence = _independent_verdict(task, review)
    if not independent_only:
        evidence = or_(review.c.kind == "owner_override", evidence)
    return and_(_accepted_episode(task, review), evidence)


def current_acceptance(task):
    """The task's recorded acceptance of its current version, whatever its evidence.

    Accepting through a review, an assigned verdict or an owner override records it; a
    plain status close no longer does. Rows recorded before review revisions existed
    keep the meaning they had, so project and iteration progress stays continuous.
    """
    return and_(task.c.status == "closed", task.c.accepted_at.is_not(None),
                task.c.accepted_by_principal_id.is_not(None), task.c.accepted_version == task.c.version)


def acceptance_exists(task, *, independent_only=False):
    """Recorded acceptance, or with ``independent_only`` a current independent verdict behind it."""
    if not independent_only:
        return func.coalesce(current_acceptance(task), false())
    review = TaskReviewRecord.__table__
    return select(review.c.id).where(
        qualifying_acceptance(task, review, independent_only=True)
    ).correlate(task).exists()
