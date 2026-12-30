"""Durable ownership, normalized effort and explicit task-domain commands."""

from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import or_, select

from app.utils.not_found import NotFoundError
from app.authority import AuthorityError, internal_authority, may_override_as_owner, require_project
from app.commands import PlanningConflict, atomic_command, current_command, lock_iterations
from app.config import get_settings
from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment
from app.models.iteration import Iteration
from app.models.task import Task
from app.models.team_member import TeamMemberProfile
from app.schemas.task_domain import TaskActionsResponse, TaskActionRequest
from app.services.delivery_merge_gate import DeliveryMergePending, merge_hold
from app.services.owner_acceptance import is_own_manual_work
from app.services.task_brief_service import TaskBriefService, clear_acceptance
from app.utils.time import utc_now


def normalize_effort(values: dict, day_hours: float, *, current_hours=None) -> dict:
    """Hours are authoritative; round once to six decimals, preserving zero and unknown."""
    days = values.get("effort_days")
    hours = values.get("effort_hours")
    if "effort_hours" not in values or hours is None and days is not None:
        hours = days * day_hours if days is not None else (None if "effort_days" in values else current_hours)
    if hours is not None and days is not None and abs(hours - days * day_hours) > 0.000001:
        raise ValueError("effort_hours and effort_days disagree for the nominal workday")
    if hours is not None:
        decimal = Decimal(str(hours))
        if not decimal.is_finite() or decimal < 0:
            raise ValueError("Effort must be finite and nonnegative")
        hours = float(decimal.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP))
    provenance = values.get("estimate_provenance") or ("estimated" if hours is not None else "unknown")
    if (provenance == "unknown") != (hours is None):
        raise ValueError("Unknown effort must be null; known effort requires assumed or estimated provenance")
    return {"effort_hours": hours, "effort_days": hours / day_hours if hours is not None else None, "estimate_provenance": provenance}


async def nominal_day_hours(db, iteration_id) -> float:
    from app.models.calendar import Calendar
    value = await db.scalar(select(Calendar.nominal_day_hours).join(Iteration, Iteration.calendar_id == Calendar.id).where(Iteration.id == iteration_id)) if iteration_id else None
    return value or 8.0


async def refresh_nominal_day_hours(db, iteration_ids, day_hours):
    """Refresh display units under the caller's planning-input reservations."""
    tasks = await db.scalars(select(Task).where(Task.iteration_id.in_(iteration_ids)).order_by(Task.id))
    for task in tasks:
        task.nominal_day_hours = day_hours
        task._legacy_effort_days = task.effort_days


async def domain_capabilities(db):
    """Advertise adoption only after the installed schema's backfill is complete."""
    if db is None:
        return {"schema_version": 1, "ready": False, "features": [], "reason": "database_unavailable"}
    with internal_authority(db):
        pending = await db.scalar(select(Task.id).where(Task.domain_backfill_version < 1).limit(1))
    ready = pending is None
    return {"schema_version": 1, "ready": ready, "reason": None if ready else "domain_backfill_pending",
        "features": ["task-actions-v1", "paged-worksets-v1", "project-backlog-v1", "human-ownership-v1", "nullable-effort-v1", "structured-brief-v1", "criterion-evidence-v1", "bounded-task-detail-v1", "profile-availability-v1", "delivery-dependencies-v1", "human-my-work-v1", "human-my-work-filters-v1", "task-discussion-v1", "delivery-metrics-v1", "task-postponement-v1"] if ready else [],
        "legacy_iteration_routes": True, "legacy_task_versions_required": get_settings().strict_mutation_versions,
        "aggregate_revisions_required": get_settings().strict_mutation_versions,
        "aggregate_revision_header": "X-Expected-Revisions",
        "planning_input_context": "tasks/planning-inputs/{kind}/{resource_id}/context",
        "missing_revision_code": "mutation_revision_required",
        "current_review_projection": ready}


