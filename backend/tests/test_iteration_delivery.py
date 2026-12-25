"""Exercise one coordinator pass from a clean checkout, on two hosts, against a disposable target."""

import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading

import httpx
import pytest

from app.cli import iteration_delivery, iteration_publish, iteration_release
from app.cli.iteration_ci import Hold, load_json
from app.cli.iteration_delivery import deliver
from tests.support.host_names import CHECKOUT, HOME, HOOKS, INPUT, PROFILES, STATE, toml
from tests.support.unusable_input import STATES, shown, unusable
from tests.test_iteration_release import ADMIN, REPO, closed_task, digest, git
from tests.test_iteration_release import deliver as merge_branch
from tests.test_iteration_release_target import SECRET, Killed, Target, install_hook, now


INSTALLATIONS = {"1" * 32: "wcpm-i." + "a" * 64, "2" * 32: "wcpm-i." + "b" * 64}
SCOPES = ["assignments:write", "planning:read", "planning:write"]


class Authority:
    """WorkChord's PM writer session: one generation at a time, taken by compare-and-set."""

    def __init__(self, world):
        self.world, self.generation, self.active, self.session = world, 0, None, None
        self.closed_on, self.writes, self.runs, self.contract = None, [], {}, "workchord-agent/v1"
        self.assignments = [{"id": 41, "actor_id": 16, "state": "accepted"}]
        self.lock = threading.Lock()

    def status(self):
        return {"generation": self.generation, "active_installation_id": self.active, "sessions_required": self.active is not None,
                "expires_at": "2099-01-01T00:00:00+00:00" if self.active else None,
                "installations": [{"id": name, "current": True, "last_seen_at": None} for name in INSTALLATIONS]}

    def handler(self, request):
        path = request.url.path.removeprefix("/api")
        if request.method != "GET":
            self.writes.append((request.method, path))
        if "X-Agent-API-Key" not in request.headers:
            if path.startswith("/agent/runs/"):
                return httpx.Response(200, json=self.runs[int(path.rsplit("/", 1)[1])])
            if path == "/agent/assignments/page":
                assert request.url.params["purpose"] == "execution"
                return httpx.Response(200, json={"items": self.assignments, "has_more": False, "next_cursor": None})
            if request.headers["X-Admin-API-Key"] != ADMIN:
                return httpx.Response(401, json={})
            return self.world.server.handler(request)
        key = request.headers["X-Agent-API-Key"]
        if key not in INSTALLATIONS.values() and key != self.session:
            return httpx.Response(401, json={})
        if path == "/agent/capabilities":
            return httpx.Response(200, json={
                "api_contract": self.contract, "server_version": "9.9.9", "scopes": SCOPES, "access_notice": None,
                "features": ["actor-task-assignments"], "actor": {"id": 15, "role": "pm", "enabled": True,
                                                                  "lifecycle_state": "active", "scopes": SCOPES}})
        if path == "/iterations/9":
            return httpx.Response(200, json={"id": 9, "project_id": 9, "closed_on": self.closed_on})
        if path.endswith("/activate"):
            body = json.loads(request.content)
            with self.lock:
                if body["expected_generation"] != self.generation:
                    return httpx.Response(409, json={"detail": "pm_harness_writer_changed"})
                self.generation, self.active, self.session = self.generation + 1, path.split("/")[-2], body["credential"]
            return httpx.Response(200, json={"installation_id": self.active, "generation": self.generation,
                                             "expires_at": "2099-01-01T00:00:00+00:00"})
        assert path == "/agent/me/pm-harnesses"
        return httpx.Response(200, json=self.status())


class Machine:
    """One coordinator host: a clean checkout, profiles beside its hooks, and its own state directory."""

    def __init__(self, fleet, name, installation):
        self.fleet, self.home, self.installation = fleet, fleet.root / name, installation
        self.checkout, self.state = self.home / CHECKOUT, self.home / STATE / INPUT
        self.home.mkdir()
        git(self.home, "clone", "-q", str(fleet.world.bare), CHECKOUT)
        git(self.checkout, "remote", "set-url", "origin", f"https://github.com/{REPO}.git")
        self.hook = install_hook(self.home / PROFILES / HOOKS)
        self.instance, self.host = (self.home / PROFILES / name for name in ("instance.toml", "host.toml"))
        self.write_profiles()

    def write_profiles(self, *, stages='["plan", "merge", "deploy"]', runner=None, installation=None, runtimes="", hook=f"{HOOKS}/release-hook"):
        self.instance.write_text(f'''base_url = "http://127.0.0.1:9"
secret_refs = {{ pm = "PM_INSTALLATION", operator = "OPERATOR_KEY" }}
authorized_stages = {stages}
requested_stages = {stages}
[dispatch]
project_id = 9
iteration_id = 9
repository = "{REPO}"
[coordinator]
actor_id = 15
installation_id = "{installation or self.installation}"
secret_ref = "pm"
[delivery]
runner_version = "{runner or iteration_delivery.runner_version()}"
operator_secret_ref = "operator"
''')
        self.host.write_text(f'''state_root = "{toml(self.state)}"
authorized_stages = {stages}
[delivery.hooks]
release-hook = "{hook}"
{runtimes}''')

    @property
    def deliveries(self):
        return self.state / "deliveries"

    @property
    def journal(self):
        return self.deliveries / "release-10.json"

    def args(self, *extra, generation=None):
        generation = self.fleet.authority.generation if generation is None else generation
        return iteration_publish.build_parser().parse_args([
            "deliver", "--instance-profile", str(self.instance), "--host-profile", str(self.host),
            "--repository-root", str(self.checkout), "--expected-generation", str(generation), "--handover", *map(str, extra)])

    def run(self, *extra, generation=None):
        self.fleet.monkeypatch.setenv("PM_INSTALLATION", INSTALLATIONS[self.installation])
        self.fleet.capsys.readouterr()
        code = deliver(self.args(*extra, generation=generation), provider=self.fleet.world.provider)
        out = self.fleet.capsys.readouterr().out
        assert "wcpm-" not in out and ADMIN not in out and SECRET not in out
        result = json.loads(out)
        rows = [*result.get("deliveries", []), *result.get("releases", [])]
        # Whoever acts next is named with the action, and only then the pass is not complete.
        for row in rows:
            assert bool(row.get("next_action")) is (row.get("next_owner") is not None), row
            owner = row.get("next_owner") or {"role": "nobody", "actor_id": None}
            assert owner["role"] and (owner["role"] in {"pm", "worker"} or owner["actor_id"] is None), row
        assert code == (2 if result["action"] in {"hold", "waiting"} else 0)
        assert "deliveries" not in result or (code == 2) is any(row.get("next_action") for row in rows)
        assert all(row["owner"] and row["reason"] for row in result.get("checks", []))
        return code, result

    def decision(self, stage, release=10, **extra):
        journal = self.deliveries / f"release-{release}.json"
        plan_sha256 = load_json(journal)["plan_sha256"] if journal.exists() else digest(
            iteration_release.validate_plan(load_json(self.fleet.plan if release == 10 else self.fleet.plans[release])))
        path = self.home / f"{release}-{stage}-{extra.get('attempt', 0)}.json"
        path.write_text(json.dumps({"authorized": True, "stage": stage, "release_id": release, "plan_sha256": plan_sha256,
                                    "decided_by": "release owner", "reason": f"Approve {stage}", **extra}))
        return "--decision", path

    def start(self, release, commit):
        """Cut and tag another release; its deployment then needs only the returned decision."""
        code, result = self.run("--plan", self.fleet.plans[release], *self.decision("cut", release),
                                *self.decision("tag", release, commit=commit))
        row, = (row for row in result["releases"] if row["release_id"] == release)
        assert code == 2 and row["next_action"] == "authorize_deployment", row
        return self.decision("deployment", release, commit=commit, attempt=1)

    def task_journal(self, task_id=1, stage="accepted", name=None, **changes):
        """The delivery journal the supervisor leaves behind for one task."""
        self.deliveries.mkdir(parents=True, exist_ok=True)
        world, head = self.fleet.world, self.fleet.world.heads[task_id]
        operations = {name: {"intent": {}, "key": name, "attempts": [], "receipt": {"operation": name, "merge_head": world.merges[task_id]}}
                      for name in ("merge", "acceptance")} if stage == "accepted" else {}
        record = {
            "schema_version": 2, "stage": iteration_publish.VERIFIED if stage == "accepted" else stage,
            "instance": "http://127.0.0.1:9/api", "project_id": 9, "iteration_id": 9, "task_id": task_id, "assignment_id": 41,
            "run_id": 51, "actor_id": 16, "repository": REPO, "base": "main", "base_head": "b" * 40, "branch": "task-a", "head": head,
            "pr": {"url": f"https://github.com/{REPO}/pull/{task_id}", "number": task_id},
            "supervisor": {"schema_version": 1, "operations": operations, "last_receipt": None, "blocked": None,
                           "publication_authorized": True, "required_ci_checks": ["backend"], "lease_seconds": 3600,
                           "next_owner": {"role": "coordinator", "actor_id": None},
                           "fence": {"generation": 1, "task_version": 3, "state": "unconfirmed", "expires_at": None}}, **changes}
        (self.deliveries / f"{name or f'task-{task_id}'}.json").write_text(json.dumps(record))


