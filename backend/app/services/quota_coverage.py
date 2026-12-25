"""One reviewed quota decision for registration, planning, dispatch and run start."""

from collections import defaultdict
from dataclasses import dataclass
from functools import cached_property
from hashlib import sha256
import json

from sqlalchemy import func, select
from sqlalchemy.orm import contains_eager

from app.authority import internal_authority
from app.commands import PlanningConflict, atomic_command
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentRun, TaskEvent
from app.models.supplier_quota import SupplierAccount
from app.schemas.supplier_quota import AgentQuotaRepair, AgentQuotaSource, QuotaMode, SupplierActorLink
from app.services.supplier_quota_service import (
    SupplierQuotaService, lock_actors, lock_supplier_account, require_admin,
)
from app.utils.time import utc_now


@dataclass(frozen=True)
class Coverage:
    mode: QuotaMode | None
    account_id: int | None
    reason: str | None
    revision: str
    catalog_key: str | None = None


def runs_free_locally(actor: AgentActor, entry: AgentModelCatalogEntry | None) -> bool:
    """Whether the approved local source covers this model; a mixed agent without a bound model needs its account."""
    return actor.quota_free_local and (entry.local_first if entry else not actor.supplier_account_id)


@dataclass
class _Snapshot:
    actor: AgentActor
    account: SupplierAccount | None
    bindings: list[tuple[AgentModelBinding, AgentModelCatalogEntry]]

    @cached_property
    def revision(self):
        actor, account = self.actor, self.account
        evidence = [
            actor.id, actor.queue_revision, actor.enabled, actor.quota_revision, actor.quota_free_local,
            actor.supplier_account_opt_out, actor.supplier_account_id, account and account.revision,
            [(b.id, b.revision, e.id, e.revision) for b, e in self.bindings],
        ]
        return sha256(json.dumps(evidence).encode()).hexdigest()

    @cached_property
    def by_id(self):
        return {b.id: (b, e) for b, e in self.bindings}

    def resolve(self, binding_id: int | None = None) -> Coverage:
        actor, account, revision = self.actor, self.account, self.revision
        pair = self.by_id.get(binding_id)
        if binding_id is not None and not pair:
            return Coverage(None, None, "quota_binding_unavailable", revision)
        entry = pair[1] if pair else None
        # A mixed agent running without a bound model must never skip a paid reservation.
        if runs_free_locally(actor, entry):
            return Coverage("free_local", None, None, revision, entry.key if entry else None)
        if actor.supplier_account_opt_out:
            reason = "supplier_account_unlinked"
        elif not account:
            reason = "quota_local_approval_required" if entry and entry.local_first else "supplier_account_not_set"
        elif account.state != "active":
            reason = "supplier_account_disabled"
        else:
            return Coverage(account.kind, account.id, None, revision, entry.key if entry else None)
        return Coverage(None, None, reason, revision, entry.key if entry else None)

    def complete(self) -> Coverage:
        default = self.resolve()
        for binding, _ in self.bindings:
            result = self.resolve(binding.id)
            if result.reason:
                return result
        return default


async def _snapshots(db, actor_id=None, *, lock=False, replacement=None, actor_ids=None, directory_only=False) -> list[_Snapshot]:
    """Take actor locks before account locks, in the same order as account moves."""
    with internal_authority(db):
        if lock:
            actors = list((await lock_actors(db, [actor_id])).values())
        else:
            query = select(AgentActor).order_by(AgentActor.id)
            if directory_only:
                query = query.where(~AgentActor.directory_archived)
            if actor_id is not None:
                query = query.where(AgentActor.id == actor_id)
            if actor_ids is not None:
                query = query.where(AgentActor.id.in_(actor_ids))
            actors = list((await db.scalars(query)).all())
        if actor_id is not None and not actors:
            raise LookupError("Agent actor not found")
        ids = {actor.supplier_account_id for actor in actors} | {replacement}
        ids.discard(None)
        if lock:
            accounts = {key: await lock_supplier_account(db, key) for key in sorted(ids)}
        else:
            accounts = {a.id: a for a in (await db.scalars(
                select(SupplierAccount).where(SupplierAccount.id.in_(ids)))).all()} if ids else {}
        query = (select(AgentModelBinding, AgentModelCatalogEntry)
                 .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
                 # A locked refresh must keep the catalog loaded for the assignment response.
                 .options(contains_eager(AgentModelBinding.model_catalog))
                 .where(AgentModelBinding.enabled.is_(True), AgentModelCatalogEntry.enabled.is_(True))
                 .order_by(AgentModelBinding.id))
        if directory_only:
            query = query.where(AgentModelBinding.actor_id.in_(select(AgentActor.id).where(~AgentActor.directory_archived)))
        if actor_id is not None:
            query = query.where(AgentModelBinding.actor_id == actor_id)
        if actor_ids is not None:
            query = query.where(AgentModelBinding.actor_id.in_(actor_ids))
        bindings = defaultdict(list)
        for binding, entry in (await db.execute(query.execution_options(populate_existing=lock))).all():
            bindings[binding.actor_id].append((binding, entry))
        return [_Snapshot(a, accounts.get(a.supplier_account_id), bindings[a.id]) for a in actors]


async def coverage_by_actor(db, actor_ids):
    return {snapshot.actor.id: snapshot for snapshot in await _snapshots(db, actor_ids=actor_ids)}


