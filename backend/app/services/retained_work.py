"""Project intentional handoffs from the existing append-only execution history.

A release alone can mean abandoned work. Only the exact canceled run's sealed
observation establishes retained output. Never expose the fence or run metadata.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from decimal import Decimal

from sqlalchemy import func, select

from app.authority import internal_authority
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.schemas.task import RetainedWork

ESTIMATE = "agent.retained_estimate"
RELEASE = "agent.recovery_released"
LIFECYCLE = (
    "agent.work_began",
    "agent.work_submitted",
    "agent.work_recovery_required",
    "agent.recovery_requeued",
    RELEASE,
    "agent.verification_verdict",
)


def _payload(event):
    """Treat incomplete historical records as missing evidence."""
    try:
        value = json.loads(event.payload)
    except (ValueError, TypeError):
        return {}
    return value if isinstance(value, dict) else {}


def _hours(value):
    if type(value) in (float, int) and 0 < value <= 10000:
        return Decimal(str(value))
    return None


async def latest_events(db, task_ids, types):
    if not task_ids:
        return {}
    ranked = (
        select(TaskEvent.id.label("event_id"), func.row_number().over(
            partition_by=TaskEvent.task_id,
            order_by=(TaskEvent.created_at.desc(), TaskEvent.id.desc()),
        ).label("event_rank"))
        .where(TaskEvent.task_id.in_(task_ids), TaskEvent.event_type.in_(types))
        .subquery()
    )
    rows = await db.scalars(select(TaskEvent).join(ranked, TaskEvent.id == ranked.c.event_id)
                            .where(ranked.c.event_rank == 1))
    return {row.task_id: row for row in rows}


def _normalized(value):
    """Stable numbers across database drivers and JSON representations, with distinct scalar types."""
    if type(value) in (int, float, Decimal):
        return ["number", format(Decimal(str(value)).normalize(), "f")]
    if isinstance(value, dict):
        return ["object", [(k, _normalized(v)) for k, v in sorted(value.items())]]
    if isinstance(value, (tuple, list)):
        return ["array", [_normalized(v) for v in value]]
    return value


def _digest(value):
    return hashlib.sha256(json.dumps(_normalized(value), separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _tags(value):
    try:
        labels = json.loads(value or "[]")
        if isinstance(labels, list) and all(isinstance(tag, str) for tag in labels):
            return sorted(labels)
    except (TypeError, ValueError):
        pass
    return value


def _basis(item, kind, revision):
    return {"schema": 1, "project_id": item._project_id, "release_id": item._release_id,
            "digest": _digest([item._context, kind, revision])}


async def estimate_basis(db, task_id, retained, data):
    """The PM command holds the task lock. Use the same scoped projection as every reader."""
    if not retained._context or retained._task_id != task_id:
        raise ValueError("Missing retained estimate context")
    return {"estimate_basis": _basis(retained, data.kind, data.evidence_revision)}


async def _contexts(db, outputs):
    """Build the work inputs in batches. The task version remains a separate write fence."""
    from app.models.agent import AgentActor, AgentModelBinding as Binding, AgentModelCatalogEntry as Model
    from app.models.iteration import Iteration
    from app.models.project import Project
    from app.models.task import Task, TaskDependency
    from app.models.team_member import TeamMember, TeamMemberProfileSkill

    if not outputs:
        return {}
    rows = (await db.execute(
        select(Task.id, Task.project_id, Task.iteration_id, Task.parent_id, Task.milestone_id, Task.title,
               Task.description, Task.assignee_id, TeamMember.profile_id, Task.owner_profile_id, Task.effort_hours,
               Task.nominal_day_hours, Task.brief, Task.brief_revision, Task.artifact_revision, Task.tags,
               Task.planned_actor_id, Task.planned_binding_id, Task.planned_binding_revision,
               Project.require_different_review_publisher, Project.routing_conflict_mode,
               Iteration.require_merged_prerequisites, Iteration.prerequisite_repository, Iteration.prerequisite_branch)
        .select_from(Task).outerjoin(TeamMember, TeamMember.id == Task.assignee_id)
        .outerjoin(Project, Project.id == Task.project_id).outerjoin(Iteration, Iteration.id == Task.iteration_id)
        .where(Task.id.in_(outputs)))).all()
    dependencies = defaultdict(list)
    for task_id, target in await db.execute(select(TaskDependency.task_id, TaskDependency.depends_on_id)
                                           .where(TaskDependency.task_id.in_(outputs))
                                           .order_by(TaskDependency.depends_on_id)):
        dependencies[task_id].append(target)
    actor_ids = {row.actor_id for row in outputs.values()}
    # A project reader may not be able to browse the workspace directory. Only a digest of
    # these specific actors' inputs is compared, no directory contents leave the service.
    with internal_authority(db):
        actors = dict((await db.execute(select(AgentActor.id, AgentActor.profile_id)
                                        .where(AgentActor.id.in_(actor_ids)))).all())
        profiles = {r.profile_id for r in rows} | set(actors.values())
        skills = defaultdict(list)
        for profile, key, level, weakness in await db.execute(
                select(TeamMemberProfileSkill.profile_id, TeamMemberProfileSkill.skill_key,
                       TeamMemberProfileSkill.level, TeamMemberProfileSkill.is_weakness)
                .where(TeamMemberProfileSkill.profile_id.in_(profiles))
                .order_by(TeamMemberProfileSkill.skill_key)):
            skills[profile].append((key, level, weakness))
        models = defaultdict(list)
        for binding in await db.execute(
                select(Binding.actor_id, Binding.id, Binding.revision, Binding.enabled, Binding.is_default,
                       Model.id.label("catalog_id"), Model.revision.label("catalog_revision"),
                       Model.configured_model_alias, Model.publisher_key, Model.effort)
                .join(Model, Model.id == Binding.model_catalog_id)
                .where(Binding.actor_id.in_(actor_ids)).order_by(Binding.id)):
            models[binding.actor_id].append(binding)
    result = {}
    for task in rows:
        run = outputs[task.id]
        profile = actors.get(run.actor_id)
        provenance = run.execution_provenance
        selected = task.planned_binding_id or provenance.get("binding_id")
        bindings = [tuple(b) for b in models[run.actor_id] if (b.id == selected if selected else b.is_default)]
        inputs = {**task._mapping, "tags": _tags(task.tags)}
        context = [inputs, dependencies[task.id], run.id, run.assignment_id, run.claim_generation,
                   run.original_member, run.original_reviewer, run.original_binding, run.original_revision,
                   run.actor_id, profile, skills[profile], skills[task.profile_id], bindings,
                   provenance.get("profile_id"), provenance.get("binding_id"),
                   provenance.get("configured_model_alias"), provenance["interruption_checkpoint"]]
        result[task.id] = task.project_id, _digest(context)
    return result


async def _project(db, sources):
    """Revalidate the original sealed output even while a recovery queue entry owns it."""
    if not sources:
        return {}
    from app.schemas.agent import AgentRetainedEstimate

    runs = await db.execute(select(AgentRun.task_id, AgentRun.id, AgentRun.execution_provenance,
                                   AgentRun.actor_id, AgentRun.assignment_id, AgentRun.claim_generation,
                                   AgentTaskAssignment.team_member_id.label("original_member"),
                                   AgentTaskAssignment.reviewer_profile_id.label("original_reviewer"),
                                   AgentTaskAssignment.model_binding_id.label("original_binding"),
                                   AgentTaskAssignment.model_binding_revision.label("original_revision"))
                            .join(AgentTaskAssignment, AgentTaskAssignment.id == AgentRun.assignment_id)
                            .where(AgentRun.id.in_([r[0] for r in sources.values()]), AgentRun.status == "canceled",
                                   AgentTaskAssignment.task_id == AgentRun.task_id,
                                   AgentTaskAssignment.actor_id == AgentRun.actor_id,
                                   AgentTaskAssignment.purpose == "execution", AgentTaskAssignment.state == "cancelled"))
    outputs = {}
    for run in runs:
        provenance = run.execution_provenance
        seal = provenance.get("interruption_checkpoint") if isinstance(provenance, dict) else None
        if (run.task_id in sources and sources[run.task_id][0] == run.id and isinstance(seal, dict)
                and seal.get("output_state") == "retained" and seal.get("source") == "sealed_worker_checkpoint"
                and tuple(seal.get(k) for k in ("run_id", "actor_id", "assignment_id", "claim_generation"))
                == (run.id, run.actor_id, run.assignment_id, run.claim_generation)):
            outputs[run.task_id] = run
    contexts = await _contexts(db, outputs)
    estimates = await latest_events(db, list(contexts), (ESTIMATE,))
    result = {}
    for task_id, (project, context) in contexts.items():
        run_id, release_id, carried = sources[task_id]
        item = RetainedWork(run_id=run_id)
        item._context = _digest([context, release_id])
        item._task_id, item._project_id, item._release_id = task_id, project, release_id
        run = outputs[task_id]
        item._executor = run.actor_id
        item._binding = run.original_binding or run.execution_provenance.get("binding_id")
        item._member = run.original_member
        result[task_id] = item
        record = estimates.get(task_id)
        data = _payload(record) if record else {}
        if data.get("run_id") != run_id or data.get("task_id") != task_id:
            continue
        basis = data.get("estimate_basis")
        if isinstance(basis, dict) and basis.get("project_id") != project:
            continue
        item.estimate_state = "review_required"
        item.review_reason = "missing_evidence"
        if not record.actor_id or record.actor_id != data.get("reviewed_by") or not _hours(data.get("remaining_hours")):
            continue
        item.reviewed_by, item.reviewed_at = record.actor_id, record.created_at
        item.previous_hours = data["remaining_hours"]
        try:
            reviewed = AgentRetainedEstimate.model_validate(
                {k: data.get(k) for k in AgentRetainedEstimate.model_fields})
        except ValueError:
            continue
        item.kind, item.evidence_revision = reviewed.kind, reviewed.evidence_revision
        if not isinstance(basis, dict) or basis.get("schema") != 1:
            continue
        item.review_reason = "basis_changed"
        if record.id <= release_id or basis != _basis(item, reviewed.kind, reviewed.evidence_revision):
            continue
        if carried is not None and record.id < carried.id:
            stored = _payload(carried).get("retained_work") or {}
            if any(stored.get(k) != data[k] for k in ("run_id", "kind", "evidence_revision", "remaining_hours")):
                continue
        item.estimate_state, item.review_reason = "current", None
        item.remaining_hours, item.previous_hours = reviewed.remaining_hours, None
    return result


def _carried(event):
    data = _payload(event)
    saved = data.get("retained_work")
    origin = data.get("retained_release_id")
    if isinstance(saved, dict) and type(saved.get("run_id")) is int:
        return saved["run_id"], origin if type(origin) is int and 0 < origin < event.id else event.id, event


async def retained_work(db, tasks, *, events=None):
    """Read in batches, under the same visibility as the selected tasks."""
    idle = {t.id for t in tasks if t.status == "active" and not t.claim_id and not t.claimed_by and not t.canceled_at}
    if not idle:
        return {}
    if events is None:
        events = await latest_events(db, list(idle), LIFECYCLE)
    released = {}
    for task_id, event in events.items():
        if task_id in idle and event.event_type == RELEASE:
            ids = _payload(event).get("cancelled_run_ids")
            if isinstance(ids, list) and len(ids) == 1 and type(ids[0]) is int:
                released[task_id] = (ids[0], event.id, None)
            elif ids == [] and (output := _carried(event)):
                released[task_id] = output
    if not released:
        return {}
    occupied = set(await db.scalars(select(AgentTaskAssignment.task_id).where(
        AgentTaskAssignment.task_id.in_(released.keys()), AgentTaskAssignment.state.in_(("queued", "accepted")))))
    occupied.update(await db.scalars(select(AgentRun.task_id).where(
        AgentRun.task_id.in_(released.keys()), AgentRun.status == "running")))
    return await _project(db, {key: value for key, value in released.items() if key not in occupied})


async def unstarted_output(db, task, assignments, runs):
    """Canceling an unbegun recovery preserves its original release identity."""
    if runs or len(assignments) != 1:
        return None
    queued = assignments[0]
    if queued.queue_class != "recovery" or queued.state != "queued" or queued.purpose != "execution":
        return None
    event = (await latest_events(db, [task.id], LIFECYCLE)).get(task.id)
    if not event or event.event_type != "agent.recovery_requeued" or _payload(event).get("assignment_id") != queued.id:
        return None
    if output := _carried(event):
        return (await _project(db, {task.id: output})).get(task.id)
    return None


async def recovery_hours(db, task_ids):
    """A queue receipt identifies the candidate. It cannot grant an estimate by itself."""
    if not task_ids:
        return {}
    rows = await db.execute(select(AgentTaskAssignment.id, AgentTaskAssignment.task_id, AgentTaskAssignment.actor_id,
                                   AgentTaskAssignment.team_member_id, AgentTaskAssignment.model_binding_id)
                            .where(AgentTaskAssignment.task_id.in_(task_ids), AgentTaskAssignment.queue_class == "recovery",
                                   AgentTaskAssignment.state.in_(("queued", "accepted")),
                                   AgentTaskAssignment.purpose == "execution"))
    owners = {row.task_id: row for row in rows}
    events = await latest_events(db, list(owners), ("agent.recovery_requeued",))
    sources = {}
    for task_id, event in events.items():
        data = _payload(event)
        if data.get("assignment_id") == owners[task_id].id and (output := _carried(event)):
            sources[task_id] = output
    items = await _project(db, sources)
    result = {}
    for task_id in sources:
        owner = owners[task_id]
        item = items.get(task_id)
        matches = (item and item._executor == owner.actor_id
                   and (not item._member or item._member == owner.team_member_id)
                   and (not owner.model_binding_id or owner.model_binding_id == item._binding))
        result[task_id] = (owner.id, _hours(item.remaining_hours) if matches else None)
    return result


async def planning_hours(db, tasks):
    active = [task for task in tasks if task.status == "active"]
    pending = await retained_work(db, active)
    result = {key: _hours(item.remaining_hours) for key, item in pending.items()}
    ongoing = await recovery_hours(db, [task.id for task in active if task.id not in pending])
    result.update({key: hours for key, (_, hours) in ongoing.items()})
    return result