class Fleet:
    def __init__(self, root, monkeypatch, capsys):
        self.root, self.monkeypatch, self.capsys = root, monkeypatch, capsys
        (root / "seed").mkdir()
        self.target = Target(root / "seed", monkeypatch)
        self.world = self.target.world
        self.world.server.features = ["release-deployments-v1"]
        self.authority = Authority(self.world)
        monkeypatch.setenv("OPERATOR_KEY", ADMIN)
        monkeypatch.delenv("WORKCHORD_ADMIN_API_KEY")
        tools = root / "bin"
        tools.mkdir()
        (tools / "gh").write_text("#!/bin/sh\nexit 0\n")
        (tools / "gh").chmod(0o755)
        monkeypatch.setenv("PATH", f"{tools}:{os.environ['PATH']}")
        for name in ("Client", "AsyncClient"):
            real = getattr(httpx, name)
            monkeypatch.setattr(httpx, name, lambda real=real, **kwargs: real(**{
                **kwargs, "transport": httpx.MockTransport(self.authority.handler)}))
        self.plan, self.plans = root / "plan.json", {}
        self.world.provider.tags.clear()
        self.plan.write_text(json.dumps({**self.target.plan, "instance": "http://127.0.0.1:9"}))
        self.first, self.second = Machine(self, f"{HOME} a", "1" * 32), Machine(self, f"{HOME} b", "2" * 32)
        self.programs, start = set(), subprocess.Popen.__init__

        def started(process, argv, *args, **kwargs):
            self.programs.add(Path(argv[0]).name)
            return start(process, argv, *args, **kwargs)

        monkeypatch.setattr(subprocess.Popen, "__init__", started)

    def run_state(self, status, *, session="gone-session"):
        self.authority.runs[51] = {
            "id": 51, "task_id": 1, "actor_id": 16, "assignment_id": 41, "status": status, "model": "m",
            "tool_name": "a-tool", "harness_sessions": [{"kind": "desk", "session_id": session}]}

    def task_state(self, status, *, displayed=None, accepted=False):
        self.world.server.tasks[1].update(status=status, displayed_state=displayed or status, is_accepted=accepted)

    def accept_another_attempt(self):
        """A second attempt merges its own pull request, and the task is accepted again."""
        self.authority.assignments.append(DONE)
        head, merge = merge_branch(self.world.repo, "task-a-again")
        self.world.provider.checks[merge] = self.world.provider.checks[self.world.merges[2]]
        link, = closed_task(8, head, merge, "task-a-again")["external_links"]
        self.world.server.tasks[1]["external_links"].append(link)
        self.world.server.tasks[1]["accepted_at"] = now()
        self.task_state("closed", accepted=True)
        return merge

    def another_task(self, task_id):
        """One more task that is merged into the release target and accepted."""
        head, merge = merge_branch(self.world.repo, f"task-{task_id}")
        self.world.heads[task_id], self.world.merges[task_id] = head, merge
        self.world.provider.checks[merge] = self.world.provider.checks[self.world.merges[2]]
        self.world.server.tasks[task_id] = {**closed_task(task_id, head, merge, f"task-{task_id}"), "accepted_at": now()}
        return merge

    def another_release(self, tasks, release=11, version="1.3.0", closeout=()):
        self.world.server.releases[release] = {
            "id": release, "project_id": 9, "status": "building", "version": version, "shipped_at": None, "environment": None,
            "task_ids": [*tasks, *closeout]}
        self.plans[release] = self.root / f"plan-{release}.json"
        self.plans[release].write_text(json.dumps({
            **load_json(self.plan), "release_id": release, "version": version, "tag": version, "closeout_tasks": list(closeout),
            "tasks": [{"task_id": task_id} for task_id in tasks]}))

    def authorize_deployment(self, machine):
        return self.authorize_deployment_at(machine, self.world.merges[2])

    def authorize_deployment_at(self, machine, commit):
        machine.task_journal()
        code, result = machine.run("--plan", self.plan, *machine.decision("cut"), *machine.decision("tag", commit=commit))
        assert code == 2 and result["releases"][0]["next_action"] == "authorize_deployment", result
        return machine.decision("deployment", commit=commit, attempt=1)


@pytest.fixture
def fleet(tmp_path, monkeypatch, capsys):
    fleet = Fleet(tmp_path, monkeypatch, capsys)
    yield fleet
    # A pass runs Git, gh, the configured hooks and a runtime's session program, and no agent.
    assert fleet.programs <= {"git", "gh", "release-hook", "adapter", Path(sys.executable).name}, fleet.programs
    for path in tmp_path.rglob("deliveries/*.json"):
        assert not any(secret in path.read_text() for secret in (ADMIN, SECRET, "wcpm-")), path


def test_clean_checkout_delivers_an_accepted_task_and_finds_it_again_after_restart(fleet):
    host = fleet.first
    host.task_journal()
    # The iteration may close while the deployment is still due.
    fleet.authority.closed_on = "2026-12-20"
    code, result = host.run()
    accepted, = result["deliveries"]
    assert code == 2 and (accepted["stage"], accepted["next_action"], accepted["next_owner"]["role"]) == (
        "accepted", "deliver_release", "coordinator")
    code, result = host.run(*fleet.authorize_deployment(host))
    assert code == 0 and result["action"] == "complete"
    assert result["deliveries"][0]["stage"] == "deployed" and result["releases"][0]["deployment"]["target"]["healthy"]
    assert fleet.target.effects() == ["maintenance", "deploy", "acceptance"]
    puts = list(fleet.world.server.puts)
    assert host.run()[0] == 0 and len(fleet.target.effects()) == 3 and fleet.world.server.puts == puts
    for path in host.deliveries.rglob("*"):
        if path.is_file():
            data = path.read_bytes()
            assert not any(value.encode() in data for value in (*INSTALLATIONS.values(), ADMIN, SECRET, str(host.home)))


def answer(fleet, part, response):
    """Answer one path with something else; no response stands for a server that cannot be reached."""
    real = fleet.authority.handler

    def handler(request):
        if not request.url.path.endswith(part):
            return real(request)
        if response is None:
            raise httpx.ConnectError("connection refused")
        return response

    fleet.monkeypatch.setattr(fleet.authority, "handler", handler)


