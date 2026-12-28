"""Explicit transaction ownership shared by HTTP, MCP and service commands."""

from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from functools import wraps
from typing import Any, Literal

from sqlalchemy import select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.not_found import NotFoundError


@dataclass
class CommandState:
    mode: Literal["apply", "preview"] = "apply"
    iterations: dict[int, int] = field(default_factory=dict)
    versioned_iterations: set[int] = field(default_factory=set)
    missing_revision_observations: set[tuple[str, str, int]] = field(default_factory=set)
    snapshots: set[int | tuple[str, int]] = field(default_factory=set)
    tasks: dict[int, int] = field(default_factory=dict)
    backlog_projects: set[int] = field(default_factory=set)
    # Each (PM, queue owner, resulting revision) is authorized for one command scope.
    dispatch_queue_revisions: dict[tuple[int, int, int], str] = field(default_factory=dict)
    # A fenced task event may set exactly its own bounded reason.
    worker_blockers: set[tuple[int, int, int, str]] = field(default_factory=set)
    failed: bool = False
    verified_publishers: set[tuple[int, int, int, int]] = field(default_factory=set)
    # A workspace owner's recorded decision to accept exactly this task state without
    # a verified publisher; it never applies to another task, revision or command.
    owner_acceptance_overrides: set[tuple[int, int, int, int]] = field(default_factory=set)
    # Work, by task, brief and artifact revision, that this command found its caller, an owner, did by hand.
    own_work_acceptances: set[tuple[int, int, int]] = field(default_factory=set)
    # Tasks whose owner-override command is running; every audit row of the command names them.
    owner_acceptance_tasks: set[int] = field(default_factory=set)
    evidence_returns: set[tuple[int, int]] = field(default_factory=set)
    # Tasks whose status this command moves into or out of postponed under manage authority.
    postponement_transitions: set[int] = field(default_factory=set)
    # Tasks whose version this command reserved to record a context change on their timeline.
    context_changes: set[int] = field(default_factory=set)
    # Previous statuses of leaves this command reopens after the reopen action's manage check.
    reopened_tasks: dict[int, str] = field(default_factory=dict)
    # One-use grants for the exact ancestor transitions caused by reopening a leaf.
    reopen_rollups: set[tuple[int | None, int, str, str]] = field(default_factory=set)
    # The routing check each task's assignee or routing change met in this command, for its response.
    routing_checks: dict[int, Any] = field(default_factory=dict)
    planning_revision: int | None = None


class AggregateVersionConflict(RuntimeError):
    def __init__(self, iteration_id: int, expected: int, current: int):
        self.iteration_id, self.expected, self.current = iteration_id, expected, current
        super().__init__("The iteration changed. Reload its current state before applying this command.")

    def detail(self):
        return {"code": "iteration_version_conflict", "iteration_id": self.iteration_id,
                "expected_revision": self.expected, "current_revision": self.current,
                "message": str(self)}


class HierarchyScopeError(RuntimeError):
    def detail(self):
        return {"code": "hierarchy_reconciliation_required", "message": "This scope contains unresolved hierarchy data. Ask an operator to run its hierarchy audit."}


class PlanningConflict(RuntimeError):
    def __init__(self, code, message, capacity_issues=None):
        self.code = code
        self.capacity_issues = capacity_issues
        super().__init__(message)

    def detail(self):
        from app.refusal_next_steps import with_next_step
        body = {"code": self.code, "message": str(self)}
        if self.capacity_issues:
            body["capacity_issues"] = self.capacity_issues
        return with_next_step(body)


async def lock_planning(db, *, expected=None, observe_only=False):
    """Reserve shared planning before narrower locks, once per command including previews."""
    from app.authority import internal_authority
    from app.models.capacity import PlanningState
    state = current_command(db)
    if state is None:
        raise RuntimeError("Shared planning requires a command transaction")
    revision = state.planning_revision
    if revision is None:
        if db.bind.dialect.name == "postgresql":
            from sqlalchemy.dialects.postgresql import insert
        else:
            from sqlalchemy.dialects.sqlite import insert
        with internal_authority(db):
            await db.execute(insert(PlanningState).values(id=1, revision=0).on_conflict_do_nothing())
            # An actual write obtains the same serialization on SQLite as PostgreSQL.
            # A conditional command can check for a replay under the lock before advancing the revision.
            increment = 0 if observe_only else 1
            revision = await db.scalar(update(PlanningState).where(PlanningState.id == 1)
                .values(revision=PlanningState.revision + increment).returning(PlanningState.revision)) - increment
            if not observe_only:
                state.planning_revision = revision
    if expected is not None and expected != revision:
        raise PlanningConflict("planning_version_conflict", "Shared availability changed. Calculate the schedule again.")
    return revision


