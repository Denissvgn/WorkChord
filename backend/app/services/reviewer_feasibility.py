"""One PM-scoped reviewer check before any work is issued.

A proposed executor and known earlier contributors can disqualify a reviewer
already. The actual submission, publisher evidence and contributor history must
still be checked by the ordinary resolved-task preview and assignment.
"""
from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from sqlalchemy import select

from app.authority import internal_authority, require_project
from app.models.agent import AgentActor, AgentModelBinding, TaskRoutingAssessment
from app.schemas.agent_routing import ReviewerFeasibility, ReviewerFeasibilityRequest, TaskRoutingAssessmentResponse
from app.services.agent_routing_policy import MIN_ROUTING_ASSESSMENT_CONFIDENCE, ROUTING_POLICY_VERSION
from app.services.agent_routing_rollout import AgentRoutingRolloutMode, AgentRoutingRolloutService
from app.services.agent_service import AgentPermissionError, require_scope
from app.services.agent_team_setup_service import AgentTeamSetupService
from app.services.operating_teams import resolve_project_team
from app.services.quota_coverage import coverage_by_actor
from app.services.retained_work import retained_work
from app.services.review_provenance import different_publisher_required, digest, prospective_review_history
from app.services.supplier_limit_service import SupplierLimitService
from app.services.task_service import TaskVersionConflictError
from app.services.team_eligibility import project_actors

if TYPE_CHECKING:
    from app.services.agent_routing_service import AgentRoutingService


_UNKNOWN = {"assessment_missing", "assessment_stale", "assessment_low_confidence",
            "verification_independence_unverifiable", "verification_publisher_unverifiable",
            "reviewer_inputs_unavailable"}


def _guidance(codes):
    if not codes:
        return "reviewer", "verify", "Run formal verification against the submitted candidate after execution."
    if any(code.startswith("assessment_") for code in codes):
        return "pm", "assessment", "Read the current assessment and complete any missing planning inputs before selection."
    if any(code.startswith("required_skill_") for code in codes):
        return "operator", "skills", "Check the reviewer's qualifications or choose an already qualified independent reviewer."
    if any(code.startswith("executor_required_skill_") for code in codes):
        return "pm", "refresh", "Select an executor with the required skills and check the proposed pair again."
    if any(code.startswith(("verification_", "reviewer_profile_")) for code in codes):
        return "pm", "independence", "Check earlier contributors and select an independent profile and publisher."
    if any(code.startswith(("runtime_", "model_", "actor_", "role_package", "profile_",
                             "reviewer_unavailable", "executor_unavailable")) for code in codes):
        return "operator", "runtime", "Check the registered actor, model and current runtime acknowledgement."
    return "pm", "refresh", "Refresh the project roster, schedule, capacity and proposed bindings before selection."


async def _assessment(db, task, requested):
    query = select(TaskRoutingAssessment).where(TaskRoutingAssessment.task_id == task.id)
    if requested is not None:
        query = query.where(TaskRoutingAssessment.id == requested)
    else:
        query = query.where(TaskRoutingAssessment.task_version == task.version,
                            TaskRoutingAssessment.policy_version == ROUTING_POLICY_VERSION)
    record = await db.scalar(query)
    if record is None:
        return None, "assessment_missing"
    state = TaskRoutingAssessmentResponse.from_record(record, current_task_version=task.version)
    if not state.is_current or record.policy_version != ROUTING_POLICY_VERSION:
        return None, "assessment_stale"
    if record.confidence < MIN_ROUTING_ASSESSMENT_CONFIDENCE:
        return None, "assessment_low_confidence"
    return record, None


