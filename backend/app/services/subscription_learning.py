"""Subscription estimates use only reviewed, isolated meter intervals.

Each rounded endpoint can differ by half a display step. Across a pair, the
difference can be off by a full step. Add these errors conservatively even
when two runs share an endpoint. This is a resolution bound, not a statistical
confidence interval. Retain flat intervals as exposure without asserting zero.
"""

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

from sqlalchemy import func, select

from app.models.agent import AgentModelCatalogEntry
from app.models.supplier_quota import SupplierRunCharge
from app.services.supplier_quota_service import ZERO, _amount

SAMPLE_WINDOW = 10
SAMPLES_REQUIRED = 3
MIN_EXPOSURE_HOURS = Decimal("1")
MAX_RELATIVE_ERROR = Decimal("0.25")


@dataclass(frozen=True)
class Interval:
    hours: Decimal
    delta: Decimal
    resolution: Decimal


@dataclass(frozen=True)
class Estimate:
    count: int = 0
    hours: Decimal = ZERO
    censored: int = 0
    lower: Decimal | None = None
    upper: Decimal | None = None
    confidence: str = "insufficient"
    rate: Decimal | None = None

    def summary(self):
        return {"confidence": self.confidence, "active_hours": self.hours, "censored_count": self.censored,
                "lower_per_hour": self.lower, "upper_per_hour": self.upper}


def estimate(intervals: list[Interval]) -> Estimate:
    """Combine the latest evidence by exposure. One interval must not decide the rate."""
    if not intervals:
        return Estimate()
    hours = sum((x.hours for x in intervals), ZERO)
    total = sum((x.delta for x in intervals), ZERO)
    error = sum((x.resolution for x in intervals), ZERO)
    rate = total / hours
    confidence = "sufficient"
    if len(intervals) < SAMPLES_REQUIRED or hours < MIN_EXPOSURE_HOURS:
        confidence = "insufficient"
    elif total <= ZERO or error > total * MAX_RELATIVE_ERROR or _amount(rate) <= ZERO:
        confidence = "coarse"
    elif any(abs((total - x.delta) / (hours - x.hours) - rate) > MAX_RELATIVE_ERROR * rate for x in intervals):
        confidence = "variable"
    return Estimate(count=len(intervals), hours=_amount(hours), censored=sum(x.delta == 0 for x in intervals),
                    lower=_amount(max(ZERO, total - error) / hours), upper=_amount((total + error) / hours),
                    confidence=confidence, rate=_amount(rate) if confidence == "sufficient" else None)


async def recent_intervals(db, accounts: set[int], catalog_entry_id: int | None = None):
    """Bounded per model and account, ordered by when the run ended, even for late reviews.

    Older samples have no verified exposure. Never fall back to their cached
    weight. The immutable account observations and original charges stay intact.
    """
    if not accounts:
        return {}
    charge, entry = SupplierRunCharge, AgentModelCatalogEntry
    identity = charge.details
    qualified = identity["subscription_training"]["eligible"].as_boolean()
    position = func.row_number().over(
        partition_by=(charge.account_id, charge.catalog_entry_id),
        order_by=(charge.run_ended_at.desc(), charge.id.desc()))
    query = select(charge.id, position.label("position")).join(
        entry, entry.id == charge.catalog_entry_id).where(
            charge.account_id.in_(accounts), charge.state == "settled", charge.basis == "measured",
            qualified.is_(True),
            identity["configured_model_alias"].as_string() == entry.configured_model_alias,
            identity["provider"].as_string() == entry.provider,
            identity["effort"].as_string() == entry.effort)
    if catalog_entry_id is not None:
        query = query.where(charge.catalog_entry_id == catalog_entry_id)
    ranked = query.subquery()
    rows = await db.execute(select(charge.account_id, charge.catalog_entry_id, charge.details)
                            .join(ranked, ranked.c.id == charge.id)
                            .where(ranked.c.position <= SAMPLE_WINDOW).order_by(ranked.c.position))
    result = defaultdict(list)
    for account_id, entry_id, details in rows:
        record = details["subscription_training"]
        result[account_id, entry_id].append(
            Interval(Decimal(record["active_hours"]), Decimal(record["delta"]), Decimal(record["resolution_percent"])))
    return result
