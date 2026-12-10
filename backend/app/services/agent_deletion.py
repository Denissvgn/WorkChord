"""Permanently remove a single disabled, unlinked agent after operator review."""

import hashlib
import json

from fastapi import HTTPException
from sqlalchemy import delete, literal, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from app.commands import PlanningConflict, lock_planning
from app.database import Base
from app.models.agent import (
    AgentActor, AgentModelBinding, AgentTeamManagedObject, AgentTeamTopology,
    AgentTeamTopologyMember, TaskEvent,
)
from app.models.identity import Principal, ProjectMembership
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.team import AgentDeletionPreview, TeamCleanupConfirmation


async def _owned_rows(db, model, condition, applying):
    query = select(model).where(condition).order_by(*model.__table__.primary_key)
    if applying:
        query = query.with_for_update()
    rows = (await db.scalars(query.limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(rows) > MAX_BOUNDED_LIST_ITEMS:
        raise CollectionLimitExceededError(model.__tablename__, MAX_BOUNDED_LIST_ITEMS)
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


async def agent_deletion(db: AsyncSession, actor_id: int,
                         confirmation: TeamCleanupConfirmation | None = None) -> AgentDeletionPreview:
    applying = confirmation is not None
    if applying:
        await lock_planning(db, observe_only=True)
    actors = await _owned_rows(db, AgentActor, AgentActor.id == actor_id, applying)
    if not actors:
        raise HTTPException(404, "Agent no longer exists.")
    actor = actors[0]
    bindings = await _owned_rows(db, AgentModelBinding, AgentModelBinding.actor_id == actor.id, applying)
    binding_ids = [b.id for b in bindings]
    mappings = await _owned_rows(db, AgentTeamManagedObject, (
        (AgentTeamManagedObject.object_type == "model_binding") & AgentTeamManagedObject.object_id.in_(binding_ids)
    ), applying)
    members = await _owned_rows(db, AgentTeamTopologyMember, AgentTeamTopologyMember.actor_id == actor.id, applying)
    principals = await _owned_rows(db, Principal, Principal.agent_actor_id == actor.id, applying)
    principal_ids = [p.id for p in principals]
    grants = await _owned_rows(db, ProjectMembership, ProjectMembership.principal_id.in_(principal_ids), applying)
    events = await _owned_rows(db, TaskEvent, TaskEvent.actor_id == actor.id, applying)
    blockers = await _retained_references(db, {
        "agent_actors.id": [actor.id], "agent_model_bindings.id": binding_ids,
        "principals.id": principal_ids, "agent_team_topology_members.id": [m.id for m in members],
    }, {"agent_model_bindings.actor_id", "agent_team_topology_members.actor_id", "principals.agent_actor_id",
        "project_memberships.principal_id", "task_events.actor_id"})
    if actor.enabled or actor.lifecycle_state != "disabled":
        blockers.append("agent is enabled or onboarding")
    if actor.profile_id is not None or any(p.kind != "agent" for p in principals):
        blockers.append("linked profile or non-agent identity")
    if any(not _is_setup_receipt(event, actor.id) for event in events):
        blockers.append("task or activity history")

    evidence = [
        actor.id, actor.name, actor.created_at.isoformat(), actor.queue_revision, actor.enabled,
        actor.lifecycle_state, actor.profile_id, [(b.id, b.revision) for b in bindings],
        [(m.id, m.object_revision) for m in mappings], [(m.id, m.object_revision) for m in members],
        principal_ids, [(g.project_id, g.role) for g in grants], [e.id for e in events], blockers,
    ]
    preview = AgentDeletionPreview(
        revision=hashlib.sha256(json.dumps(evidence).encode()).hexdigest(), name=actor.name,
        bindings=len(bindings), project_grants=len(grants), setup_members=len(members),
        setup_receipts=sum(_is_setup_receipt(e, actor.id) for e in events), blockers=blockers,
    )
    if confirmation is None:
        return preview
    if confirmation.revision != preview.revision or blockers:
        raise PlanningConflict("agent_deletion_conflict", "Agent or linked records changed, or retain history. Review again.")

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
