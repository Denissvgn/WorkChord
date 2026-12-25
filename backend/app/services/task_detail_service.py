"""Small UI reads, independent of the complete authoritative execution graph."""

from sqlalchemy import and_, literal, or_, select
from sqlalchemy.orm import aliased, selectinload, raiseload

from app.authority import require_project
from app.models.task_acceptance import acceptance_exists
from app.models.task import Task, TaskDependency
from app.schemas.task_detail import TaskDetailResponse, TaskReference, TaskReferencePage
from app.schemas.task import TaskAgentReadiness


# Stopped work a person's first My Work page lists; the rest stays behind `stopped_has_more`.
STOPPED_WORK_LIMIT = 20


class TaskDetailService:
    def __init__(self, db):
        self.db = db

    async def _policy_flags(self, task_id):
        """Observe only bounded parent identities and policy flags, without hydrating execution relationships."""
        from app.authority import internal_authority
        from app.query_limits import MAX_ITERATION_TREE_TASKS
        table = Task.__table__
        ancestry = select(table.c.id, table.c.parent_id, table.c.project_id, table.c.is_deferred,
            table.c.is_optional, literal(0).label('depth')).where(table.c.id == task_id).cte(recursive=True)
        ancestry = ancestry.union_all(select(table.c.id, table.c.parent_id, table.c.project_id,
            table.c.is_deferred, table.c.is_optional, ancestry.c.depth + 1)
            .join(ancestry, table.c.id == ancestry.c.parent_id).where(ancestry.c.depth < MAX_ITERATION_TREE_TASKS - 1))
        with internal_authority(self.db):
            rows = (await self.db.execute(select(ancestry))).all()
        for scope in {row.project_id for row in rows}:
            require_project(self.db, scope)
        if not rows or not any(row.parent_id is None for row in rows):
            raise ValueError('Task policy ancestry is unavailable or exceeds the supported bound')
        return {'effective_is_deferred': any(row.is_deferred for row in rows),
                'effective_is_optional': any(row.is_optional for row in rows)}

    @staticmethod
    def references():
        from app.models.project import Project
        from app.models.iteration import Iteration
        from app.services.task_display_state import displayed_state_expression
        return select(Task.id, Task.title, Task.version, Task.status,
            displayed_state_expression(id_column=Task.id, status_column=Task.status, canceled_at_column=Task.canceled_at).label("displayed_state"),
            Task.project_id, Task.iteration_id,
            Task.parent_id, Task.owner_profile_id, Project.name.label("project_name"), Iteration.name.label("iteration_name"),
            Task.blocked_reason, Task.canceled_at,
            and_(Task.canceled_at.is_(None), acceptance_exists(Task.__table__)).label("acceptance_current")
            ).outerjoin(Project, Project.id == Task.project_id).outerjoin(Iteration, Iteration.id == Task.iteration_id)

    async def reviewer_names(self, task_ids):
        """Name the agent that holds each task's live review assignment."""
        if not task_ids:
            return {}
        from app.models.agent import AgentActor, AgentTaskAssignment
        rows = (await self.db.execute(
            select(AgentTaskAssignment.task_id, AgentActor.display_name, AgentActor.name)
            .join(AgentActor, AgentActor.id == AgentTaskAssignment.actor_id)
            .where(AgentTaskAssignment.task_id.in_(list(task_ids)),
                   AgentTaskAssignment.purpose == "verification",
                   AgentTaskAssignment.state.in_(("queued", "accepted")))
            .order_by(AgentTaskAssignment.id))).all()
        return {row.task_id: row.display_name or row.name for row in rows}

    async def page(self, query, *, limit=50, after_id=0):
        if not 1 <= limit <= 100 or after_id < 0:
            raise ValueError("Use a limit from 1 to 100 and a nonnegative cursor")
        rows = (await self.db.execute(query.where(Task.id > after_id).order_by(Task.id).limit(limit + 1))).all()
        more = len(rows) > limit
        items = [TaskReference.model_validate(row) for row in rows[:limit]]
        return TaskReferencePage(items=items, has_more=more, next_after_id=items[-1].id if more else None, limit=limit)

    async def lookup(self, *, project_id=None, iteration_id=None, query=None, backlog_only=False, limit=50, after_id=0, status=None, parent_id=None, roots_only=False, leaf_only=False):
        statement = self.references()
        if leaf_only:
            child = aliased(Task)
            statement = statement.where(Task.is_summary.is_(False), ~select(child.id).where(child.parent_id == Task.id).exists())
        if project_id is not None:
            require_project(self.db, project_id)
            statement = statement.where(Task.project_id == project_id)
        if iteration_id is not None:
            statement = statement.where(Task.iteration_id == iteration_id)
        if backlog_only:
            statement = statement.where(Task.iteration_id.is_(None))
        if status is not None:
            # The displayed state: canceled and superseded work no longer matches the status it had when withdrawn.
            from app.services.task_display_state import task_state_clause, validate_state_filter
            statement = statement.where(task_state_clause(validate_state_filter(status)))
        if roots_only and parent_id is not None:
            raise ValueError("Select roots or a parent, not both")
        if roots_only:
            statement = statement.where(Task.parent_id.is_(None))
        if parent_id is not None:
            parent = await self.db.get(Task, parent_id)
            if parent is None:
                raise LookupError("Parent task not found or inaccessible")
            require_project(self.db, parent.project_id)
            if project_id is not None and parent.project_id != project_id or iteration_id is not None and parent.iteration_id != iteration_id:
                raise ValueError("Parent must belong to the selected scope")
            statement = statement.where(Task.parent_id == parent_id)
        if query:
            if len(query) > 200:
                raise ValueError("Search text must contain at most 200 characters")
            from app.sql_semantics import portable_contains
            text = query.strip()
            identifier = text.removeprefix("#")
            predicate = portable_contains(Task.title, text)
            if identifier.isascii() and identifier.isdigit() and len(identifier) <= 18:
                predicate = or_(predicate, Task.id == int(identifier))
            statement = statement.where(predicate)
        return await self.page(statement, limit=limit, after_id=after_id)

    async def my_work(self, *, limit=50, after_id=0, project_id=None, iteration_id=None, backlog_only=False):
        """Bounded human ownership queues, independent of exact-agent assignment decisions."""
        from app.services.task_domain_service import TaskDomainService
        authority = self.db.info.get("authority")
        queues = {key: [] for key in ("active", "queued", "blocked", "awaiting_review")}
        stopped = []
        unlinked = {"state": "profile_unlinked", "queues": queues, "stopped": stopped, "has_more": False, "next_after_id": None}
        if authority is None or authority.profile_id is None or authority.kind not in {"human", "local"}:
            return unlinked
        if authority.kind == "local":
            from app.services.identity_service import local_work_profile
            if await local_work_profile(self.db, authority.profile_id) is None:
                return unlinked
        if not authority.operator and not authority.is_local_person and not authority.projects and not authority.workspace_role:
            return {"state": "membership_required", "queues": queues, "stopped": stopped, "has_more": False, "next_after_id": None}
        from app.models.team_member import TeamMember
        # The person's work: tasks they own, and tasks assigned to a capacity row of their profile.
        capacity_rows = select(TeamMember.id).where(TeamMember.profile_id == authority.profile_id)
        mine = or_(Task.owner_profile_id == authority.profile_id, Task.assignee_id.in_(capacity_rows))
        # Stopped work (postponed, canceled, superseded) never takes a queue page: it is fetched apart below.
        statement = self.references().where(mine, ~acceptance_exists(Task.__table__),
            Task.status != "postponed", Task.canceled_at.is_(None), Task.is_summary.is_(False))
        stopped_statement = self.references().where(mine, or_(Task.status == "postponed", Task.canceled_at.is_not(None)), Task.is_summary.is_(False))
        if backlog_only and iteration_id is not None:
            raise ValueError("Select backlog or an iteration, not both")
        if project_id is not None:
            from app.authority import require_project
            require_project(self.db, project_id)
            statement = statement.where(Task.project_id == project_id)
            stopped_statement = stopped_statement.where(Task.project_id == project_id)
        if iteration_id is not None:
            statement = statement.where(Task.iteration_id == iteration_id)
            stopped_statement = stopped_statement.where(Task.iteration_id == iteration_id)
        if backlog_only:
            statement = statement.where(Task.iteration_id.is_(None))
            stopped_statement = stopped_statement.where(Task.iteration_id.is_(None))
        page = await self.page(statement, limit=limit, after_id=after_id)
        stopped_has_more = False
        if after_id == 0:
            # Newest first and bounded, so long history never crowds out live work; only the first page carries it.
            rows = (await self.db.execute(stopped_statement.order_by(Task.id.desc()).limit(STOPPED_WORK_LIMIT + 1))).all()
            stopped_has_more = len(rows) > STOPPED_WORK_LIMIT
            for row in rows[:STOPPED_WORK_LIMIT]:
                stopped.append({**TaskReference.model_validate(row).model_dump(mode="json"), "actions": []})
        reviewers = await self.reviewer_names([item.id for item in page.items if item.status == "resolved"])
        for item in page.items:
            item.reviewer_name = reviewers.get(item.id)
            # Deferred work is backlog: not queued work.
            if (await self._policy_flags(item.id))['effective_is_deferred']:
                continue
            actions = await TaskDomainService(self.db).allowed_actions(item.id)
            blocked = item.status == "closed" or bool(item.blocked_reason) or any(
                blocker.code in {"dependencies_incomplete", "dependency_incomplete", "owner_approval_required"}
                for action in actions.actions if action.action == "start_manual" for blocker in action.blockers)
            from app.services.delivery_dependency_service import DeliveryDependencyService
            blocked = blocked or not await DeliveryDependencyService(self.db).ready(item.id)
            category = "blocked" if blocked else "awaiting_review" if item.status == "resolved" else "active" if item.status == "active" else "queued"
            queues[category].append({**item.model_dump(mode="json"), "actions": actions.model_dump(mode="json")["actions"]})
        return {"state": "ready", "queues": queues, "stopped": stopped, "stopped_has_more": stopped_has_more, "has_more": page.has_more, "next_after_id": page.next_after_id}

    async def detail(self, task_id, *, limit=50, children_after_id=0, dependencies_after_id=0):
        from app.services.task_service import TaskService
        task = await self.db.scalar(select(Task).where(Task.id == task_id).options(raiseload("*"),
            selectinload(Task.project), selectinload(Task.iteration), selectinload(Task.assignee), selectinload(Task.owner_profile), selectinload(Task.milestone), selectinload(Task.claimed_agent)))
        if task is None:
            return None
        require_project(self.db, task.project_id)
        await TaskService(self.db).load_owner_names([task])
        response = TaskService(self.db).task_to_response(task, effective_flags=await self._policy_flags(task.id))
        # A detail projection is never eligible as input to dispatch or scheduling.
        response.children = []
        response.dependencies = []
        response.agent_readiness = TaskAgentReadiness(blocker_codes=["execution_context_required"], blockers=["Load the complete execution context to evaluate agent readiness."])
        from app.services.task_routing_service import routing_check_on_read
        response.routing_check = await routing_check_on_read(self.db, task)
        if task.status == "resolved" and not task.is_summary:
            from app.services.delivery_merge_gate import merge_hold
            from app.services import merge_approval_service as approvals
            from app.services.accepted_prerequisites import awaiting_merge_approval
            response.merge_hold = await merge_hold(self.db, task)
            approval = await approvals.latest_for_task(self.db, task.id)
            if approval is not None and approval.state == "pending":
                response.merge_approval = await approvals.receipt(self.db, task, approval)
            response.accepted_awaiting_merge = await awaiting_merge_approval(self.db, task) is not None
        from app.services.accepted_prerequisites import acceptance_flags
        response.prerequisite_acceptance_flags = (await acceptance_flags(self.db, [task])).get(task.id, [])
        from app.services import delivery_evidence, task_approval_service
        await delivery_evidence.annotate(self.db, [response])
        await task_approval_service.annotate(self.db, [response])
        children = await self.page(self.references().where(Task.parent_id == task.id), limit=limit, after_id=children_after_id)
        dependencies = await self.page(self.references().join(TaskDependency, TaskDependency.depends_on_id == Task.id).where(TaskDependency.task_id == task.id), limit=limit, after_id=dependencies_after_id)
        ancestors, seen, parent_id = [], {task.id}, task.parent_id
        for _ in range(20):
            if parent_id is None:
                break
            if parent_id in seen:
                raise ValueError("Task ancestry contains a cycle")
            seen.add(parent_id)
            row = (await self.db.execute(self.references().where(Task.id == parent_id))).first()
            if row is None:
                break
            ancestors.append(TaskReference.model_validate(row))
            parent_id = row.parent_id
        response.is_composite = response.is_composite or bool(children.items)
        observed_version = await self.db.scalar(select(Task.version).where(Task.id == task.id))
        if observed_version != task.version:
            from app.commands import PlanningConflict
            raise PlanningConflict('task_context_changed', 'This task changed during the initial read. Reload before opening a draft.')
        reviewer_name = (await self.reviewer_names([task.id])).get(task.id) if task.status == "resolved" else None
        postponement = None
        if task.status == "postponed":
            from app.services.task_postponement_service import open_postponement, postponement_record
            open_row = await open_postponement(self.db, task.id)
            postponement = await postponement_record(self.db, open_row) if open_row is not None else None
        from app.services.task_approval_service import TaskApprovalService
        approvals = await TaskApprovalService(self.db).read(task.id)
        return TaskDetailResponse(task=response, ancestors=list(reversed(ancestors)), ancestors_complete=parent_id is None, children=children, dependencies=dependencies,
                                  reviewer_name=reviewer_name, postponement=postponement, approvals=approvals)
