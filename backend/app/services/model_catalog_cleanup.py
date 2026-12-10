"""Retire redundant declarations while preserving model keys and recorded work."""

from collections import defaultdict
import hashlib
import json

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.commands import PlanningConflict, lock_planning
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.model_card import ModelCardCatalogLink
from app.models.supplier_quota import IterationModelTarget, SupplierModelSetting
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.team import ModelCleanupDuplicate, ModelCleanupPreview, TeamCleanupConfirmation
from app.services.execution_planning_window import LIVE_ASSIGNMENT_STATES, LIVE_RUN_STATE
from app.utils.time import utc_now


def _configuration(entry, cards):
    # A missing publisher can match the provider's own declaration. Distinct upstream
    # publishers, capability settings, qualifications and card evidence stay separate.
    return (entry.provider, entry.publisher_key or entry.provider, entry.configured_model_alias,
            entry.effort, entry.reasoning_tier, entry.context_tier, entry.cost_tier,
            entry.latency_tier, entry.local_first, tuple(sorted(entry.modality_tags)),
            tuple(sorted(entry.qualification_keys)), tuple(sorted(cards)))


async def model_cleanup(db: AsyncSession, confirmation: TeamCleanupConfirmation | None = None) -> ModelCleanupPreview:
    applying = confirmation is not None
    if applying:
        await lock_planning(db, observe_only=True)
    query = select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.archived_at.is_(None)).order_by(AgentModelCatalogEntry.id)
    if applying:
        query = query.with_for_update()
    entries = list(await db.scalars(query.limit(MAX_BOUNDED_LIST_ITEMS + 1)))
    if len(entries) > MAX_BOUNDED_LIST_ITEMS:
        raise CollectionLimitExceededError("model cleanup catalog", MAX_BOUNDED_LIST_ITEMS)
    by_id = {entry.id: entry for entry in entries}
    bindings_query = (select(AgentModelBinding, AgentActor.enabled, AgentActor.lifecycle_state)
                      .join(AgentActor, AgentActor.id == AgentModelBinding.actor_id)
                      .where(AgentModelBinding.model_catalog_id.in_(by_id), AgentModelBinding.archived_at.is_(None)).order_by(AgentModelBinding.id))
    if applying:
        bindings_query = bindings_query.with_for_update()
    bindings = (await db.execute(bindings_query.limit(MAX_BOUNDED_LIST_ITEMS + 1))).all()
    if len(bindings) > MAX_BOUNDED_LIST_ITEMS:
        raise CollectionLimitExceededError("model cleanup bindings", MAX_BOUNDED_LIST_ITEMS)
    in_use = {b.model_catalog_id for b, enabled, lifecycle in bindings if b.enabled and (enabled or lifecycle == "onboarding")}
    configured = set(await db.scalars(select(IterationModelTarget.catalog_entry_id).where(IterationModelTarget.catalog_entry_id.in_(by_id)).distinct()))
    configured.update(await db.scalars(select(SupplierModelSetting.catalog_entry_id).where(SupplierModelSetting.catalog_entry_id.in_(by_id)).distinct()))
    cards = defaultdict(list)
    for entry_id, card_id in await db.execute(select(ModelCardCatalogLink.catalog_entry_id, ModelCardCatalogLink.card_id)
            .where(ModelCardCatalogLink.catalog_entry_id.in_(by_id), ModelCardCatalogLink.active.is_(True))):
        cards[entry_id].append(card_id)

    groups = defaultdict(list)
    disabled = []
    for entry in entries:
        if entry.enabled:
            groups[_configuration(entry, cards[entry.id])].append(entry)
        else:
            disabled.append(entry)
    removed = {entry.id for entry in disabled}
    duplicates = []
    blockers = []
    for group in groups.values():
        # Keep a key already used by routing or capacity planning, then the oldest stable key.
        ordered = sorted(group, key=lambda e: (e.id not in in_use, e.id not in configured, e.id))
        keep = ordered[0]
        for extra in ordered[1:]:
            duplicates.append(ModelCleanupDuplicate(remove=extra.key, keep=keep.key))
            removed.add(extra.id)
            if extra.id in in_use:
                blockers.append(f"Rebind the active or onboarding agent using {extra.key} to {keep.key} first.")
            if extra.id in configured:
                blockers.append(f"Review the supplier settings or iteration targets for {extra.key} before merging it.")

    affected = [b for b, _, _ in bindings if b.model_catalog_id in removed]
    binding_ids = [b.id for b in affected]
    held = await db.scalar(select(AgentTaskAssignment.id).where(AgentTaskAssignment.model_binding_id.in_(binding_ids),
                           AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES)).limit(1))
    running = await db.scalar(select(AgentRun.id).where(AgentRun.model_binding_id.in_(binding_ids),
                              AgentRun.status == LIVE_RUN_STATE).limit(1))
    if held is not None or running is not None:
        blockers.append("Finish or reassign work using the affected model bindings before cleanup.")
    evidence = [
        [(e.id, e.revision, e.key, e.enabled, _configuration(e, cards[e.id])) for e in entries],
        [(b.id, b.revision, b.model_catalog_id, enabled, lifecycle) for b, enabled, lifecycle in bindings],
        sorted(configured.intersection(by_id)), blockers,
    ]
    preview = ModelCleanupPreview(
        revision=hashlib.sha256(json.dumps(evidence).encode()).hexdigest(),
        disabled=[e.key for e in disabled], duplicates=duplicates, bindings=len(affected),
        remaining=len(entries) - len(removed), blockers=blockers,
    )
    if confirmation is None:
        return preview
    if preview.revision != confirmation.revision:
        raise PlanningConflict("model_cleanup_stale", "The model catalog changed. Review the cleanup again.")
    if blockers:
        raise PlanningConflict("model_cleanup_blocked", " ".join(blockers))
    if removed:
        now = utc_now()
        for binding in affected:
            binding.enabled = False
            binding.is_default = False
            binding.revision += 1
        for entry_id in removed:
            entry = by_id[entry_id]
            entry.enabled = False
            entry.archived_at = now
            entry.revision += 1
        db.add(TaskEvent(task_id=None, actor_type="operator", event_type="agent.model_catalog_cleaned",
                         payload=json.dumps(preview.model_dump(exclude={"revision"}))))
        await db.flush()
    return preview
