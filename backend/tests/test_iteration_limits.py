"""Observe supplier transitions independently of network, account and calendar."""
from datetime import datetime, timedelta, timezone
from copy import deepcopy
import json

import pytest

from app.cli.iteration_ci import Hold
from app.cli.iteration_limits import SubscriptionGate, RunCheckpoint, sample
from app.cli.iteration_throttle import ReadThrottle, cooldown, github_throttle, retry_deadline

NOW = datetime(2026, 3, 28, 12, 0, tzinfo=timezone.utc)
DAY = timedelta(days=1)


def snapshot(used=0, reset=NOW + 7 * DAY, short=None):
    meter = {"limitId": "codex", "primary": short, "secondary": {
        "usedPercent": used, "windowDurationMins": 10080, "resetsAt": int(reset.timestamp())}}
    return {"rateLimits": meter, "rateLimitsByLimitId": {"codex": deepcopy(meter)}}


class Server:
    def __init__(self, path):
        self.path = path
        self.data = {"account_id": 4, "actor_id": 5, "account_kind": "subscription", "quota_unit": "percent",
                     "windows": [{"key": "weekly", "limit": "100", "used": "34", "estimated": "1.75",
                                  "reserved": "0", "remaining": "64.25", "source": "measured",
                                  "observed_at": (NOW - DAY).isoformat(), "stale": False, "reset_pending": False,
                                  "resets_at": (NOW + 4 * DAY).isoformat()}]}
        self.binding = {"actor_id": 5, "account_id": 4, "status": "set"}
        self.writes = []
        self.snap = snapshot()
        self.now = NOW

    def record(self, payload):
        self.writes.append(deepcopy(payload))
        w, = payload["windows"]
        self.data["windows"][0].update(used=str(w["used_percent"]), resets_at=w["resets_at"],
                                       observed_at=payload["observed_at"], remaining=str(98.25 - w["used_percent"]),
                                       stale=False, reset_pending=False, source="measured")
        self.binding["session_limited_until"] = payload.get("session_limited_until")
        return {"actor_id": 5, "quota_recorded": True}

    def gate(self):
        return SubscriptionGate(5, 4, self.path, lambda: deepcopy(self.data), lambda: deepcopy(self.binding),
                                self.record, lambda: self.snap, lambda: self.now, self.ledger)

    def ledger(self):
        return [{"kind": "observation", "actor_id": 5, "account_id": 4, "window_key": "weekly",
                 "details": {**p["windows"][0], "observed_at": p["observed_at"]}} for p in self.writes]


@pytest.fixture
def server(tmp_path):
    return Server(tmp_path / "observer.json")


def test_confirmed_early_reset_preserves_open_estimate(server):
    with pytest.raises(Hold, match="Refresh usage"):
        server.gate().check(report=False)
    assert not server.writes
    result = server.gate().check(report=True)
    assert result["rollover"] and result["refresh_decision"]
    assert result["windows"]["weekly"]["remaining"] == "98.25"
    assert not server.gate().check(report=True)["refresh_decision"]
    assert len(server.writes) == 1
    server.now += timedelta(minutes=5)
    server.gate().check(report=True, boundary=True)
    assert len(server.writes) == 2


def test_lazy_reset_needs_actual_report(server):
    server.data["windows"][0].update(reset_pending=True, source="window_reset", used="0", observed_at=None)
    server.snap = snapshot(2)
    assert server.gate().check(report=True)["windows"]["weekly"]["used"] == "2"


@pytest.mark.parametrize("days", [4, 4.5])
def test_lower_usage_in_the_same_window_needs_a_second_agreeing_reading(server, days):
    lower = snapshot(1, NOW + days * DAY)
    for second in (snapshot(0, NOW + days * DAY), snapshot(1, NOW + 5 * DAY)):
        gate = server.gate()
        gate.read = iter([lower, second]).__next__
        with pytest.raises(Hold, match="Inconsistent"):
            gate.check(report=True)
    server.snap = lower
    with pytest.raises(Hold, match="Refresh usage"):
        server.gate().check(report=False)
    assert not server.writes
    gate = server.gate()
    gate.read = iter([lower, snapshot(2, NOW + days * DAY)]).__next__
    result = gate.check(report=True)
    assert result["refresh_decision"] and result["rollover"] == (days != 4)
    assert [w["used_percent"] for w in server.writes[0]["windows"]] == [2]


