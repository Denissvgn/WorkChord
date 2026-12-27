"""A subscription from a used-up week to a confirmed new one, for each runtime, through the two quota commands."""

from datetime import datetime, timedelta, timezone
from functools import partial
from io import BytesIO
import json
import subprocess
from types import SimpleNamespace

import httpx
import pytest

from app.cli import iteration_limits, iteration_publish, subscription_sources

NOW = datetime(2026, 8, 24, 10, tzinfo=timezone.utc)
RESET = NOW + timedelta(days=1)
NEXT = RESET + timedelta(days=7)
MINUTE = timedelta(minutes=1)
ORIGIN = "http://127.0.0.1:8001"
CAPTURED = ("claude-code", "antigravity", "pi", "lab-runtime")


def claude_code(used, resets, at):
    return {"session_id": "private", "rate_limits": {"seven_day": {
        "used_percentage": used, "resets_at": int(resets.timestamp())}} if used is not None else {}}


def antigravity(used, resets, at):
    weekly = [{"id": "a-weekly", "window": "weekly", "remaining_fraction": 1 - used / 100, "reset_time": resets.isoformat()}
              ] if used is not None else []
    return {"status": "SUCCESS", "num_turns": 0, "command": {"name": "usage", "data": {"groups": [{"buckets": weekly}]}}}


def portable(harness):
    return lambda used, resets, at: {"harness": harness, "observed_at": at.isoformat(), "windows": [
        {"key": "weekly", "used_percent": str(used), "resets_at": resets.isoformat()}] if used is not None else []}


EVENTS = {"claude-code": (claude_code, []), "antigravity": (antigravity, ["--window", "a-weekly=weekly"]),
          "pi": (portable("pi"), ["--portable"]), "lab-runtime": (portable("lab-runtime"), ["--portable"])}


def meter(used, resets, **changes):
    """What Codex answers. Without a use it names no weekly window."""
    weekly = {"usedPercent": used, "windowDurationMins": 10080, "resetsAt": int(resets.timestamp())}
    return {"rateLimits": {"limitId": "codex", "primary": None, "secondary": weekly if used is not None else None}, **changes}


class Codex:
    """Stands in for the Codex program: it records how it was started and what it was sent."""

    def __init__(self):
        self.answers, self.started, self.messages, self.kills = [], [], [], 0
        self.lines, self.stdin, self.stdout = [], self, self

    def __call__(self, argv, *, env, **options):
        self.started.append((argv, env))
        self.lines.clear()
        return self

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return None

    def write(self, text):
        for line in filter(None, text.splitlines()):
            message = json.loads(line)
            self.messages.append(message)
            if message.get("id") == 1:
                self.lines.append(json.dumps({"id": 1, "result": {}}))
            elif message.get("id") == 2 and (answer := self.answers.pop(0)) is not None:
                self.lines.append(json.dumps({"id": 2, **answer}))

    def flush(self):
        pass

    def __iter__(self):
        while self.lines:
            yield self.lines.pop(0)

    def kill(self):
        self.kills += 1


