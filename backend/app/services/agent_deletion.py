"""Review a disabled agent for permanent deletion or history-preserving directory archival."""

import hashlib
import json

from fastapi import HTTPException
from sqlalchemy import delete, func, literal, or_, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from app.commands import PlanningConflict, lock_planning
from app.database import Base
from app.models.agent import (
    AgentActor, AgentModelBinding, AgentRun, AgentTaskAssignment, AgentTeamManagedObject, AgentTeamTopology,
    AgentTeamTopologyMember, TaskEvent,
)
from app.models.identity import Principal, PrincipalProfileLink, ProjectMembership
from app.models.task import Task
from app.services.execution_planning_window import LIVE_ASSIGNMENT_STATES, LIVE_RUN_STATE
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.schemas.team import AgentDeletionPreview, TeamCleanupConfirmation


async def _owned_rows(db, model, condition, applying):
    query = select(model).where(condition).order_by(*model.__table__.primary_key)
    if applying:
        query = query.with_for_update()
    rows = (await db.scalars(query.limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(rows) > MAX_BOUNDED_LIST_ITEMS:
        raise PlanningConflict("agent_deletion_conflict", "The cleanup scope changed. Review the agent again.")
    return rows


async def _retained_references(db, targets, handled):
    # Even nullable and cascading FKs can belong to work history. Only the exact
    # configuration links reviewed below may be detached or removed.
    checks = []
    for table in Base.metadata.tables.values():
        for fk in table.foreign_keys:
            ids = targets.get(fk.target_fullname)
            if ids and str(fk.parent) not in handled:
                found = select(1).select_from(table).where(fk.parent.in_(ids)).exists()
                checks.append(select(literal(table.name)).where(found))
    return sorted(set(await db.scalars(union_all(*checks)))) if checks else []


def _is_setup_receipt(event, actor_id):
    if (event.task_id is not None or event.actor_type != "agent"
            or event.event_type != "agent.team_runtime_acknowledged"):
        return False
    try:
        payload = json.loads(event.payload)
    except (TypeError, ValueError):
        return False
    return isinstance(payload, dict) and payload.get("actor_id") == actor_id and bool(payload.get("actor_key"))


def _count(model, condition):
    return select(func.count()).select_from(model).where(condition).scalar_subquery()


async def _protection(db, actor, principal_ids):
    if actor.enabled or actor.lifecycle_state != "disabled":
        return "enabled"
    if actor.profile_id is not None or await db.scalar(select(or_(
        select(Principal.id).where(Principal.id.in_(principal_ids), Principal.kind != "agent").exists(),
        select(PrincipalProfileLink.principal_id).where(PrincipalProfileLink.principal_id.in_(principal_ids)).exists(),
    ))):
        return "profile"
    if await db.scalar(select(or_(
        select(AgentTaskAssignment.id).where(AgentTaskAssignment.actor_id == actor.id,
            AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES)).exists(),
        select(AgentRun.id).where(AgentRun.actor_id == actor.id, AgentRun.status == LIVE_RUN_STATE).exists(),
        select(Task.id).where(Task.claimed_by == actor.id).exists(),
    ))):
        return "work"
    if actor.directory_archived_revision == actor.queue_revision:
        return "archived"
    return None


async def agent_deletion(db: AsyncSession, actor_id: int,
                         confirmation: TeamCleanupConfirmation | None = None, *, operation="delete") -> AgentDeletionPreview:
    applying = confirmation is not None
    if applying:
        await lock_planning(db, observe_only=True)
    actor_query = select(AgentActor).where(AgentActor.id == actor_id)
    actor = await db.scalar(actor_query.with_for_update() if applying else actor_query)
    if actor is None:
        raise HTTPException(404, "Agent no longer exists.")
    principals = await _owned_rows(db, Principal, Principal.agent_actor_id == actor.id, applying)
    principal_ids = [p.id for p in principals]
    protection = await _protection(db, actor, principal_ids)
    binding_filter = AgentModelBinding.actor_id == actor.id
    member_filter = AgentTeamTopologyMember.actor_id == actor.id
    grant_filter = ProjectMembership.principal_id.in_(principal_ids)
    mapping_filter = (AgentTeamManagedObject.object_type == "model_binding") & AgentTeamManagedObject.object_id.in_(
        select(AgentModelBinding.id).where(binding_filter))
    event_filter = TaskEvent.actor_id == actor.id
    receipt_filter = (event_filter & TaskEvent.task_id.is_(None) & (TaskEvent.actor_type == "agent")
                      & (TaskEvent.event_type == "agent.team_runtime_acknowledged"))
    binding_count, member_count, grant_count, mapping_count, event_count, receipt_count, assignments = (
        await db.execute(select(_count(AgentModelBinding, binding_filter), _count(AgentTeamTopologyMember, member_filter),
            _count(ProjectMembership, grant_filter), _count(AgentTeamManagedObject, mapping_filter),
            _count(TaskEvent, event_filter), _count(TaskEvent, receipt_filter),
            _count(AgentTaskAssignment, AgentTaskAssignment.actor_id == actor.id)))
    ).one()
    counts = [binding_count, member_count, grant_count, mapping_count, event_count, receipt_count]
    evidence = [actor.id, actor.name, actor.created_at.isoformat(), actor.queue_revision, actor.profile_id,
                principal_ids, protection, counts, assignments]
    # An archive changes only directory membership. Summarize large histories in SQL;
    # materialize individual records only for the bounded permanent deletion.
    blockers = []
    if event_count != receipt_count:
        blockers.append("task or activity history")
    if max(counts) > MAX_BOUNDED_LIST_ITEMS:
        blockers.append("retained records")
    if not blockers:
        bindings = await _owned_rows(db, AgentModelBinding, binding_filter, applying)
        binding_ids = [b.id for b in bindings]
        members = await _owned_rows(db, AgentTeamTopologyMember, member_filter, applying)
        blockers = await _retained_references(db, {
            "agent_actors.id": [actor.id], "agent_model_bindings.id": binding_ids,
            "principals.id": principal_ids, "agent_team_topology_members.id": [m.id for m in members],
        }, {"agent_model_bindings.actor_id", "agent_team_topology_members.actor_id", "principals.agent_actor_id",
            "project_memberships.principal_id", "task_events.actor_id"})
        if not blockers and not protection:
            mappings = await _owned_rows(db, AgentTeamManagedObject, mapping_filter, applying)
            grants = await _owned_rows(db, ProjectMembership, grant_filter, applying)
            events = await _owned_rows(db, TaskEvent, event_filter, applying)
            receipt_count = sum(_is_setup_receipt(e, actor.id) for e in events)
            if receipt_count != len(events):
                blockers.append("task or activity history")
            evidence.extend([[(b.id, b.revision) for b in bindings], [(m.id, m.object_revision) for m in members],
                             [(m.id, m.object_revision) for m in mappings], [(g.project_id, g.role) for g in grants],
                             [e.id for e in events]])
    if protection:
        blockers.append({"profile": "linked profile or non-agent identity", "enabled": "agent is enabled or onboarding",
                         "work": "unfinished work", "archived": "already archived"}[protection])
    action = "blocked" if protection else "archive" if blockers else "delete"
    evidence.extend([action, blockers])
    preview = AgentDeletionPreview(
        revision=hashlib.sha256(json.dumps(evidence).encode()).hexdigest(), name=actor.name,
        action=action, protected_reason=protection, bindings=binding_count, project_grants=grant_count,
        setup_members=member_count, setup_receipts=receipt_count, blockers=blockers,
        task_events=event_count, assignments=assignments,
    )
    if confirmation is None:
        return preview
    if confirmation.revision != preview.revision or operation != action:
        raise PlanningConflict("agent_deletion_conflict", "The cleanup action or agent changed. Review the agent again.")
    if action == "archive":
        actor.directory_archived_revision = actor.queue_revision
        db.add(TaskEvent(actor_type="operator", event_type="agent.directory_archived", payload=json.dumps({
            "actor_id": actor.id, "actor_name": actor.name, "review_revision": preview.revision,
        })))
        await db.flush()
        return preview

    # Only the live lookup is detached. Each taskless setup receipt has its
    # original actor ID and stable actor key embedded in its immutable payload.
    for event in events:
        event.actor_id = None
    for member in members:
        topology = await db.get(AgentTeamTopology, member.topology_id, with_for_update=True)
        topology.revision += 1
        await db.delete(member)
    for row in [*mappings, *grants]:
        await db.delete(row)
    await db.flush()
    for row in [*bindings, *principals]:
        await db.delete(row)
    await db.flush()
    # Avoid ORM relationship cascades implicitly rewriting retained work.
    await db.execute(delete(AgentActor).where(AgentActor.id == actor.id))
    db.add(TaskEvent(actor_type="operator", event_type="agent.identity_deleted", payload=json.dumps({
        "actor_id": actor_id, "actor_name": preview.name, "setup_event_ids": [e.id for e in events],
        "bindings": binding_ids, "principal_ids": principal_ids, "review_revision": preview.revision,
    })))
    await db.flush()
    return preview