def current_command(db) -> CommandState | None:
    info = getattr(db, "info", None)
    return info.get("command") if isinstance(info, dict) else None


async def commit_or_flush(db) -> None:
    """Collaborators flush under an owner; standalone legacy calls retain commit behavior."""
    if current_command(db) is not None:
        await db.flush()
    else:
        await db.commit()


@asynccontextmanager
async def command_transaction(db: AsyncSession, *, mode="apply", commit=True):
    previous = current_command(db)
    if previous is not None:
        if mode == "preview" and previous.mode != "preview":
            raise RuntimeError("A preview must own its rollback boundary")
        try:
            yield previous
        except BaseException:
            previous.failed = True
            raise
        return
    state = CommandState(mode=mode)
    db.info["command"] = state
    try:
        yield state
        if state.failed:
            raise RuntimeError("A failed nested command cannot commit")
        await db.flush()
        if mode == "apply" and db.info.get("reactivation_checks"):
            # Work postponed tasks wait for may have changed; evaluate them, before delivery is reconciled, inside this transaction.
            from app.services.task_reactivation_service import process_reactivation_checks
            await process_reactivation_checks(db)
        if db.info.get("delivery_changed_nodes") or db.info.get("delivery_graph_changed") or db.info.get("delivery_scope_changed"):
            from app.services.delivery_dependency_service import DeliveryDependencyService
            await DeliveryDependencyService(db).reconcile()
        if db.info.get("closed_prerequisite_checks"):
            # Acceptance waits for closed prerequisites; judge them once the whole command applied.
            from app.services.accepted_prerequisites import check_pending_prerequisites
            await check_pending_prerequisites(db)
        for task_id, version, kind in sorted(db.info.pop("discussion_events", set())):
            from app.services.discussion_service import DiscussionService
            await DiscussionService(db).enqueue(task_id, kind, f"task:{task_id}:{version}:{kind}")
        if mode == "preview":
            await db.rollback()
        elif commit:
            writer = db.info.get("pm_writer")
            if writer is not None:
                from app.authority import AuthorityError
                from app.utils.time import utc_now
                if writer.expires_at <= utc_now():
                    raise AuthorityError("pm_harness_session_expired", "Take control again before writing.", 409)
            await db.commit()
        else:
            await db.flush()
    except BaseException:
        await db.rollback()
        raise
    finally:
        db.info.pop("command", None)
        db.info.pop("pm_writer", None)
        db.info.pop("pm_write_command", None)
        db.info.pop("time_entry_commands", None)
        for key in ["request_expected_revisions", "command_triage_projects", "review_rework_tasks", "domain_queue_actors", "command_task_projects", "derived_rollups", "claim_bound_discovery", "authority_audited", "authority_audit_pending", "closed_prerequisite_checks", "delivery_changed_nodes", "delivery_graph_changed", "delivery_reconciling", "delivery_scope_changed", "discussion_events", "observation_acceptance_preservations", "reactivation_checks", "supplier_measurement_actor"]:
            db.info.pop(key, None)


def atomic_command(function):
    """Give standalone service commands an owner without committing inside another command."""
    @wraps(function)
    async def wrapped(self, *args, **kwargs):
        preview = kwargs.get("dry_run", False) or bool(args and getattr(args[0], "dry_run", False))
        async with command_transaction(self.db, mode="preview" if preview else "apply", commit=kwargs.get("commit", True)):
            return await function(self, *args, **kwargs)
    return wrapped


def preview_command(function):
    """Give a calculation a rollback boundary in every transport and direct invocation."""
    @wraps(function)
    async def wrapped(self, *args, **kwargs):
        async with command_transaction(self.db, mode="preview"):
            return await function(self, *args, **kwargs)
    return wrapped


async def lock_backlog_project(db, project_id):
    """Serialize unscheduled hierarchy writes without manufacturing an iteration."""
    from app.authority import internal_authority, require_project
    from app.models.project import Project
    # Skipping the check is safe only because no internal_authority block passes a caller-chosen project.
    if not db.info.get("authority_internal"):
        require_project(db, project_id, "read")
    await lock_planning(db)
    state = current_command(db)
    if state is None:
        raise RuntimeError("Backlog reservations require a command transaction")
    if project_id in state.backlog_projects:
        return
    # Excludes every change of the project, but not a new row that names it, such as an audit or time entry.
    exists = await db.scalar(select(Project.id).where(Project.id == project_id).with_for_update(key_share=True))
    if exists is None:
        raise NotFoundError("Project not found or inaccessible")
    # SQLite needs an actual writer reservation; the predicate was authorized
    # above, and this no-op never changes project content or grants.
    with internal_authority(db):
        await db.execute(update(Project).where(Project.id == project_id).values(id=Project.id, updated_at=Project.updated_at).execution_options(synchronize_session=False))
    state.backlog_projects.add(project_id)


