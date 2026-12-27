"""One simulated host for ``wait``: a clock that only sleeping moves, scripted services, and a record of every read."""

import json
import os
import subprocess
from types import SimpleNamespace

import httpx
import pytest

from app.cli import iteration_publish as cli
from app.cli import iteration_watch
from app.cli.iteration_profiles import ProfileError
from app.cli.iteration_throttle import ReadThrottle


KEY, ORIGIN = "fixture-reader-key", "http://127.0.0.1:8000"
EPOCH = 1_800_000_000  # What the wall clock shows at second 0.


class Killed(BaseException):
    """The process ends here. No handler of the command may catch it."""


def refused(at):
    return ReadThrottle()


def unreachable(at):
    return ProfileError("unreachable")


def gh_refused(at):
    return subprocess.CalledProcessError(1, "gh", stderr="HTTP 429: too many requests")


def task(task_id, status="planned", **changes):
    return {"id": task_id, "status": status, "displayed_state": status, "is_implemented": False, "is_accepted": False,
            "agent_working": False, "blocked_reason": None, "agent_readiness": {"blocker_codes": []}, **changes}


def quota(actor, state="current", reason="newer_reading_unknown", action="none", **changes):
    return {"actor_id": actor, "account_id": 8, "account_kind": "subscription", "catalog_key": "model-a",
            "available_units": "12.5", "observation": {
                "state": state, "reason": reason, "next_action": action, "observed_at": "2026-12-01T00:00:00Z"}, **changes}


class World:
    """Tasks, pull requests and quotas by watch name. ``fail`` maps a watch name to what a read raises at a second."""

    def __init__(self, folder, monkeypatch):
        folder.mkdir(exist_ok=True)
        monkeypatch.setenv("WC_FIXTURE_READER", KEY)
        # Whatever a wait does goes through this host. It starts no program and opens no connection of its own.
        self.outside = []
        monkeypatch.setattr(subprocess, "Popen", lambda *args, **options: self._refuse(f"started {args}"))
        monkeypatch.setattr("app.cli.iteration_profiles.build_opener", lambda *args: self._refuse("opened a connection"))
        # The transports of httpx that use the network. A test that calls the application in this process uses another one.
        monkeypatch.setattr(httpx.HTTPTransport, "handle_request", lambda _, request: self._refuse(f"sent {request}"))
        monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", lambda _, request: self._refuse(f"sent {request}"))
        self.folder, self.now, self.wall_shift = folder, 0.0, 0
        self.reads, self.fail, self.sleeps, self.plan = {}, {}, [], []
        self.tasks, self.pulls, self.quotas, self.iterations = {}, {}, {}, {}
        self.alive = set()
        self.on_read = lambda name: None
        self.profile = folder / "instance.toml"
        self.connect(ORIGIN)

    def connect(self, origin):
        self.origin = origin
        self.profile.write_text(f'base_url = "{origin}"\nsecret_refs = {{ reader = "WC_FIXTURE_READER" }}\n'
                                '[dispatch]\nreader_secret_ref = "reader"\n')

    def _refuse(self, what):
        """Fail, and remember it for the end of the call, in case the command swallows the failure."""
        self.outside.append(what)
        pytest.fail(what)

    def clock(self):
        return self.now

    def wall(self):
        return EPOCH + self.now + self.wall_shift

    def at(self, second, action):
        self.plan.append((second, action))
        self.plan.sort(key=lambda row: row[0])

    def sleep(self, seconds):
        assert seconds > 0
        self.sleeps.append(seconds)
        self.advance(self.now + seconds)

    def advance(self, second):
        while self.plan and self.plan[0][0] <= second:
            at, action = self.plan.pop(0)
            self.now = max(self.now, at)
            action()
        self.now = second

    def write(self, name, text="x"):
        path = self.folder / name
        path.write_text(text)
        # The time of the change is the simulated one, so two writes never share it by the speed of the computer.
        stamp = int(self.wall() * 1_000_000_000)
        os.utime(path, ns=(stamp, stamp))

    def _read(self, name):
        self.reads.setdefault(name, []).append(self.now)
        self.on_read(name)
        if name in self.fail and (error := self.fail[name](self.now)):
            raise error

    def get(self, origin, path, key, *, header):
        assert (origin, key, header) == (self.origin, KEY, "X-Admin-API-Key")
        kind, _, rest = path[1:].partition("/")
        if kind == "tasks":
            self._read(f"task:{rest}")
            return self.tasks[int(rest)]
        if kind == "iterations":
            self._read(f"iteration:{rest.partition('/')[0]}")
            return self.iterations[int(rest.partition("/")[0])]
        actor, _, model = path.removeprefix("/supplier-capacity?actor_id=").partition("&catalog_key=")
        name = actor + (f":{model}" if model else "")
        self._read(f"quota:{name}")
        return {"agents": [self.quotas[name]]}

    def run(self, argv, **options):
        assert argv[:3] == ["gh", "pr", "view"], argv
        self._read(f"pr:{argv[3]}")
        return SimpleNamespace(stdout=json.dumps({
            "state": "OPEN", "isDraft": False, "headRefOid": "a" * 40, "reviewDecision": "", "statusCheckRollup": [],
            **self.pulls.get(int(argv[3]), {})}))

    @property
    def state(self):
        return self.folder / "wait.json"

    def stored(self):
        return json.loads(self.state.read_text())

    def call(self, capsys, *argv, state=None, timeout=1500, repository="example/project"):
        """One call of the command, checked for what no call may do. Its result also says when it started and ended."""
        path = state or self.state
        args = cli.build_parser().parse_args([
            "wait", "--state", str(path), "--instance-profile", str(self.profile), "--repository", repository,
            "--timeout", str(timeout), *map(str, argv)])
        started = self.now
        try:
            code = iteration_watch.wait(args, http_get=self.get, run=self.run, clock=self.clock, sleep=self.sleep,
                                        pid_alive=self.alive.__contains__, wall=self.wall)
        finally:
            assert not self.outside
            output = capsys.readouterr().out
            for text in (output, path.read_text() if path.exists() else ""):
                assert not any(secret in text for secret in (KEY, "available_units", "12.5", "observed_at", "too many requests"))
        assert code == 0
        return {**json.loads(output), "at": (started, self.now)}

    def seconds(self, name, start=0, end=float("inf")):
        """When a watch was read, in whole seconds."""
        return [round(at) for at in self.reads.get(name, []) if start <= at < end]


def changes(result):
    """The events of a result as {watch: fields after the change}."""
    return {event["watch"]: event["after"] for event in result.get("events", [])}
