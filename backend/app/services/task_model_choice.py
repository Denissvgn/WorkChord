"""A PM may fill an empty model choice. Dispatch remains a separate command."""
import hashlib
import json

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.authority import AuthorityError, internal_authority, require_project
from app.commands import atomic_command, PlanningConflict
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentTaskAssignment
from app.models.task import Task
from app.models.team_member import TeamMember, TeamMemberProfile
from app.schemas.task import TaskUpdate
from app.schemas.task_brief import TaskBrief
from app.schemas.task_model_choice import ModelOption, ModelTask, ModelTaskPage, SetTaskModel, TaskModelOptions, TaskModelSaved
from app.services.agent_dispatchability import profile_dispatchability, requesting_dispatch_team
from app.services.supplier_capacity_service import SupplierCapacityService
from app.services.supplier_quota_service import PERCENT, quota_observation, read_access
from app.services.supplier_limit_service import SupplierLimitService
from app.services.task_routing_service import check_routing
from app.services.task_service import TaskService
from app.services.team_eligibility import project_actors


def _task_info(task, reason=None):
    return ModelTask(task_id=task.id, title=task.title, project_id=task.project_id, iteration_id=task.iteration_id,
                     version=task.version, assignee_id=task.assignee_id, reason=reason)


def _live():
    return select(AgentTaskAssignment.id).where(
        AgentTaskAssignment.task_id == Task.id, AgentTaskAssignment.purpose == "execution",
        AgentTaskAssignment.state.in_(("queued", "accepted"))).exists()


def _routing(task):
    return (task.brief or {}).get("routing") or {}


def _proposal(task, key):
    return {**_routing(task), "first_rung": {"catalog_key": key}}