async def lock_iterations(db: AsyncSession, iteration_ids, *, expected=None, require_expected=False, revision_field="expected_revisions") -> dict[int, int]:
    """Acquire aggregate locks in ascending ID order, then task locks in ascending ID order."""
    from app.models.iteration import Iteration
    from app.runtime_telemetry import metrics

    await lock_planning(db)

    state = current_command(db)
    if state is None:
        raise RuntimeError("Iteration reservations require a command transaction")
    expected = dict(expected or {})
    request_expected = {} if db.info.get("authority_internal") and not require_expected else db.info.get("request_expected_revisions", {})
    if any(key in expected and expected[key] != value for key, value in request_expected.items()):
        raise PlanningConflict("conflicting_revision_context", "Body and header revisions disagree. Send one observed revision for each iteration.")
    expected = {**request_expected, **expected}
    for iteration_id in sorted({item for item in iteration_ids if item is not None}):
        if require_expected and iteration_id not in state.versioned_iterations:
            from app.mutation_versions import require_mutation_revision
            require_mutation_revision(db, expected.get(iteration_id), field=revision_field, resource="iteration", resource_id=iteration_id)
        if iteration_id in state.iterations:
            if iteration_id in expected and expected[iteration_id] != state.iterations[iteration_id]:
                raise AggregateVersionConflict(iteration_id, expected[iteration_id], state.iterations[iteration_id])
            if iteration_id in expected:
                state.versioned_iterations.add(iteration_id)
            continue
        current = await db.scalar(select(Iteration.revision).where(Iteration.id == iteration_id).with_for_update())
        if current is None:
            raise NotFoundError("Iteration not found or inaccessible")
        authority = db.info.get("authority")
        if authority is not None and not authority.operator and not authority.local and not db.info.get("authority_internal"):
            from app.models.task import Task
            from app.authority import AuthorityError, internal_authority
            with internal_authority(db):
                scopes = (await db.scalars(select(Task.project_id).where(Task.iteration_id == iteration_id).distinct())).all()
            if any(not authority.allows(scope, "read") for scope in scopes):
                raise AuthorityError("incomplete_authorized_graph", "This command requires access to all of its scheduling inputs.")
        wanted = expected.get(iteration_id, current)
        if wanted != current:
            raise AggregateVersionConflict(iteration_id, wanted, current)
        reserved = await db.execute(update(Iteration).where(Iteration.id == iteration_id, Iteration.revision == current)
                                    .values(revision=current + 1).execution_options(synchronize_session=False))
        if reserved.rowcount != 1:
            fresh = await db.scalar(select(Iteration.revision).where(Iteration.id == iteration_id))
            raise AggregateVersionConflict(iteration_id, wanted, fresh or current)
        from sqlalchemy.orm.attributes import set_committed_value
        loaded = db.identity_map.get((Iteration, (iteration_id,), None))
        if loaded is not None:
            set_committed_value(loaded, "revision", current + 1)
        state.iterations[iteration_id] = current
        if iteration_id in expected:
            state.versioned_iterations.add(iteration_id)
        if iteration_id not in expected and state.mode == "apply":
            metrics.increment("workchord_legacy_aggregate_commands_total")
    return dict(state.iterations)


async def before_table_locks(db, table) -> None:
    """Wait for a dispatch here, before this command locks a row that it is about to write in ``table``.

    A dispatch locks whole tables against writers and then waits for rows. A command that first locked a row and
    then came to the table could wait for the dispatch while the dispatch waits for it.
    """
    if db.bind.dialect.name == "postgresql":
        # The lock that every write of the table takes anyway, only earlier.
        await (await db.connection()).execute(text(f"LOCK TABLE {table} IN ROW EXCLUSIVE MODE"))


def plan_lock_round(task_iteration, record_iteration, busy) -> list[tuple[int | str, bool]]:
    """The rows that a round of ``lock_task_after_iteration`` locks, in order, each with whether only if it is free.

    The different iterations come by ascending id and then the task, but the row that was busy in the round before
    comes first when it is still one of them. A round waits for its first row only: then it holds none of the others.
    """
    rows = [*sorted({task_iteration, record_iteration} - {None}), "task"]
    if busy in rows:
        rows.sort(key=lambda row: row != busy)
    return [(row, position > 0) for position, row in enumerate(rows)]


