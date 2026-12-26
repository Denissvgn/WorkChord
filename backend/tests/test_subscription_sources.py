"""Meter events from different subscription profiles must stay isolated."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from types import SimpleNamespace

import pytest

from app.cli import iteration_publish, subscription_sources as sources
from app.cli.iteration_ci import Hold
from app.cli.iteration_limits import SubscriptionGate

NOW = datetime(2026, 8, 24, 10, tzinfo=timezone.utc)
WEEK = NOW + timedelta(days=6)
STOP = NOW + timedelta(hours=1)


def claude(weekly=20.25, short=10):
    return {"session_id": "private", "rate_limits": {
        "seven_day": {"used_percentage": weekly, "resets_at": int(WEEK.timestamp())},
        "five_hour": {"used_percentage": short, "resets_at": int(STOP.timestamp())}}}


def agy():
    return {"status": "SUCCESS", "num_turns": 0, "conversation_id": "private", "command": {
        "name": "usage", "data": {"groups": [
            {"buckets": [{"id": "a-weekly", "window": "weekly", "remaining_fraction": 0.7975, "reset_time": WEEK.isoformat()},
                         {"id": "a-5h", "window": "5h", "remaining_fraction": 0, "reset_time": STOP.isoformat()}]},
            {"buckets": [{"id": "b-weekly", "window": "weekly", "remaining_fraction": 1}]},
        ]}}}


def portable():
    return {"harness": "lab-runtime", "observed_at": NOW.isoformat(), "windows": [
        {"key": "weekly", "used_percent": "20.25", "resets_at": WEEK.isoformat()}]}


def test_only_the_mapped_group_and_its_session_stop_apply():
    data = agy()
    reading = sources.normalize("antigravity", data, NOW, {"a-weekly": "weekly"})
    assert reading.payload() == {"observed_at": NOW.isoformat(), "session_limited_until": STOP.isoformat(),
                                 "harness": "antigravity", "windows": [
                                     {"key": "weekly", "resets_at": WEEK.isoformat(), "used_percent": "20.250000"}]}
    with pytest.raises(Hold, match="Missing provider reset"):
        sources.normalize("antigravity", data, NOW, {"b-weekly": "weekly"})
    data["command"]["data"]["groups"][1]["buckets"][0]["reset_time"] = WEEK.isoformat()
    second = sources.normalize("antigravity", data, NOW, {"b-weekly": "weekly"})
    assert not second.short_stop and second.windows["weekly"][0] == "0.000000"


@pytest.mark.parametrize("event", [claude(-1), claude(101), claude(None), claude("NaN"), {},
                                   {"rate_limits": {"spend_limit": {}}}])
def test_bad_or_incomplete_limits_never_become_a_fresh_balance(event):
    with pytest.raises(Hold):
        sources.normalize("claude-code", event, NOW, {"seven_day": "weekly"})


@pytest.mark.parametrize("harness,make,argv", [
    ("claude-code", claude, []),
    ("antigravity", agy, ["--window", "a-weekly=weekly"]),
    ("lab-runtime", portable, ["--portable"]),
])
@pytest.mark.parametrize("recorded_reset", [NOW + timedelta(days=1), WEEK])
def test_capture_and_reconcile_via_the_same_gate(harness, make, argv, recorded_reset, monkeypatch, tmp_path):
    """A new window, and lower usage in the recorded one, both wait for a second fresh event."""
    instance = "http://127.0.0.1:8001"
    profile = tmp_path / "instance.toml"
    profile.write_text(f'base_url = "{instance}"')
    path = tmp_path / "reading.json"
    meter = tmp_path / "actor.json"
    sent = []
    binding = {"actor_id": 7, "account_id": 8, "status": "set"}
    row = {"key": "weekly", "limit": "100", "used": "91", "remaining": "9", "estimated": "0", "reserved": "0",
           "source": "measured", "stale": False, "reset_pending": False, "observed_at": (NOW - timedelta(days=1)).isoformat(),
           "resets_at": recorded_reset.isoformat()}

    def capacity():
        return {**binding, "account_kind": "subscription", "quota_unit": "percent", "windows": [deepcopy(row)]}

    def report(body):
        sent.append(deepcopy(body))
        obs, = body["windows"]
        row.update(used=obs["used_percent"], remaining="79.75", observed_at=body["observed_at"],
                   resets_at=obs["resets_at"])
        return {"actor_id": 7, "quota_recorded": True}

    def receive(when):
        packet = make()
        if when == NOW and harness == "claude-code":
            packet = claude(18)
        if when == NOW and harness == "antigravity":
            packet["command"]["data"]["groups"][0]["buckets"][0]["remaining_fraction"] = 0.82
        if harness == "lab-runtime":
            packet["observed_at"] = when.isoformat()
        monkeypatch.setattr(sources, "now_utc", lambda: when)
        monkeypatch.setattr(sources.sys, "stdin", SimpleNamespace(buffer=BytesIO(json.dumps(packet).encode())))
        assert iteration_publish.main(["quota-capture", "--instance-profile", str(profile), "--actor-id", "7", "--account-id", "8",
                                       "--harness", harness, "--observed-at", when.isoformat(), "--readings", str(path), *argv]) == 0

    receive(NOW)
    gate = SubscriptionGate(7, 8, meter, capacity, lambda: binding, report, read=lambda: pytest.fail("No Codex fallback"),
                            clock=lambda: NOW + timedelta(seconds=3), harness=harness, readings=path, instance=instance)
    with pytest.raises(Hold, match="second fresh"):
        gate.check(report=True)
    assert not sent
    with pytest.raises(Hold, match="belong"):
        sources.captured_reader(path, 7, 8, harness, instance="https://another.invalid", clock=gate.clock)
    with pytest.raises(Hold, match="Duplicate|duplicate"):
        event = make()
        if harness == "claude-code":
            event = claude(18)
        if harness == "antigravity":
            event["command"]["data"]["groups"][0]["buckets"][0]["remaining_fraction"] = 0.82
        monkeypatch.setattr(sources, "now_utc", lambda: NOW + timedelta(milliseconds=50))
        monkeypatch.setattr(sources.sys, "stdin", SimpleNamespace(buffer=BytesIO(json.dumps(event).encode())))
        parsed = iteration_publish.build_parser().parse_args(["quota-capture", "--instance-profile", str(profile),
            "--actor-id", "7", "--account-id", "8", "--harness", harness, "--observed-at", NOW.isoformat(), "--readings", str(path), *argv])
        sources.capture(parsed)
    receive(NOW + timedelta(seconds=1))
    assert "private" not in path.read_text()
    with pytest.raises(Hold, match="another|belong"):
        sources.captured_reader(path, 7, 9, harness, instance=instance, clock=gate.clock)
    with pytest.raises(Hold, match="Stale"):
        sources.captured_reader(path, 7, 8, harness, instance=instance, clock=lambda: NOW + timedelta(hours=1))
    with pytest.raises(Hold, match="Refresh usage"):
        gate.check(report=False)
    assert not sent
    if harness == "antigravity":
        with pytest.raises(Hold, match="limit reached"):
            gate.check(report=True)
    else:
        assert gate.check(report=True)["rollover"] == (recorded_reset != WEEK)
    assert len(sent) == 1 and sent[0]["harness"] == harness
    assert sent[0]["windows"][0]["used_percent"] == "20.250000"


def test_session_and_weekly_reset_are_separate_for_claude():
    result = sources.normalize("claude-code", claude(12, 100), NOW, {"seven_day": "weekly"})
    assert result.short_stop == STOP and result.windows == {"weekly": ("12.000000", WEEK)}


def test_unidentified_and_missing_readers_cannot_fall_back_to_codex(tmp_path):
    fail = lambda: pytest.fail("wrong profile")  # noqa: E731
    gate = SubscriptionGate(7, 8, tmp_path / "a.json", fail, fail, fail, read=fail, harness="other")
    with pytest.raises(Hold, match="fresh subscription"):
        gate.check(report=True)
    with pytest.raises(Hold, match="another harness"):
        sources.normalize("other", portable(), NOW, {"weekly": "weekly"}, portable=True)


def test_cli_uses_only_bound_workchord_routes_and_no_provider_writes(monkeypatch, tmp_path, capsys):
    import httpx

    now = datetime.now(timezone.utc) - timedelta(seconds=5)
    origin = "http://127.0.0.1:8001"
    end = now + timedelta(days=1)
    row = {"key": "weekly", "limit": "100", "used": "20", "remaining": "80",
           "estimated": "0", "reserved": "0", "source": "measured", "stale": False,
           "reset_pending": False, "resets_at": end.isoformat(), "observed_at": (now - timedelta(days=1)).isoformat()}
    data = {"account_id": 8, "actor_id": 7, "account_kind": "subscription", "quota_unit": "percent"}
    observed = {"harness": "lab-runtime", "observed_at": now.isoformat(),
                "windows": [{"key": "weekly", "used_percent": "23.5", "resets_at": end.isoformat()}]}
    path = tmp_path / "input.json"
    monkeypatch.setattr(sources.sys, "stdin", SimpleNamespace(buffer=BytesIO(json.dumps(observed).encode())))
    ids = ["--actor-id", "7", "--account-id", "8", "--readings", str(path)]
    instance = tmp_path / "instance.toml"
    instance.write_text(f'base_url = "{origin}"')
    assert iteration_publish.main(["quota-capture", "--instance-profile", str(instance),
                                   "--portable", "--harness", "lab-runtime", *ids]) == 0
    profile = tmp_path / "profile.toml"
    profile.write_text(f'base_url = "{origin}"\n[secret_refs]\nreview = "EXAMPLE_AGENT"\nplanner = "EXAMPLE_PM"\n')
    monkeypatch.setenv("EXAMPLE_AGENT", "example-agent")
    monkeypatch.setenv("EXAMPLE_PM", "example-pm")
    written = []

    def respond(request):
        assert request.url.host == "127.0.0.1"
        path = request.url.path.removeprefix("/api/")
        pm = request.headers["x-agent-api-key"] == "example-pm"
        if request.method == "POST":
            assert not pm and path == "agent/supplier-quota/measurements"
            body = json.loads(request.content)
            written.append(body)
            row.update(used="23.5", remaining="76.5", observed_at=body["observed_at"])
            return httpx.Response(200, json={"quota_recorded": True, "actor_id": 7})
        assert request.method == "GET"
        routes = {"agent/capabilities": {"actor": {"role": "pm" if pm else "worker", "id": 6 if pm else 7}},
                  "supplier-capacity": {"agents": [{**data, "windows": [row]}]},
                  "supplier-accounts/resolve": {**data, "status": "set"},
                  "supplier-accounts/8": {"id": 8, "state": "active", "harness": "lab-runtime", "kind": "subscription"}}
        return httpx.Response(200, json=routes[path])

    real = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kw: real(transport=httpx.MockTransport(respond), **kw))
    args = ["quota-check", "--instance-profile", str(profile), "--state", str(tmp_path / "state.json"),
            "--secret-ref", "review", "--reader-ref", "planner", *ids]
    capsys.readouterr()
    assert iteration_publish.main(args) == 2
    assert not written
    held = capsys.readouterr()
    window, = json.loads(held.out)["comparison"]["windows"]
    assert (window["state"], window["recorded"]["remaining"], window["observed"]["remaining"]) == (
        "unsynchronized", "80", "76.500000")
    assert "Refresh usage before dispatch" in held.err
    assert iteration_publish.main([*args, "--report"]) == 0
    assert len(written) == 1 and written[0]["harness"] == "lab-runtime"
    assert iteration_publish.main(args) == 0
    assert len(written) == 1


class QuotaService:
    """The WorkChord routes of one quota-check, with an account that a test can change between two requests."""

    def __init__(self, monkeypatch, tmp_path):
        import httpx

        self.tmp, self.monkeypatch = tmp_path, monkeypatch
        self.origin = "http://127.0.0.1:8001"
        self.now = datetime.now(timezone.utc) - timedelta(seconds=30)
        end = (self.now + timedelta(days=1)).isoformat()
        self.end, self.captured = end, 0
        self.row = {"key": "weekly", "limit": "100", "used": "20", "remaining": "80", "estimated": "0",
                    "reserved": "0", "source": "measured", "stale": False, "reset_pending": False, "resets_at": end,
                    "observed_at": (self.now - timedelta(days=1)).isoformat()}
        self.account = {"id": 8, "state": "active", "harness": "lab-runtime", "kind": "subscription"}
        self.calls, self.landing, self.ledger_rows, self.after, self.failing = [], True, [], {}, None
        self.ids = ["--actor-id", "7", "--account-id", "8", "--readings", str(tmp_path / "input.json")]
        self.instance = tmp_path / "instance.toml"
        self.instance.write_text(f'base_url = "{self.origin}"')
        profile = tmp_path / "profile.toml"
        profile.write_text(
            f'base_url = "{self.origin}"\n[secret_refs]\nreview = "EXAMPLE_AGENT"\nplanner = "EXAMPLE_PM"\n')
        monkeypatch.setenv("EXAMPLE_AGENT", "example-agent")
        monkeypatch.setenv("EXAMPLE_PM", "example-pm")
        self.args = ["quota-check", "--instance-profile", str(profile), "--state", str(tmp_path / "state.json"),
                     "--secret-ref", "review", "--reader-ref", "planner", *self.ids]
        real = httpx.Client
        monkeypatch.setattr(httpx, "Client", lambda **kw: real(transport=httpx.MockTransport(self.respond), **kw))

    def capture(self, used):
        self.captured += 1
        observed = {"harness": "lab-runtime", "observed_at": (self.now + timedelta(seconds=self.captured)).isoformat(),
                    "windows": [{"key": "weekly", "used_percent": used, "resets_at": self.end}]}
        self.monkeypatch.setattr(
            sources.sys, "stdin", SimpleNamespace(buffer=BytesIO(json.dumps(observed).encode())))
        assert iteration_publish.main(["quota-capture", "--instance-profile", str(self.instance), "--portable",
                                       "--harness", "lab-runtime", *self.ids]) == 0

    def respond(self, request):
        import httpx

        path = request.url.path.removeprefix("/api/")
        pm = request.headers["x-agent-api-key"] == "example-pm"
        self.calls.append(f"{request.method} {path}")
        data = {"account_id": 8, "actor_id": 7, "account_kind": "subscription", "quota_unit": "percent"}
        if self.failing == path:
            return httpx.Response(503, json={})
        if request.method == "POST":
            assert not pm and path == "agent/supplier-quota/measurements"
            if not self.landing:
                raise httpx.ConnectError("the connection was lost")
            body = json.loads(request.content)
            used = body["windows"][0]["used_percent"]
            self.row.update(used=used, remaining=str(100 - float(used)), observed_at=body["observed_at"])
            self.ledger_rows = [{"actor_id": 7, "account_id": 8, "window_key": "weekly", "kind": "observation",
                                 "details": {**window, "observed_at": body["observed_at"]}}
                                for window in body["windows"]]
            return httpx.Response(200, json={"quota_recorded": True, "actor_id": 7})
        routes = {
            "agent/capabilities": {"actor": {"role": "pm" if pm else "worker", "id": 6 if pm else 7}},
            "supplier-capacity": {"agents": [{**data, "windows": [dict(self.row)]}]},
            "supplier-accounts/resolve": {**data, "status": "set"},
            "supplier-accounts/8": dict(self.account),
            "supplier-accounts/8/ledger": {"items": self.ledger_rows},
        }
        reply = httpx.Response(200, json=routes[path])
        for change in self.after.pop(path, []):
            change()
        return reply

    def run(self, *extra):
        self.calls.clear()
        return iteration_publish.main([*self.args, *extra])


_IDENTITY = ["GET agent/capabilities"] * 2
_ACCOUNT, _RESOLVE = "GET supplier-accounts/8", "GET supplier-accounts/resolve"
_CAPACITY, _SEND = "GET supplier-capacity", "POST agent/supplier-quota/measurements"
_CHECK = [*_IDENTITY, _ACCOUNT, _RESOLVE, _CAPACITY]
_REPORT = [*_CHECK, _ACCOUNT, _RESOLVE, _CAPACITY, _SEND, _CAPACITY]


def test_quota_check_reads_the_account_once_before_its_first_resolution(monkeypatch, tmp_path, capsys):
    service = QuotaService(monkeypatch, tmp_path)
    service.capture("23.5")
    assert service.run() == 2 and service.calls == _CHECK
    assert "Refresh usage before dispatch" in capsys.readouterr().err
    assert service.run("--report") == 0 and service.calls == _REPORT
    assert service.run() == 0 and service.calls == _CHECK
    service.capture("23.5")
    assert service.run("--boundary", "--report") == 0 and service.calls == _REPORT


def _pending_report(service):
    """A report whose reply is lost: the journal keeps it as pending."""
    service.capture("23.5")
    service.landing = False
    assert service.run("--report") == 2 and service.calls == _REPORT[:-1]
    assert json.loads((service.tmp / "state.json").read_text())["pending"]
    service.landing = True


def test_a_pending_report_reads_the_account_for_its_first_resolution(monkeypatch, tmp_path, capsys):
    service = QuotaService(monkeypatch, tmp_path)
    _pending_report(service)
    capsys.readouterr()
    assert service.run("--report") == 2
    assert service.calls == [*_IDENTITY, _ACCOUNT, _ACCOUNT, _RESOLVE, _CAPACITY, _SEND, _CAPACITY,
                             "GET supplier-accounts/8/ledger"]
    assert "Measurement reconciled" in capsys.readouterr().err


@pytest.mark.parametrize("change, reasons", [
    pytest.param({"state": "disabled"}, ("Inactive subscription",), id="disabled"),
    pytest.param({"harness": "another-runtime"}, ("Concurrent supplier change", "Subscription harness changed"),
                 id="harness"),
])
@pytest.mark.parametrize("pending", [False, True], ids=["new-report", "pending-report"])
def test_an_account_changed_after_its_first_read_receives_no_measurement(
    change, reasons, pending, monkeypatch, tmp_path, capsys,
):
    service = QuotaService(monkeypatch, tmp_path)
    if pending:
        _pending_report(service)
    else:
        service.capture("23.5")
    capsys.readouterr()
    service.after[_ACCOUNT.removeprefix("GET ")] = [lambda: service.account.update(change)]
    assert service.run("--report") == 2
    assert _SEND not in service.calls
    error = capsys.readouterr().err
    assert any(reason in error for reason in reasons), error
    if pending:
        # The pending report is sent right after the first resolution, so that one reads the account itself.
        assert service.calls.count(_ACCOUNT) == 2 and reasons[-1] in error


def test_a_quota_check_that_holds_early_or_cannot_read_the_account_is_unchanged(monkeypatch, tmp_path, capsys):
    service = QuotaService(monkeypatch, tmp_path)
    service.capture("23.5")
    binding = {"actor": 7, "account": 8, "harness": "lab-runtime", "instance": service.origin}
    until = (service.now + timedelta(hours=2)).isoformat()
    (service.tmp / "state.json").write_text(json.dumps({"binding": binding, "wake_at": until}))
    assert service.run("--report") == 2 and service.calls == [*_IDENTITY, _ACCOUNT]
    assert "Supplier paused until" in capsys.readouterr().err
    (service.tmp / "state.json").unlink()
    service.failing = "supplier-accounts/8"
    assert service.run("--report") == 2 and service.calls == [*_IDENTITY, _ACCOUNT]
    assert "503" in capsys.readouterr().err


@pytest.mark.parametrize("value", ["", False, 0, "no deadline"])
def test_malformed_session_deadlines_hold(value):
    event = dict(portable(), session_limited_until=value)
    with pytest.raises((Hold, ValueError)):
        sources.normalize("lab-runtime", event, NOW, {"weekly": "weekly"}, portable=True)


@pytest.mark.parametrize("value", ["", False, 0, "not-a-time"])
def test_non_exhausted_session_does_not_ignore_invalid_deadlines(value):
    event = claude()
    event["rate_limits"]["five_hour"]["resets_at"] = value
    with pytest.raises((Hold, ValueError)):
        sources.normalize("claude-code", event, NOW, {"seven_day": "weekly"})


def test_native_replay_cannot_be_redated_after_the_history_rotates(monkeypatch, tmp_path):
    profile = tmp_path / "source.toml"
    profile.write_text('base_url = "http://127.0.0.1:8001"')
    path = tmp_path / "meter.json"
    monkeypatch.setattr(sources, "now_utc", lambda: NOW + timedelta(seconds=30))

    def capture(index):
        packet = claude(10 + index)
        monkeypatch.setattr(sources.sys, "stdin", SimpleNamespace(buffer=BytesIO(json.dumps(packet).encode())))
        args = iteration_publish.build_parser().parse_args(["quota-capture", "--instance-profile", str(profile),
            "--actor-id", "7", "--account-id", "8", "--harness", "claude-code", "--readings", str(path),
            "--observed-at", (NOW + timedelta(seconds=index)).isoformat()])
        return sources.capture(args)

    for index in range(4):
        assert capture(index) == 0
    before = path.read_bytes()
    for index in [0, 1]:
        with pytest.raises(Hold, match="newer"):
            capture(index)
    assert path.read_bytes() == before