async def require_owner(db, profile_id, project_id):
    """Validate human ownership independently of capacity IDs and agent assignment."""
    if profile_id is None:
        return
    require_project(db, project_id, "edit")
    from app.services.operating_teams import resolve_project_team
    scope = await resolve_project_team(db, project_id, lock=True)
    if scope.required and profile_id not in scope.person_ids:
        raise ValueError("Choose a person on the project's operating team.")
    from app.models.identity import Principal, PrincipalProfileLink, ProjectMembership, WorkspaceMembership
    # Membership lookup reveals only an eligibility result, never another identity's credentials.
    with internal_authority(db):
        profile = await db.get(TeamMemberProfile, profile_id)
        principal = await db.scalar(select(Principal).join(PrincipalProfileLink, PrincipalProfileLink.principal_id == Principal.id)
            .where(PrincipalProfileLink.profile_id == profile_id))
        role = await db.scalar(select(ProjectMembership.role).where(ProjectMembership.principal_id == principal.id, ProjectMembership.project_id == project_id)) if principal else None
        workspace_role = await db.scalar(select(WorkspaceMembership.role).where(WorkspaceMembership.principal_id == principal.id)) if principal else None
    from app.services.profile_merge_service import refuse_merged_profile
    refuse_merged_profile(profile)
    if profile is None or profile.profile_kind != "human":
        raise ValueError("Owner must be an existing human profile")
    authority = db.info.get("authority")
    from app.config import get_settings
    if authority is not None and authority.local or authority is None and get_settings().workchord_auth_mode == "trusted_local":
        return
    if principal is None or not principal.enabled or principal.kind != "human" or not (
        workspace_role in {"owner", "operator"} or role in {"editor", "executor", "manager"}
        or project_id is None and workspace_role == "member"
    ):
        raise ValueError("Owner needs an enabled human identity with execution membership in this project")


def action_projection(task, authority, *, dependencies_complete=True, live_assignment=False):
    """Transport-independent availability; execution commands recheck under row locks."""
    human = authority is None or authority.kind in {"human", "local"}
    from app.services.work_metrics import effective_work_flags
    deferred = effective_work_flags(task)["effective_is_deferred"]
    claimed = task.claimed_by is not None or live_assignment
    output = []
    permissions = {"start_manual": "execute", "resolve_manual": "execute", "block": "edit", "unblock": "edit",
                   "cancel": "manage", "reopen": "manage", "commit": "edit", "uncommit": "edit", "review": "review"}
    for action, permission in permissions.items():
        blockers = []
        def block(code, message):
            blockers.append({"code": code, "message": message})
        if authority is not None and not authority.allows(task.project_id, permission):
            block("permission_denied", f"Project {permission} permission is required.")
        if task.is_summary and action not in {"commit", "uncommit"}:
            block("composite_task", "Lifecycle is derived from leaf work.")
        if task.canceled_at and action != "reopen":
            block("task_canceled", "Reopen canceled work before continuing.")
        if action in {"start_manual", "resolve_manual"}:
            if not human:
                block("human_execution_required", "Agents must use assigned work with its current fence.")
            if claimed:
                block("agent_ownership_active", "Recover or cancel agent ownership before manual execution.")
            if task.blocked_reason:
                block("task_blocked", task.blocked_reason)
            if deferred:
                block("task_deferred", "Remove deferral before executing work.")
            if action == "start_manual":
                if task.status != "planned":
                    block("invalid_lifecycle", "Manual start requires planned work.")
                if not dependencies_complete:
                    block("dependencies_incomplete", "Complete the prerequisites before starting.")
            elif task.status != "active" or task.execution_mode != "manual":
                block("invalid_lifecycle", "Manual resolution requires active manual work.")
        if action == "reopen" and not task.canceled_at and task.status != "closed":
            block("invalid_lifecycle", "Only closed or canceled work can be reopened.")
        if action == "unblock" and not task.blocked_reason:
            block("not_blocked", "This task has no explicit block.")
        if action == "block" and task.status == "closed":
            block("invalid_lifecycle", "Reopen accepted work before blocking it.")
        if action in {"commit", "uncommit"}:
            if claimed:
                block("agent_ownership_active", "Recover agent ownership before changing schedule commitment.")
            if task.status != "planned":
                block("invalid_lifecycle", "Schedule commitment changes require planned work.")
            if action == "commit" and task.iteration_id is not None:
                block("already_committed", "Use the iteration move command for committed work.")
            if action == "uncommit" and task.iteration_id is None:
                block("not_committed", "This task is already in the project backlog.")
            if task.project_id is None:
                block("project_required", "Choose a project before changing schedule commitment.")
        if action == "review":
            if task.status != "resolved":
                block("invalid_lifecycle", "Only resolved work can be reviewed.")
            if authority is not None and authority.principal_id is not None and task.executed_by_principal_id == authority.principal_id and not (authority.operator and authority.review_override and authority.reason):
                block("independent_review_required", "Another reviewer must review this work.")
            if not human:
                block("agent_protocol_required", "Use the assigned verification command.")
        output.append({"action": action, "allowed": not blockers, "blockers": blockers})
    return output


