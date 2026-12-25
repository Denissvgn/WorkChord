"""Turn each agent run into exactly one change of its supplier account's quota.

Every run of an agent linked to a supplier account gets one charge row, keyed
by the run's identity (the same identity its usage reports carry), so a run is
counted once however often it is reported, resent or reconciled.

Subscription accounts are measured by the agent itself. A run carries an
estimate (the model's weight × the task's remaining effort, at most 8 hours,
else the account's ``default_run_percent``) on every window that applies
to its model from its start until a measurement taken after it ends replaces
the estimate. The run is linked to the measurements before and after it, and a
run with independently reviewed activity can inform the rate. A run with no measurement within 30 minutes of its end is flagged
``unmeasured`` and keeps its estimate until the next measurement.

API accounts are billed by cost. A run carries its expected charge (the
model's weight × remaining effort, else the account's ``default_run_charge``)
as an estimate until its usage report is converted to the account's currency (reported cost, else the single active
model card's list prices, else the report's own pricing basis) and booked.
A correction books only the difference to what was booked before; a report
that cannot be converted, or none within 30 minutes of the run's end, books the
expected charge as provisional and flags the run.

Late work is lazy: open runs are swept on run starts, usage reports,
measurements and run reads, a bounded batch at a time. Everything here runs
under the account lock and inside the caller's transaction.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal, localcontext
from typing import Any, Optional

from sqlalchemy import func, or_, select
from sqlalchemy.exc import DBAPIError

from app.authority import AuthorityError, internal_authority
from app.commands import atomic_command
from app.models.agent import AgentActor, AgentHarnessSession, AgentModelBinding, AgentModelCatalogEntry, AgentRun
from app.models.supplier_quota import (
    SupplierAccount,
    SupplierQuotaLedgerEntry,
    SupplierQuotaWindow,
    SupplierQuotaWindowState,
    SupplierRunCharge,
    SupplierWeightSample,
)
from app.schemas.supplier_quota import SupplierRunAttribution
from app.services.supplier_quota_service import (
    API_WINDOW,
    FULL,
    PERCENT,
    SUBSCRIPTION_WINDOW,
    ZERO,
    SupplierQuotaError,
    SupplierQuotaService,
    _amount,
    _json,
    lock_supplier_account,
    require_admin,
)
from app.utils.time import as_utc, utc_now

# A measurement this close to a run's start or end still counts as taken before or after it.
MEASUREMENT_GRACE = timedelta(minutes=10)
# How long after a run ends its usage report or measurement may arrive before the run is flagged.
REPORT_WAIT = timedelta(minutes=30)
SWEEP_BATCH = 100
# Shorter runs give no weight sample: the measured percent is too coarse for them.
MIN_SAMPLE_HOURS = Decimal("0.1")
# Converted amounts above this are refused as implausible (and would lose precision).
MAX_CHARGE = Decimal("1000000000")
MILLION = Decimal(1_000_000)
CACHE_WRITE_FACTOR = Decimal("1.25")
# Canonical token quantity names in usage reports, each priced by the model card's list price.
CANONICAL_TOKENS = ("input_tokens", "output_tokens", "cached_input_tokens", "cache_write_tokens")
RECENT_FLAGS = timedelta(days=7)


@dataclass
class Conversion:
    amount: Optional[Decimal]
    basis: Optional[str] = None
    estimate: bool = False
    price_snapshot: Optional[dict[str, Any]] = None
    reasons: list[str] = field(default_factory=list)


async def linked_model_card(db, catalog_entry_id: Optional[int]) -> tuple[Optional[Any], Optional[str]]:
    """The single active model card linked to a catalog entry, or why there is none.

    Model cards are optional: when this server has no model card table, every
    card estimate is unconvertible and other conversions still apply.
    """
    if catalog_entry_id is None:
        return None, "catalog_entry_unknown"
    try:
        from app.models.model_card import ModelCard, ModelCardCatalogLink
    except ImportError:
        return None, "model_cards_unavailable"
    query = (select(ModelCard).join(ModelCardCatalogLink, ModelCardCatalogLink.card_id == ModelCard.id)
             .where(ModelCardCatalogLink.catalog_entry_id == catalog_entry_id, ModelCardCatalogLink.active.is_(True),
                    ModelCard.state == "active").order_by(ModelCard.id).limit(2))
    try:
        async with db.begin_nested():
            cards = list((await db.scalars(query)).all())
    except DBAPIError:
        return None, "model_cards_unavailable"
    if not cards:
        return None, "model_card_missing"
    if len(cards) > 1:
        return None, "model_card_ambiguous"
    return cards[0], None


def card_estimate(card, quantities: dict[str, Optional[Decimal]], currency: str,
                  started_on: Optional[date] = None) -> tuple[Optional[Decimal], Optional[dict], Optional[str]]:
    """Σ canonical token quantities × the card's list price per million, in the card's currency.

    A run that started after the price's last day (``price_effective_until``) is not priced by the
    card: the reason is ``card_price_expired``. A run on that day or earlier, or a price with no end
    date, is priced as usual.
    """
    until = getattr(card, "price_effective_until", None)
    if until is not None and started_on is not None and started_on > until:
        return None, None, "card_price_expired"
    if card.price_currency != currency:
        return None, None, "card_currency_mismatch"
    rates: dict[str, Optional[Decimal]] = {
        "input_tokens": card.price_input_per_million,
        "output_tokens": card.price_output_per_million,
        "cached_input_tokens": card.price_cached_input_per_million,
        "cache_write_tokens": getattr(card, "price_cache_write_per_million", None),
    }
    cache_write_basis = "card"
    if rates["cache_write_tokens"] is None and rates["input_tokens"] is not None:
        rates["cache_write_tokens"] = Decimal(rates["input_tokens"]) * CACHE_WRITE_FACTOR
        cache_write_basis = "input_price_x1.25"
    present = {name: quantities[name] for name in CANONICAL_TOKENS if name in quantities}
    if not present:
        return None, None, "token_quantities_missing"
    if any(value is None for value in present.values()):
        return None, None, "token_quantity_unknown"
    total = Decimal(0)
    with localcontext() as context:
        context.prec = 64
        for name, quantity in present.items():
            if quantity == 0:
                continue
            if rates[name] is None:
                return None, None, "card_price_missing"
            total += quantity * Decimal(rates[name]) / MILLION
    snapshot = {"source": "model_card", "card_id": card.id, "card_key": card.key,
                "card_revision": getattr(card, "revision", None), "currency": card.price_currency,
                "price_effective_date": str(card.price_effective_date) if getattr(card, "price_effective_date", None) else None,
                "price_effective_until": str(until) if until else None,
                "per_million": {name: rates[name] for name in CANONICAL_TOKENS},
                "cache_write_price": cache_write_basis, "quantities": present, "price_cliffs_applied": False}
    return total, snapshot, None


def _observed_at(entry: SupplierQuotaLedgerEntry) -> datetime:
    return as_utc(datetime.fromisoformat((entry.details or {})["observed_at"]))


class SupplierRunService:
    def __init__(self, db, quota: Optional[SupplierQuotaService] = None):
        self.db = db
        self.quota = quota or SupplierQuotaService(db)

    # ------------------------------------------------------------------ lookups
    async def _catalog_entry_id(self, run: AgentRun) -> Optional[int]:
        """The catalog entry the run was bound to, else the actor's default binding."""
        if (run.execution_provenance or {}).get("catalog_id") is not None:
            return run.execution_provenance["catalog_id"]
        if run.model_binding_id is not None:
            entry_id = await self.db.scalar(select(AgentModelBinding.model_catalog_id).where(
                AgentModelBinding.id == run.model_binding_id))
            if entry_id is not None:
                return entry_id
        return await self.db.scalar(
            select(AgentModelBinding.model_catalog_id).where(AgentModelBinding.actor_id == run.actor_id,
                                                             AgentModelBinding.enabled.is_(True))
            .order_by(AgentModelBinding.is_default.desc(), AgentModelBinding.id).limit(1))

    @staticmethod
    def _applies(window: SupplierQuotaWindow, catalog_key: Optional[str]) -> bool:
        keys = list(window.applies_to or [])
        return not keys or catalog_key in keys

    async def _charge(self, account_id: int, identity: str) -> Optional[SupplierRunCharge]:
        return await self.db.scalar(select(SupplierRunCharge).where(
            SupplierRunCharge.account_id == account_id, SupplierRunCharge.run_identity == identity)
            .execution_options(populate_existing=True))

    async def _latest_observation(self, account: SupplierAccount) -> Optional[SupplierQuotaLedgerEntry]:
        """The newest measurement of the weekly window that set its state (not a superseded one)."""
        entries = (await self.db.scalars(
            select(SupplierQuotaLedgerEntry).join(
                SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierQuotaLedgerEntry.window_state_id)
            .join(SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id)
            .where(SupplierQuotaLedgerEntry.account_id == account.id, SupplierQuotaLedgerEntry.kind == "observation",
                   SupplierQuotaWindow.key == SUBSCRIPTION_WINDOW)
            .order_by(SupplierQuotaLedgerEntry.id.desc()).limit(10))).all()
        return next((entry for entry in entries if not (entry.details or {}).get("superseded")), None)

    async def expected_charge(self, account: SupplierAccount, run: AgentRun,
                              catalog_entry_id: Optional[int]) -> tuple[Decimal, dict[str, Any]]:
        """What a new run is expected to charge until it is measured or reported, and how that was decided.

        The model's weight × the task's remaining effort (at most 8 hours) when
        both are known, else the account's default.
        """
        from app.services.supplier_capacity_service import SupplierCapacityService

        return await SupplierCapacityService(self.db, self.quota).expected_charge(account, run, catalog_entry_id)

    async def _ensure_charge(self, account: SupplierAccount, run: AgentRun, *,
                             expected: Optional[Decimal] = None,
                             details: Optional[dict[str, Any]] = None) -> tuple[SupplierRunCharge, bool]:
        from app.services.execution_usage_service import run_identity

        identity = run_identity(run)
        charge = await self._charge(account.id, identity)
        if charge is not None:
            return charge, False
        catalog_entry_id = await self._catalog_entry_id(run)
        if expected is None:
            expected, basis = await self.expected_charge(account, run, catalog_entry_id)
            details = {**basis, **(details or {})}
        entry = await self.db.get(AgentModelCatalogEntry, catalog_entry_id) if catalog_entry_id else None
        if entry is not None:
            snapshot = run.execution_provenance or {}
            details = {**(details or {}),
                       "configured_model_alias": snapshot.get("configured_model_alias") or entry.configured_model_alias,
                       "provider": snapshot.get("provider") or entry.provider,
                       "effort": snapshot.get("effort") or entry.effort,
                       "catalog_revision": snapshot.get("catalog_revision") or entry.revision}
        charge = SupplierRunCharge(
            account_id=account.id, run_identity=identity, run_id=run.id, actor_id=run.actor_id,
            catalog_entry_id=catalog_entry_id, run_started_at=as_utc(run.started_at),
            run_ended_at=as_utc(run.ended_at) if run.ended_at else None, expected_amount=_amount(expected),
            estimate_open=True, booked_total=ZERO, estimate=False, flag="none", state="open",
            details=_json(details or {}), revision=1)
        if account.kind == "subscription":
            before = await self._latest_observation(account)
            if before is not None and _observed_at(before) <= as_utc(run.started_at) + MEASUREMENT_GRACE:
                charge.measured_before_entry_id = before.id
        self.db.add(charge)
        await self.db.flush()
        return charge, True

    # ------------------------------------------------------------------ estimates
    async def _in_flight(self, account: SupplierAccount) -> dict[Optional[str], Decimal]:
        """Open estimates of the account by catalog key."""
        rows = (await self.db.execute(
            select(AgentModelCatalogEntry.key, func.sum(SupplierRunCharge.expected_amount))
            .select_from(SupplierRunCharge)
            .outerjoin(AgentModelCatalogEntry, AgentModelCatalogEntry.id == SupplierRunCharge.catalog_entry_id)
            .where(SupplierRunCharge.account_id == account.id, SupplierRunCharge.estimate_open.is_(True))
            .group_by(AgentModelCatalogEntry.key))).all()
        return {key: _amount(Decimal(str(total or 0))) for key, total in rows}

    async def refresh_estimates(self, account: SupplierAccount, *, at: datetime, cause: str,
                                actor_id: Optional[int] = None, mark_estimated: bool = False) -> None:
        """Make every window's ``estimated`` equal the open estimates that apply to it; book each change.

        On an API account the open runs are reservations: they count as the
        month's ``reserved``, booked as ``reservation`` and ``reservation_release``.
        """
        in_flight = await self._in_flight(account)
        for window in await self.quota._windows(account.id):
            if account.kind == "api" and window.key != API_WINDOW:
                continue
            state = await self.quota.current_state(account, window, at, actor_id=actor_id)
            if state is None:
                continue
            target = _amount(sum((amount for key, amount in in_flight.items() if self._applies(window, key)), ZERO))
            if account.kind == "api":
                if target == state.reserved:
                    continue
                previous = state.reserved
                state.reserved = target
                state.revision += 1
                self.quota._entry(account, "reservation" if target > previous else "reservation_release",
                                  target - previous, state=state, used_after=state.used, actor_id=actor_id,
                                  details={"window_key": window.key, "cause": cause, "previous_reserved": previous,
                                           "reserved_after": target})
                continue
            if target == state.estimated:
                continue
            delta = target - state.estimated
            previous = state.estimated
            state.estimated = target
            # An estimate does not turn a reset that nobody observed into a reading.
            if mark_estimated and delta > 0 and state.last_source != "window_reset":
                state.last_source = "estimated"
            state.revision += 1
            self.quota._entry(account, "estimate", delta, state=state, used_after=state.used, actor_id=actor_id,
                              details={"window_key": window.key, "cause": cause, "previous_estimated": previous,
                                       "estimated_after": target})

    # ------------------------------------------------------------------ bookings
    async def _state_at(self, account: SupplierAccount, window: SupplierQuotaWindow,
                        at: datetime) -> Optional[SupplierQuotaWindowState]:
        """The window instance containing ``at``; a charge never reduces a later instance."""
        state = await self.db.scalar(select(SupplierQuotaWindowState).where(
            SupplierQuotaWindowState.window_id == window.id, SupplierQuotaWindowState.starts_at <= at)
            .order_by(SupplierQuotaWindowState.starts_at.desc(), SupplierQuotaWindowState.id.desc()).limit(1))
        latest = await self.quota._latest_state(window.id)
        if state is None:
            state = await self.db.scalar(select(SupplierQuotaWindowState).where(
                SupplierQuotaWindowState.window_id == window.id).order_by(SupplierQuotaWindowState.starts_at).limit(1))
        if state is not None and latest is not None and state.id == latest.id and at >= as_utc(state.resets_at):
            state = await self.quota.current_state(account, window, at)
        return state

    async def _book(self, account: SupplierAccount, charge: SupplierRunCharge, *, target: Decimal, kind: str,
                    source_ref: str, at: datetime, basis: Optional[str], estimate: bool, flag: str, state_name: str,
                    snapshot: Optional[dict] = None, details: Optional[dict] = None) -> None:
        """Book ``target`` as the run's total: one ledger entry of the difference to what was booked before."""
        target = _amount(target)
        state = await self.db.get(SupplierQuotaWindowState, charge.window_state_id) if charge.window_state_id else None
        if state is None:
            window = await self.quota._window(account, API_WINDOW)
            state = await self._state_at(account, window, at)
        delta = target - charge.booked_total
        record = {"previous_total": charge.booked_total, "total": target, "basis": basis, "flag": flag,
                  **(details or {})}
        if state is not None:
            used = state.used + delta
            if used < 0:
                record["clamped_at_zero"] = True
                used = ZERO
            state.used = _amount(used)
            state.revision += 1
            entry = self.quota._entry(account, kind, delta, state=state, used_after=state.used, source_ref=source_ref,
                                      actor_id=charge.actor_id, run_id=charge.run_id, details=record)
            entry.catalog_entry_id = charge.catalog_entry_id
            entry.estimate = estimate
            entry.price_snapshot = _json(snapshot) if snapshot is not None else None
            charge.window_state_id = state.id
        charge.booked_total = target
        charge.basis, charge.estimate, charge.flag, charge.state = basis, estimate, flag, state_name
        charge.estimate_open = False
        charge.revision += 1

    async def convert(self, account: SupplierAccount, report, catalog_entry_id: Optional[int],
                      started_on: Optional[date] = None) -> Conversion:
        """Reported cost in the account currency, then the linked card's list prices, then the report's pricing basis.

        ``started_on`` is the run's start date: a card price that ended before it is not used.
        """
        from app.services.execution_usage_service import estimate_cost

        reasons: list[str] = []
        if report.reported_cost is not None:
            if report.currency == account.currency:
                return self._bounded(Conversion(report.reported_cost, "reported_cost", False))
            reasons.append("reported_cost_currency_mismatch")
        card, why = await linked_model_card(self.db, catalog_entry_id)
        if card is not None:
            amount, snapshot, why = card_estimate(card, report.quantities, account.currency, started_on)
            if amount is not None:
                return self._bounded(Conversion(amount, "card_estimate", True, snapshot, reasons))
        reasons.append(why)
        basis = report.pricing_basis
        if basis is not None:
            if basis.currency != account.currency:
                reasons.append("pricing_basis_currency_mismatch")
            else:
                amount = estimate_cost(report)
                if amount is not None:
                    snapshot = {"source": "pricing_basis", "pricing_basis": basis.model_dump(mode="json")}
                    return self._bounded(Conversion(amount, "pricing_basis", True, snapshot, reasons))
                reasons.append("pricing_basis_quantity_unknown")
        else:
            reasons.append("pricing_basis_missing")
        return Conversion(None, reasons=reasons)

    @staticmethod
    def _bounded(conversion: Conversion) -> Conversion:
        if conversion.amount is not None and conversion.amount > MAX_CHARGE:
            return Conversion(None, reasons=[*conversion.reasons, "amount_out_of_range"])
        return conversion

    # ------------------------------------------------------------------ hooks
    @staticmethod
    def _account_at_run_start(actor: Optional[AgentActor], run: AgentRun) -> Optional[int]:
        if run.quota_mode == "free_local" or actor is None or (
            actor.supplier_account_assigned_at is not None and as_utc(run.started_at) < actor.supplier_account_assigned_at
        ):
            return None
        return actor.supplier_account_id

    async def on_run_started(self, run: AgentRun) -> None:
        """Start the run's charge: its estimate (subscription) or reservation (API) counts from now.

        The run is refused, and its transaction rolled back, when its account
        holds dispatch (subscription) or its allocation or total cannot take
        the smallest reservation (API).
        """
        from app.services.execution_usage_service import run_identity
        from app.services.supplier_limit_service import SupplierLimitService
        from app.services.quota_coverage import require_coverage

        await self.db.flush()
        if run.quota_mode is not None:
            return
        # A self-report alone must never exempt a mixed account from a paid reservation.
        decision = await require_coverage(self.db, run.actor_id, run.model_binding_id)
        with internal_authority(self.db):
            run.quota_mode = decision.mode
            await self.db.flush()
            if decision.account_id is None:
                return
            account = await self.db.get(SupplierAccount, decision.account_id)
            now = utc_now()
            limits = SupplierLimitService(self.db, self.quota)
            created = False
            if await self._charge(account.id, run_identity(run)) is None:
                # Book what is due first, so the check sees every finished run as spent.
                await self._sweep(account, now)
                # The weight-based expected charge, capped by what the allocation and the total have left.
                expected, basis = await self.expected_charge(account, run, await self._catalog_entry_id(run))
                expected, sized = await limits.reserve(account, run.actor_id, expected, now=now,
                                                       catalog_key=decision.catalog_key)
                _, created = await self._ensure_charge(account, run, expected=expected,
                                                       details={**basis, **({"reservation": sized} if sized else {})})
            if created:
                await self.refresh_estimates(account, at=now, cause=f"run_started:{run.id}", actor_id=run.actor_id,
                                             mark_estimated=True)
            await self._sweep(account, now)
            await limits.after_change(account, now=now)
            await self.db.flush()

    async def on_usage_report(self, run: AgentRun, row, report) -> None:
        """Book an accepted usage report of an API run once; a later revision books only the difference."""
        from app.services.execution_usage_service import run_identity

        if run.quota_mode == "free_local":
            return
        await self.db.flush()
        with internal_authority(self.db):
            identity = run_identity(run)
            account_id = await self.db.scalar(select(SupplierRunCharge.account_id).where(
                SupplierRunCharge.run_identity == identity).order_by(SupplierRunCharge.id).limit(1))
            if account_id is None:
                actor = await self.db.get(AgentActor, run.actor_id)
                account_id = self._account_at_run_start(actor, run)
            if account_id is None:
                return
            account = await lock_supplier_account(self.db, account_id)
            if account.kind != "api":
                # Subscriptions are measured by the agent; reported cost is not their quota.
                return
            charge = await self._charge(account.id, identity)
            if charge is None:
                if account.state != "active":
                    return
                charge, _ = await self._ensure_charge(account, run)
            now = utc_now()
            if charge.last_sequence is not None and row.sequence <= charge.last_sequence:
                return
            await self._book_report(account, charge, run, row, report)
            await self.refresh_estimates(account, at=now, cause=f"usage_report:{identity}:{row.sequence}",
                                         actor_id=run.actor_id)
            await self._sweep(account, now)
            await self._after_change(account, now)
            await self.db.flush()

    async def _after_change(self, account: SupplierAccount, now: datetime) -> None:
        from app.services.supplier_limit_service import SupplierLimitService

        await SupplierLimitService(self.db, self.quota).after_change(account, now=now)

    async def _book_report(self, account: SupplierAccount, charge: SupplierRunCharge, run: AgentRun, row,
                           report) -> None:
        sequence = row.sequence
        details: dict[str, Any] = {"sequence": sequence, "report_id": report.report_id, "coverage": report.coverage,
                                   "provenance": report.provenance}
        at = as_utc(report.interval_end)
        if run.ended_at is not None:
            charge.run_ended_at = as_utc(run.ended_at)
        if report.provenance == "simulated":
            # A simulated run is never charged; anything booked before is reversed.
            target, basis, estimate, flag, conversion = ZERO, "simulated", False, "none", Conversion(ZERO)
        else:
            conversion = Conversion(None, reasons=["coverage_unavailable"]) if report.coverage == "unavailable" \
                else await self.convert(account, report, charge.catalog_entry_id,
                                        as_utc(run.started_at).date() if run.started_at else None)
            details["conversion_reasons"] = [reason for reason in conversion.reasons if reason]
            if conversion.amount is None:
                target, basis, estimate = charge.expected_amount, "provisional", True
                flag = "unreported" if report.coverage == "unavailable" else "unconvertible"
            elif report.coverage == "partial":
                target = max(_amount(conversion.amount), charge.expected_amount)
                basis, estimate, flag = conversion.basis, True, "partial"
                details["converted"] = conversion.amount
            else:
                target, basis, estimate, flag = conversion.amount, conversion.basis, conversion.estimate, "none"
        provisional = basis == "provisional"
        if charge.basis is None:
            kind = "unreported_provisional" if provisional else "run_usage"
        elif charge.state == "provisional" and not provisional:
            kind = "late_report_adjustment"
        else:
            kind = "report_correction"
        charge.last_sequence = sequence
        if basis == "simulated" and charge.basis is None:
            charge.basis, charge.state, charge.estimate_open, charge.flag = "simulated", "settled", False, "none"
            charge.revision += 1
            return
        await self._book(account, charge, target=target, kind=kind, source_ref=f"{charge.run_identity}:{sequence}",
                         at=at, basis=basis, estimate=estimate, flag=flag,
                         state_name="provisional" if provisional else "settled",
                         snapshot=conversion.price_snapshot, details=details)
        if not provisional:
            # A settled report is a cost-per-hour sample of the run's model.
            from app.services.supplier_capacity_service import SupplierCapacityService
            await SupplierCapacityService(self.db, self.quota).refresh_weight(account, charge.catalog_entry_id)

    async def after_measurement(self, account: SupplierAccount, actor_id: int, observed_at: datetime,
                                entry: Optional[SupplierQuotaLedgerEntry], *, agent: bool = True) -> None:
        """Link runs to a measurement, close the estimates it replaces and re-add those still running.

        ``entry`` is the weekly window's observation when it set the state (not
        a replay or an older measurement); only then are estimates replaced.
        """
        await self.db.flush()
        now = utc_now()
        with internal_authority(self.db):
            if agent:
                actor = await self.db.get(AgentActor, actor_id)
                # Recover estimates only for runs that belong to this assignment and have no charge.
                running = (await self.db.scalars(select(AgentRun).where(
                    AgentRun.actor_id == actor_id, AgentRun.status == "running",
                    ~select(SupplierRunCharge.id).where(SupplierRunCharge.run_id == AgentRun.id).exists(),
                ))).all()
                for run in running:
                    if self._account_at_run_start(actor, run) == account.id:
                        await self._ensure_charge(account, run)
            if account.kind == "subscription" and (entry is not None or not agent):
                await self._replace_estimates(account, observed_at, entry if agent else None)
            await self.refresh_estimates(account, at=now, cause=f"measurement:{actor_id}:{observed_at.isoformat()}",
                                         actor_id=actor_id)
            await self._sweep(account, now)
            await self._after_change(account, now)
            await self.db.flush()

    async def _replace_estimates(self, account: SupplierAccount, observed_at: datetime,
                                 entry: Optional[SupplierQuotaLedgerEntry]) -> None:
        rows = (await self.db.execute(
            select(SupplierRunCharge, AgentRun).outerjoin(AgentRun, AgentRun.id == SupplierRunCharge.run_id)
            .where(SupplierRunCharge.account_id == account.id, SupplierRunCharge.estimate_open.is_(True))
            .order_by(SupplierRunCharge.id).limit(500))).all()
        for charge, run in rows:
            # Record every end first, so overlap checks of weight samples see all of them.
            if charge.run_ended_at is None and run is not None and run.ended_at is not None:
                charge.run_ended_at = as_utc(run.ended_at)
        await self.db.flush()
        for charge, run in rows:
            ended_at = charge.run_ended_at
            if run is not None and run.ended_at is None:
                # Still running: a measurement at its start is the one before it.
                if entry is not None and observed_at <= as_utc(charge.run_started_at) + MEASUREMENT_GRACE:
                    charge.measured_before_entry_id = entry.id
                    charge.revision += 1
                continue
            if ended_at is not None and ended_at > observed_at + MEASUREMENT_GRACE:
                continue
            charge.estimate_open = False
            charge.revision += 1
            on_time = entry is not None and ended_at is not None and observed_at <= ended_at + REPORT_WAIT \
                and charge.state == "open"
            if on_time:
                charge.measured_after_entry_id = entry.id
                charge.basis, charge.state, charge.flag = "measured", "settled", "none"
                before = await self.db.get(SupplierQuotaLedgerEntry, charge.measured_before_entry_id) \
                    if charge.measured_before_entry_id else None
                reason = await self._measurement_exclusion(charge, before, entry)
                # The account already reflects the meter. Keep attribution separate from settlement.
                charge.details = {**(charge.details or {}), "weight_sample": None,
                                  "weight_sample_skipped": reason or "attribution_required"}
                charge.booked_total, charge.estimate = charge.expected_amount, True
            else:
                charge.basis, charge.state, charge.estimate = "provisional", "settled", True
                charge.booked_total = charge.expected_amount
                charge.flag = "unmeasured"

    async def _measurement_exclusion(self, charge: SupplierRunCharge, before, after) -> str | None:
        """A usable pair is necessary, never sufficient, for attributing account consumption."""
        if before is None:
            return "no_measurement_before"
        start, end = _observed_at(before), _observed_at(after)
        if start < as_utc(charge.run_started_at) - REPORT_WAIT:
            return "measurement_before_stale"
        if before.window_state_id != after.window_state_id or not before.window_state_id:
            return "window_reset_between"
        if charge.catalog_entry_id is None:
            return "catalog_entry_unknown"
        if (as_utc(charge.run_ended_at) - as_utc(charge.run_started_at)).total_seconds() < MIN_SAMPLE_HOURS * 3600:
            return "run_too_short"
        if start >= end or before.used_after is None or after.used_after is None:
            return "measurement_interval_invalid"
        if after.used_after < before.used_after:
            return "usage_decreased"
        if await self.db.scalar(select(SupplierRunCharge.id).where(
                SupplierRunCharge.account_id == charge.account_id, SupplierRunCharge.id != charge.id,
                SupplierRunCharge.run_started_at < end,
                or_(SupplierRunCharge.run_ended_at.is_(None), SupplierRunCharge.run_ended_at > start)).limit(1)):
            return "overlapping_runs"
        if before.actor_id != charge.actor_id or after.actor_id != charge.actor_id:
            return "different_observer"
        if await self.db.scalar(select(SupplierQuotaLedgerEntry.id).where(
                SupplierQuotaLedgerEntry.account_id == charge.account_id,
                SupplierQuotaLedgerEntry.window_state_id == after.window_state_id,
                SupplierQuotaLedgerEntry.id.between(before.id + 1, after.id - 1),
                SupplierQuotaLedgerEntry.kind.in_(("observation", "correction")),
                or_(SupplierQuotaLedgerEntry.actor_id.is_(None),
                    SupplierQuotaLedgerEntry.actor_id != charge.actor_id)).limit(1)):
            return "other_account_activity"
        return None

    async def _session_exclusion(self, charge, run, before, after, data: SupplierRunAttribution) -> str | None:
        if data.planner_sessions or data.reviewer_sessions or data.other_sessions:
            return "mixed_sessions"
        if run.status != "succeeded":
            return "incomplete_run"
        if data.coverage != "complete" or not data.worker_sessions or not run.harness_kind or not run.harness_session_id:
            return "missing_session_coverage"
        if (run.model_trust_state != "matched" or not data.observed_model
                or data.observed_model != run.configured_model_alias
                or data.observed_model != charge.details.get("configured_model_alias")):
            return "model_unverified"
        sessions = await self.db.scalar(select(func.count()).select_from(AgentHarnessSession).where(
            AgentHarnessSession.run_id == run.id))
        if data.worker_sessions != 1 + sessions:
            return "session_count_mismatch"
        start, end = _observed_at(before), _observed_at(after)
        # A reviewer may have declared an assignment session without starting a charged execution.
        other = await self.db.scalar(select(AgentHarnessSession.id)
            .join(AgentActor, AgentActor.id == AgentHarnessSession.actor_id)
            .where(AgentActor.supplier_account_id == charge.account_id,
                   AgentHarnessSession.created_at >= start, AgentHarnessSession.created_at < end,
                   or_(AgentHarnessSession.run_id.is_(None), AgentHarnessSession.run_id != run.id)).limit(1))
        if other is not None:
            return "other_account_activity"
        seconds = Decimal(str((end - start).total_seconds()))
        overlap = min(end, as_utc(run.ended_at)) - max(start, as_utc(run.started_at))
        if (abs(seconds - data.active_seconds - data.waiting_seconds) > 1
                or data.active_seconds > Decimal(str(overlap.total_seconds())) + 1):
            return "unaccounted_time"
        if data.active_seconds < MIN_SAMPLE_HOURS * 3600:
            return "insufficient_active_time"
        return None

    @atomic_command
    async def record_attribution(self, account_id: int, run_id: int, data: SupplierRunAttribution):
        """A trusted host reports the complete interval separately from the worker's own meter report."""
        require_admin(self.quota._authority)
        account = await lock_supplier_account(self.db, account_id)
        with internal_authority(self.db):
            charge = await self.db.scalar(select(SupplierRunCharge).where(
                SupplierRunCharge.account_id == account.id, SupplierRunCharge.run_id == run_id))
            if account.kind != "subscription" or not charge:
                raise LookupError("Subscription run not found")
            if (charge.state != "settled" or charge.basis != "measured" or charge.actor_id != data.actor_id
                    or charge.measured_before_entry_id != data.before_entry_id
                    or charge.measured_after_entry_id != data.after_entry_id):
                raise SupplierQuotaError("supplier_interval_changed", "Check the settled run and its meter pair.", 409)
            evidence = _json(data.model_dump())
            previous = charge.details.get("session_evidence")
            if previous is not None:
                if previous == evidence:
                    return charge.details["subscription_training"]
                raise SupplierQuotaError("supplier_attribution_conflict", "This run already has an activity report.", 409)
            run = await self.db.get(AgentRun, run_id)
            before = await self.db.get(SupplierQuotaLedgerEntry, data.before_entry_id)
            after = await self.db.get(SupplierQuotaLedgerEntry, data.after_entry_id)
            if (not run or run.actor_id != charge.actor_id or not run.ended_at or not before or not after
                    or before.used_after is None or after.used_after is None
                    or any(row.account_id != account.id or row.kind != "observation" for row in (before, after))):
                raise SupplierQuotaError("supplier_interval_changed", "Check the run and its observations.", 409)
            reason = await self._measurement_exclusion(charge, before, after)
            if not reason and account.harness and account.harness != run.harness_kind:
                reason = "harness_unverified" if run.harness_kind else "missing_session_coverage"
            if not reason:
                reason = await self._session_exclusion(charge, run, before, after, data)
            hours = _amount(data.active_seconds / 3600)
            delta = _amount(after.used_after - before.used_after)
            receipt = _json(dict(run_id=run_id, eligible=reason is None, reason=reason,
                                 active_hours=hours, delta=delta, resolution_percent=data.resolution_percent))
            details = {**charge.details, "session_evidence": evidence, "subscription_training": receipt,
                       "weight_sample_skipped": reason}
            if not reason:
                # A flat display still contributes exposure and uncertainty, never an exact zero rate.
                if delta > 0:
                    sample = _amount(delta / hours)
                    details["weight_sample"] = format(sample, "f")
                    historical = await self.db.scalar(select(SupplierWeightSample.id).where(
                        SupplierWeightSample.run_charge_id == charge.id))
                    if historical is None:
                        self.db.add(SupplierWeightSample(
                            account_id=account.id, catalog_entry_id=charge.catalog_entry_id, run_charge_id=charge.id,
                            run_id=run_id, window_key=SUBSCRIPTION_WINDOW, used_before=before.used_after,
                            used_after=after.used_after, run_hours=hours, sample=sample))
                        charge.booked_total, charge.estimate = delta, False
                else:
                    details["weight_sample_skipped"] = "below_resolution"
            charge.details = details
            charge.revision += 1
            self.quota._entry(account, "configuration", run_id=run_id, reason="Review subscription run activity",
                              details={"action": "run_attribution", "evidence": evidence, "training": receipt})
            await self.db.flush()
            if not reason:
                from app.services.supplier_capacity_service import SupplierCapacityService
                await SupplierCapacityService(self.db, self.quota).refresh_weight(account, charge.catalog_entry_id)
            return receipt

    # ------------------------------------------------------------------ lazy sweep
    async def _sweep(self, account: SupplierAccount, now: datetime) -> int:
        """Flag runs that ended over 30 minutes ago without a measurement or usable report."""
        rows = (await self.db.execute(
            select(SupplierRunCharge, AgentRun).join(AgentRun, AgentRun.id == SupplierRunCharge.run_id)
            .where(SupplierRunCharge.account_id == account.id, SupplierRunCharge.state == "open",
                   AgentRun.ended_at.is_not(None), AgentRun.ended_at <= now - REPORT_WAIT)
            .order_by(SupplierRunCharge.id).limit(SWEEP_BATCH))).all()
        for charge, run in rows:
            charge.run_ended_at = as_utc(run.ended_at)
            if account.kind == "subscription":
                # The estimate stays until the next measurement replaces it.
                charge.basis, charge.state, charge.flag, charge.estimate = "provisional", "provisional", "unmeasured", True
                charge.booked_total = charge.expected_amount
                charge.revision += 1
            else:
                await self._book(account, charge, target=charge.expected_amount, kind="unreported_provisional",
                                 source_ref=f"{charge.run_identity}:unreported", at=as_utc(run.ended_at),
                                 basis="provisional", estimate=True, flag="unreported", state_name="provisional",
                                 details={"reason": "no_usage_report"})
        if rows and account.kind == "api":
            await self.refresh_estimates(account, at=now, cause="unreported_sweep")
        return len(rows)

    async def sweep(self, account_id: int) -> None:
        await self.db.flush()
        with internal_authority(self.db):
            account = await lock_supplier_account(self.db, account_id)
            now = utc_now()
            if await self._sweep(account, now):
                await self._after_change(account, now)
            await self.db.flush()

    # ------------------------------------------------------------------ reads
    async def flag_counts(self, account_id: int, now: datetime) -> dict[str, int]:
        rows = (await self.db.execute(
            select(SupplierRunCharge.flag, func.count()).where(
                SupplierRunCharge.account_id == account_id, SupplierRunCharge.flag != "none",
                SupplierRunCharge.run_started_at >= now - RECENT_FLAGS)
            .group_by(SupplierRunCharge.flag))).all()
        return {flag: count for flag, count in rows}

    async def list_runs(self, account_id: int, *, access: str = FULL, before_id: Optional[int] = None,
                        limit: int = 50, flag: Optional[str] = None) -> dict[str, Any]:
        """Run charges of an account, newest first, after sweeping runs that are due."""
        if access == PERCENT:
            raise AuthorityError("run_charges_read_not_permitted",
                                 "Run charges are visible to operators and PM agents.")
        with internal_authority(self.db):
            await self.quota._account(account_id)
        await self.sweep(account_id)
        with internal_authority(self.db):
            query = (select(SupplierRunCharge, AgentModelCatalogEntry.key)
                     .outerjoin(AgentModelCatalogEntry, AgentModelCatalogEntry.id == SupplierRunCharge.catalog_entry_id)
                     .where(SupplierRunCharge.account_id == account_id))
            if before_id is not None:
                query = query.where(SupplierRunCharge.id < before_id)
            if flag is not None:
                query = query.where(SupplierRunCharge.flag == flag)
            rows = (await self.db.execute(query.order_by(SupplierRunCharge.id.desc()).limit(limit + 1))).all()
            entry_ids = {entry_id for charge, _ in rows[:limit]
                         for entry_id in (charge.measured_before_entry_id, charge.measured_after_entry_id) if entry_id}
            entries = {entry.id: entry for entry in (await self.db.scalars(select(SupplierQuotaLedgerEntry).where(
                SupplierQuotaLedgerEntry.id.in_(entry_ids)))).all()} if entry_ids else {}
            samples = {sample.run_charge_id: sample for sample in (await self.db.scalars(
                select(SupplierWeightSample).where(SupplierWeightSample.run_charge_id.in_(
                    [charge.id for charge, _ in rows[:limit]])))).all()} if rows else {}

        def measurement(entry_id):
            entry = entries.get(entry_id)
            if entry is None:
                return None
            return {"ledger_entry_id": entry.id, "observed_at": _observed_at(entry), "used_percent": entry.used_after}

        items = []
        for charge, catalog_key in rows[:limit]:
            sample = samples.get(charge.id)
            details = charge.details or {}
            if sample and not details.get("subscription_training"):
                details = {**details, "weight_sample_skipped": "historical_attribution_missing"}
            items.append({
                "id": charge.id, "account_id": charge.account_id, "run_id": charge.run_id,
                "run_identity": charge.run_identity, "actor_id": charge.actor_id, "catalog_key": catalog_key,
                "configured_model_alias": (charge.details or {}).get("configured_model_alias"),
                "effort": (charge.details or {}).get("effort"),
                "run_started_at": charge.run_started_at, "run_ended_at": charge.run_ended_at,
                "state": charge.state, "basis": charge.basis, "flag": charge.flag, "estimate": charge.estimate,
                "estimate_open": charge.estimate_open, "expected_amount": charge.expected_amount,
                "booked_total": charge.booked_total, "last_sequence": charge.last_sequence,
                "window_state_id": charge.window_state_id,
                "measured_before": measurement(charge.measured_before_entry_id),
                "measured_after": measurement(charge.measured_after_entry_id),
                "weight_sample": None if sample is None else {
                    "window_key": sample.window_key, "used_before": sample.used_before,
                    "used_after": sample.used_after, "run_hours": sample.run_hours, "sample": sample.sample},
                "details": details, "revision": charge.revision,
                "created_at": charge.created_at, "updated_at": charge.updated_at,
            })
        has_more = len(rows) > limit
        return {"items": items, "has_more": has_more, "next_before_id": items[-1]["id"] if has_more else None,
                "limit": limit}