async def resolve_coverage(db, actor_id: int, binding_id: int | None = None, *, lock=False) -> Coverage:
    snapshot, = await _snapshots(db, actor_id, lock=lock)
    return snapshot.resolve(binding_id) if binding_id is not None else snapshot.complete()


async def coverage_required(db, actor):
    from app.services.operating_teams import teams_required

    return actor.quota_revision > 0 or await teams_required(db)


def _refuse(reason: str) -> None:
    raise PlanningConflict(reason, "Review this agent's quota sources in Quotas before enabling or assigning work.")


async def require_coverage(db, actor_id: int, binding_id: int | None = None, *, strict=False) -> Coverage:
    snapshot, = await _snapshots(db, actor_id, lock=True)
    decision = snapshot.resolve(binding_id) if binding_id is not None else snapshot.complete()
    if decision.reason and (strict or await coverage_required(db, snapshot.actor)):
        _refuse(decision.reason)
    return decision


async def guard_account_removal(db, actor: AgentActor) -> None:
    """Called under the account lock before disabling an account or detaching an actor."""
    if not actor.enabled or not await coverage_required(db, actor):
        return
    if not actor.quota_free_local or await db.scalar(
        select(AgentModelBinding.id)
        .join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id)
        .where(AgentModelBinding.actor_id == actor.id, AgentModelBinding.enabled.is_(True),
               AgentModelCatalogEntry.enabled.is_(True), AgentModelCatalogEntry.local_first.is_(False)).limit(1)
    ):
        _refuse("quota_replacement_required")


class QuotaCoverageService:
    def __init__(self, db):
        self.db = db

    async def report(self, actor_id=None) -> list[dict]:
        """Include unbound and disabled directory actors. Archived identities retain their ledger only."""
        from app.http_authority import require_workspace_admin_authority

        if authority := self.db.info.get("authority"):
            require_workspace_admin_authority(authority, write=False)
        snapshots = await _snapshots(self.db, actor_id, directory_only=True)
        with internal_authority(self.db):
            end = func.coalesce(AgentRun.ended_at, utc_now())
            if self.db.bind.dialect.name == "sqlite":
                elapsed = (func.julianday(end) - func.julianday(AgentRun.started_at)) * 86400
            else:
                elapsed = func.extract("epoch", end - AgentRun.started_at)
            query = (select(AgentRun.actor_id, func.count(), func.sum(elapsed))
                     .where(AgentRun.quota_mode == "free_local").group_by(AgentRun.actor_id))
            if actor_id is not None:
                query = query.where(AgentRun.actor_id == actor_id)
            totals = {key: (count, max(0, round(seconds))) for key, count, seconds in await self.db.execute(query)}
        rows = []
        for snapshot in snapshots:
            actor = snapshot.actor
            decision = snapshot.complete()
            count, seconds = totals.get(actor.id, (0, 0))
            bindings = []
            for binding, entry in snapshot.bindings:
                item = snapshot.resolve(binding.id)
                bindings.append(dict(binding_id=binding.id, catalog_key=entry.key, local_first=entry.local_first,
                                     configured_model_alias=entry.configured_model_alias, effort=entry.effort,
                                     mode=item.mode, reason=item.reason))
            rows.append(dict(actor_id=actor.id, name=actor.name, role=actor.role, enabled=actor.enabled,
                             account_id=actor.supplier_account_id, free_local=actor.quota_free_local,
                             revision=decision.revision, mode=decision.mode, reason=decision.reason,
                             local_runs=count, local_seconds=seconds, bindings=bindings))
        return rows

    @atomic_command
    async def repair(self, actor_id: int, data: AgentQuotaRepair) -> dict:
        await self.configure(actor_id, data, expected=data.expected_revision, reason=data.reason)
        return (await self.report(actor_id))[0]

    async def configure(self, actor_id: int, data: AgentQuotaSource, *, expected=None, reason="Registration"):
        """Join the caller's command so registration, approval and account ledger commit together."""
        require_admin(self.db.info.get("authority"))
        snapshot, = await _snapshots(self.db, actor_id, lock=True, replacement=data.account_id)
        actor = snapshot.actor
        if actor.directory_archived:
            raise PlanningConflict("quota_coverage_changed", "This agent was archived. Refresh quota coverage.")
        if expected is not None and expected != snapshot.complete().revision:
            raise PlanningConflict("quota_coverage_changed", "Reload quota coverage and review the current bindings.")
        if data.account_id is None and not data.free_local and actor.enabled:
            _refuse("quota_replacement_required")
        before = dict(account_id=actor.supplier_account_id, free_local=actor.quota_free_local)
        quota = SupplierQuotaService(self.db)
        with internal_authority(self.db):
            actor.quota_free_local = data.free_local
            actor.quota_revision += 1
            await self.db.flush()
        link = SupplierActorLink(expected_account_id=actor.supplier_account_id, reason=reason)
        if data.account_id is not None:
            await quota.link_actor(data.account_id, actor.id, link)
        elif actor.supplier_account_id is not None:
            await quota.unlink_actor(actor.supplier_account_id, actor.id, link)
        if actor.enabled:
            await require_coverage(self.db, actor.id, strict=True)
        with internal_authority(self.db):
            self.db.add(TaskEvent(actor_type="user", event_type="agent.quota_changed", payload=json.dumps({
                "actor_id": actor.id, "principal_id": quota._principal_id(), "reason": reason, "before": before,
                "after": {"account_id": data.account_id, "free_local": actor.quota_free_local},
                "revision": actor.quota_revision,
            })))
            await self.db.flush()