@pytest.mark.parametrize(("row", "used", "state"), [
    ({}, 34, "synchronized"),
    ({}, 35, "unsynchronized"),
    ({"stale": True}, 34, "unsynchronized"),
    ({"observed_at": (NOW + DAY).isoformat()}, 35, "superseded"),
    ({"observed_at": None, "used": None, "remaining": None}, 35, "unavailable"),
    ({"source": "window_reset", "reset_pending": True, "used": "0"}, 35, "unavailable"),
])
def test_a_check_shows_the_recorded_figures_beside_the_live_ones(server, row, used, state):
    server.data["windows"][0].update(row)
    server.snap = snapshot(used, NOW + 4 * DAY)
    gate = server.gate()
    try:
        gate.check(report=False)
    except Hold:
        assert state != "synchronized"
    window, = gate.comparison["windows"]
    assert (window["key"], window["state"], gate.comparison["synchronized"]) == (
        "weekly", state, state == "synchronized")
    # Both remainders leave out the 1.75 points kept for running work.
    assert (window["observed"]["used"], window["observed"]["remaining"]) == (str(used), str(98.25 - used))
    if row.get("used", "34") == "34":
        assert (window["recorded"]["used"], window["recorded"]["remaining"]) == ("34", "64.25")
    assert not server.writes and not server.path.exists()


def test_an_unlikely_weekly_reading_is_named_and_not_asked_for_twice(server):
    """Less use and a reset within a session's reach: the server would not count it, so nothing is sent."""
    reads = []
    server.snap = snapshot(10, NOW + timedelta(hours=6))
    for report in (False, True):
        gate = server.gate()
        gate.read = lambda: reads.append(1) or server.snap
        with pytest.raises(Hold, match="possible_session_window.*check again after its reset, or have an admin"):
            gate.check(report=report)
        assert gate.comparison["windows"][0]["state"] == "superseded"
    assert len(reads) == 2 and not server.writes and not server.path.exists()


@pytest.mark.parametrize("observation, held", [
    ({"state": "current"}, False),
    ({"state": "exhausted", "reason": "supplier_quota_exhausted", "expires_at": "2026-03-30T00:00:00Z"}, True)])
def test_a_server_hold_leaves_no_headroom(server, observation, held):
    server.snap = snapshot(34, NOW + 4 * DAY)
    server.data["observation"] = observation
    if held:
        with pytest.raises(Hold, match="no work before 2026-03-30T00:00:00Z: supplier_quota_exhausted"):
            server.gate().check(report=False)
    else:
        assert server.gate().check(report=False)["windows"]


def test_changing_boundary_and_competing_observations_hold(server):
    gate = server.gate()
    gate.read = iter([snapshot(), snapshot(reset=NOW + 6 * DAY)]).__next__
    with pytest.raises(Hold, match="Inconsistent"):
        gate.check(report=True)
    gate = server.gate()
    gate.capacity = iter([deepcopy(server.data), {**server.data, "actor_id": 6}]).__next__
    with pytest.raises(Hold, match="changed"):
        gate.check(report=True)
    server.data["windows"][0]["observed_at"] = (NOW + DAY).isoformat()
    with pytest.raises(Hold, match="Newer"):
        server.gate().check(report=True)
    assert not server.writes


def test_ambiguous_named_or_missing_buckets_fail_closed():
    snap = snapshot()
    snap["rateLimitsByLimitId"]["codex"]["secondary"]["usedPercent"] = 2
    with pytest.raises(Hold):
        sample(snap, NOW, {"codex": "weekly"})
    snap = snapshot()
    snap["rateLimitsByLimitId"]["extra"] = dict(snap["rateLimits"], limitId="extra")
    with pytest.raises(Hold, match="Unmapped"):
        sample(snap, NOW, {"codex": "weekly"})
    names = {"codex": "weekly", "extra": "weekly-model"}
    assert len(sample(snap, NOW, names).payload()["windows"]) == 2
    with pytest.raises(Hold):
        sample(snapshot(), NOW, names)
    for invalid in [snapshot(101), snapshot(True), snapshot(reset=NOW)]:
        with pytest.raises(Hold):
            sample(invalid, NOW, {"codex": "weekly"})


@pytest.mark.parametrize("committed", [True, False])
def test_unknown_post_outcome_reuses_exact_reading(server, committed):
    gate = server.gate()

    def lost(payload):
        if committed:
            server.record(payload)
        raise TimeoutError

    gate.measure = lost
    with pytest.raises(TimeoutError):
        gate.check(report=True)
    server.now += timedelta(minutes=2)
    with pytest.raises(Hold, match="Refresh the work decision"):
        server.gate().check(report=True)
    assert len(server.writes) == 1 and server.writes[0]["observed_at"] == NOW.isoformat()
    assert not server.gate().check(report=True)["refresh_decision"]


def test_short_session_stop_and_weekly_refusal_are_distinct(server):
    stop = NOW + timedelta(hours=2)
    server.snap = snapshot(short={"windowDurationMins": 300, "usedPercent": 100, "resetsAt": int(stop.timestamp())})
    with pytest.raises(Hold, match="limit reached"):
        server.gate().check(report=True)
    assert server.writes[0]["session_limited_until"] == stop.isoformat()
    assert [w["key"] for w in server.writes[0]["windows"]] == ["weekly"]
    with pytest.raises(Hold, match="paused"):
        server.gate().check(report=True)
    server.now = stop
    server.snap = snapshot(100)
    with pytest.raises(Hold, match="limit reached"):
        server.gate().check(report=True)
    assert "session_limited_until" not in server.writes[-1]
    assert json.loads(server.path.read_text())["wake_at"] == (NOW + 7 * DAY).isoformat()