async def release_execution(db, task, reason, *, expected_claim_generation, expected_live_assignment_ids,
                            expected_running_run_ids, event_type, purpose, only_when_live=False, extra=None):
    """End a task's claim, live assignments and running runs under the caller's ownership fence.

    The caller holds the task's scope lock. When anything is live, the caller must
    supply the current claim generation and the exact running run and live
    assignment IDs, so ownership that changed after the caller read it is never
    ended blind. Each affected agent's queue revision advances, and each run ends
    with its server-recorded profile. The release is recorded as ``event_type``.
    With ``only_when_live`` nothing is changed or recorded when nothing is live,
    and None is returned; otherwise the released IDs are returned.
    """
    domain = TaskDomainService(db)
    hints, run_hints = await domain.ownership(task.id)
    actor_ids = {item.actor_id for item in hints} | {run.actor_id for run in run_hints}
    if task.claimed_by:
        actor_ids.add(task.claimed_by)
    # Not FOR UPDATE: an event of the worker holds the task and then names its agent.
    actors = list((await db.scalars(select(AgentActor).where(AgentActor.id.in_(actor_ids)).order_by(AgentActor.id).with_for_update(key_share=True))).all())
    assignments, runs = await domain.ownership(task.id, lock=True)
    live = bool(assignments or runs or task.claimed_by is not None)
    if live and (expected_claim_generation != task.claim_generation
                 or sorted(expected_live_assignment_ids) != [item.id for item in assignments]
                 or sorted(expected_running_run_ids) != [run.id for run in runs]):
        raise AuthorityError("execution_ownership_changed", f"Reload current claims, runs and assignments before {purpose} active execution.", 409)
    if only_when_live and not live:
        return None
    claim_actor_id = task.claimed_by
    for actor in actors:
        db.info.setdefault("domain_queue_actors", set()).add(actor.id)
        actor.queue_revision += 1
    for assignment in assignments:
        assignment.state, assignment.reason = "cancelled", reason
    for run in runs:
        from app.services.review_provenance import (
            different_publisher_required, mark_server_interruption, record_server_end_profile,
        )
        if ((run.execution_provenance or {}).get("different_publisher_required") or
                await different_publisher_required(db, task.project_id)):
            await mark_server_interruption(db, run)
        await record_server_end_profile(db, run)
        run.status, run.ended_at, run.error = "cancelled", utc_now(), reason
    task.claimed_by = task.claim_id = task.claim_expires_at = None
    task.claim_generation += 1
    released = {"run_ids": [run.id for run in runs], "assignment_ids": [item.id for item in assignments],
                "claim_generation": task.claim_generation}
    await domain.tasks.record_task_event(task.id, event_type, {"reason": reason, **released, **(extra or {})})
    return {**released, "claim_actor_id": claim_actor_id}