async def lock_task_after_iteration(db, task_id, names) -> bool:
    """Lock a task for a new row that also names an iteration, without the shared planning lock.

    PostgreSQL locks the iteration that a new row names, so it is taken here together with the task's own
    iteration, which planning commands lock before anything else of the task. ``names`` maps the task's own
    iteration to the one that the new row will name.

    The task can move while this waits, and other commands may take two iterations in either order. So this never
    waits for one of these rows while it holds another: it waits for one, takes the others only if they are free,
    and when one is busy it gives all back and begins again with that one.
    Returns False when the task is gone or not visible to the caller.
    """
    from sqlalchemy.exc import DBAPIError
    from app.authority import internal_authority
    from app.models.iteration import Iteration
    from app.models.task import Task

    # A savepoint that is given back must not take unsaved changes of the caller with it.
    await db.flush()
    postgresql = db.bind.dialect.name == "postgresql"
    if not postgresql:
        with internal_authority(db):
            # SQLite has no row locks. This write takes its one writer slot and changes nothing.
            await db.execute(update(Task).where(Task.id == task_id).values(id=Task.id, updated_at=Task.updated_at)
                             .execution_options(synchronize_session=False))
    own_iteration = select(Task.iteration_id).where(Task.id == task_id)
    connection = await db.connection()
    busy = None
    while True:
        seen = (await db.execute(own_iteration)).first()
        if seen is None:
            return False
        with internal_authority(db):
            named = await names(seen.iteration_id)
            iterations = {seen.iteration_id, named} - {None}
            plan, busy = plan_lock_round(seen.iteration_id, named, busy), None
            savepoint = await connection.begin_nested() if postgresql else None
            task = None
            for row, only_if_free in plan:
                query = own_iteration if row == "task" else select(Iteration.id).where(Iteration.id == row)
                try:
                    # The task is locked, not written: a second write of a row in one transaction makes PostgreSQL
                    # check, and lock, everything that the row names.
                    found = (await db.execute(query.with_for_update(
                        read=row != "task", key_share=True, nowait=only_if_free))).first()
                except DBAPIError as exc:
                    if not only_if_free or getattr(exc.orig, "sqlstate", None) != "55P03":
                        raise
                    busy = row
                    break
                if row == "task":
                    task = found
            else:
                # The task can have moved while this command waited.
                if task is None or {task.iteration_id, await names(task.iteration_id)} - {None} == iterations:
                    if savepoint is not None:
                        await savepoint.commit()
                    return task is not None
            if savepoint is not None:
                await savepoint.rollback()