def test_resuming_never_replays_publication_or_adopts_another_claim(server, tmp_path):
    path = tmp_path / "interruption.json"
    saved = RunCheckpoint(5, 6, 7, 8, 1, 4, 3, "a" * 40)
    saved.save(path, server.gate(), operation="publish")
    status = {"actor": {"id": 5}, "state": "resume", "server_time": NOW.isoformat(), "current": {
        "task": {"id": 6, "version": 4, "brief_revision": 3, "status": "active"},
        "assignment": {"id": 7, "actor_id": 5, "state": "accepted"},
        "run": {"id": 8, "actor_id": 5, "task_id": 6, "assignment_id": 7, "status": "running"},
        "claim": {"actor_id": 5, "claim_generation": 1, "claim_expires_at": (NOW + DAY).isoformat(), "claim_id": "private"}}}
    assert saved.resume(path, server.gate(), lambda: {"state": "no_work"}) == "reconcile_delivery"
    assert not server.writes
    path = tmp_path / "work.json"
    saved.save(path, server.gate(), operation="work")
    assert saved.resume(path, server.gate(), lambda: status) == "resume_work"
    assert "private" not in path.read_text()
    for part, field, value in [("claim", "claim_generation", 2), ("claim", "claim_expires_at", NOW.isoformat()),
                                ("task", "version", 5), ("assignment", "id", 9), ("run", "actor_id", 9)]:
        other = deepcopy(status)
        other["current"][part][field] = value
        with pytest.raises(Hold, match="PM recovery"):
            saved.resume(path, server.gate(), lambda: other)


def test_retry_headers_and_capped_probe_count():
    assert retry_deadline({"Retry-After": "30", "X-RateLimit-Reset": "200",
                           "X-RateLimit-Remaining": "0"}, 100) == 200
    assert retry_deadline({"retry-after": "Sun, 06 Nov 1994 08:49:37 GMT"}, 100) == 784111777
    assert github_throttle("HTTP 403 access denied") is None
    assert github_throttle("HTTP 403 secondary rate limit") is not None
    saved = {}
    for i, wait in enumerate([60, 120, 240, 480], 1):
        saved = cooldown(saved, ReadThrottle(), 100)
        assert saved == {"until": 100 + wait, "attempts": i}


def test_peer_reading_does_not_confirm_lost_post(server):
    gate = server.gate()
    gate.measure = lambda p: (_ for _ in ()).throw(TimeoutError())
    with pytest.raises(TimeoutError):
        gate.check(report=True)
    server.data["windows"][0]["observed_at"] = (NOW + DAY).isoformat()
    with pytest.raises(Hold, match="actor measurement"):
        server.gate().check(report=True)
    assert "pending" in json.loads(server.path.read_text()) and not server.writes


def test_boundary_updates_shared_quota_without_clearing_session_stop(server):
    stop = (NOW + timedelta(minutes=45)).isoformat()
    server.binding["session_limited_until"] = stop
    server.snap = snapshot(100)
    with pytest.raises(Hold, match="limit reached"):
        server.gate().check(report=True, boundary=True)
    assert server.writes[0]["windows"][0]["used_percent"] == 100
    assert server.writes[0]["session_limited_until"] == stop


def test_lost_boundary_report_while_session_limited_uses_original_payload(server):
    stop = (NOW + timedelta(hours=1)).isoformat()
    server.binding["session_limited_until"] = stop
    server.snap = snapshot(100)
    gate = server.gate()
    gate.measure = lambda p: (_ for _ in ()).throw(TimeoutError())
    with pytest.raises(TimeoutError):
        gate.check(report=True, boundary=True)
    original = json.loads(server.path.read_text())["pending"]
    server.now += timedelta(minutes=1)
    with pytest.raises(Hold, match="Refresh the work decision"):
        server.gate().check(report=True, boundary=True)
    assert server.writes == [original]
    assert server.binding["session_limited_until"] == stop
    assert server.data["windows"][0]["used"] == "100"


def test_replay_cannot_shorten_a_newer_session_limit(server):
    gate = server.gate()
    gate.measure = lambda p: (_ for _ in ()).throw(TimeoutError())
    with pytest.raises(TimeoutError):
        gate.check(report=True, boundary=True)
    server.binding["session_limited_until"] = (NOW + DAY).isoformat()
    with pytest.raises(Hold, match="actor measurement"):
        server.gate().check(report=True, boundary=True)
    assert not server.writes