@pytest.mark.parametrize("remove,check", [
    (lambda f, h: h.instance.unlink(), "profiles"),
    (lambda f, h: setattr(h, "instance", h.instance.rename(h.checkout / "instance.toml")), "profile location"),
    (lambda f, h: f.monkeypatch.delenv("OPERATOR_KEY"), "credential: operator reader"),
    (lambda f, h: h.instance.write_text(h.instance.read_text().replace("PM_INSTALLATION", "UNSET_PM")), "credential: PM installation"),
    (lambda f, h: f.monkeypatch.delenv("TARGET_PASSWORD"), "release plan: hook environment"),
    (lambda f, h: h.hook.unlink(), "release plan: deploy hook"),
    (lambda f, h: h.hook.write_text("#!/bin/sh\n"), "release plan: deploy hook"),
    (lambda f, h: h.write_profiles(stages='["plan"]'), "stage: deploy"),
    (lambda f, h: h.write_profiles(runner="0.0.1"), "runner"),
    (lambda f, h: h.write_profiles(installation="3" * 32), "PM installation"),
    (lambda f, h: git(h.checkout, "remote", "set-url", "origin", "https://github.com/other/place.git"), "checkout"),
    (lambda f, h: (f.root / "bin" / "gh").write_text("#!/bin/sh\nexit 1\n"), "GitHub access"),
    (lambda f, h: setattr(f.authority, "contract", "workchord-agent/v2"), "WorkChord contract"),
    (lambda f, h: f.monkeypatch.setenv("OPERATOR_KEY", "revoked-operator-key"), "operator reader"),
    (lambda f, h: setattr(f.authority, "generation", 4), "writer"),
    (lambda f, h: answer(f, "", None), "WorkChord contract"),
    (lambda f, h: answer(f, "/agent/capabilities", httpx.Response(200, text="<html>Sign in</html>")), "WorkChord contract"),
    (lambda f, h: answer(f, "/iterations/9", httpx.Response(200, json=[])), "WorkChord contract"),
    (lambda f, h: answer(f, "/iterations/9", httpx.Response(200, json={"id": 9, "project_id": 8, "closed_on": None})), "iteration"),
    (lambda f, h: answer(f, "/agent/me/pm-harnesses", httpx.Response(200, json={**f.authority.status(), "installations": [
        {"id": "1" * 32, "current": False}]})), "PM installation"),
    (lambda f, h: answer(f, "/auth/me", None), "operator reader"),
    (lambda f, h: answer(f, "/auth/me", httpx.Response(200, text="<html>Sign in</html>")), "operator reader"),
    (lambda f, h: answer(f, "/auth/me", httpx.Response(200, json=[])), "operator reader"),
    (lambda f, h: answer(f, "/auth/me", httpx.Response(200, json={"principal": None, "workspace_role": "operator"})), "operator reader"),
    (lambda f, h: answer(f, "/auth/me", httpx.Response(200, json={"principal": {"id": 1}, "workspace_role": "member"})), "operator reader"),
    (lambda f, h: h.host.write_text(h.host.read_text().replace(toml(h.state), toml(h.checkout / "state"))), "state root"),
    (lambda f, h: h.instance.write_text(h.instance.read_text() + f'note = "{INSTALLATIONS["1" * 32]}"\n'), "profile secrets"),
    (lambda f, h: f.plan.write_text("{}"), "release plan"),
    (lambda f, h: (h.deliveries / "task-1.json").unlink(), "release plan: task 1 journal"),
])
def test_missing_prerequisite_stops_before_any_write(fleet, remove, check):
    host = fleet.first
    host.task_journal()
    remove(fleet, host)
    code, result = host.run("--plan", fleet.plan, generation=0)
    assert code == 2 and result["reason"] == "missing_prerequisites"
    blocked = [row for row in result["checks"] if row["status"] == "blocked"]
    assert check in {row["check"] for row in blocked} and all(row["owner"] and row["reason"] for row in blocked)
    assert fleet.authority.writes == [] and fleet.target.effects() == []
    assert {path.name for path in host.state.rglob("*")} <= {"deliveries", "task-1.json"}


@pytest.mark.parametrize("profile,key,owner", [("instance", "authorized_stages", "instance profile owner"),
                                                ("instance", "requested_stages", "instance profile owner"),
                                                ("host", "authorized_stages", "host owner")])
@pytest.mark.parametrize("value", ['["plan", "merge"]', '"deploy"', "[]", '["deploy", 5]'])
def test_deploy_stage_that_one_profile_leaves_out_names_who_can_add_it(fleet, profile, key, owner, value):
    host = fleet.first
    host.task_journal()
    path = getattr(host, profile)
    path.write_text(path.read_text().replace(f'{key} = ["plan", "merge", "deploy"]', f"{key} = {value}"))
    code, result = host.run("--plan", fleet.plan)
    blocked, = (row for row in result["checks"] if row["status"] == "blocked")
    assert code == 2 and (blocked["check"], blocked["owner"]) == ("stage: deploy", owner)
    assert fleet.authority.writes == [] and not host.journal.exists()


def profile(name, old, new):
    """Change one line of a profile."""
    def change(fleet, host):
        path = getattr(host, name)
        text = path.read_text()
        assert text.count(old) == 1, text
        path.write_text(text.replace(old, new))
    return change


def without(tool):
    def change(fleet, host):
        real = shutil.which
        fleet.monkeypatch.setattr(iteration_delivery.shutil, "which", lambda name, *args: None if name == tool else real(name, *args))
    return change


def missing_package(name):
    raise iteration_delivery.PackageNotFoundError(name)


def not_started(*args, **kwargs):
    raise PermissionError("program")


def unavailable(*args, **kwargs):
    raise subprocess.TimeoutExpired("program", 1)