@asynccontextmanager
async def planning_input_reservation(db, kind, values):
    """Validate one complete outer observation and bound nested input writes to it."""
    from app.services.planning_input_context import affected_iteration_ids
    from app.services.snapshot_service import SnapshotService
    from app.services.task_service import TaskService
    from app.models.task import Task
    from app.mutation_versions import require_mutation_revision

    history = None
    if kind == "member_removal":
        from app.services.allocation_removal import inspect_allocation_history
        await affected_iteration_ids(db, "member", values)
        history = await inspect_allocation_history(db, values["member_id"])
    await lock_planning(db)
    # A dated capacity adjustment observes the same scope as its capacity row.
    resolved_kind = 'member' if kind in ('member_removal', 'member_capacity_adjustment', 'capacity_transfer') else 'vacation' if 'vacation_id' in values else kind
    if kind == 'capacity_transfer':
        # A transfer observes the scopes of every row it changes, together.
        from app.services.capacity_transfers import transfer_iteration_ids
        ids = await transfer_iteration_ids(db, values)
    else:
        ids = await affected_iteration_ids(db, resolved_kind, values)
    data = values.get('data')
    body_expected = values.get('expected_revisions', getattr(data, 'expected_revisions', None))
    explicit_body = ('expected_revisions' in values and values['expected_revisions'] is not None
        or data is not None and 'expected_revisions' in getattr(data, 'model_fields_set', set()))
    supplied = dict(body_expected or {})
    header = db.info.get('request_expected_revisions')
    if header is not None:
        if any(key in supplied and supplied[key] != value for key, value in header.items()):
            raise PlanningConflict('conflicting_revision_context', 'Body and header revisions disagree.')
        supplied = {**header, **supplied}
    parent = db.info.get('planning_input_scope')
    if parent is not None:
        if not set(ids).issubset(parent):
            raise PlanningConflict('planning_scope_changed', 'A nested write exceeds the observed planning scope. Reload the import preview.')
    else:
        if (explicit_body or header is not None) and set(supplied) != set(ids):
            raise PlanningConflict('planning_scope_changed', 'The affected planning scope changed or the observed context is incomplete. Reload the initial resource context.')
        require_mutation_revision(db, supplied if explicit_body or header is not None else None,
            field='expected_revisions', resource=resolved_kind, resource_id=next((values[key] for key in
                ['iteration_id', 'member_id', 'vacation_id', 'calendar_id', 'profile_id', 'project_id'] if values.get(key) is not None), 0))
    await lock_iterations(db, ids, expected=body_expected, require_expected=True)
    unused_allocation = False
    if kind == "member_removal":
        from app.services.allocation_removal import is_unused_allocation
        unused_allocation = await is_unused_allocation(db, values["member_id"], history, unused_only=values.get("unused_only", False))
        if values.get("unused_only") and not unused_allocation:
            raise PlanningConflict("allocation_not_unused", "The allocation is in use or its history could not be verified.")
    from app.services.execution_planning_window import current_window, extension_input, live_assignments, make_window, seal_authority, task_context
    extension = await extension_input(db, values, ids) if kind == "iteration" and parent is None else None
    for iteration_id in ids:
        filename = await SnapshotService(db).create_snapshot(iteration_id, 'before_planning_input_change')
        if extension and filename:
            from app.models.recovery import ApplicationSnapshot
            snapshot = (await db.execute(select(ApplicationSnapshot.id, ApplicationSnapshot.checksum, ApplicationSnapshot.input_revision)
                .where(ApplicationSnapshot.iteration_id == iteration_id, ApplicationSnapshot.filename == filename))).one()
            extension.update(snapshot_id=snapshot.id, snapshot_sha256=snapshot.checksum, input_revision=snapshot.input_revision)
    # A dated capacity adjustment or transfer changes no task: its command refuses reducing
    # issued work instead of reserving every open task version in the affected iterations.
    tasks = [] if unused_allocation or kind in ("member_capacity_adjustment", "capacity_transfer") else list((await db.scalars(select(Task).where(Task.iteration_id.in_(ids), Task.status != 'closed').order_by(Task.id))).all())
    if kind == "iteration" and data is not None:
        policy_fields = {"require_merged_prerequisites", "prerequisite_repository", "prerequisite_branch"}
        changed_fields = set(data.model_fields_set) - {"expected_revisions"}
        if changed_fields and changed_fields <= policy_fields:
            tasks = []
    if kind == "iteration" and parent is None and len(ids) == 1:
        from app.services.calendar_rules import reserve_iteration_annuals
        if await reserve_iteration_annuals(db, ids[0], data, tasks):
            # The iteration and global schedule revisions are already reserved. This command changes no task or issued work.
            tasks = []
    service = TaskService(db)
    issued = await live_assignments(db, [task.id for task in tasks], lock=True) if extension else {}
    before = {task.id: (task.version, task_context(task), current_window(task)) for task in tasks if task.id in issued}
    for task in tasks:
        await service.reserve_task_version(task, task.version)
    db.info['planning_input_scope'] = parent if parent is not None else set(ids)
    try:
        yield db.info['planning_input_scope']
        if extension and extension.get("snapshot_id") and current_command(db).mode == "apply":
            for task in tasks:
                if task.id not in before:
                    continue
                previous_version, previous_context, prior = before[task.id]
                if task_context(task) == previous_context:
                    window = make_window(task, previous_version, issued[task.id], prior=prior, evidence=extension)
                    if window:
                        window = await seal_authority(db, task, window, issued[task.id], prior=prior, lock=True)
                    if window:
                        task.execution_planning_window = window
                        await service.record_task_event(task.id, "task.execution_planning_window",
                            {"source": "iteration_end_extension", "window_kind": window["kind"], "from": window["from"], "through": window["through"],
                             "assignment_ids": sorted(map(int, window["assignments"])), **extension}, actor_type="system")
    finally:
        if parent is None:
            db.info.pop('planning_input_scope', None)
        else:
            db.info['planning_input_scope'] = parent


def schedule_input_command(kind):
    """Capture and revise every affected iteration before editing shared planning inputs."""
    import inspect as python_inspect

    def decorate(function):
        signature = python_inspect.signature(function)
        @wraps(function)
        async def wrapped(self, *args, **kwargs):
            values = signature.bind(self, *args, **kwargs).arguments
            async with command_transaction(self.db, commit=kwargs.get('commit', True)):
                async with planning_input_reservation(self.db, kind, values):
                    return await function(self, *args, **kwargs)
        return wrapped
    return decorate