class TaskModelChoiceService:
    def __init__(self, db):
        self.db = db

    def _authorize(self):
        authority = self.db.info.get("authority")
        if authority and authority.kind == "agent" and not authority.operator and (
                authority.actor_role != "pm" or "planning:write" not in authority.scopes):
            raise AuthorityError("pm_required", "A planning PM is required for model selection.")
        return authority

    async def pending(self, after_id=0, project_id=None):
        authority = self._authorize()
        query = select(Task).where(Task.id > after_id, Task.status == "planned",
            Task.is_summary.is_(False), Task.planned_binding_id.is_(None), Task.claimed_by.is_(None),
            ~_live()).order_by(Task.id).limit(101)
        if project_id is not None:
            require_project(self.db, project_id, "edit")
            query = query.where(Task.project_id == project_id)
        tasks = list((await self.db.scalars(query)).all())
        items = []
        for task in tasks[:100]:
            if authority and not authority.allows(task.project_id, "edit"):
                continue
            if _routing(task).get("first_rung"):
                continue
            items.append(_task_info(task, "iteration_required" if task.iteration_id is None else
                                    "brief_required" if not task.brief else None))
        return ModelTaskPage(items=items, next_after_id=tasks[99].id if len(tasks) > 100 else None)

    async def options(self, task_id, *, selection: SetTaskModel | None = None, after_binding_id=0):
        from app.services.operating_teams import resolve_project_team
        from app.services.quota_coverage import coverage_by_actor, resolve_coverage
        from app.services.agent_team_setup_service import AgentTeamSetupService

        authority = self._authorize()
        saving = selection is not None
        task = await self.db.get(Task, task_id, populate_existing=True, with_for_update=saving)
        if task is None:
            raise LookupError("Task unavailable")
        require_project(self.db, task.project_id, "edit")

        team = None
        cursor = None

        def result(reason=None, options=None):
            return TaskModelOptions(**_task_info(task, reason).model_dump(), options=options or [],
                team_id=team.team_id if team else None, team_source=team.source if team else None,
                next_after_binding_id=cursor)

        if task.is_summary or task.status != "planned" or task.claimed_by is not None:
            return result("task_unavailable")
        if task.planned_binding_id is not None:
            team = await resolve_project_team(self.db, task.project_id)
            saved = result("model_already_planned")
            visible = authority is None or authority.operator or (
                authority.kind != "agent" and authority.projects.get(task.project_id) == "manager")
            if not visible and authority.kind == "agent" and authority.actor_id:
                with internal_authority(self.db):
                    boundary = await AgentTeamSetupService(self.db).membership_boundary(
                        authority.actor_id, project_id=task.project_id)
                    visible = boundary is not None and task.planned_actor_id in boundary.member_actor_ids
            if visible:
                with internal_authority(self.db):
                    binding = await self.db.get(AgentModelBinding, task.planned_binding_id, populate_existing=True)
                saved.planned_actor_id = task.planned_actor_id
                saved.planned_binding_id = task.planned_binding_id
                saved.planned_catalog_key = (_routing(task).get("first_rung") or {}).get("catalog_key")
                saved.planned_stale = (task.planned_team_revision != team.revision or not binding or
                    not binding.enabled or binding.revision != task.planned_binding_revision or
                    binding.actor_id != task.planned_actor_id or task.planned_actor_id not in team.agent_ids)
            return saved
        if _routing(task).get("first_rung"):
            return result("model_already_planned")
        # A caller's assignment visibility must never hide an existing execution.
        with internal_authority(self.db):
            if await self.db.scalar(select(Task.id).where(Task.id == task.id, _live())):
                return result("execution_already_assigned")
        if task.iteration_id is None:
            return result("iteration_required")
        if not task.brief:
            return result("brief_required")
        if not _routing(task) and (await check_routing(self.db, task=task, project_id=task.project_id,
                assignee_id=task.assignee_id, routing=None, brief_text=task.description)).text_routing:
            return result("text_routing")
        if (authority and authority.kind != "agent" and not authority.operator
                and authority.projects.get(task.project_id) != "manager"):
            return result("roster_permission_required")
        team = await resolve_project_team(self.db, task.project_id)
        allowed = await project_actors(self.db, task.project_id, team)
        if allowed is None or not team.team_id:
            return result("team_required")
        rows = (await self.db.execute(select(TeamMember.profile_id, TeamMember.id)
            .where(TeamMember.iteration_id == task.iteration_id))).all()
        profiles = {profile: row for profile, row in rows if profile and
                    (task.assignee_id is None or row == task.assignee_id)}
        if task.assignee_id and set(profiles) & team.person_ids:
            return result("human_assignee")
        if not profiles:
            return result("agent_capacity_required")
        dispatch = await requesting_dispatch_team(self.db)
        eligible = await profile_dispatchability(self.db, profiles, team=dispatch, require_model_binding=True)
        allowed = allowed.intersection(a for group in eligible.values() for a in group.actor_ids)
        with internal_authority(self.db):
            if authority and authority.actor_id and authority.actor_role == "pm":
                boundary = await AgentTeamSetupService(self.db).membership_boundary(
                    authority.actor_id, project_id=task.project_id)
                if boundary is None:
                    return result("pm_connection_required")
                allowed = allowed.intersection(boundary.runtime_ready_actor_ids)
            if selection is not None:
                allowed = allowed.intersection({selection.actor_id})
                if selection.actor_id in allowed:
                    await resolve_coverage(self.db, selection.actor_id, selection.binding_id, lock=True)
            pairs = (await self.db.execute(select(AgentActor, AgentModelBinding)
                .join(AgentModelBinding, AgentModelBinding.actor_id == AgentActor.id)
                .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
                .join(TeamMemberProfile, TeamMemberProfile.id == AgentActor.profile_id)
                .options(selectinload(AgentModelBinding.model_catalog), selectinload(AgentActor.profile))
                .where(AgentActor.id.in_(allowed), AgentActor.profile_id.in_(profiles),
                       TeamMemberProfile.automation_enabled.is_(True),
                       TeamMemberProfile.merged_into_profile_id.is_(None),
                       AgentModelBinding.enabled.is_(True), AgentModelCatalogEntry.enabled.is_(True),
                       AgentModelBinding.id == selection.binding_id if saving else AgentModelBinding.id > after_binding_id)
                .order_by(AgentModelBinding.id).limit(51))).all()
        if len(pairs) > 50:
            cursor = pairs[49][1].id
        pairs = [(a, b) for a, b in pairs[:50] if b.selectable and a.profile and "execution" in a.profile.assignment_modes]
        snapshots = await coverage_by_actor(self.db, {a.id for a, _ in pairs})
        blockers = await SupplierLimitService(self.db).binding_blockers(snapshots)
        capacities = await SupplierCapacityService(self.db).agent_capacities(
            [(a, b.model_catalog) for a, b in pairs], access=PERCENT)
        restricted = None
        try:
            read_access(authority)
        except AuthorityError:
            restricted = quota_observation("restricted")
        options = []
        for (actor, binding), capacity in zip(pairs, capacities):
            entry = binding.model_catalog
            member = profiles[actor.profile_id]
            coverage = snapshots[actor.id].resolve(binding.id)
            reason = coverage.reason or blockers.get(binding.id)
            if entry.key in {r["catalog_key"] for r in _routing(task).get("escalation", [])}:
                reason = "already_escalation"
            if not reason:
                check = await check_routing(self.db, task=task, project_id=task.project_id, assignee_id=member,
                                            routing=_proposal(task, entry.key))
                if not check.consistent and check.conflict_mode == "refuse":
                    reason = next(issue.code for issue in check.issues if issue.severity == "conflict")
            revision = hashlib.sha256(json.dumps([task.id, task.version, team.revision, actor.id,
                actor.queue_revision, member, binding.id, binding.revision, entry.revision, coverage.revision]).encode()).hexdigest()
            options.append(ModelOption(actor_id=actor.id, actor_name=actor.display_name, binding_id=binding.id,
                binding_revision=binding.revision, catalog_key=entry.key, model=entry.configured_model_alias,
                assignee_id=member, effort=entry.effort, quota_mode=coverage.mode,
                available_hours=capacity.get("available_hours"), reason=reason, revision=revision,
                observation=restricted or capacity["observation"]))
        return result(None if options or cursor else "no_eligible_binding", options)

    @atomic_command
    async def save(self, task_id: int, data: SetTaskModel):
        from app.services.quota_coverage import require_coverage
        service = TaskService(self.db)
        await service._lock_task_scope(task_id)
        current = await self.options(task_id, selection=data)
        if current.reason or current.version != data.expected_version:
            raise PlanningConflict(current.reason or "model_choice_stale", "Reload the task before selecting a model.")
        chosen = next((option for option in current.options if (option.actor_id, option.binding_id, option.assignee_id,
            option.revision) == (data.actor_id, data.binding_id, data.assignee_id, data.revision)), None)
        if chosen is None or chosen.reason:
            raise PlanningConflict("model_choice_stale", "This model choice is no longer available. Review the options.")
        from app.services.operating_teams import resolve_project_team
        team = await resolve_project_team(self.db, current.project_id)
        await require_coverage(self.db, chosen.actor_id, chosen.binding_id, strict=True)
        with internal_authority(self.db):
            binding = await self.db.get(AgentModelBinding, chosen.binding_id, with_for_update=True, populate_existing=True)
            if binding is None or not binding.enabled or binding.revision != chosen.binding_revision:
                raise PlanningConflict("model_choice_stale", "The model binding changed.")
        task = await self.db.get(Task, task_id)
        brief = TaskBrief.model_validate({**task.brief, "routing": _proposal(task, chosen.catalog_key)})
        authority = self.db.info.get("authority")
        actor_id = authority.actor_id if authority else None
        updated = await service.update(task_id, TaskUpdate(expected_version=data.expected_version,
            assignee_id=chosen.assignee_id, brief=brief), actor_type="agent" if actor_id else "user",
            actor_id=actor_id, commit=False)
        updated.planned_actor_id = chosen.actor_id
        updated.planned_binding_id = chosen.binding_id
        updated.planned_binding_revision = chosen.binding_revision
        updated.planned_team_revision = team.revision
        saved = TaskModelSaved(task_id=task.id, version=updated.version, actor_id=chosen.actor_id,
                               binding_id=chosen.binding_id, catalog_key=chosen.catalog_key)
        await service.record_task_event(task_id, "task.model_planned", saved.model_dump(),
            actor_type="agent" if actor_id else "user", actor_id=actor_id)
        return saved