class Course:
    """WorkChord with one actor on one account, and a host that runs the commands at a chosen time."""

    def __init__(self, folder, harness, monkeypatch, capsys):
        self.folder, self.harness, self.capsys, self.monkeypatch = folder, harness, capsys, monkeypatch
        self.now, self.requests, self.reports = NOW, [], []
        self.account, self.codex = 8, Codex()
        self.row = {"key": "weekly", "limit": "100", "used": "97", "remaining": "3", "estimated": "0", "reserved": "0",
                    "source": "measured", "stale": False, "reset_pending": False,
                    "observed_at": (NOW - timedelta(hours=2)).isoformat(), "resets_at": RESET.isoformat()}
        self.profile = folder / "profile.toml"
        self.profile.write_text(f'base_url = "{ORIGIN}"\n[secret_refs]\nworker = "EXAMPLE_AGENT"\npm = "EXAMPLE_PM"\n')
        monkeypatch.setenv("EXAMPLE_AGENT", "example-agent")
        monkeypatch.setenv("EXAMPLE_PM", "example-pm")
        client = httpx.Client
        monkeypatch.setattr(httpx, "Client", lambda **options: client(transport=httpx.MockTransport(self.answer), **options))
        monkeypatch.setattr(subscription_sources, "now_utc", lambda: self.now)
        monkeypatch.setattr(iteration_limits, "SubscriptionGate", partial(iteration_limits.SubscriptionGate, clock=lambda: self.now))
        monkeypatch.setattr(subprocess, "Popen", self.codex if harness == "codex" else lambda *args, **options: pytest.fail(
            f"started {args}"))

    def answer(self, request):
        assert str(request.url).startswith(ORIGIN)
        self.requests.append((request.method, request.url.path))
        path, pm = request.url.path.removeprefix("/api/"), request.headers["x-agent-api-key"] == "example-pm"
        if request.method == "POST":
            body = json.loads(request.content)
            self.reports.append(body)
            window, = body["windows"]
            self.row.update(used=str(window["used_percent"]), remaining=str(100 - float(window["used_percent"])),
                            observed_at=body["observed_at"], resets_at=window["resets_at"], source="measured",
                            reset_pending=False)
            return httpx.Response(200, json={"actor_id": 7, "quota_recorded": True})
        binding = {"actor_id": 7, "account_id": self.account, "account_kind": "subscription", "quota_unit": "percent"}
        if path.startswith("supplier-accounts/") and path != "supplier-accounts/resolve":
            answer = {"id": int(path.removeprefix("supplier-accounts/")), "state": "active", "harness": self.harness,
                      "kind": "subscription"}
        else:
            answer = {"agent/capabilities": {"actor": {"id": 6 if pm else 7, "role": "pm" if pm else "worker"}},
                      "supplier-capacity": {"agents": [{**binding, "windows": [self.row]}]},
                      "supplier-accounts/resolve": {**binding, "status": "set"}}[path]
        return httpx.Response(200, json=answer)

    def pass_reset(self):
        """The week ended and nobody has read it since, as WorkChord shows it then."""
        self.now = RESET + MINUTE
        self.row.update(used="0", remaining="100", observed_at=None, resets_at=NEXT.isoformat(), source="window_reset",
                        reset_pending=True)

    def capture(self, used, resets, *, actor=7, account=8, harness=None, profile=None):
        make, argv = EVENTS[self.harness]
        event = make(used, resets, self.now)
        if harness:
            event["harness"] = harness
        self.monkeypatch.setattr(subscription_sources.sys, "stdin", SimpleNamespace(buffer=BytesIO(json.dumps(event).encode())))
        return iteration_publish.main([
            "quota-capture", "--instance-profile", str(profile or self.profile), "--actor-id", str(actor), "--account-id",
            str(account), "--harness", harness or self.harness, "--observed-at", self.now.isoformat(),
            "--readings", str(self.folder / "readings.json"), *argv])

    def check(self, *options):
        """The command's exit code and its reason to hold, after the check of what it asked for."""
        readings = [] if self.harness == "codex" else ["--readings", str(self.folder / "readings.json")]
        code = iteration_publish.main([
            "quota-check", "--instance-profile", str(self.profile), "--actor-id", "7", "--account-id", "8", "--secret-ref",
            "worker", "--reader-ref", "pm", "--state", str(self.folder / "journal.json"), *readings, *options])
        assert {path for method, path in self.requests if method != "GET"} <= {"/api/agent/supplier-quota/measurements"}
        return code, self.capsys.readouterr().err.strip()


@pytest.fixture
def course(request, tmp_path, monkeypatch, capsys):
    return Course(tmp_path, request.param, monkeypatch, capsys)


def held(result, reason):
    return result[0] == 2 and reason in result[1]


@pytest.mark.parametrize("course", CAPTURED, indirect=True)
def test_a_used_up_week_is_free_after_two_agreeing_readings_of_the_new_one(course):
    assert course.capture(100, RESET) == 0
    first = course.now
    assert held(course.check("--report"), f"Supplier limit reached. Recheck at {RESET.isoformat()}")
    course.pass_reset()
    assert held(course.check("--report"), "Stale or future observation")
    # A use that differs a little is a new event of the same window.
    assert course.capture(2, NEXT) == 0
    course.now += MINUTE
    assert held(course.check("--report"), "Confirm the new window or the lower usage with a second fresh status event")
    assert course.capture(3, NEXT) == 0
    assert len(course.reports) == 1 and held(course.check(), "Refresh usage before dispatch")
    assert course.check("--report") == (0, "")
    assert [(body["harness"], body["observed_at"], [(window["key"], float(window["used_percent"]), window["resets_at"])
             for window in body["windows"]]) for body in course.reports] == [
        (course.harness, first.isoformat(), [("weekly", 100, RESET.isoformat())]),
        (course.harness, course.now.isoformat(), [("weekly", 3, NEXT.isoformat())])]