@pytest.mark.parametrize("change,check,owner", [
    (profile("instance", '"http://127.0.0.1:9"', '"http://work.example.org"'), "instance", "instance profile owner"),
    (profile("instance", '"http://127.0.0.1:9"', "5"), "instance", "instance profile owner"),
    (profile("instance", "project_id = 9", 'project_id = "9"'), "delivery scope", "instance profile owner"),
    (profile("instance", "project_id = 9\n", ""), "delivery scope", "instance profile owner"),
    (profile("instance", "actor_id = 15", "actor_id = 0"), "delivery scope", "instance profile owner"),
    (profile("instance", f'repository = "{REPO}"', "repository = 5"), "repository", "instance profile owner"),
    (profile("instance", f'repository = "{REPO}"', 'repository = "acme"'), "repository", "instance profile owner"),
    (profile("instance", 'secret_ref = "pm"', "secret_ref = 5"), "credential: PM installation", "operator"),
    (profile("instance", 'pm = "PM_INSTALLATION"', "pm = 5"), "credential: PM installation", "operator"),
    (profile("instance", 'secret_ref = "pm"', 'secret_ref = ["pm"]'), "credential: PM installation", "operator"),
    (profile("instance", f'"{"1" * 32}"', "5"), "delivery scope", "instance profile owner"),
    (profile("instance", 'operator_secret_ref = "operator"', 'operator_secret_ref = "other"'), "credential: operator reader", "operator"),
    (lambda f, h: h.instance.write_text(h.instance.read_text().replace("runner_version", "other_version")), "runner", "host owner"),
    (lambda f, h: f.monkeypatch.setattr(iteration_delivery, "package_version", missing_package), "runner", "host owner"),
    (lambda f, h: (f.monkeypatch.setenv("not a name", "wcpm-i." + "c" * 64), profile("instance", '"PM_INSTALLATION"', '"not a name"')(f, h)),
     "credential: PM installation", "operator"),
    (profile("host", "state_root", "other_root"), "state root", "host owner"),
    (lambda f, h: profile("host", f'"{toml(h.state)}"', '""')(f, h), "state root", "host owner"),
    (lambda f, h: profile("host", f'"{toml(h.state)}"', "5")(f, h), "state root", "host owner"),
    (lambda f, h: profile("host", toml(h.state), toml(h.home))(f, h), "state root", "host owner"),
    (lambda f, h: (h.home.joinpath("locked").mkdir(mode=0o500), profile("host", toml(h.state), toml(h.home / "locked" / "state"))(f, h)),
     "state root", "host owner"),
    (profile("host", "[delivery.hooks]", "[delivery]\nremote = 5\n[delivery.hooks]"), "checkout", "host owner"),
    (profile("host", "[delivery.hooks]", '[delivery]\nremote = "other"\n[delivery.hooks]'), "checkout", "host owner"),
    (profile("host", f'"{HOOKS}/release-hook"', "5"), "release plan: deploy hook", "host owner"),
    (lambda f, h: h.write_profiles(runtimes="[runtime]\ndesk = 5\n"), "runtime: desk", "host owner"),
    (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "always"\n'), "runtime: desk", "host owner"),
    (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "session"\n'), "runtime: desk", "host owner"),
    (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "session"\nargv = ["not-installed"]\n'), "runtime: desk", "host owner"),
    (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "always"\nargv = ["git"]\n'), "runtime: desk", "host owner"),
    (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "queue"\n'), None, None),
    (without("git"), "tool: git", "host owner"), (without("gh"), "tool: gh", "host owner"),
    (lambda f, h: f.monkeypatch.setattr(iteration_delivery.subprocess, "run", unavailable), "GitHub access", "host owner"),
    (lambda f, h: (h.instance.write_text(h.instance.read_text().replace("runner_version", "other_version")),
                   f.monkeypatch.setattr(iteration_delivery, "package_version", missing_package)), "runner", "host owner"),
    (lambda f, h: f.monkeypatch.setattr(iteration_delivery.subprocess, "run", not_started), "GitHub access", "host owner"),
    (lambda f, h: h.checkout.rename(h.home / "moved"), "checkout", "host owner"),
    (profile("instance", 'pm = "PM_INSTALLATION"', 'pm = "PM_INSTALLATION", unused = 5'), None, None),
])
def test_profile_that_cannot_be_used_is_a_named_prerequisite(fleet, change, check, owner):
    host = fleet.first
    host.task_journal()
    change(fleet, host)
    code, result = host.run("--plan", fleet.plan, "--check")
    blocked = {row["check"]: row["owner"] for row in result["checks"] if row["status"] == "blocked"}
    assert (blocked == {} and code == 0) if check is None else (code == 2 and blocked.get(check) == owner), blocked
    assert fleet.authority.writes == []


@pytest.mark.parametrize("change,check,reason", [
    ({"project_id": 8}, "release plan: scope", "the plan names another project"),
    ({"repository": "acme/other"}, "release plan: scope", "the plan names another project"),
    ({"instance": "https://other.example.test"}, "release plan: scope", "the plan names another project"),
    ({"pass_environment": ["OPERATOR_KEY"]}, "release plan: hook environment", "WorkChord credentials cannot be passed"),
    ({"pass_environment": ["TARGET_STATE", "NOT_SET_HERE"]}, "release plan: hook environment", "set NOT_SET_HERE")])
def test_plan_that_does_not_fit_this_host_is_a_named_prerequisite(fleet, change, check, reason):
    host, plan = fleet.first, load_json(fleet.plan)
    host.task_journal()
    if "pass_environment" in change:
        plan["deployment"].update(change)
    else:
        plan.update(change)
    fleet.plan.write_text(json.dumps(plan))
    code, result = host.run("--plan", fleet.plan)
    blocked, = (row for row in result["checks"] if row["status"] == "blocked")
    assert code == 2 and blocked["check"] == check and blocked["reason"].startswith(reason), blocked
    assert fleet.authority.writes == []


@pytest.mark.parametrize("text", [None, "{", "[]", "{}", '{"release_id": [10]}', '{"release_id": 11}'])
def test_decision_that_names_no_release_of_this_host_is_a_named_prerequisite(fleet, text):
    host, path = fleet.first, fleet.root / "decision.json"
    host.task_journal()
    if text is not None:
        path.write_text(text)
    code, result = host.run("--plan", fleet.plan, "--decision", path)
    blocked, = ((row["check"], row["owner"]) for row in result["checks"] if row["status"] == "blocked")
    assert code == 2 and blocked == ("decision: decision.json", "release approver") and fleet.authority.writes == []


@pytest.mark.parametrize("option,state", [
    *((option, state) for option in ("--plan", "--decision") for state in STATES),
    # A pass finds a journal by listing its directory, so it exists and has a usable name.
    *(("a journal", state) for state in STATES if state not in {"missing", "name too long", "NUL in the path"})])
def test_unusable_input_is_a_named_prerequisite(fleet, option, state):
    host = fleet.first
    host.task_journal()
    if option == "a journal":
        with unusable(host.deliveries / "task-2.json", state):
            code, result = host.run()
        expected = "journal: task-2.json", "operator"
    else:
        with unusable(fleet.root / "given" / "input.json", state) as path:
            code, result = host.run("--plan", fleet.plan, option, path)
        expected = ("release plan" if option == "--plan" else f"decision: {path.name}"), "release approver"
    blocked = {(row["check"], row["owner"]): row["reason"] for row in result["checks"] if row["status"] == "blocked"}
    assert code == 2 and expected in blocked and fleet.authority.writes == []
    if option == "--plan":
        assert blocked[expected] == shown(path, state)


@pytest.mark.parametrize("version", [1, 3, None])
def test_delivery_journal_of_another_format_is_named_and_not_read(fleet, version):
    host = fleet.first
    host.task_journal(**({"schema_version": version} if version else {}))
    if version is None:
        path = host.deliveries / "task-1.json"
        path.write_text(json.dumps({key: value for key, value in load_json(path).items() if key != "schema_version"}))
    code, result = host.run()
    blocked, = ((row["check"], row["owner"]) for row in result["checks"] if row["status"] == "blocked")
    assert code == 2 and blocked == ("journal: task-1.json", "operator") and fleet.authority.writes == []


def test_step_of_a_submitted_delivery_is_not_replaced_by_the_route_of_a_worker(fleet):
    host = fleet.first
    host.task_journal()
    step = {"stage": "merged", "next_owner": {"role": "pm", "actor_id": 15}, "next_action": "recover_fence", "blocker": "why"}
    fleet.monkeypatch.setattr(iteration_delivery, "coordinate_delivery", lambda *args, **kwargs: step)
    entry, = host.run()[1]["deliveries"]
    assert (entry["next_action"], entry["blocker"]) == ("recover_fence", "why") and "runtime" not in entry


def test_other_files_of_the_deliveries_directory_are_not_taken_for_journals(fleet):
    host = fleet.first
    host.task_journal()
    (host.deliveries / "review.json").write_text(json.dumps({"schema_version": 2, "candidate": {}, "observations": []}))
    (host.deliveries / "notes.txt").write_text("{")
    code, result = host.run()
    assert code == 2 and [row["journal"] for row in result["deliveries"]] == ["task-1.json"] and result["releases"] == []


def test_short_value_of_a_secret_reference_does_not_garble_the_output(fleet):
    host = fleet.first
    host.task_journal()
    host.instance.write_text(host.instance.read_text().replace("secret_refs = { ", 'secret_refs = { short = "SHORT", '))
    fleet.monkeypatch.setenv("SHORT", "waiting")
    code, result = host.run()
    assert code == 2 and result["action"] == "waiting"


def test_unexpected_answer_to_the_activation_is_a_named_hold(fleet):
    host = fleet.first
    host.task_journal()
    answer(fleet, "/activate", httpx.Response(200, json={}))
    code, result = host.run()
    assert code == 2 and (result["action"], result["reason"], result["owner"]) == ("hold", "check_writer_receipt", "operator")
    assert "generation" in result["corrective_action"]


def test_command_line_runs_the_pass(fleet):
    host = fleet.first
    fleet.monkeypatch.setenv("PM_INSTALLATION", INSTALLATIONS["1" * 32])
    fleet.capsys.readouterr()
    assert iteration_publish.main([
        "deliver", "--instance-profile", str(host.instance), "--host-profile", str(host.host), "--repository-root", str(host.checkout),
        "--expected-generation", "0", "--check"]) == 0
    assert json.loads(fleet.capsys.readouterr().out)["action"] == "ready"


@pytest.mark.parametrize("part,response,owner,reason", [
    ("/iterations/9", httpx.Response(404, json={}), "pm", "reconcile_server_state"),
    ("/iterations/9", httpx.Response(200, text="<html>"), "runtime", "check_server_data"),
    ("/iterations/9", httpx.Response(200, json=[]), "operator", "unknown shape"),
    ("/agent/capabilities", {"scopes": ["planning:read"], "actor": {"id": 15, "role": "pm", "enabled": True, "scopes": ["planning:read"]}},
     "operator", "Have the operator restore")])
def test_contract_that_cannot_be_confirmed_names_who_can_correct_it(fleet, part, response, owner, reason):
    host = fleet.first
    host.task_journal()
    if isinstance(response, dict):
        fleet.monkeypatch.setenv("PM_INSTALLATION", INSTALLATIONS["1" * 32])
        response = httpx.Response(200, json={"api_contract": "workchord-agent/v1", "access_notice": None,
                                             "features": ["actor-task-assignments"], **response})
    answer(fleet, part, response)
    code, result = host.run()
    blocked, = (row for row in result["checks"] if row["check"] == "WorkChord contract")
    assert code == 2 and blocked["owner"] == owner and reason in blocked["reason"], blocked


def test_missing_prerequisites_of_the_host_are_named_together_before_the_server_is_asked(fleet):
    host = fleet.first
    host.task_journal()
    fleet.monkeypatch.delenv("OPERATOR_KEY")
    host.write_profiles(runner="0.0.1", stages='["plan", "merge"]')
    asked = []
    real = fleet.authority.handler
    fleet.monkeypatch.setattr(fleet.authority, "handler", lambda request: (asked.append(request), real(request))[1])
    code, result = host.run()
    assert {row["check"] for row in result["checks"] if row["status"] == "blocked"} == {
        "credential: operator reader", "runner", "stage: deploy"} and asked == []


def test_active_writer_is_replaced_only_with_an_explicit_handover(fleet):
    host = fleet.first
    host.task_journal()
    code, result = host.run()
    assert result["generation"] == 1 and fleet.authority.writes == [("POST", f"/agent/me/pm-harnesses/{'1' * 32}/activate")]
    fleet.authority.writes.clear()
    args = host.args()
    args.handover = False
    fleet.capsys.readouterr()
    assert deliver(args, provider=fleet.world.provider) == 2
    blocked, = (row for row in json.loads(fleet.capsys.readouterr().out)["checks"] if row["status"] == "blocked")
    assert (blocked["check"], blocked["owner"]) == ("writer", "operator") and "check_existing_writer" in blocked["reason"]
    assert fleet.authority.writes == [] and host.run()[1]["generation"] == 2
    # The journal names the coordinator that continued it last, also when nothing else changed.
    assert load_json(host.deliveries / "task-1.json")["owner"] == {"actor_id": 15, "installation_id": "1" * 32, "generation": 2}


def test_attempt_of_a_dead_coordinator_is_recorded_as_interrupted(fleet):
    host, provider = fleet.first, fleet.world.provider
    host.task_journal()
    host.run("--plan", fleet.plan, *host.decision("cut"))
    real = provider.create_tag

    def dies(*args):
        real(*args)
        raise Killed

    with fleet.monkeypatch.context() as patch:
        patch.setattr(provider, "create_tag", dies)
        with pytest.raises(Killed):
            host.run(*host.decision("tag", commit=fleet.world.merges[2]))
    host.run()
    tag = load_json(host.journal)["operations"]["tag"]
    assert [attempt["outcome"] for attempt in tag["attempts"]] == ["interrupted"] and tag["receipt"]


def test_only_a_delivery_may_take_the_writer_of_a_closed_iteration(fleet):
    from app.cli.iteration_coordinator import Connection, Pause, Scope, activate

    async def take(**options):
        async with httpx.AsyncClient(base_url="http://127.0.0.1:9") as client:
            return await activate(Scope(9, 9, 15, "1" * 32), Connection(client, INSTALLATIONS["1" * 32]), fleet.authority.generation,
                                  handover=True, **options)

    assert asyncio.run(take()).generation == 1
    fleet.authority.closed_on = "2026-12-20"
    with pytest.raises(Pause, match="check_iteration"):
        asyncio.run(take())
    assert fleet.authority.generation == 1 and asyncio.run(take(require_open=False)).generation == 2


def test_journal_that_another_process_holds_is_left_alone(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    before = {name: (host.deliveries / name).read_bytes() for name in ("task-1.json", "release-10.json")}
    with iteration_publish._journal_lock(host.deliveries / "task-1.json"), iteration_publish._journal_lock(host.journal):
        code, result = host.run(*decision)
    assert code == 2 and all("busy" in row["blocker"] for row in (*result["deliveries"], *result["releases"])), result
    assert {name: (host.deliveries / name).read_bytes() for name in before} == before and fleet.target.effects() == []


def test_first_pass_of_a_new_host_creates_its_directory(fleet):
    host = fleet.first
    fleet.monkeypatch.setenv("PM_INSTALLATION", INSTALLATIONS["1" * 32])
    args = host.args()
    # No writer is active yet, so there is nothing to hand over.
    args.handover = False
    assert deliver(args, provider=fleet.world.provider) == 0
    assert json.loads(fleet.capsys.readouterr().out)["action"] == "complete" and host.deliveries.is_dir()


def test_check_reports_readiness_without_a_write(fleet):
    fleet.first.task_journal()
    code, result = fleet.first.run("--plan", fleet.plan, "--check")
    assert code == 0 and result["action"] == "ready"
    assert {row["check"] for row in result["checks"]} == {
        "profile location", "profile secrets", "instance", "delivery scope", "repository", "credential: PM installation",
        "credential: operator reader", "runner", "state root", "stage: deploy", "tool: git", "tool: gh", "GitHub access", "checkout",
        "release plan: portable", "release plan: scope", "release plan: task 1 journal", "release plan: target hook",
        "release plan: maintenance hook", "release plan: deploy hook", "release plan: acceptance hook",
        "release plan: hook environment", "WorkChord contract", "iteration", "PM installation", "writer", "operator reader"}
    assert fleet.authority.writes == [] and not fleet.first.journal.exists()


def test_second_host_with_other_paths_finishes_an_interrupted_deployment(fleet):
    first, second = fleet.first, fleet.second
    decision = fleet.authorize_deployment(first)
    real = subprocess.run

    def dies(argv, **kwargs):
        result = real(argv, **kwargs)
        if argv[-1] == "deploy":
            raise Killed
        return result

    with fleet.monkeypatch.context() as patch:
        patch.setattr(iteration_release.subprocess, "run", dies)
        with pytest.raises(Killed):
            first.run(*decision)
    shutil.copytree(first.deliveries, second.deliveries)
    code, result = second.run()
    assert code == 0 and result["generation"] == 3 and result["releases"][0]["shipped"]
    assert fleet.target.effects() == ["maintenance", "deploy", "acceptance"]
    owner = load_json(second.journal)["owner"]
    assert owner == {"actor_id": 15, "installation_id": "2" * 32, "generation": 3}
    # The first host still holds its old copy. Neither a stale generation nor a fresh one repeats the effect.
    code, result = first.run(generation=2)
    assert code == 2 and "check_existing_writer" in json.dumps(result)
    code, result = first.run()
    assert fleet.target.effects() == ["maintenance", "deploy", "acceptance"] and len(fleet.world.server.puts) == 1


@pytest.mark.parametrize("fault,reason", [
    ("no-evidence", "Cannot read the maintenance evidence deployment-1-maintenance.json (FileNotFoundError ENOENT)"),
    ("not-json", "Cannot read the maintenance evidence deployment-1-maintenance.json (JSONDecodeError)"),
    ("list", "Expected a JSON object in the maintenance evidence deployment-1-maintenance.json"),
    ("unreadable", "The hook output deployment-1-maintenance.json cannot be checked for credentials (PermissionError EACCES); restore access to it"),
    ("directory", "The hook output deployment-1-maintenance.json cannot be checked for credentials (IsADirectoryError EISDIR); restore access to it"),
])
def test_unusable_evidence_is_named_by_its_file_on_both_hosts(fleet, fault, reason):
    first, second = fleet.first, fleet.second
    decision = fleet.authorize_deployment(first)
    fleet.target.fault(maintenance=fault)
    code, result = first.run(*decision)
    assert code == 2 and result["releases"][0]["next_action"] == "authorize_deployment"
    evidence = first.deliveries / "release-10.json.evidence" / "deployment-1-maintenance.json"
    if fault == "unreadable":
        evidence.chmod(0o600)
    if fault == "directory":
        evidence.rmdir()
    shutil.copytree(first.deliveries, second.deliveries)
    second.run()
    for host in (first, second):
        assert load_json(host.journal)["operations"]["deployment-1"]["hooks"]["maintenance"]["reason"] == reason
    fleet.target.fault()
    code, result = second.run(*second.decision("deployment", commit=fleet.world.merges[2], attempt=2))
    assert code == 0 and result["deliveries"][0]["stage"] == "deployed"
    assert load_json(second.journal)["operations"]["deployment-1"]["hooks"]["maintenance"]["reason"] == reason


def test_evidence_of_a_release_that_this_pass_started_by_a_plan_is_named_too(fleet):
    host, commit = fleet.first, fleet.world.merges[2]
    host.task_journal()
    fleet.target.fault(maintenance="not-json")
    host.run("--plan", fleet.plan, *host.decision("cut"), *host.decision("tag", commit=commit),
             *host.decision("deployment", commit=commit, attempt=1))
    assert load_json(host.journal)["operations"]["deployment-1"]["hooks"]["maintenance"]["reason"] == (
        "Cannot read the maintenance evidence deployment-1-maintenance.json (JSONDecodeError)")


def test_operating_system_error_names_only_a_file_that_moves_with_the_journal(fleet):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    evidence = host.deliveries / "release-10.json.evidence"
    evidence.write_text("not a directory")
    code, result = host.run(*decision)
    expected = "Read unavailable (FileExistsError EEXIST for release-10.json.evidence); retry the pass"
    assert code == 2 and result["releases"][0]["blocker"] == expected and fleet.target.effects() == []
    assert load_json(host.journal)["next"]["blocker"] == expected
    evidence.unlink()
    assert host.run()[0] == 0


def test_replaced_coordinator_stops_at_the_next_side_effect(fleet):
    first, second = fleet.first, fleet.second
    decision = fleet.authorize_deployment(first)
    real = subprocess.run

    def replaced_during_backup(argv, **kwargs):
        result = real(argv, **kwargs)
        if argv[-1] == "maintenance":
            fleet.authority.generation, fleet.authority.active = 7, second.installation
        return result

    with fleet.monkeypatch.context() as patch:
        patch.setattr(iteration_release.subprocess, "run", replaced_during_backup)
        code, result = first.run(*decision)
    assert code == 2 and "no longer the confirmed writer (writer_changed)" in result["releases"][0]["blocker"]
    assert fleet.target.effects() == ["maintenance"] and fleet.world.server.puts == []


def test_two_coordinators_race_and_one_owns_the_deployment(fleet):
    first, second = fleet.first, fleet.second
    decision = fleet.authorize_deployment(first)
    shutil.copytree(first.deliveries, second.deliveries)
    generation, barrier, outcomes = fleet.authority.generation, threading.Barrier(2), {}
    real = iteration_delivery.activate

    async def together(*args, **kwargs):
        barrier.wait(timeout=20)
        return await real(*args, **kwargs)

    fleet.monkeypatch.setattr(iteration_delivery, "activate", together)
    fleet.monkeypatch.setenv("PM_INSTALLATION", INSTALLATIONS["1" * 32])

    def compete(host):
        outcomes[host] = deliver(host.args(*decision, generation=generation), provider=fleet.world.provider)

    threads = [threading.Thread(target=compete, args=(host,)) for host in (first, second)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)
    assert sorted(outcomes.values()) == [0, 2]
    assert fleet.target.effects() == ["maintenance", "deploy", "acceptance"]
    assert len(fleet.world.server.deployments) == 1 and len(fleet.world.server.puts) == 1


ADAPTER = """import json, os, sys
query = json.load(sys.stdin)
print(json.dumps({"resumable": query["session_id"] == "live-session" and not {"OPERATOR_KEY", "PM_INSTALLATION"} & set(os.environ)}))
"""


def runtimes(fleet, resume):
    script = fleet.root / "adapter.py"
    script.write_text(ADAPTER)
    return f'[runtime.desk]\nresume = "{resume}"\nargv = ["{sys.executable}", "{toml(script)}"]\n'


@pytest.mark.parametrize("configured,session,run_status,action,owner", [
    ("session", "live-session", "running", "resume_session", "worker"),
    ("session", "gone-session", "running", "requeue_for_new_attempt", "pm"),
    ("queue", "live-session", "running", "requeue_for_new_attempt", "pm"),
    (None, "live-session", "running", "hold", "operator"),
    ("session", "live-session", "abandoned", "requeue_for_new_attempt", "pm"),
    # The submission committed and only its reply was lost: no new attempt.
    ("queue", "gone-session", "succeeded", "confirm_submit", "worker"),
])
def test_unfinished_worker_step_is_routed_by_its_runtime_adapter(fleet, configured, session, run_status, action, owner):
    host = fleet.first
    host.write_profiles(runtimes=runtimes(fleet, configured) if configured else "")
    host.task_journal(stage="pushing")
    before = (host.deliveries / "task-1.json").read_bytes()
    fleet.run_state(run_status, session=session)
    fleet.task_state("resolved" if run_status == "succeeded" else "active")
    code, result = host.run()
    entry, = result["deliveries"]
    assert code == 2 and (entry["next_action"], entry["next_owner"]["role"]) == (action, owner)
    assert entry["runtime"] == {"kind": "desk", "model": "m"} and session not in json.dumps(result)
    # The coordinator has no worker credential and leaves the worker's journal and claim alone.
    assert (host.deliveries / "task-1.json").read_bytes() == before
    assert {path for _, path in fleet.authority.writes} == {f"/agent/me/pm-harnesses/{'1' * 32}/activate"}


def test_publication_without_an_authorization_stays_the_step_of_the_coordinator(fleet):
    host = fleet.first
    host.task_journal(stage="prepared")
    record = load_json(host.deliveries / "task-1.json")
    record["supervisor"]["publication_authorized"] = False
    (host.deliveries / "task-1.json").write_text(json.dumps(record))
    fleet.run_state("running")
    fleet.task_state("active")
    fleet.world.server.tasks[1]["external_links"] = []
    code, result = host.run()
    entry, = result["deliveries"]
    assert code == 2 and (entry["next_action"], entry["next_owner"]["role"]) == ("authorize_publication", "coordinator"), entry


def test_run_without_a_recorded_session_is_requeued(fleet):
    host = fleet.first
    host.write_profiles(runtimes=runtimes(fleet, "session"))
    # The submission of a run whose journal never recorded a pull request was returned.
    host.task_journal(stage="pushing", pr=None)
    fleet.task_state("active")
    fleet.world.server.tasks[1]["external_links"].append({"provider": "github", "url": "https://github.com/acme/demo/tree/x",
                                                          "metadata_json": None})
    for status in ("running", "succeeded"):
        fleet.run_state(status)
        fleet.authority.runs[51].update(harness_sessions=None, tool_name="desk")
        code, result = host.run()
        entry, = result["deliveries"]
        assert (entry["next_action"], entry["next_owner"]["role"]) == ("requeue_for_new_attempt", "pm"), entry
        assert status == "succeeded" or entry["runtime"]["kind"] == "desk"


@pytest.mark.parametrize("adapter", ["import sys; sys.exit(3)", "print('{\"resumable\": true}'); raise SystemExit(3)", "print('not json')", "print('[]')", "print('null')",
                                     "import time; time.sleep(60)", None])
def test_adapter_that_fails_leaves_the_claim_and_asks_for_a_new_attempt(fleet, adapter):
    host = fleet.first
    if adapter is None:
        # Installed when the profile was checked, but it cannot be started.
        script = fleet.root / "adapter"
        script.write_text("#!/nonexistent/interpreter\n")
        script.chmod(0o755)
        argv = [str(script)]
    else:
        argv = [sys.executable, "-c", adapter]
    host.write_profiles(runtimes=f'[runtime.desk]\nresume = "session"\nargv = {json.dumps(argv)}\n')
    host.task_journal(stage="pushing")
    before = (host.deliveries / "task-1.json").read_bytes()
    fleet.run_state("running", session="live-session")
    fleet.task_state("active")
    real = subprocess.run
    fleet.monkeypatch.setattr(iteration_delivery.subprocess, "run", lambda argv, **kwargs: real(
        argv, **{**kwargs, "timeout": 2 if kwargs.get("input") else kwargs.get("timeout")}))
    code, result = host.run()
    entry, = result["deliveries"]
    assert code == 2 and (entry["next_action"], entry["next_owner"]["role"]) == ("requeue_for_new_attempt", "pm"), entry
    assert "While the claim is live, the same worker can still resume" in entry["blocker"]
    assert (host.deliveries / "task-1.json").read_bytes() == before
    assert {path for _, path in fleet.authority.writes} == {f"/agent/me/pm-harnesses/{'1' * 32}/activate"}


REWORK = {"id": 44, "actor_id": 18, "state": "queued"}
DONE = {"id": 44, "actor_id": 18, "state": "fulfilled"}


@pytest.mark.parametrize("journal,run_status,task,newer,action,owner,stage", [
    # Accepted and closed: nothing sends the task to another attempt.
    ("pushing", "abandoned", ("closed", None, True), [DONE], "deliver_release", "coordinator", "superseded"),
    ("pushing", "abandoned", ("closed", None, True), [], "deliver_release", "coordinator", "superseded"),
    ("submitting", "succeeded", ("closed", None, True), [], "confirm_submit", "worker", "submitting"),
    ("submitting", "succeeded", ("closed", None, True), [DONE], "deliver_release", "coordinator", "superseded"),
    ("submitted", None, ("closed", None, True), [DONE], "deliver_release", "coordinator", "superseded"),
    ("pushing", "abandoned", ("closed", None, False), [], "reconcile", "pm", "pushing"),
    # Implemented, and waiting for its review or merge.
    ("pushing", "abandoned", ("resolved", None, False), [DONE], "review", "reviewer", "superseded"),
    ("submitted", None, ("resolved", None, False), [DONE], "review", "reviewer", "superseded"),
    ("submitting", "succeeded", ("resolved", None, False), [{**REWORK, "state": "cancelled"}], "confirm_submit", "worker", "submitting"),
    # Returned for rework.
    ("pushing", "abandoned", ("active", None, False), [REWORK], "continue_newer_attempt", "worker", "superseded"),
    ("submitting", "succeeded", ("active", None, False), [REWORK], "continue_newer_attempt", "worker", "superseded"),
    ("submitted", None, ("active", None, False), [REWORK], "continue_newer_attempt", "worker", "superseded"),
    ("submitted", None, ("active", None, False), [], "requeue_for_new_attempt", "pm", "submitted"),
    ("submitted", None, ("active", None, False), [{**REWORK, "state": "cancelled"}], "requeue_for_new_attempt", "pm", "submitted"),
    ("submitted", None, ("active", None, False), [DONE], "requeue_for_new_attempt", "pm", "submitted"),
    ("pushing", "running", ("active", None, False), [DONE], "requeue_for_new_attempt", "pm", "pushing"),
    # Withdrawn or postponed.
    ("pushing", "abandoned", ("active", "canceled", False), [], None, None, "withdrawn"),
    ("submitted", None, ("resolved", "superseded", False), [], None, None, "withdrawn"),
    ("pushing", "abandoned", ("postponed", None, False), [], "hold", "pm", "pushing"),
])
def test_task_state_decides_before_a_leftover_journal(fleet, journal, run_status, task, newer, action, owner, stage):
    host = fleet.first
    status, displayed, accepted = task
    known = {"submitted": iteration_publish.VERIFIED}
    host.task_journal(stage=known.get(journal, journal))
    before = (host.deliveries / "task-1.json").read_bytes()
    fleet.run_state(run_status)
    fleet.task_state(status, displayed=displayed, accepted=accepted)
    fleet.world.server.tasks[1]["external_links"][0]["metadata_json"]["merged"] = accepted
    fleet.authority.assignments += newer
    code, result = host.run()
    entry, = result["deliveries"]
    assert (entry["next_action"], (entry["next_owner"] or {}).get("role")) == (action, owner), entry
    assert entry["stage"] == known.get(stage, stage) and code == (2 if action else 0)
    if action == "continue_newer_attempt":
        assert entry["next_owner"]["actor_id"] == 18 and "Assignment 44" in entry["blocker"]
    assert (host.deliveries / "task-1.json").read_bytes() == before


def test_implemented_or_accepted_work_is_never_sent_to_a_new_attempt(fleet):
    host = fleet.first
    for accepted in (False, True):
        fleet.task_state("closed" if accepted else "resolved", accepted=accepted)
        for stage in ("prepared", "pushing", "creating_pr", "pr_confirmed", "submitting"):
            for run_status in ("running", "abandoned", "failed", "stale", "succeeded", "completed"):
                for newer in ([], [DONE], [REWORK], [{**REWORK, "state": "cancelled"}]):
                    host.task_journal(stage=stage)
                    fleet.run_state(run_status)
                    fleet.authority.assignments = [{"id": 41, "actor_id": 16, "state": "accepted"}, *newer]
                    entry, = host.run()[1]["deliveries"]
                    assert entry["next_action"] in {"deliver_release", "review", "confirm_submit"}, (
                        accepted, stage, run_status, newer, entry)


def test_leftover_journals_of_a_deployed_task_do_not_keep_the_delivery_open(fleet):
    host = fleet.first
    host.task_journal(stage="pushing", name="abandoned", assignment_id=40, run_id=50)
    host.task_journal(stage="submitting", name="unconfirmed")
    fleet.run_state("succeeded")
    fleet.authority.runs[50] = {**fleet.authority.runs[51], "id": 50, "assignment_id": 40, "status": "abandoned"}
    code, result = host.run()
    assert code == 2 and "requeue_for_new_attempt" not in json.dumps(result)
    unconfirmed, = (row for row in result["deliveries"] if row["journal"] == "unconfirmed.json")
    assert "resumes the journal to confirm it" in unconfirmed["blocker"]
    code, result = host.run(*fleet.authorize_deployment(host))
    assert code == 0 and result["action"] == "complete", result
    assert {row["journal"]: row["stage"] for row in result["deliveries"]} == {
        "abandoned.json": "superseded", "task-1.json": "deployed", "unconfirmed.json": "submitting"}
    assert fleet.target.effects() == ["maintenance", "deploy", "acceptance"]


def test_damaged_journal_is_named_and_does_not_hide_the_others(fleet):
    host = fleet.first
    host.task_journal()
    host.task_journal(name="damaged", supervisor={"operations": {}})
    code, result = host.run()
    rows = {row["journal"]: row for row in result["deliveries"]}
    assert code == 2 and rows["task-1.json"]["next_action"] == "deliver_release"
    assert rows["damaged.json"]["next_owner"]["role"] == "operator" and "damaged.json" in rows["damaged.json"]["blocker"]
    fleet.authorize_deployment(host)
    journal = load_json(host.journal)
    del journal["plan"]["project_id"]
    host.journal.write_text(json.dumps(journal))
    code, result = host.run()
    assert code == 2 and result["reason"] == "missing_prerequisites"
    assert {row["check"] for row in result["checks"] if row["status"] == "blocked"} == {"journal: release-10.json"}
    complete = {**journal, "plan": {**load_json(fleet.plan), "instance": "http://127.0.0.1:9/api", "unknown": 1}}
    host.journal.write_text(json.dumps(complete))
    code, result = host.run()
    assert {row["check"] for row in result["checks"] if row["status"] == "blocked"} == {"journal: release-10.json"}
    host.journal.write_text(json.dumps({"kind": "release-closeout"}))
    code, result = host.run()
    assert {(row["check"], row["owner"]) for row in result["checks"] if row["status"] == "blocked"} == {
        ("journal: release-10.json", "operator")}


@pytest.mark.parametrize("other", [{"actor_id": 17}, {"assignment_id": 42}, {"task_id": 2}])
def test_run_of_another_actor_cannot_be_adopted(fleet, other):
    host = fleet.first
    host.write_profiles(runtimes=runtimes(fleet, "session"))
    host.task_journal(stage="pushing")
    fleet.run_state("running", session="live-session")
    fleet.authority.runs[51].update(other)
    code, result = host.run()
    assert code == 2 and "cannot be adopted" in result["deliveries"][0]["blocker"]


def test_each_journal_kind_gets_its_own_provider_adapter(fleet):
    host, used = fleet.first, []
    host.task_journal()
    real = iteration_delivery.coordinate_delivery
    fleet.monkeypatch.setattr(iteration_delivery, "coordinate_delivery", lambda *args, provider, **kwargs: (
        used.append(provider), real(*args, provider=provider, **kwargs))[1])
    fleet.monkeypatch.setattr(iteration_release, "continue_release", lambda ctx, *args: (used.append(ctx.provider), ctx.save()))
    fleet.monkeypatch.setenv("PM_INSTALLATION", INSTALLATIONS[host.installation])
    deliver(host.args("--plan", fleet.plan))
    assert [type(provider) for provider in used] == [iteration_publish.GitHubCli, iteration_release.ReleaseGitHub]


def test_journal_of_another_project_and_unreadable_journal_are_named(fleet):
    host = fleet.first
    for foreign in ({"project_id": 8}, {"repository": "acme/other"}, {"instance": "https://other.example.test/api"}):
        host.task_journal(**foreign)
        before = (host.deliveries / "task-1.json").read_bytes()
        code, result = host.run()
        row, = result["deliveries"]
        assert code == 2 and "belongs to another project, repository or WorkChord instance" in row["blocker"]
        assert (row["next_action"], row["next_owner"]["role"]) == ("reconcile", "operator")
        assert (host.deliveries / "task-1.json").read_bytes() == before
        # The same before the submission, when the pass would only route the worker's step.
        host.task_journal(stage="pushing", **foreign)
        fleet.run_state("running")
        fleet.task_state("active")
        row, = host.run()[1]["deliveries"]
        assert "belongs to another project" in row["blocker"] and row["next_owner"]["role"] == "operator"
        fleet.task_state("closed", accepted=True)
    # Another PM's journal is the operator's to reconcile, and it does not hide the others.
    host.task_journal()
    host.task_journal(2, assignment_id=42, run_id=52, owner={"actor_id": 99, "installation_id": "9" * 32, "generation": 1})
    code, result = host.run()
    rows = {row["journal"]: row for row in result["deliveries"]}
    assert code == 2 and rows["task-1.json"]["next_action"] == "deliver_release"
    assert (rows["task-2.json"]["next_action"], rows["task-2.json"]["next_owner"]["role"]) == ("reconcile", "operator")
    assert "PM actor 99" in rows["task-2.json"]["blocker"]
    (host.deliveries / "task-2.json").write_text("{")
    code, result = host.run()
    assert code == 2 and result["reason"] == "missing_prerequisites"
    assert "journal: task-2.json" in {row["check"] for row in result["checks"] if row["status"] == "blocked"}


def test_release_command_refuses_a_supervised_journal(fleet):
    host = fleet.first
    fleet.authorize_deployment(host)
    args = iteration_publish.build_parser().parse_args(["release", "--journal", str(host.journal)])
    with pytest.raises(Hold, match="continue it with deliver"):
        iteration_release.release(args)
    args = iteration_publish.build_parser().parse_args(["release", "--journal", str(host.home / "new.json"), "--plan", str(fleet.plan)])
    with pytest.raises(Hold, match="run it with deliver"):
        iteration_release.release(args)


@pytest.mark.parametrize("deployed", [False, True])
@pytest.mark.parametrize("task,newer,action,owner,stage", [
    (("active", None), [], "reconcile", "pm", "reopened"),
    (("active", None), [DONE], "reconcile", "pm", "reopened"),
    (("active", None), [{**REWORK, "state": "cancelled"}], "reconcile", "pm", "reopened"),
    (("closed", None), [], "reconcile", "pm", "reopened"),
    (("resolved", None), [], "reconcile", "pm", "reopened"),
    (("postponed", None), [], "reconcile", "pm", "reopened"),
    (("active", "canceled"), [REWORK], "reconcile", "pm", "reopened"),
    (("active", None), [REWORK], "continue_newer_attempt", "worker", "superseded"),
    (("resolved", None), [DONE], "review", "reviewer", "superseded"),
])
def test_task_reopened_after_its_acceptance_is_no_longer_reported_as_accepted(fleet, deployed, task, newer, action, owner, stage):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    if deployed:
        assert host.run(*decision)[0] == 0
    effects, puts, before = fleet.target.effects(), list(fleet.world.server.puts), (host.deliveries / "task-1.json").read_bytes()
    fleet.task_state(task[0], displayed=task[1])
    fleet.authority.assignments += newer
    code, result = host.run(*(() if deployed else decision))
    entry, = result["deliveries"]
    if deployed and task[1] == "canceled":
        # What was deployed stays deployed, and canceled work needs no delivery.
        assert code == 0 and (entry["stage"], entry["next_action"]) == ("withdrawn", None)
        return
    assert code == 2 and (entry["stage"], entry["next_action"], entry["next_owner"]["role"]) == (stage, action, owner), entry
    assert "acceptance" not in entry
    if action == "reconcile":
        assert entry["next_owner"]["actor_id"] == 15 and "reopened after its acceptance" in entry["blocker"]
    release, = result["releases"]
    if not deployed:
        assert (release["next_action"], release["next_owner"]) == ("reconcile", {"role": "pm", "actor_id": 15})
        assert "Task 1 was reopened after its acceptance" in release["blocker"]
    assert fleet.target.effects() == effects and fleet.world.server.puts == puts
    assert (host.deliveries / "task-1.json").read_bytes() == before


def test_accepted_task_that_was_canceled_before_its_deployment_goes_to_the_pm(fleet):
    host = fleet.first
    host.task_journal()
    # The server still knows the acceptance of the canceled task.
    fleet.task_state("closed", displayed="canceled", accepted=True)
    code, result = host.run()
    entry, = result["deliveries"]
    assert code == 2 and (entry["stage"], entry["next_action"], entry["next_owner"]["role"]) == ("reopened", "reconcile", "pm"), entry


@pytest.mark.parametrize("bare", [False, True])
@pytest.mark.parametrize("stage,run_status", [(iteration_publish.PENDING, None), ("submitting", "succeeded")])
def test_task_reopened_before_its_acceptance_was_recorded_is_not_requeued(fleet, stage, run_status, bare):
    host = fleet.first
    host.task_journal(stage=stage)
    fleet.run_state(run_status)
    fleet.task_state("active")
    if bare:
        # Another server version may say less about the link.
        fleet.world.server.tasks[1]["external_links"] = [{"url": f"https://github.com/{REPO}/pull/1", "metadata_json": {"merged": True}}]
    code, result = host.run()
    entry, = result["deliveries"]
    assert code == 2 and (entry["stage"], entry["next_action"], entry["next_owner"]["role"]) == ("reopened", "reconcile", "pm"), entry
    assert "already merged" in entry["blocker"]


@pytest.mark.parametrize("deployed", [False, True])
@pytest.mark.parametrize("lost", [False, True])
@pytest.mark.parametrize("unreadable", ["/tasks/1", "/agent/assignments/page"])
def test_unreadable_task_is_not_reported_as_accepted(fleet, deployed, unreadable, lost):
    host = fleet.first
    decision = fleet.authorize_deployment(host)
    if deployed:
        assert host.run(*decision)[0] == 0
    real = fleet.authority.handler

    def handler(request):
        if not request.url.path.endswith(unreadable):
            return real(request)
        if lost:
            raise httpx.ReadTimeout("no answer")
        return httpx.Response(503, json={})

    fleet.monkeypatch.setattr(fleet.authority, "handler", handler)
    code, result = host.run()
    entry, = result["deliveries"]
    assert code == 2 and (entry["next_action"], entry["next_owner"]["role"]) == ("reconcile", "coordinator"), entry
    assert "stage" not in entry and "acceptance" not in entry


def test_new_attempt_accepted_before_the_cut_finishes_the_old_journal_with_the_ship(fleet):
    host = fleet.first
    host.task_journal()
    merge = fleet.accept_another_attempt()
    code, result = host.run()
    entry, = result["deliveries"]
    assert code == 2 and (entry["stage"], entry["next_action"]) == ("superseded", "deliver_release")
    host.run("--plan", fleet.plan, *host.decision("cut"), *host.decision("tag", commit=merge))
    code, result = host.run(*host.decision("deployment", commit=merge, attempt=1))
    assert code == 0 and result["releases"][0]["release_commit"] == merge, result
    entry, = result["deliveries"]
    assert (entry["stage"], entry["next_action"]) == ("superseded", None)


def test_new_attempt_accepted_after_the_cut_needs_a_new_release_journal(fleet):
    host = fleet.first
    host.task_journal()
    old = fleet.world.merges[2]
    host.run("--plan", fleet.plan, *host.decision("cut"))
    fleet.task_state("active")
    assert host.run()[1]["releases"][0]["next_owner"]["role"] == "pm"
    merge = fleet.accept_another_attempt()
    # The release commit lacks the accepted work, so nothing is published from it.
    code, result = host.run(*host.decision("tag", commit=old))
    release, = result["releases"]
    assert code == 2 and "cut the release again" in release["blocker"] and merge in release["blocker"]
    assert release["next_owner"]["role"] == "coordinator" and fleet.world.provider.tags == {}
    host.journal.rename(host.home / "old-release.json")
    host.run("--plan", fleet.plan, *host.decision("cut"), *host.decision("tag", commit=merge))
    code, result = host.run(*host.decision("deployment", commit=merge, attempt=1))
    assert code == 0 and result["releases"][0]["release_commit"] == merge, result
    assert result["deliveries"][0]["stage"] == "superseded" and fleet.target.state()["commit"] == merge
