"""Bounds and evidence requirements for learning a subscription consumption rate."""

from decimal import Decimal

from app.services.subscription_learning import Interval, estimate
from app.services.supplier_capacity_service import median


def interval(hours, delta, step="1"):
    return Interval(Decimal(hours), Decimal(delta), Decimal(step))


def test_rounded_readings_do_not_double_the_planning_rate_on_one_more_tick():
    # The first six and all seven previously yielded very different medians.
    rates = list(map(Decimal, ("0", "0", "2.260382", "0", "2.093631", "0.981633", "1.124899")))
    assert median(rates[:6]) == Decimal("0.490816")
    assert median(rates) == Decimal("0.981633")
    hours = ("0.108199", "0.173143", "0.884806", "0.345469", "0.477639", "2.037421", "0.888968")
    readings = [interval(duration, tick) for duration, tick in zip(hours, (0, 0, 2, 0, 1, 2, 1), strict=True)]
    for size in (6, 7):
        result = estimate(readings[:size])
        assert result.rate is None and result.confidence == "coarse"
        assert result.censored == 3 and result.count == size
        assert result.lower == 0 < result.upper


def test_small_real_changes_can_be_learned_when_the_meter_can_resolve_them():
    flat = estimate([interval(1, 0)] * 4)
    assert flat.rate is None and flat.lower == 0 and flat.upper == 1
    assert estimate([interval(1, "0.03", "0.01")] * 5).rate is None
    precise = estimate([interval(1, "0.04", "0.01")] * 5)
    assert precise.rate == Decimal("0.04")
    assert (precise.lower, precise.upper) == (Decimal("0.03"), Decimal("0.05"))
    assert estimate([interval("0.1", "1", "0.01")] * 3).confidence == "insufficient"


def test_exposure_includes_flat_intervals_and_limits_the_influence_of_one_run():
    data = [interval(3, 6), interval(2, 4), interval(4, 8), interval("0.25", 0)]
    with_flat = estimate(data)
    assert with_flat.rate == Decimal("1.945946") and with_flat.censored == 1
    outlier = estimate([interval(2, 4)] * 5 + [interval("0.1", 25)])
    assert outlier.rate is None and outlier.confidence == "variable"
    assert estimate([interval(2, 8)] * 10).rate == 4