@pytest.mark.parametrize("course", ["codex"], indirect=True)
def test_codex_is_only_asked_for_its_limits_and_confirms_a_new_week_in_one_check(course):
    course.codex.answers = [{"result": meter(100, RESET)}]
    assert held(course.check("--report"), f"Supplier limit reached. Recheck at {RESET.isoformat()}")
    course.pass_reset()
    course.codex.answers = [{"result": meter(100, RESET)}]
    assert held(course.check("--report"), "Stale or inconsistent reset time")
    course.codex.answers = [{"result": meter(2, NEXT)}, {"result": meter(2, NEXT + timedelta(hours=9))}]
    assert held(course.check("--report"), "Stale or inconsistent reset time")
    course.codex.answers = [{"result": meter(2, NEXT)}, {"result": meter(1, NEXT)}]
    assert held(course.check("--report"), "Inconsistent reset evidence")
    course.codex.answers = [{"result": meter(2, NEXT)}, {"result": meter(2, NEXT)}]
    assert course.check("--report") == (0, "") and course.codex.answers == []
    assert [body["windows"][0]["used_percent"] for body in course.reports] == [100, 2]

    assert len(course.codex.started) == course.codex.kills == 8
    for argv, env in course.codex.started:
        assert argv == ["codex", "app-server", "--listen", "stdio://"]
        assert set(env) <= {"PATH", "HOME", "USER", "TMPDIR", "LANG", "CODEX_HOME", "XDG_CONFIG_HOME"}
        assert not {"example-agent", "example-pm"} & set(env.values())
    # Nothing but the start of the session and the read: no reset, sign-in, setting or turn.
    assert [message["method"] for message in course.codex.messages] == [
        "initialize", "initialized", "account/rateLimits/read"] * 8


@pytest.mark.parametrize("missing", ["capture file", "fresh reading", "weekly window"])
@pytest.mark.parametrize("course", CAPTURED, indirect=True)
def test_no_usable_event_permits_and_reports_nothing(course, missing):
    before = dict(course.row)
    if missing == "fresh reading":
        assert course.capture(98, RESET) == 0
        course.now += 11 * MINUTE
    elif missing == "weekly window":
        assert course.capture(None, RESET) == 2
        course.capsys.readouterr()
    code, reason = course.check("--report")
    assert code == 2 and ("Stale or future observation" if missing == "fresh reading" else "Cannot read JSON input") in reason
    assert not course.reports and course.row == before


@pytest.mark.parametrize(("answer", "reason"), [
    (None, "No Codex rate-limit observation"),
    ({"error": {"message": "refused"}}, "Codex refused the rate-limit read"),
    ({"result": meter(None, RESET)}, "Incomplete weekly coverage"),
    ({"result": meter(98, NOW - MINUTE)}, "Stale or inconsistent reset time"),
], ids=["ends", "refuses", "no weekly window", "past reset"])
@pytest.mark.parametrize("course", ["codex"], indirect=True)
def test_no_usable_answer_of_codex_permits_and_reports_nothing(course, answer, reason):
    before = dict(course.row)
    course.codex.answers = [answer]
    assert held(course.check("--report"), reason) and not course.reports and course.row == before


@pytest.mark.parametrize("other", ["actor", "account", "harness", "instance"])
@pytest.mark.parametrize("course", ["pi"], indirect=True)
def test_a_reading_of_another_profile_is_refused(course, other, tmp_path):
    elsewhere = tmp_path / "elsewhere.toml"
    elsewhere.write_text('base_url = "http://127.0.0.1:8009"')
    assert course.capture(98, RESET, **{"actor": {"actor": 9}, "account": {"account": 9}, "harness": {"harness": "other"},
                                        "instance": {"profile": elsewhere}}[other]) == 0
    assert held(course.check("--report"), "Observation does not belong to this subscription profile") and not course.reports


@pytest.mark.parametrize("course", ["pi"], indirect=True)
def test_a_moved_actor_and_a_foreign_journal_are_refused(course):
    assert course.capture(98, RESET) == 0
    course.account = 9
    assert held(course.check("--report"), "Supplier binding unavailable")
    course.account = 8
    (course.folder / "journal.json").write_text(json.dumps({"binding": {
        "actor": 9, "account": 8, "harness": "pi", "instance": ORIGIN}}))
    assert held(course.check("--report"), "Different quota journal owner") and not course.reports


@pytest.mark.parametrize("second", ["another reset", "lower use", "overtaken"])
@pytest.mark.parametrize("course", ["pi", "lab-runtime"], indirect=True)
def test_readings_that_disagree_or_are_overtaken_are_refused(course, second):
    course.pass_reset()
    assert course.capture(5, NEXT) == 0
    course.now += MINUTE
    used, resets = {"another reset": (6, NEXT - timedelta(hours=9)), "lower use": (4, NEXT), "overtaken": (6, NEXT)}[second]
    assert course.capture(used, resets) == 0
    if second == "overtaken":
        course.row.update(observed_at=(course.now + MINUTE).isoformat(), used="7", remaining="93", reset_pending=False,
                          source="measured")
    assert held(course.check("--report"), "Newer supplier observation" if second == "overtaken" else "Confirm the new window")
    assert not course.reports
