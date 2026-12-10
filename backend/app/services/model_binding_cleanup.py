"""Archive catalog bindings owned by disabled agents under operator confirmation."""

import hashlib
import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.commands import PlanningConflict, lock_planning
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentRun, AgentTaskAssignment, TaskEvent
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.team import BindingCleanupAgent, BindingCleanupPreview, TeamCleanupConfirmation
from app.services.execution_planning_window import LIVE_ASSIGNMENT_STATES, LIVE_RUN_STATE
from app.utils.time import utc_now


async def binding_cleanup(db: AsyncSession, confirmation: TeamCleanupConfirmation | None = None) -> BindingCleanupPreview:
    query = (
        select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at)
        .join(AgentActor, AgentActor.id == AgentModelBinding.actor_id)
        .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
        .where(AgentActor.enabled.is_(False), AgentActor.lifecycle_state == "disabled",
               AgentModelBinding.archived_at.is_(None))
        .order_by(AgentModelBinding.actor_id, AgentModelBinding.id)
        .limit(MAX_BOUNDED_LIST_ITEMS + 1)
    )
    if confirmation is not None:
        await lock_planning(db, observe_only=True)
        query = query.with_for_update()
    rows = (await db.execute(query)).all()
    if len(rows) > MAX_BOUNDED_LIST_ITEMS:
        raise CollectionLimitExceededError("model binding cleanup", MAX_BOUNDED_LIST_ITEMS)

    agents: dict[int, BindingCleanupAgent] = {}
    evidence = []
    binding_ids = []
    hidden = 0
    for binding, name, model_archived_at in rows:
        if binding.actor_id not in agents:
            agents[binding.actor_id] = BindingCleanupAgent(id=binding.actor_id, name=name, bindings=0)
        agents[binding.actor_id].bindings += 1
        hidden += int(model_archived_at is not None)
        binding_ids.append(binding.id)
        evidence.append((binding.id, binding.revision, binding.actor_id, name, binding.model_catalog_id, model_archived_at is not None))

    assignment = await db.scalar(select(AgentTaskAssignment.id).where(
        AgentTaskAssignment.model_binding_id.in_(binding_ids), AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES)
    ).limit(1))
    run = await db.scalar(select(AgentRun.id).where(
        AgentRun.model_binding_id.in_(binding_ids), AgentRun.status == LIVE_RUN_STATE
    ).limit(1))
    live_work = assignment is not None or run is not None
    preview = BindingCleanupPreview(
        revision=hashlib.sha256(json.dumps([evidence, live_work]).encode()).hexdigest(),
        agents=list(agents.values()), bindings=len(rows), hidden_by_catalog=hidden, live_work=live_work,
    )
    if confirmation is None:
        return preview
    if preview.revision != confirmation.revision:
        raise PlanningConflict("binding_cleanup_stale", "Bindings or agent status changed. Review the cleanup again.")
    if live_work:
        raise PlanningConflict("binding_cleanup_busy", "Finish or reassign work using these bindings first.")
    if rows:
        now = utc_now()
        for binding, _, _ in rows:
            binding.enabled = False
            binding.is_default = False
            binding.archived_at = now
            binding.revision += 1
        db.add(TaskEvent(task_id=None, actor_type="operator", event_type="agent.model_bindings_cleaned",
                         payload=json.dumps({"binding_ids": binding_ids, "agents": list(agents)})))
        await db.flush()
    return preview