class TaskDomainService:
    def __init__(self, db):
        self.db = db

    @property
    def tasks(self):
        from app.services.task_service import TaskService
        return TaskService(self.db)

    async def ownership(self, task_id, *, lock=False):
        assignments = select(AgentTaskAssignment).where(AgentTaskAssignment.task_id == task_id, AgentTaskAssignment.state.in_(["queued", "accepted"])).order_by(AgentTaskAssignment.id)
        runs = select(AgentRun).where(AgentRun.task_id == task_id, AgentRun.status == "running").order_by(AgentRun.id)
        if lock:
            assignments, runs = assignments.with_for_update(), runs.with_for_update()
        return list((await self.db.scalars(assignments)).all()), list((await self.db.scalars(runs)).all())

    async def _policy_task(self, task_id):
        from app.commands import PlanningConflict
        from app.services.task_hierarchy_service import TaskTreeIntegrityError
        try:
            return await self.tasks.get_by_id(task_id)
        except TaskTreeIntegrityError as exc:
            raise PlanningConflict("task_ancestry_invalid", "Reload or repair this task's ancestry before executing work.") from exc

    async def allowed_actions(self, task_id, *, root_blocker=False):
        task = await self._policy_task(task_id)
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        assignments, runs = await self.ownership(task.id)
        from app.models.task import TaskDependency
        edge, target = TaskDependency.__table__, Task.__table__.alias("action_dependency")
        unavailable = select(edge.c.id).outerjoin(target, target.c.id == edge.c.depends_on_id).where(edge.c.task_id == task.id,
            or_(target.c.id.is_(None), target.c.status.notin_(["resolved", "closed"]), target.c.canceled_at.is_not(None))).exists()
        from app.services.delivery_dependency_service import DeliveryDependencyService
        dependencies_complete = not bool(await self.db.scalar(select(unavailable))) and await DeliveryDependencyService(self.db).ready(task.id)
        actions = action_projection(task, self.db.info.get("authority"), dependencies_complete=dependencies_complete, live_assignment=bool(assignments or runs))
        if task.status == "planned":
            from app.services.task_approval_service import gate_message, unmet_approval_gates
            approval_waits = await unmet_approval_gates(self.db, task.id)
            if approval_waits:
                start = next(item for item in actions if item["action"] == "start_manual")
                start["allowed"] = False
                start["blockers"].append({"code": "owner_approval_required", "message": gate_message(approval_waits)})
        if root_blocker and not dependencies_complete:
            from app.services.task_root_blocker_service import TaskRootBlockerService
            root = await TaskRootBlockerService(self.db).root_blocker(task.id)
            for item in actions:
                for blocker in item["blockers"]:
                    if blocker["code"] == "dependencies_incomplete" and root is not None:
                        blocker["root_blocker"] = root
        from app.services.task_replacement_service import replaced_by
        relation = await replaced_by(self.db, task.id)
        if relation is not None:
            # Reopening would count the replaced deliverable twice.
            reopen = next(item for item in actions if item["action"] == "reopen")
            reopen["allowed"] = False
            reopen["blockers"].append({"code": "task_replaced",
                                       "message": f"Task {relation.replacement_task_id} delivers this work instead."})
        from app.services.task_replacement_service import SUPERSESSION, replacing
        delivering = await replacing(self.db, task.id)
        if delivering is not None and delivering.disposition == SUPERSESSION:
            # Canceling the successor would leave the superseded original's deliverable counted nowhere.
            cancel = next(item for item in actions if item["action"] == "cancel")
            cancel["allowed"] = False
            cancel["blockers"].append({"code": "task_delivers_supersession",
                                       "message": f"This task delivers superseded task {delivering.original_task_id}."})
        authority = self.db.info.get("authority")
        review_action = next(item for item in actions if item["action"] == "review")
        import copy
        accept_action = copy.deepcopy(review_action)
        accept_action["action"] = "accept_review"
        for availability, accepting in ((review_action, False), (accept_action, True)):
            if availability["allowed"]:
                try:
                    try:
                        await TaskBriefService(self.db).require_review(task, accepting=accepting)
                    except DeliveryMergePending as exc:
                        if not accepting or authority is None or authority.kind == "agent":
                            raise
                        # A person's or operator's accept on a merge hold records accepted, awaiting merge.
                        await TaskBriefService(self.db).require_held_acceptance(task)
                        availability["holds_for_merge"] = True
                        availability["merge_hold"] = exc.hold
                except DeliveryMergePending as exc:
                    availability["allowed"] = False
                    availability["blockers"] = [{"code": exc.code, "message": str(exc), "next_step": exc.hold["next_step"]}]
                except (AuthorityError, ValueError) as exc:
                    availability["allowed"] = False
                    availability["blockers"] = [{"code": getattr(exc, "code", "review_refused"), "message": str(exc)}]
        actions.append(accept_action)
        await self._offer_owner_acceptance(task, authority, actions)
        actions.append(await self._hold_for_merge_availability(task, authority))
        progress_blockers = []
        if authority is not None and not authority.allows(task.project_id, "execute"):
            progress_blockers.append({"code": "permission_denied", "message": "Execution permission is required to record evidence."})
        if authority is not None and authority.kind == "agent":
            progress_blockers.append({"code": "agent_protocol_required", "message": "Submit evidence through assigned work with its current fence."})
        if task.canceled_at or task.status in {"closed", "postponed"} or task.is_summary:
            progress_blockers.append({"code": "open_leaf_required", "message": "Evidence requires open leaf work."})
        actions.append({"action": "record_progress", "allowed": not progress_blockers, "blockers": progress_blockers})
        # Postpone and reactivate run through their own commands; postponing live work
        # takes the claim generation, run and assignment IDs this response returns.
        from app.services.task_postponement_service import postponement_actions
        actions.extend(postponement_actions(task, authority))
        if authority is not None and authority.kind == "agent":
            from app.services.agent_work_service import AgentWorkService
            from app.services.live_attempt import only_observed_updates
            from app.utils.time import as_utc
            full_task = await self.tasks.get_by_id(task_id)
            assignment = next((item for item in assignments if item.actor_id == authority.actor_id and item.purpose == "execution"), None)
            start_codes = await AgentWorkService(self.db)._start_blockers(full_task, assignment, utc_now()) if assignment is not None else ["exact_assignment_required"]
            if not authority.allows(task.project_id, "execute"):
                start_codes.append("permission_denied")
            if task.canceled_at or task.blocked_reason:
                start_codes.append("task_unavailable")
            live = assignment is not None and assignment.state == "accepted" and (assignment.task_version == task.version or await only_observed_updates(self.db, full_task, assignment)) and task.status == "active" and task.claimed_by == authority.actor_id and task.claim_expires_at is not None and as_utc(task.claim_expires_at) > as_utc(utc_now()) and any(run.actor_id == authority.actor_id and run.assignment_id == assignment.id and run.claim_generation == task.claim_generation for run in runs)
            review_assignment = next((item for item in assignments if item.actor_id == authority.actor_id and item.purpose == "verification" and item.task_version == task.version), None)
            review_codes = [] if review_assignment is not None else ["exact_verification_assignment_required"]
            if not review_codes:
                try:
                    # A pass while the delivery merge is pending records a non-closing approval.
                    await TaskBriefService(self.db).require_review(task, accepting=True, merge_gate=False)
                except (AuthorityError, ValueError) as exc:
                    review_codes.append(getattr(exc, "code", "review_refused"))
            for action_name, codes in (("begin_assigned_work", start_codes), ("submit_assigned_work", [] if live and authority.allows(task.project_id, "execute") and not task.canceled_at and not task.blocked_reason else ["live_execution_fence_required"]), ("review_assigned_work", review_codes)):
                actions.append({"action": action_name, "allowed": not codes, "blockers": [{"code": code, "message": code.replace("_", " ")} for code in sorted(set(codes))]})
        from app.services.manual_provenance_service import provenance_blockers
        provenance = await provenance_blockers(self.db, task)
        actions.append({"action": "record_provenance", "allowed": not provenance, "blockers": provenance})
        from app.services.task_approval_service import recorder_blockers
        approval = recorder_blockers(self.db, task)
        actions.append({"action": "record_approval", "allowed": not approval, "blockers": approval})
        from app.refusal_next_steps import next_step_for
        for item in actions:
            for blocker in item.get("blockers", ()):
                if "next_step" in blocker:
                    continue  # The check that knows the cause already chose the step.
                step = next_step_for(blocker.get("code"), task_id=task.id)
                if step is not None:
                    blocker["next_step"] = step
        return TaskActionsResponse(task_id=task.id, version=task.version,
            actions=actions,
            claim_generation=task.claim_generation, running_run_ids=[run.id for run in runs], live_assignment_ids=[item.id for item in assignments])

    @atomic_command
    async def command(self, task_id: int, data: TaskActionRequest):
        from app.commands import PlanningConflict
        from app.services.task_hierarchy_service import TaskTreeIntegrityError
        try:
            await self.tasks._lock_task_scope(task_id, target_iteration_id=data.iteration_id, expected_revisions=data.expected_revisions,
                require_revisions=data.action in {"commit", "uncommit"})
        except TaskTreeIntegrityError as exc:
            raise PlanningConflict("task_ancestry_invalid", "Reload or repair this task's ancestry before executing work.") from exc
        task = await self._policy_task(task_id)
        if task is None:
            raise NotFoundError("Task not found or inaccessible")
        self.tasks.ensure_expected_version(task, data.expected_version)
        available = await self.allowed_actions(task.id)
        selected = next(item for item in available.actions if item.action == data.action)
        if not selected.allowed:
            first = selected.blockers[0]
            raise AuthorityError(first.code, first.message, 409 if first.code != "permission_denied" else 403)
        from app.services.snapshot_service import SnapshotService
        await SnapshotService(self.db).create_snapshot(task.iteration_id, "before_task_command")
        if data.action in {"commit", "uncommit"}:
            return await self._commitment(task, data)
        if data.action == "start_manual":
            task.execution_mode = "manual"
            task, _, _ = await self.tasks.change_status(task.id, "active", reason=data.reason, expected_version=task.version, manual_execution=True, commit=False)
        elif data.action == "resolve_manual":
            task, _, _ = await self.tasks.change_status(task.id, "resolved", reason=data.reason, expected_version=task.version, manual_execution=True, commit=False)
        else:
            await self.tasks.reserve_task_version(task, data.expected_version)
            if data.action == "block":
                task.blocked_reason = data.reason
            elif data.action == "unblock":
                task.blocked_reason = None
            elif data.action == "cancel":
                await self._cancel_execution(task, data)
                task.canceled_at, task.canceled_reason = utc_now(), data.reason
                task.canceled_by_principal_id = getattr(self.db.info.get("authority"), "principal_id", None)
                clear_acceptance(task)
            elif data.action == "hold_for_merge":
                hold_payload = await self._hold_for_merge(task, data)
            elif data.action == "reopen":
                await self.tasks._require_unclaimed_structure([task.id])
                old_status = task.status
                task.canceled_at = task.canceled_reason = task.canceled_by_principal_id = None
                if old_status == "postponed":
                    # Canceled postponed work returns to its open postponement with its evidence
                    # intact; only reactivation returns it to work.
                    clear_acceptance(task)
                    payload = {"reason": data.reason, "version": task.version}
                    await self.tasks.record_task_event(task.id, "task_reopen", payload)
                    await self.db.flush()
                    return await self.tasks.get_by_id(task.id)
                task.status = "active" if old_status in {"active", "resolved", "closed"} else "planned"
                task.execution_mode = "manual" if getattr(self.db.info.get("authority"), "kind", "local") in {"human", "local"} else "scheduled"
                clear_acceptance(task)
                task.progress = None
                task.resolved_at = task.actual_end_date = None
                from app.models.task_status_log import TaskStatusLog
                if task.status != old_status:
                    command_state = current_command(self.db)
                    if command_state is not None:
                        # The projection above allowed reopen, which needs manage on the task's project.
                        command_state.reopened_tasks[task.id] = old_status
                    self.db.add(TaskStatusLog(task_id=task.id, from_status=old_status, to_status=task.status, reason=data.reason, triggered_by="user"))
                if task.parent_id:
                    await self.tasks.status_service.reconcile_parent_chain(
                        task.parent_id, visited={task.id}, commit=False,
                        reopened_task_id=task.id if task.status != old_status else None,
                    )
        payload = {"reason": data.reason, "version": task.version}
        if data.action == "hold_for_merge":
            payload.update(hold_payload)
        authority = self.db.info.get("authority")
        if data.action in {"start_manual", "resolve_manual"} and authority and authority.kind == "human" and authority.profile_id:
            payload["executor_profile_id"] = authority.profile_id
        await self.tasks.record_task_event(task.id, f"task_{data.action}", payload)
        await self.db.flush()
        return await self.tasks.get_by_id(task.id)

    async def _offer_owner_acceptance(self, task, authority, actions):
        """Say whether this owner may accept the task as owner, and point their refused review there when they may.

        Only a signed-in workspace owner or operator gets the entry: nobody else can ever use it, and what
        refuses it says who worked on the task.
        """
        if not may_override_as_owner(authority) or task.status != "resolved":
            return
        from app.refusal_next_steps import next_step_for
        from app.services.review_provenance import different_publisher_required
        service, blockers = TaskBriefService(self.db), []
        try:
            await service.require_review(task, accepting=True, probe=await service.owner_acceptance_ground(task))
        except (AuthorityError, PlanningConflict, ValueError) as exc:
            blocker = {"code": getattr(exc, "code", "review_refused"), "message": str(exc)}
            step = exc.detail().get("next_step") if hasattr(exc, "detail") else None
            blockers = [{**blocker, "next_step": step} if step else blocker]
        actions.append({"action": "accept_as_owner", "allowed": not blockers, "blockers": blockers})
        if await different_publisher_required(self.db, task.project_id) or not await is_own_manual_work(self.db, task):
            return
        for item in actions:
            for blocker in item["blockers"]:
                if item["action"] in {"review", "accept_review"} and blocker["code"] == "independent_review_required":
                    blocker["next_step"] = next_step_for(None, task_id=task.id, variant="accept_own_work")

    async def _hold_for_merge_availability(self, task, authority):
        """Closed work whose delivery pull request is not verified as merged can return to Implemented."""
        blockers = []
        if authority is not None and not authority.allows(task.project_id, "manage"):
            blockers.append({"code": "permission_denied", "message": "Project manage permission is required."})
        if task.canceled_at or task.is_summary or task.status != "closed":
            blockers.append({"code": "invalid_lifecycle", "message": "Only closed, uncanceled leaf work can return to wait for its merge."})
        elif await merge_hold(self.db, task) is None:
            blockers.append({"code": "delivery_merge_verified",
                             "message": "The delivery pull request is verified as merged or not required; nothing to repair."})
        return {"action": "hold_for_merge", "allowed": not blockers, "blockers": blockers}

    async def _hold_for_merge(self, task, data):
        """Return prematurely closed work to Implemented without rewriting its history.

        Progress, evidence, execution attribution and every review record stay as they
        were; only the current acceptance is cleared, and the event records who had
        accepted which version so the original closure stays attributable.
        """
        from app.models.task_status_log import TaskStatusLog
        await self.tasks._require_unclaimed_structure([task.id])
        hold = await merge_hold(self.db, task)
        previous = {"previous_accepted_at": task.accepted_at, "previous_accepted_by_principal_id": task.accepted_by_principal_id,
                    "previous_accepted_version": task.accepted_version, "previous_closed_version": data.expected_version,
                    "merge_hold": hold}
        task.status = "resolved"
        task.actual_end_date = None
        clear_acceptance(task)
        self.db.add(TaskStatusLog(task_id=task.id, from_status="closed", to_status="resolved", reason=data.reason, triggered_by="user"))
        if task.parent_id:
            await self.tasks.status_service.reconcile_parent_chain(task.parent_id, commit=False)
        return previous

    async def _cancel_execution(self, task, data):
        await release_execution(self.db, task, data.reason, expected_claim_generation=data.expected_claim_generation,
                                expected_live_assignment_ids=data.expected_live_assignment_ids,
                                expected_running_run_ids=data.expected_running_run_ids,
                                event_type="execution_canceled", purpose="canceling")

    async def _commitment(self, task, data):
        if data.action == "commit":
            return await self.tasks.move_task(task.id, data.iteration_id, expected_version=data.expected_version, expected_revisions=data.expected_revisions)
        ids = await self.tasks._task_subtree_ids(task.id)
        await self.tasks._require_no_cross_subtree_dependencies(ids)
        await self.tasks._require_unclaimed_structure(ids)
        rows = list((await self.db.scalars(select(Task).where(Task.id.in_(ids)).order_by(Task.id))).all())
        if any(item.status != "planned" for item in rows):
            raise ValueError("All leaf work must be planned before removing schedule commitment")
        old_parent = task.parent_id
        for item in rows:
            await self.tasks.reserve_task_version(item, item.version)
            from app.services.operating_teams import clear_planned_choice
            clear_planned_choice(item)
            previous = item.iteration_id
            item.iteration_id = item.assignee_id = item.start_date = item.end_date = item.calculated_effort_days = None
            if item.id == task.id:
                item.parent_id = None
            await self.tasks.record_task_event(item.id, "schedule_uncommitted", {"iteration_id": previous, "reason": data.reason, "version": item.version})
        await self.db.flush()
        if old_parent:
            await self.tasks.status_service.reconcile_parent_chain(old_parent, commit=False)
        return await self.tasks.get_by_id(task.id)