async def check_reviewer(service: AgentRoutingService, task_id: int, actor: AgentActor,
                         data: ReviewerFeasibilityRequest) -> ReviewerFeasibility:
    db = service.db
    if not actor or actor.role != "pm" or not actor.enabled or actor.lifecycle_state != "active":
        raise AgentPermissionError("Only an active PM may check a proposed reviewer")
    require_scope(actor, "planning:read")
    task = await service.task_service.get_by_id(task_id)
    if task is None:
        raise LookupError("Task not found")
    require_project(db, task.project_id, "read")
    if task.version != data.expected_task_version:
        raise TaskVersionConflictError(data.expected_task_version, service.task_service._metadata_from_task(task))

    team = await resolve_project_team(db, task.project_id)
    strict = await different_publisher_required(db, task.project_id)
    revisions = dict(task=str(task.version), policy=ROUTING_POLICY_VERSION, team=str(team.revision))
    result = dict(task_id=task.id, task_version=task.version, assessment_id=None,
                  executor_actor_id=data.executor_actor_id, executor_binding_id=data.executor_binding_id,
                  reviewer_profile_id=data.reviewer_profile_id, reviewer_actor_id=None,
                  reviewer_binding_id=data.reviewer_binding_id, different_publisher_required=strict,
                  required_skill_levels={}, observed_skill_levels={}, revisions=revisions)

    def answer(*codes):
        blockers = sorted(set(codes))
        status = "eligible" if not blockers else "insufficient" if set(blockers) <= _UNKNOWN else "blocked"
        role, action, step = _guidance(blockers)
        return ReviewerFeasibility(**result, status=status, blocker_codes=blockers, responsible_role=role,
                                   next_step_code=action, next_step=step)

    if task.iteration_id is None or task.status not in {"planned", "active"}:
        return answer("task_status_incompatible")
    if task.status == "active" and task.id not in await retained_work(db, [task]):
        return answer("task_status_incompatible")
    assessment, error = await _assessment(db, task, data.assessment_id)
    if error:
        return answer(error)
    revisions["assessment"] = str(assessment.id)
    result.update(assessment_id=assessment.id, required_skill_levels=assessment.required_skill_levels)

    # Respect the ordinary roster scope before inspecting operational facts.
    # A project viewer may read a task without being allowed to see its agents.
    bindings = set(await db.scalars(select(AgentModelBinding.id).where(
        AgentModelBinding.id.in_((data.executor_binding_id, data.reviewer_binding_id)))))
    if data.executor_binding_id not in bindings:
        return answer("executor_unavailable")
    if data.reviewer_binding_id not in bindings:
        return answer("reviewer_unavailable")
    with internal_authority(db):
        setup = AgentTeamSetupService(db)
        boundary = await setup.membership_boundary(actor.id, project_id=task.project_id)
        if not boundary or boundary.responsible_pm(task.project_id) != actor.id:
            return answer("actor_topology_incompatible")
        visible = boundary.member_actor_ids
        if team.required or team.team_id is not None:
            visible = visible & team.agent_ids
        scoped = replace(team, required=True, agent_ids=visible)
        workers = await project_actors(db, task.project_id, scoped)
        reviewers = await project_actors(db, task.project_id, scoped, review=True)
        if data.executor_actor_id not in workers:
            return answer("executor_unavailable")
        reviewer_id = await db.scalar(select(AgentActor.id)
            .join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
            .where(AgentActor.id.in_(reviewers), AgentActor.profile_id == data.reviewer_profile_id,
                   AgentModelBinding.id == data.reviewer_binding_id))
        if reviewer_id is None:
            return answer("reviewer_unavailable")
        result["reviewer_actor_id"] = reviewer_id
        selected = {reviewer_id, data.executor_actor_id}
        iteration, members, actors, assignments, running_runs, counts, running = await service._preview_context(
            task, candidate_ids=selected)
        by_id = {row.id: row for row in actors}
        if set(by_id) != selected:
            return answer("reviewer_inputs_unavailable")
        worker, reviewer = by_id[data.executor_actor_id], by_id[reviewer_id]
        worker_binding = next((b for b in worker.model_bindings if b.id == data.executor_binding_id), None)
        reviewer_binding = next((b for b in reviewer.model_bindings if b.id == data.reviewer_binding_id), None)
        if not worker_binding or not reviewer_binding:
            return answer("model_binding_missing")
        readiness, _ = await setup.readiness_gate(actor, verifier_actor_id=reviewer_id, project_id=task.project_id)
        rollout = (service.rollout_service or AgentRoutingRolloutService(topology_readiness=readiness)).status()
        blockers = list(rollout.blocker_codes)
        for row in boundary.non_ready_actors:
            if row["actor_id"] in selected:
                blockers.extend(row["blocker_codes"])
        capacity = await service._capacity_inputs(task=task, iteration=iteration, members=members)
        if team.required or team.team_id is not None:
            coverage = await coverage_by_actor(db, selected)
            revisions["quota"] = digest([[key, item.revision] for key, item in sorted(coverage.items())])
            quota = await SupplierLimitService(db).binding_blockers(coverage)
            if reviewer_binding.id in quota or worker_binding.id in quota:
                blockers.append("quota_unavailable")
    if task.planned_binding_id is not None and (
        task.planned_actor_id != worker.id or task.planned_binding_id != worker_binding.id
        or task.planned_binding_revision != worker_binding.revision or task.planned_team_revision != team.revision
    ):
        blockers.append("planned_model_changed")
    if task.status == "active" and rollout.effective_mode == AgentRoutingRolloutMode.SHADOW:
        # A shadow recovery inherits the original review floor. Never suggest
        # a reviewer the actual recovery command would refuse or replace.
        from app.services.agent_work_service import AgentWorkService

        work = AgentWorkService(db)
        reviewer_ids = {row.reviewer_profile_id for row in assignments if row.reviewer_profile_id is not None}
        refusal = work._shadow_recovery_refusal(
            actor, boundary, worker, assignments, reviewer_ids,
            await work._supervised_rework_ids(task.id, assignments), project_id=task.project_id)
        if refusal:
            blockers.append(refusal["condition"])
        elif reviewer_ids and reviewer.profile_id not in reviewer_ids:
            blockers.append("reviewer_profile_mismatch")
    if task.claim_id or task.claimed_by or running_runs or any(a.state in {"queued", "accepted"} for a in assignments):
        blockers.append("current_work_conflict")
    if iteration.closed_on or not task.start_date or not task.end_date:
        blockers.append("schedule_missing")
    elif not iteration.start_date <= task.start_date <= task.end_date <= iteration.end_date:
        blockers.append("schedule_conflict")
    if task.is_deferred or task.canceled_at or task.blocked_reason or task.children or task.is_summary:
        blockers.append("task_blocked")

    history = await prospective_review_history(db, task, assignments)
    history.contributors.append({"actor_id": worker.id, "profile_id": worker.profile_id,
                                 "publisher_key": getattr(worker_binding.model_catalog, "publisher_key", None)})
    revisions.update(iteration=str(iteration.revision), topology=str(boundary.topology_revision),
                     rollout=rollout.effective_mode.value, publisher_policy=str(strict),
                     contributors=digest([history.contributors, history.manual_execution]))
    if strict:
        publisher = getattr(reviewer_binding.model_catalog, "publisher_key", None)
        if publisher and any(row.get("publisher_key") == publisher for row in history.contributors):
            blockers.append("verification_publisher_not_independent")
        else:
            blockers.extend(history.publisher_blockers(publisher))
    for label, candidate, binding, purpose in (
        ("executor", worker, worker_binding, "execution"),
        ("reviewer", reviewer, reviewer_binding, "verification"),
    ):
        member = service._member_for_candidate(task=task, purpose=purpose, profile_id=candidate.profile_id,
                                               members=members)
        profile = service._profile_evidence(candidate.profile)
        revisions[f"{label}_profile"] = service._profile_revision(candidate.profile) or ""
        revisions[f"{label}_binding"] = str(binding.revision)
        revisions[f"{label}_catalog"] = str(getattr(binding.model_catalog, "revision", ""))
        revisions[f"{label}_queue"] = str(candidate.queue_revision)
        if purpose == "verification" and profile:
            result["observed_skill_levels"] = {
                key: profile.skill_levels.get(key, 0) for key in assessment.required_skill_levels
            }
        if candidate.lifecycle_state != "active" or candidate.directory_archived or not candidate.api_key_hash:
            blockers.append("actor_disabled")
        queued, accepted = counts.get(candidate.id, (0, 0))
        _, rejected = service._candidate_checks(
            purpose=purpose, actor=candidate, profile=profile, member=member,
            reviewer_profile_id=data.reviewer_profile_id,
            execution_actor_ids=[x["actor_id"] for x in history.contributors],
            execution_profile_ids=[x["profile_id"] for x in history.contributors],
            history=history if purpose == "verification" else None, assessment=assessment,
            topology_boundary=boundary, member_capacity=capacity.get(member.id) if member else None,
            accepted=accepted, running=running.get(candidate.id, 0))
        blockers.extend("executor_" + code if purpose == "execution" and code.startswith("required_skill_")
                        else code for code in rejected)
        blockers.extend(service._binding_checks(assessment, binding).hard_blocker_codes)
        if queued:
            blockers.append("current_work_conflict")
    return answer(*blockers)
