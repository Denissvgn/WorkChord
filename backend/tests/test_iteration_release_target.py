"""Exercise deployments that read their target back, on a disposable target with real hook processes."""

import base64
from dataclasses import replace
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import httpx
import pytest

from app.cli import iteration_release
from app.cli.iteration_ci import Hold, journal_text, load_json, naming_files_beside
from app.cli.iteration_release import (
    AwaitingDecision, Context, Host, StaleOwner, TaskReopened, _advance, _record_decision, continue_release, validate_plan,
)
from tests.support import delivery_target
from tests.support.host_names import HOOKS
from tests.test_iteration_release import Provider, Server, World, digest, git


SECRET = "disposable-target-password"
KEY = base64.b64encode(Ed25519PrivateKey.from_private_bytes(bytes([7]) * 32).public_key().public_bytes_raw()).decode()


def now():
    return datetime.now(timezone.utc).isoformat()


class Killed(BaseException):
    """The coordinator process ends here."""


def install_hook(directory: Path) -> Path:
    path = directory / "release-hook"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!{sys.executable}\n" + Path(delivery_target.__file__).read_text())
    path.chmod(0o755)
    return path


class Target:
    """A release cut and authorized for deployment, one host, and the target it deploys to."""

    def __init__(self, root: Path, monkeypatch, *, ship_at="deployment", window=None, publish=False):
        self.world, self.root, self.monkeypatch = World(root), root / "target", monkeypatch
        self.root.mkdir()
        # The target runs the commit that the release was built on.
        self.old = git(self.world.repo, "rev-list", "--max-parents=0", "main")
        self.set(commit=self.old, version="1.1.0", idle=True, healthy=True, fence=None, deployment_id=None, backup=None)
        monkeypatch.setenv("TARGET_STATE", str(self.root))
        monkeypatch.setenv("TARGET_PASSWORD", SECRET)
        monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "disposable-operator-key")
        self.hook = install_hook(root / HOOKS)
        self.journal = self.world.journal
        self.world.task_journal()
        sha256 = hashlib.sha256(self.hook.read_bytes()).hexdigest()
        self.plan = load_json(self.world.plan(
            tasks=[{"task_id": 1, "journal": "task-1.json"}, {"task_id": 2}],
            deployment={"environment": "shared", "acceptance_key": KEY, "pass_environment": ["TARGET_STATE", "TARGET_PASSWORD"],
                        "hooks": {name: {"ref": "release-hook", "sha256": sha256, "args": [name], "timeout_seconds": 60}
                                  for name in ("target", "maintenance", "deploy", "acceptance")}}))
        for name in () if publish else ("protected_docs", "provider_release"):
            del self.plan[name]
        self.plan["ship_at"] = ship_at
        if window:
            self.plan["deployment"]["maintenance_window_id"] = 2
            self.world.server.windows[2] = {"id": 2, "state": window, "release_label": "1.2.0"}
        self.host = self.on("1" * 32, 1)
        plan = validate_plan(self.plan)
        self.save({"schema_version": 1, "kind": "release-closeout", "plan": plan, "plan_sha256": digest(plan),
                   "decisions": [], "stages": {}, "operations": {}, "next": None, "server": {"features": ["release-deployments-v1"]},
                   "owner": self.host.identity})
        self.commit = self.world.merges[2]
        self.decide("cut")
        if publish:
            with pytest.raises(AwaitingDecision, match="before docs"):
                self.run()
            self.commit = self.world.land_docs()
            self.decide("docs", commit=self.commit)
            self.decide("provider_release", commit=self.commit)
        self.decide("tag", commit=self.commit)
        with pytest.raises(AwaitingDecision, match="before deployment"):
            self.run()
        assert not self.effects()
        self.decide("deployment", commit=self.commit, attempt=1)

    def on(self, installation, generation, hook=None):
        return Host(actor_id=15, installation_id=installation, generation=generation, confirm=lambda: None,
                    hooks={"release-hook": hook or self.hook}, repository_root=self.world.repo)

    def save(self, journal):
        self.journal.write_text(json.dumps(journal))

    def set(self, **values):
        path = self.root / "state.json"
        path.write_text(json.dumps({**(json.loads(path.read_text()) if path.exists() else {}), **values}))

    def state(self):
        return json.loads((self.root / "state.json").read_text())

    def fault(self, **faults):
        (self.root / "faults.json").write_text(json.dumps(faults))

    def effects(self):
        path = self.root / "effects.log"
        return path.read_text().split() if path.exists() else []

    def decide(self, stage, **extra):
        journal = load_json(self.journal)
        _record_decision(journal, {"authorized": True, "stage": stage, "release_id": 10, "decided_by": "release owner",
                                   "plan_sha256": journal["plan_sha256"], "reason": f"Approve {stage}", **extra})
        self.save(journal)

    def run(self, host=None, journal=None):
        path = journal or self.journal
        with naming_files_beside(path.parent, [path]):
            _advance(Context(path, load_json(path), self.world.client, self.world.provider, None, host or self.host))

    def resume(self):
        """One release step of a coordinator pass, from the saved journal on."""
        continue_release(Context(self.journal, load_json(self.journal), self.world.client, self.world.provider, None, self.host))

    def operation(self, attempt=1, journal=None):
        return load_json(journal or self.journal)["operations"][f"deployment-{attempt}"]

    def kill(self, name, *, before=False):
        """End the coordinator around one hook: before it has an effect, or after it and before its result is saved."""
        real = subprocess.run

        def run(argv, **kwargs):
            if argv[-1] != name:
                return real(argv, **kwargs)
            if not before:
                real(argv, **kwargs)
            raise Killed(name)

        with self.monkeypatch.context() as patch:
            patch.setattr(iteration_release.subprocess, "run", run)
            with pytest.raises(Killed):
                self.run()
        assert self.operation()["hooks"][name]["outcome"] == "in_flight"


    def reopen(self):
        self.world.server.tasks[1].update(status="active", displayed_state="active", is_accepted=False, accepted_at=None)

    def accept_again(self):
        self.world.server.tasks[1].update(status="closed", displayed_state="closed", is_accepted=True,
                                          accepted_at=now())

    def holds_for_the_pm(self):
        with pytest.raises(TaskReopened, match="Task 1 was reopened after its acceptance; it is now active"):
            self.run()
        following = load_json(self.journal)["next"]
        assert (following["owner"], following["action"]) == ("pm", "reconcile")

    def window(self, state):
        self.world.server.windows[2]["state"] = state


@pytest.fixture
def target(tmp_path, monkeypatch):
    return Target(tmp_path, monkeypatch)


def test_every_effect_of_a_release_is_preceded_by_its_own_check_of_the_writer(tmp_path, monkeypatch):
    """Replace the coordinator at each of its checks in turn: nothing happens after the check that fails."""
    monkeypatch.setattr(Target, "run", lambda target, host=None, run=Target.run: run(target, host or replace(
        target.host, confirm=getattr(target, "confirm", lambda: None))))

    def effects(target):
        provider, server = target.world.provider, target.world.server
        return dict(provider.created), target.effects(), len(server.deployment_posts), len(server.puts)

    checks, seen = 1, []
    while True:
        root = tmp_path / str(checks)
        root.mkdir()
        target = Target(root, monkeypatch, publish=True)
        before(target, "tag")
        target.world.provider.created.clear()
        calls = []

        def confirm():
            calls.append(effects(target))
            if len(calls) == checks:
                raise StaleOwner("writer_changed")

        target.confirm = confirm
        try:
            target.run()
        except StaleOwner:
            assert effects(target) == calls[-1]
            seen.append(calls[-1])
            checks += 1
            continue
        break
    # Two provider objects, three hooks, the deployment record and the ship: one check right before each.
    done = effects(target)
    assert len(seen) == 7 and seen == calls and done == ({"tag": 1, "release": 1}, ["maintenance", "deploy", "acceptance"], 1, 1)
    totals = [sum(created.values()) + len(hooks) + posts + puts for created, hooks, posts, puts in seen]
    assert totals == list(range(7))


def test_verified_deployment_keeps_backup_rollback_acceptance_and_readback(target):
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    receipt = load_json(target.journal)["stages"]["deployment"]["receipt"]
    # A reading before the backup and after every hook, and logs that only this account can read.
    assert [row["step"] for row in target.operation()["target_reads"]] == [
        "before", "after maintenance", "after deploy", "after acceptance"]
    logs = list((target.journal.parent / "release.json.evidence").glob("*.log"))
    assert len(logs) == 3 and all(log.stat().st_mode & 0o777 == 0o600 for log in logs)
    assert receipt["rollback"] == {"commit": target.old, "version": "1.1.0", "deployment_id": None, "backup": receipt["backup"]}
    assert receipt["backup"]["verified"] is True and receipt["target"]["healthy"] is True
    assert receipt["target"]["commit"] == target.commit and receipt["target"]["deployment_id"] == receipt["deployment_id"]
    acceptance = target.operation()["hooks"]["acceptance"]
    assert acceptance["signature_verified"] is True and acceptance["evidence"] == "deployment-1-acceptance.json"
    assert [row["step"] for row in target.operation()["target_reads"]] == [
        "before", "after maintenance", "after deploy", "after acceptance"]
    posted, = target.world.server.deployment_posts
    assert posted["recovery_point_reference"] == receipt["backup"]["reference"]
    assert target.world.server.releases[10]["status"] == "shipped"
    target.run()
    assert len(target.effects()) == 3 and len(target.world.server.puts) == 1
    # Nothing in the journal belongs to one host.
    assert str(target.world.root) not in target.journal.read_text()


@pytest.mark.parametrize("name", ["maintenance", "deploy", "acceptance"])
def test_restart_adopts_a_hook_whose_reply_was_lost(target, name):
    target.kill(name)
    done = target.effects()
    target.run()
    assert target.effects() == [*done, *("maintenance", "deploy", "acceptance")[len(done):]]
    assert target.operation()["hooks"][name]["confirmed_by"] == (
        "signed evidence" if name == "acceptance" else "target readback")
    assert target.world.server.releases[10]["status"] == "shipped"


@pytest.mark.parametrize("name", ["maintenance", "deploy", "acceptance"])
def test_restart_repeats_a_hook_once_when_the_target_shows_no_effect(target, name):
    target.kill(name, before=True)
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert [row["hook"] for row in target.operation()["interrupted_hooks"]] == [name]
    assert target.operation()["hooks"][name]["evidence"] == f"deployment-1-{name}-retry.json"


@pytest.mark.parametrize("name", ["maintenance", "deploy"])
def test_evidence_alone_does_not_prove_the_effect_of_an_interrupted_hook(target, name):
    target.fault(**{name: "no-effect"})
    target.kill(name)
    target.fault()
    done = target.effects()
    target.run()
    assert target.effects() == [*done, *("maintenance", "deploy", "acceptance")[len(done) - 1:]]
    assert target.operation()["target_reads"][-1]["step"] == "after acceptance"
    assert "resume" in [row["step"] for row in target.operation()["target_reads"]]


@pytest.mark.parametrize("name", ["maintenance", "deploy"])
def test_second_interruption_needs_a_new_decision(target, name):
    target.kill(name, before=True)
    target.kill(name, before=True)
    with pytest.raises(Hold, match="record a deployment decision for attempt 2"):
        target.run()
    assert name not in target.effects()
    target.decide("deployment", commit=target.commit, attempt=2)
    target.run()
    assert target.world.server.releases[10]["status"] == "shipped" and target.effects().count("deploy") == 1


def test_another_host_adopts_a_proven_effect_but_never_repeats_an_unproven_one(target, tmp_path):
    second = target.on("2" * 32, 2, install_hook(tmp_path / "host-b" / "elsewhere"))
    target.kill("maintenance")
    moved = tmp_path / "host-b" / "state" / "release.json"
    shutil.copytree(target.journal.parent, moved.parent)
    target.kill("deploy", before=True)
    shutil.rmtree(moved.parent)
    shutil.copytree(target.journal.parent, moved.parent)
    with pytest.raises(Hold, match="Check that the hook has ended on the host that started it"):
        target.run(second, moved)
    assert target.effects() == ["maintenance"]
    target.kill("deploy")
    shutil.rmtree(moved.parent)
    shutil.copytree(target.journal.parent, moved.parent)
    target.run(second, moved)
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert target.operation(journal=moved)["hooks"]["deploy"]["confirmed_by"] == "target readback"


def test_hook_that_outlived_its_runner_blocks_a_restart(target):
    target.kill("deploy", before=True)
    lock, = target.journal.parent.glob("*.hooks.lock")
    with lock.open("ab") as orphan:
        fcntl.flock(orphan, fcntl.LOCK_EX)
        with pytest.raises(Hold, match="still running on this host"):
            target.run()
    assert target.effects() == ["maintenance"]
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]


@pytest.mark.parametrize("fault", ["child", "detached"])
def test_work_that_a_timed_out_hook_left_behind_holds_every_later_hook(target, fault):
    journal = load_json(target.journal)
    journal["plan"]["deployment"]["hooks"]["maintenance"]["timeout_seconds"] = 2
    target.save(journal)
    target.fault(maintenance=fault)
    with pytest.raises(Hold, match="attempt 1 failed at the maintenance hook"):
        target.run()
    target.fault()
    target.decide("deployment", commit=target.commit, attempt=2)
    if fault == "detached":
        # A child without the hook's files is not seen: the target itself has to report such work.
        target.run()
        assert target.effects() == ["maintenance", "deploy", "acceptance"]
        return
    # The runner ended the hook, not its child, and the child still holds the lock.
    with pytest.raises(Hold, match="still running on this host"):
        target.run()
    assert target.effects() == []


def test_hooks_inherit_the_lock_that_shows_they_still_run(target):
    real, inherited = subprocess.run, []

    def run(argv, **kwargs):
        if "pass_fds" in kwargs:
            descriptor, = kwargs["pass_fds"]
            inherited.append(os.fstat(descriptor).st_ino)
        return real(argv, **kwargs)

    target.monkeypatch.setattr(iteration_release.subprocess, "run", run)
    target.run()
    lock, = target.journal.parent.glob("*.hooks.lock")
    assert inherited == [lock.stat().st_ino] * 3


@pytest.mark.parametrize("fault", ["exit", "late-exit", "garbage", "omits", "silent", "hang"])
def test_unreadable_target_is_uncertain_not_empty(target, fault):
    journal = load_json(target.journal)
    journal["plan"]["deployment"]["hooks"]["target"]["timeout_seconds"] = 3
    target.save(journal)
    target.fault(target=fault)
    with pytest.raises(Hold, match="state is uncertain"):
        target.run()
    assert target.effects() == []
    target.fault()
    target.kill("deploy")
    target.fault(target=fault)
    with pytest.raises(Hold, match="state is uncertain"):
        target.run()
    assert target.effects() == ["maintenance", "deploy"]


@pytest.mark.parametrize("answer", [
    {"commit": "main"}, {"commit": 5}, {"version": ""}, {"version": 12}, {"commit": None}, {"version": None}, {"idle": "yes"},
    {"idle": None}, {"healthy": 1}, {"fence": "15"}, {"fence": "0:1"}, {"fence": 15}, {"deployment_id": "abc"}, {"deployment_id": 5},
    {"backup": "backup:one"}])
def test_target_answer_with_one_unusable_field_is_uncertain(target, answer):
    target.set(**answer)
    with pytest.raises(Hold, match="state is uncertain"):
        target.run()
    assert target.effects() == [] and "target_reads" not in target.operation()


@pytest.mark.parametrize("change", [
    {"extra": 1}, {"ref": None}, {"ref": "Not A Name"}, {"ref": 5}, {"sha256": None}, {"sha256": "abc"}, {"sha256": 5}, {"args": "target"},
    {"args": [5]}, {"timeout_seconds": 0}, {"timeout_seconds": "60"}, {"timeout_seconds": 1.5}, {"timeout_seconds": 86401}, {"argv": ["/bin/true"]}, 5])
def test_plan_with_an_unusable_hook_reference_is_refused(target, change):
    validate_plan(target.plan)
    deployment = target.plan["deployment"]
    for name in deployment["hooks"]:
        hook = change if change == 5 else {**deployment["hooks"][name], **change}
        with pytest.raises(Hold, match="incomplete"):
            validate_plan({**target.plan, "deployment": {**deployment, "hooks": {**deployment["hooks"], name: hook}}})


def test_plan_does_not_mix_the_two_kinds_of_hooks(target):
    deployment = target.plan["deployment"]
    argv = {name: {"argv": ["/bin/true"]} for name in ("deploy", "acceptance")}
    plain = {key: value for key, value in deployment.items() if key != "acceptance_key"}
    with pytest.raises(Hold, match="incomplete"):
        validate_plan({**target.plan, "tasks": [{"task_id": 1}], "deployment": {**deployment, "hooks": argv}})
    with pytest.raises(Hold, match="incomplete"):
        validate_plan({**target.plan, "tasks": [{"task_id": 1}], "deployment": {**plain, "hooks": {**argv, "target": argv["deploy"]}}})
    for broken in ({**argv, "deploy": {"argv": []}}, {**argv, "deploy": 5}, {**argv, "deploy": "ref"}, {"deploy": argv["deploy"]}):
        with pytest.raises(Hold, match="incomplete"):
            validate_plan({**target.plan, "tasks": [{"task_id": 1}], "deployment": {**plain, "hooks": broken}})
    for change in ({"unknown": 1}, {"environment": "not a name"}, {"acceptance_key": "****"}):
        with pytest.raises(Hold, match="incomplete"):
            validate_plan({**target.plan, "deployment": {**deployment, **change}})
    with pytest.raises(Hold, match="incomplete"):
        validate_plan({**target.plan, "tasks": [{"task_id": 1, "unknown": 1}]})
    # A task journal named without a directory needs a host that knows the directory.
    with pytest.raises(Hold, match="incomplete"):
        validate_plan({**target.plan, "deployment": {**plain, "hooks": argv}})
    validate_plan({**target.plan, "tasks": [{"task_id": 1, "journal": "/state/task-1.json"}], "deployment": {**plain, "hooks": argv}})
    for journal in ("../task-1.json", "task-1.txt", "a/task-1.json"):
        with pytest.raises(Hold, match="incomplete"):
            validate_plan({**target.plan, "tasks": [{"task_id": 1, "journal": journal}]})
    resources = [{"task_id": 1, "resources": [{"kind": "local_branch", "name": "task-a"}]}]
    validate_plan({**target.plan, "tasks": resources, "cleanup": {}})
    with pytest.raises(Hold, match="portable"):
        validate_plan({**target.plan, "tasks": resources, "cleanup": {"repository_root": "/work/repo"}})
    argv_plan = {**target.plan, "tasks": resources, "deployment": {**plain, "hooks": argv}}
    validate_plan({**argv_plan, "cleanup": {"repository_root": "/work/repo"}})
    for cleanup in ({}, {"repository_root": "work/repo"}):
        with pytest.raises(Hold, match="incomplete"):
            validate_plan({**argv_plan, "cleanup": cleanup})


def test_first_deployment_needs_an_explicitly_empty_target(target):
    target.set(commit=None, version=None)
    target.fault(target="omits-version")
    with pytest.raises(Hold, match="state is uncertain"):
        target.run()
    target.fault()
    target.run()
    assert target.operation()["rollback"]["commit"] is None


@pytest.mark.parametrize("faults,effects,message", [
    ({"maintenance": "exit"}, ["maintenance"], "failed at the maintenance hook"),
    ({"maintenance": "corrupt"}, ["maintenance"], "failed at the maintenance hook"),
    ({"maintenance": "busy"}, ["maintenance"], "not idle after the backup"),
    ({"deploy": "exit"}, ["maintenance"], "failed at the deploy hook"),
    ({"deploy": "other-build"}, ["maintenance", "deploy"], "does not run the released build"),
    ({"deploy": "unhealthy"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"deploy": "unhealthy", "acceptance": "optimistic"}, ["maintenance", "deploy", "acceptance"], "not healthy"),
    ({"acceptance": "wrong-key"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"acceptance": "unsigned"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"acceptance": "damaged-signature"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"acceptance": "leak-and-exit"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"acceptance": "declined"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"acceptance": "leak-evidence"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"maintenance": "leak-evidence"}, ["maintenance"], "failed at the maintenance hook"),
    ({"deploy": "leak-evidence"}, ["maintenance", "deploy"], "failed at the deploy hook"),
    ({"maintenance": "late-exit"}, ["maintenance"], "failed at the maintenance hook"),
    ({"deploy": "late-exit"}, ["maintenance", "deploy"], "failed at the deploy hook"),
    ({"acceptance": "late-exit"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
    ({"maintenance": "other-deployment"}, ["maintenance"], "failed at the maintenance hook"),
    ({"deploy": "other-deployment"}, ["maintenance", "deploy"], "failed at the deploy hook"),
    # The signature is valid; the evidence belongs to another deployment.
    ({"acceptance": "other-deployment"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
])
def test_failed_check_stops_delivery(target, faults, effects, message):
    if "exit" in faults.values():
        effects = effects[:-1] if faults.get("maintenance") else effects
    target.fault(**faults)
    with pytest.raises(Hold, match=message):
        target.run()
    # A plain resume does not get past the failed check either.
    with pytest.raises(Hold):
        target.run()
    assert target.effects() == effects
    assert target.world.server.releases[10]["status"] == "building" and not target.world.server.deployments
    assert SECRET not in "".join(path.read_text() for path in (target.journal.parent / "release.json.evidence").iterdir())


@pytest.mark.parametrize("fault", ["no-evidence", "not-json", "list", "unreadable", "directory"])
@pytest.mark.parametrize("name", ["maintenance", "deploy", "acceptance"])
def test_unusable_evidence_fails_the_attempt_without_naming_a_host_path(target, name, fault):
    target.fault(**{name: fault})
    with pytest.raises(Hold, match=f"attempt 1 failed at the {name} hook"):
        target.run()
    state = target.operation()["hooks"][name]
    assert state["outcome"] == "failed" and state["reason"], state
    evidence = target.journal.parent / "release.json.evidence" / state["evidence_name"]
    if fault == "unreadable":
        evidence.chmod(0o600)
    assert str(evidence.parent) not in target.journal.read_text() and "/" not in state["reason"]
    output = f"The hook output {evidence.name} cannot be checked for credentials"
    expected = {"unreadable": f"{output} (PermissionError EACCES); restore access to it",
                "directory": f"{output} (IsADirectoryError EISDIR); restore access to it"}
    if name == "maintenance":
        called = f"the maintenance evidence {evidence.name}"
        expected.update({"no-evidence": f"Cannot read {called} (FileNotFoundError ENOENT)", "not-json": f"Cannot read {called} (JSONDecodeError)",
                         "list": f"Expected a JSON object in {called}"})
    # The other two hooks have to confirm the build, and evidence without a build does not.
    assert state["reason"] == expected.get(fault, state["reason"]) and name in state["reason"]
    assert target.effects()[-1] == name and not target.world.server.deployments and target.world.server.puts == []


def test_path_in_the_repository_is_saved_whole(tmp_path, monkeypatch):
    real = Provider.changed_files
    changed = "docs/(old) notes, 'draft'/a.md"
    with monkeypatch.context() as patch:
        patch.setattr(Provider, "changed_files", lambda *args: {*real(*args), changed})
        with pytest.raises(Hold, match="outside the protected docs"):
            Target(tmp_path, monkeypatch, publish=True)
    journal, = (load_json(path) for path in tmp_path.rglob("release.json"))
    assert journal["next"]["blocker"] == (f"The docs commit changes files outside the protected docs since the cut ({changed}); "
                                          "cut the release again or approve a docs-only commit")


@pytest.mark.parametrize("change", ["sha256", "reference", "deployment_id", "missing"])
def test_backup_that_differs_at_readback_stops_the_deploy(target, change):
    real = subprocess.run

    def swapped(argv, **kwargs):
        result = real(argv, **kwargs)
        if argv[-1] == "maintenance":
            other = {"sha256": "0" * 64, "reference": "backup:another", "deployment_id": "0" * 64}
            target.set(backup=None if change == "missing" else {**target.state()["backup"], change: other[change]})
        return result

    with target.monkeypatch.context() as patch:
        patch.setattr(iteration_release.subprocess, "run", swapped)
        with pytest.raises(Hold, match="different backup" if change in {"sha256", "reference"} else "No verified backup"):
            target.run()
    assert target.effects() == ["maintenance"]


def test_coordinator_replaced_before_the_deployment_record_writes_nothing_more(target):
    server = target.world.server

    def confirm():
        if target.effects() == ["maintenance", "deploy", "acceptance"]:
            raise StaleOwner("writer_changed")

    with pytest.raises(StaleOwner, match="writer_changed"):
        target.run(replace(target.host, confirm=confirm))
    assert server.deployment_posts == [] and server.puts == []
    # A replaced coordinator names no next step either.
    assert "writer_changed" not in target.journal.read_text()


@pytest.mark.parametrize("kind", ["elsewhere", "other-branch", "unread", "no-commit", "no-head"])
@pytest.mark.parametrize("stage", ["tag", "provider_release", "deployment"])
def test_merged_pull_request_that_was_not_observed_on_the_target_holds_for_the_pm(tmp_path, monkeypatch, stage, kind):
    target = Target(tmp_path, monkeypatch, publish=True)
    before(target, stage)
    provider, link = target.world.provider, target.world.server.tasks[1]["external_links"][0]
    created, url = dict(provider.created), "https://github.com/acme/other/pull/77"
    facts = {"elsewhere": {"repo_full_name": "acme/other"}, "other-branch": {"base_ref": "maintenance"},
             "unread": {"status_refresh_error": "GitHub returned 503"}, "no-commit": {"merge_commit_sha": None},
             "no-head": {"head_sha": None}}[kind]
    links = target.world.server.tasks[1]["external_links"]
    links.append({**link, "url": url, "metadata_json": {**link["metadata_json"], **facts}})
    way_out = "record the task's acceptance again" if kind in {"elsewhere", "other-branch"} else "Refresh this link"
    for _ in range(2):
        holds_for(target, "pm", "reconcile", f"Task 1 has a merged pull request.*{url}.*{way_out}")
    assert provider.created == created and target.effects() == [] and target.world.server.puts == []
    # The way out: the link is gone, or its next read succeeds.
    links.pop()
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"] and len(target.world.server.puts) == 1


def test_busy_target_foreign_build_and_unknown_copy_stop_before_the_backup(target):
    target.set(idle=False)
    with pytest.raises(Hold, match="not idle"):
        target.run()
    target.set(idle=True, commit=target.commit, version="1.2.0", deployment_id="f" * 64)
    with pytest.raises(Hold, match="deployment this journal does not know"):
        target.run()
    target.set(deployment_id=target.operation()["deployment_id"])
    with pytest.raises(Hold, match="newest copy of the journal"):
        target.run()
    assert target.effects() == []


def test_mismatched_hook_build_stops_before_any_hook(target):
    target.hook.write_text(target.hook.read_text() + "\n# changed\n")
    with pytest.raises(Hold, match="differs from the build the release plan approves"):
        target.run()
    target.hook.unlink()
    with pytest.raises(Hold, match="configures no executable"):
        target.run()
    assert target.effects() == []


@pytest.mark.parametrize("changed", ["target", "maintenance", "deploy", "acceptance"])
def test_each_hook_file_is_compared_with_its_own_digest(target, changed):
    """Give every hook its own file and change one: whichever it is, no hook with an effect runs."""
    journal, files = load_json(target.journal), {}
    for name, hook in journal["plan"]["deployment"]["hooks"].items():
        files[name] = target.hook.with_name(name)
        shutil.copy(target.hook, files[name])
        hook["ref"] = name
    target.save(journal)
    target.host = replace(target.host, hooks=files)
    files[changed].write_text(files[changed].read_text() + "# changed\n")
    with pytest.raises(Hold, match=f"The {changed} hook on this host differs"):
        target.run()
    assert target.effects() == []


def test_failed_attempt_keeps_the_build_from_before_it_as_rollback(target):
    target.fault(acceptance="exit")
    with pytest.raises(Hold, match="failed at the acceptance hook"):
        target.run()
    target.fault()
    first = target.operation()["rollback"]
    target.decide("deployment", commit=target.commit, attempt=2)
    target.run()
    receipt = load_json(target.journal)["stages"]["deployment"]["receipt"]
    assert receipt["attempt"] == 2 and receipt["rollback"] == first and first["commit"] == target.old
    assert target.world.server.deployment_posts[-1]["recovery_point_reference"] == first["backup"]["reference"]


def test_replaced_coordinator_cannot_write_or_deploy(target):
    stale = target.host
    journal = load_json(target.journal)
    newer = target.on("2" * 32, 2)
    old = Context(target.journal, load_json(target.journal), target.world.client, target.world.provider, None, stale)
    journal["owner"] = newer.identity
    target.save(journal)
    with pytest.raises(StaleOwner, match="generation 1 is stale"):
        _advance(old)
    assert target.effects() == [] and load_json(target.journal) == journal
    # The target itself remembers the newest coordinator, whatever a stale copy of the journal says.
    target.set(fence="15:2")
    journal["owner"] = stale.identity
    target.save(journal)
    with pytest.raises(StaleOwner, match="target already serves coordinator generation 2"):
        target.run()
    assert target.effects() == []

    def replaced():
        raise Hold("writer_changed")

    target.set(fence=None)
    with pytest.raises(Hold, match="writer_changed"):
        target.run(replace(stale, confirm=replaced))
    assert target.effects() == []


def test_hook_output_keeps_no_credential_or_claim(target):
    target.fault(deploy="leak")
    target.run()
    log = (target.journal.parent / "release.json.evidence" / "deployment-1-deploy.log").read_text()
    assert log == "using [redacted] [redacted]\n"


def test_restart_cleans_the_output_of_a_hook_its_coordinator_did_not_see_finish(target):
    target.fault(deploy="leak")
    target.kill("deploy")
    log = target.journal.parent / "release.json.evidence" / "deployment-1-deploy.log"
    target.world.server.releases[10]["status"] = "canceled"
    with pytest.raises(Hold, match="is canceled"):
        target.resume()
    assert log.read_text() == "using [redacted] [redacted]\n"


def test_plan_with_hook_references_refuses_host_paths(target):
    for tasks in ([{"task_id": 1, "journal": "/state/task-1.json"}],
                  [{"task_id": 1, "resources": [{"kind": "worktree", "path": "/work/one"}]}]):
        cleanup = {"cleanup": {}} if "resources" in tasks[0] else {}
        with pytest.raises(Hold, match="portable"):
            validate_plan({**target.plan, "tasks": tasks, **cleanup})
    for change in ({"acceptance_key": "c2hvcnQ="}, {"environment": None}):
        with pytest.raises(Hold, match="incomplete"):
            validate_plan({**target.plan, "deployment": {**target.plan["deployment"], **change}})
    hooks = target.plan["deployment"]["hooks"]
    for missing in hooks:
        with pytest.raises(Hold, match="incomplete"):
            validate_plan({**target.plan, "deployment": {**target.plan["deployment"], "hooks": {
                name: hook for name, hook in hooks.items() if name != missing}}})


def test_withdrawn_acceptance_or_closed_release_stops_the_deployment(target):
    target.world.server.tasks[1]["is_accepted"] = False
    with pytest.raises(Hold, match="reopened after its acceptance"):
        target.run()
    target.world.server.tasks[1]["is_accepted"] = True
    target.world.server.releases[10]["status"] = "canceled"
    with pytest.raises(Hold, match="is canceled"):
        target.run()
    assert target.effects() == []


def test_every_pass_waits_for_the_maintenance_window(tmp_path, monkeypatch):
    target = Target(tmp_path, monkeypatch, window="announced")
    for _ in range(3):
        with pytest.raises(Hold, match="maintenance window"):
            target.run()
    assert target.effects() == []
    # The target moved on while the delivery waited: the new state is what counts, not the first one read.
    moved = target.world.merges[1]
    target.set(commit=moved, version="1.1.1", idle=False)
    target.window("in_progress")
    with pytest.raises(Hold, match="not idle"):
        target.run()
    assert target.effects() == []
    target.set(idle=True)
    target.run()
    operation = target.operation()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert operation["rollback"]["commit"] == moved
    assert operation["receipt"]["maintenance_window"]["state"] == "in_progress"


@pytest.mark.parametrize("name,before,effects", [
    ("maintenance", True, []), ("maintenance", False, ["maintenance"]), ("deploy", True, ["maintenance"])])
def test_window_that_ended_stops_the_next_change_and_the_repeat(tmp_path, monkeypatch, name, before, effects):
    target = Target(tmp_path, monkeypatch, window="in_progress")
    target.kill(name, before=before)
    target.window("completed")
    for _ in range(2):
        with pytest.raises(Hold, match="maintenance window"):
            target.run()
    assert target.effects() == effects and target.state()["commit"] == target.old


@pytest.mark.parametrize("name,before", [("deploy", False), ("acceptance", True)])
def test_window_that_ended_after_the_deploy_does_not_strand_the_build(tmp_path, monkeypatch, name, before):
    target = Target(tmp_path, monkeypatch, window="in_progress")
    target.kill(name, before=before)
    target.window("completed")
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert target.operation()["receipt"]["maintenance_window"]["state"] == "in_progress"


def test_target_refuses_the_fence_of_another_pm_actor(target):
    target.set(fence="99:9")
    with pytest.raises(Hold, match="failed at the maintenance hook"):
        target.run()
    assert target.state()["backup"] is None and target.state()["commit"] == target.old


def test_release_shipped_at_its_tag_still_deploys(tmp_path, monkeypatch):
    target = Target(tmp_path, monkeypatch, ship_at="tag")
    assert target.world.server.releases[10]["status"] == "shipped"
    receipt = load_json(target.journal)["operations"]["ship"]["receipt"]
    target.run()
    assert load_json(target.journal)["operations"]["ship"]["receipt"] == receipt
    assert target.effects() == ["maintenance", "deploy", "acceptance"] and len(target.world.server.deployments) == 1


@pytest.mark.parametrize("stage", ["tag", "provider_release", "deployment"])
def test_reopened_task_stops_each_stage_before_its_effect(tmp_path, monkeypatch, stage):
    target = Target(tmp_path, monkeypatch, publish=True)
    provider = target.world.provider
    before(target, stage)
    created, reads = dict(provider.created), []
    real = iteration_release._read_target
    monkeypatch.setattr(iteration_release, "_read_target", lambda *args: (reads.append(args[-1]), real(*args))[1])
    target.reopen()
    for _ in range(2):
        target.holds_for_the_pm()
    assert dict(provider.created) == created and reads == [] and target.effects() == [] and target.world.server.puts == []
    # The same work was accepted again, so the release commit still holds all of it.
    target.accept_again()
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"] and len(target.world.server.puts) == 1


@pytest.mark.parametrize("stage", ["tag", "provider_release"])
def test_task_reopened_during_a_stage_stops_its_effect(tmp_path, monkeypatch, stage):
    target = Target(tmp_path, monkeypatch, publish=True)
    provider, journal = target.world.provider, load_json(target.journal)
    del journal["stages"][stage], journal["operations"][stage]
    target.save(journal)
    objects = {"tag": provider.tags, "provider_release": provider.releases}[stage]
    objects.clear()
    created, name = dict(provider.created), {"tag": "tag", "provider_release": "release"}[stage]
    real = getattr(provider, name)
    monkeypatch.setattr(provider, name, lambda *args: (target.reopen() if real(*args) is None else None, real(*args))[1])
    target.holds_for_the_pm()
    assert dict(provider.created) == created and not objects


@pytest.mark.parametrize("name,effects", [("maintenance", ["maintenance"]), ("deploy", ["maintenance", "deploy"])])
def test_task_reopened_between_two_hooks_stops_the_next_one(target, name, effects):
    real = subprocess.run

    def reopened_during(argv, **kwargs):
        result = real(argv, **kwargs)
        if argv[-1] == name:
            target.reopen()
        return result

    with target.monkeypatch.context() as patch:
        patch.setattr(iteration_release.subprocess, "run", reopened_during)
        target.holds_for_the_pm()
    target.holds_for_the_pm()
    assert target.effects() == effects and target.world.server.deployment_posts == []
    target.accept_again()
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]


def test_task_reopened_after_the_deployment_was_accepted_stops_the_ship(target):
    real = target.world.server.record_deployment
    target.monkeypatch.setattr(target.world.server, "record_deployment", lambda *args: (real(*args), target.reopen())[0])
    target.holds_for_the_pm()
    target.holds_for_the_pm()
    assert target.effects() == ["maintenance", "deploy", "acceptance"] and target.world.server.puts == []
    target.accept_again()
    target.run()
    assert target.world.server.releases[10]["status"] == "shipped" and len(target.effects()) == 3


@pytest.mark.parametrize("change", ["reopened", "canceled"])
def test_lost_record_of_an_accepted_deployment_is_written_whatever_changed_since(target, change):
    server = target.world.server
    server.fail_deployment_posts = 1
    with pytest.raises(Hold, match="HTTP 503"):
        target.run()
    if change == "reopened":
        target.reopen()
    else:
        server.releases[10]["status"] = "canceled"
    target.fault(target="garbage")
    # The record states what happened, whatever the target answers now. The release still waits for the PM.
    for _ in range(2):
        holds_for(target, "pm", "reconcile", "was reopened after its acceptance" if change == "reopened" else "is canceled")
    assert len(server.deployments) == 1 and server.puts == [] and len(target.effects()) == 3
    assert load_json(target.journal)["stages"]["deployment"]["receipt"]["workchord_record"]["recorded"] is True
    target.accept_again()
    server.releases[10]["status"] = "building"
    target.run()
    assert server.releases[10]["status"] == "shipped" and len(server.deployments) == 1 and len(target.effects()) == 3


def test_accepted_deployment_is_finished_before_another_attempt(target):
    target.world.server.fail_deployment_posts = 1
    with pytest.raises(Hold, match="HTTP 503"):
        target.run()
    target.decide("deployment", commit=target.commit, attempt=2)
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert target.world.server.releases[10]["status"] == "shipped"
    journal = load_json(target.journal)
    first = next(row for row in journal["decisions"] if row["stage"] == "deployment")
    assert journal["stages"]["deployment"]["decision_sha256"] == first["sha256"]


def test_restart_does_not_adopt_a_backup_that_was_not_verified(target):
    target.fault(maintenance="corrupt")
    target.kill("maintenance")
    target.fault()
    target.run()
    # The target is unchanged, so the backup is made once more, and the first one counts for nothing.
    assert target.effects() == ["maintenance", "maintenance", "deploy", "acceptance"]
    assert target.operation()["backup"]["verified"] is True


def test_credential_in_the_answer_of_the_target_does_not_reach_the_journal(target):
    target.set(version=f"1.1.0-{SECRET}")
    target.run()
    assert SECRET not in target.journal.read_text() and "1.1.0-[redacted]" in target.journal.read_text()


@pytest.mark.parametrize("suffix", ["json", "log"])
def test_existing_evidence_of_an_attempt_is_never_overwritten(target, suffix):
    directory = target.journal.parent / "release.json.evidence"
    directory.mkdir()
    (directory / f"deployment-1-maintenance.{suffix}").write_text("{}")
    with pytest.raises(Hold, match="already exists"):
        target.run()
    assert target.effects() == [] and (directory / f"deployment-1-maintenance.{suffix}").read_text() == "{}"


def test_release_commit_that_left_the_target_branch_is_not_deployed(target):
    target.monkeypatch.setattr(target.world.provider, "current_base", lambda *args: target.old)
    with pytest.raises(Hold, match="no longer on the release target"):
        target.run()
    assert target.effects() == []


@pytest.mark.parametrize("name,text", [("maintenance", "changed or is not idle after the backup"), ("deploy", "does not run the released build"),
                                       ("acceptance", "does not run the released build")])
def test_build_that_another_party_changes_during_the_deployment_stops_it(target, name, text):
    real = subprocess.run

    def changed(argv, **kwargs):
        result = real(argv, **kwargs)
        if argv[-1] == name:
            target.set(version="9.9.9")
        return result

    with target.monkeypatch.context() as patch:
        patch.setattr(iteration_release.subprocess, "run", changed)
        with pytest.raises(Hold, match=text):
            target.run()
    effects = target.effects()
    with pytest.raises(Hold, match=text):
        target.run()
    assert target.effects() == effects == ["maintenance", "deploy", "acceptance"][:["maintenance", "deploy", "acceptance"].index(name) + 1]
    assert target.world.server.puts == [] and target.world.server.deployment_posts == []


@pytest.mark.parametrize("state", [{"idle": False}, {"healthy": False}])
def test_target_that_is_not_ready_after_the_acceptance_is_not_shipped(target, state):
    real = subprocess.run

    def changed(argv, **kwargs):
        result = real(argv, **kwargs)
        if argv[-1] == "acceptance":
            target.set(**state)
        return result

    target.monkeypatch.setattr(iteration_release.subprocess, "run", changed)
    with pytest.raises(Hold, match="not healthy on the released build"):
        target.run()
    assert target.world.server.puts == [] and target.world.server.deployment_posts == []


def test_result_of_a_hook_is_saved_before_the_target_is_read_again(target):
    real = iteration_release._read_target

    def dies(ctx, operation, commit, step):
        if step == "after maintenance":
            raise Killed
        return real(ctx, operation, commit, step)

    with target.monkeypatch.context() as patch:
        patch.setattr(iteration_release, "_read_target", dies)
        with pytest.raises(Killed):
            target.run()
    assert target.operation()["hooks"]["maintenance"]["outcome"] == "succeeded"
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"] and "interrupted_hooks" not in target.operation()


def dies(*args, **kwargs):
    raise Killed


def killed_in(target, name):
    """End the coordinator at the start of one of its steps, and return what its journal holds then."""
    with target.monkeypatch.context() as patch:
        patch.setattr(iteration_release, name, dies)
        with pytest.raises(Killed):
            target.run()
    return load_json(target.journal)["operations"]


def test_journal_holds_each_reading_and_decision_before_the_next_step(tmp_path, monkeypatch):
    target = Target(tmp_path, monkeypatch)
    # The reading of the target, then the build it ran before.
    assert len(killed_in(target, "_first_read")["deployment-1"]["target_reads"]) == 1
    assert killed_in(target, "_run_hook")["deployment-1"]["before"]["commit"] == target.old
    # An interrupted hook that is repeated, and one that is adopted.
    target.kill("maintenance", before=True)
    assert killed_in(target, "_run_hook")["deployment-1"]["hooks"]["maintenance"]["outcome"] == "interrupted"
    target.kill("maintenance")
    assert killed_in(target, "_run_hook")["deployment-1"]["hooks"]["maintenance"]["outcome"] == "succeeded"
    target.run()
    assert target.world.server.releases[10]["status"] == "shipped"


def test_ship_found_at_the_server_is_recorded_before_anything_else(tmp_path, monkeypatch):
    target = Target(tmp_path, monkeypatch, ship_at="tag")
    journal = load_json(target.journal)
    journal["operations"]["ship"]["receipt"] = None
    target.save(journal)
    assert killed_in(target, "_check_status")["ship"]["receipt"]


def test_reopened_task_is_recognised_by_the_cut_of_its_own_journal(target):
    # This journal has a name that the other journals of the host are not found by.
    other = target.journal.parent.parent / "other"
    other.mkdir()
    shutil.copy(target.journal.parent / "task-1.json", other)
    journal = shutil.copy(target.journal, other / "release.state")
    target.world.server.tasks[2].update(status="active", displayed_state="active", is_accepted=False)
    with pytest.raises(TaskReopened, match="Task 2 was reopened"):
        target.run(journal=Path(journal))


def test_hook_that_cannot_be_started_fails_the_attempt(target):
    real = subprocess.run

    def refused(argv, **kwargs):
        if argv[-1] == "maintenance":
            raise PermissionError(argv[0])
        return real(argv, **kwargs)

    target.monkeypatch.setattr(iteration_release.subprocess, "run", refused)
    with pytest.raises(Hold, match="attempt 1 failed at the maintenance hook"):
        target.run()
    assert target.operation()["hooks"]["maintenance"]["error"] == "PermissionError"


def test_merge_that_the_release_commit_holds_needs_no_new_cut(tmp_path, monkeypatch):
    target = Target(tmp_path, monkeypatch, publish=True)
    links = target.world.server.tasks[1]["external_links"]
    # The protected docs were merged after the cut, with a pull request that is linked to the task.
    links.append({**links[0], "url": "https://github.com/acme/demo/pull/9",
                  "metadata_json": {**links[0]["metadata_json"], "merge_commit_sha": target.commit}})
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]


def test_merges_that_the_cut_compared_are_not_compared_again(target):
    compared, real = [], target.world.provider.target_contains
    target.monkeypatch.setattr(target.world.provider, "target_contains",
                               lambda repository, commit, other: (compared.append(commit), real(repository, commit, other))[1])
    target.run()
    assert target.world.merges[1] not in compared


@pytest.mark.parametrize("field,value", [("release_id", 11), ("project_id", 8), ("environment", "other"), ("source_revision", "9" * 40),
                                         ("acceptance_decision", "rejected"), ("receipt_digest", "9" * 64),
                                         ("recovery_point_reference", "backup:other"), ("deployed_at", "2020-01-01T00:00:00Z")])
def test_deployment_record_that_differs_from_the_accepted_one_holds_the_ship(target, field, value):
    real = target.world.server.record_deployment

    def altered(*args):
        response = real(*args)
        return httpx.Response(response.status_code, json={**response.json(), field: value})

    target.monkeypatch.setattr(target.world.server, "record_deployment", altered)
    with pytest.raises(Hold, match="recorded a different deployment"):
        target.run()
    assert target.world.server.puts == []


@pytest.mark.parametrize("error", [subprocess.TimeoutExpired("gh", 60), OSError("gh"), httpx.ReadTimeout("no answer")])
def test_provider_write_without_an_answer_is_read_back_and_not_repeated(tmp_path, monkeypatch, error):
    target = Target(tmp_path, monkeypatch)
    before(target, "tag")
    provider = target.world.provider
    provider.created.clear()
    real = provider.create_tag

    def unanswered(*args):
        real(*args)
        raise error

    with monkeypatch.context() as patch:
        patch.setattr(provider, "create_tag", unanswered)
        with pytest.raises(Hold, match="did not confirm"):
            target.run()
    assert load_json(target.journal)["operations"]["tag"]["attempts"][0]["outcome"] == "unconfirmed"
    target.run()
    assert provider.created["tag"] == 1 and len(target.effects()) == 3


@pytest.mark.parametrize("status", ["shipped", "building"])
def test_release_that_a_newer_copy_shipped_at_the_same_time_is_recognised(target, status):
    server = target.world.server

    def refused(*args):
        raise Hold("WorkChord refused with HTTP 503")

    with target.monkeypatch.context() as patch:
        patch.setattr(target.world.client, "put", refused)
        with pytest.raises(Hold):
            target.run()
    journal = load_json(target.journal)
    ship = journal["operations"]["ship"]
    server.releases[10].update(status=status, shipped_at=ship["intent"]["shipped_at"])
    # This copy of the journal was made before the first attempt.
    ship["attempts"] = []
    target.save(journal)
    target.run()
    # Without an attempt of its own, only the shipped status proves that the release was shipped.
    assert len(server.puts) == (0 if status == "shipped" else 1) and server.releases[10]["status"] == "shipped"
    assert load_json(target.journal)["operations"]["ship"]["receipt"]


def before(target, stage):
    """Go back to just before one stage; its decision stays recorded."""
    provider, journal = target.world.provider, load_json(target.journal)
    for later in ("tag", "provider_release", "deployment")[("tag", "provider_release", "deployment").index(stage):]:
        journal["stages"].pop(later, None)
        journal["operations"].pop(later, None)
        {"tag": provider.tags, "provider_release": provider.releases}.get(later, {}).clear()
    target.save(journal)


def holds_for(target, owner, action, text):
    with pytest.raises(Hold, match=text):
        target.run()
    following = load_json(target.journal)["next"]
    assert (following["owner"], following["action"]) == (owner, action), following


@pytest.mark.parametrize("stage", ["tag", "provider_release", "deployment"])
def test_canceled_release_stops_each_stage_before_its_effect(tmp_path, monkeypatch, stage):
    target = Target(tmp_path, monkeypatch, publish=True)
    before(target, stage)
    created = dict(target.world.provider.created)
    target.world.server.releases[10]["status"] = "canceled"
    for _ in range(2):
        holds_for(target, "pm", "reconcile", "is canceled")
    assert load_json(target.journal)["next"]["stage"] == stage
    assert dict(target.world.provider.created) == created and target.effects() == [] and target.world.server.puts == []


@pytest.mark.parametrize("stage,read", [("tag", "tag"), ("provider_release", "release")])
def test_release_canceled_during_a_stage_stops_its_effect(tmp_path, monkeypatch, stage, read):
    target = Target(tmp_path, monkeypatch, publish=True)
    before(target, stage)
    provider, release = target.world.provider, target.world.server.releases[10]
    created, real = dict(provider.created), getattr(provider, read)
    monkeypatch.setattr(provider, read, lambda *args: (release.update(status="canceled") if real(*args) is None else None, real(*args))[1])
    holds_for(target, "pm", "reconcile", "is canceled")
    assert dict(provider.created) == created


@pytest.mark.parametrize("name,effects", [("maintenance", ["maintenance"]), ("deploy", ["maintenance", "deploy"])])
def test_release_canceled_during_a_hook_stops_the_next_one(target, name, effects):
    real = subprocess.run

    def canceled_during(argv, **kwargs):
        result = real(argv, **kwargs)
        if argv[-1] == name:
            target.world.server.releases[10]["status"] = "canceled"
        return result

    target.monkeypatch.setattr(iteration_release.subprocess, "run", canceled_during)
    for _ in range(2):
        holds_for(target, "pm", "reconcile", "is canceled")
    assert target.effects() == effects and target.world.server.puts == []


@pytest.mark.parametrize("change", [{"displayed_state": "canceled"}, {"displayed_state": "superseded"}])
def test_canceled_or_replaced_task_stops_the_next_effect(target, change):
    target.world.server.tasks[2].update(change)
    for _ in range(2):
        holds_for(target, "pm", "reconcile", f"Task 2 was reopened after its acceptance; it is now {change['displayed_state']}")
    assert target.effects() == []


@pytest.mark.parametrize("stage", ["tag", "provider_release"])
def test_replaced_coordinator_writes_nothing_at_the_provider(tmp_path, monkeypatch, stage):
    target = Target(tmp_path, monkeypatch, publish=True)
    before(target, stage)
    provider = target.world.provider
    created = dict(provider.created)

    def replaced():
        raise Hold("writer_changed")

    with pytest.raises(Hold, match="writer_changed"):
        target.run(replace(target.host, confirm=replaced))
    assert provider.created == created and target.effects() == []


def test_webhook_that_ships_at_the_provider_release_holds_for_the_pm(tmp_path, monkeypatch):
    real, worlds = Provider.create_release, []

    def announced(provider, *args):
        real(provider, *args)
        worlds[0].server.releases[10].update(status="shipped", shipped_at="2026-12-01T16:30:00Z")

    monkeypatch.setattr(Provider, "create_release", announced)
    monkeypatch.setattr(Target, "run", lambda target, run=Target.run: (worlds.append(target.world), run(target))[1])
    with pytest.raises(Hold, match="webhook"):
        Target(tmp_path, monkeypatch, publish=True, ship_at="provider_release")
    server, journal = worlds[0].server, load_json(worlds[0].journal)
    assert (journal["next"]["owner"], journal["next"]["action"]) == ("pm", "reconcile") and server.puts == []
    # The PM sets the release back; the release is then shipped at the time this delivery recorded.
    server.releases[10]["status"] = "building"
    with pytest.raises(AwaitingDecision, match="before deployment"):
        _advance(Context(worlds[0].journal, journal, worlds[0].client, worlds[0].provider, None, Host(
            actor_id=15, installation_id="1" * 32, generation=1, confirm=lambda: None)))
    assert len(server.puts) == 1 and server.releases[10]["status"] == "shipped"


@pytest.mark.parametrize("ship_at,step", [("deployment", "tag"), ("deployment", "release"), ("deployment", "record"),
                                          ("deployment", "ship"), ("provider_release", "ship"), ("tag", "ship")])
def test_lost_reply_of_a_provider_or_server_write_is_read_back(tmp_path, monkeypatch, ship_at, step):
    real, lost = Server.handler, []

    def handler(server, request):
        response = real(server, request)
        if request.method == {"record": "POST", "ship": "PUT"}.get(step) and not lost:
            lost.append(request)
            raise httpx.ReadTimeout("reply lost")
        return response

    monkeypatch.setattr(Server, "handler", handler)
    if step == "ship" and ship_at != "deployment":
        # The release ships while the fixture is still on its way to the deployment.
        run = Target.run

        def twice(target):
            if lost or not ("tag" in load_json(target.journal)["stages"] or any(
                    row["stage"] == "tag" for row in load_json(target.journal)["decisions"])):
                return run(target)
            with pytest.raises(Hold, match="did not confirm"):
                run(target)
            return run(target)

        monkeypatch.setattr(Target, "run", twice)
    target = Target(tmp_path, monkeypatch, publish=True, ship_at=ship_at)
    provider, server = target.world.provider, target.world.server
    if step in {"tag", "release"}:
        before(target, {"tag": "tag", "release": "provider_release"}[step])
        provider.created.clear()
        provider.lose_response.add(step)
    if not lost:
        with pytest.raises(Hold):
            target.run()
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert set(provider.created.values()) == {1} and len(server.deployments) == 1 and len(server.puts) == 1
    assert server.releases[10]["status"] == "shipped"


def leaked(target):
    return [path.name for path in (target.journal.parent / "release.json.evidence").iterdir() if SECRET in path.read_text()]


@pytest.mark.parametrize("fault,mode", [("leak", None), ("leak-evidence", None), ("leak-evidence", 0o444)])
@pytest.mark.parametrize("hold", ["reopened", "canceled", "undecided", "other-plan"])
def test_next_pass_cleans_an_interrupted_hook_before_any_hold(target, fault, mode, hold):
    target.fault(maintenance=fault)
    target.kill("maintenance")
    name, = leaked(target)
    path = target.journal.parent / "release.json.evidence" / name
    if mode:
        path.chmod(mode)
    if hold == "reopened":
        target.reopen()
    elif hold == "canceled":
        target.world.server.releases[10]["status"] = "canceled"
    elif hold == "undecided":
        journal = load_json(target.journal)
        journal["decisions"] = [row for row in journal["decisions"] if row["stage"] != "deployment"]
        target.save(journal)
    else:
        target.world.client.origin = "http://elsewhere.test"
    with pytest.raises(Hold):
        target.resume()
    assert leaked(target) == [] and "[redacted]" in path.read_text()
    assert not mode or path.stat().st_mode & 0o777 == mode


def test_output_of_a_hook_that_ends_during_the_pass_is_cleaned_before_the_next_hook(target):
    target.fault(maintenance="leak")
    target.kill("maintenance")
    real, calls = iteration_release._hook_lock, []

    def lock(ctx):
        calls.append(ctx)
        if len(calls) == 1:
            raise iteration_release.HookRunning("still running")
        return real(ctx)

    target.monkeypatch.setattr(iteration_release, "_hook_lock", lock)
    target.resume()
    assert len(calls) == 2 and leaked(target) == [] and target.effects() == ["maintenance", "deploy", "acceptance"]


def test_replaced_coordinator_does_not_touch_the_output_of_a_hook(target):
    target.fault(maintenance="leak")
    target.kill("maintenance")
    target.save({**load_json(target.journal), "owner": target.on("2" * 32, 2).identity})
    stored = target.journal.read_bytes()
    with pytest.raises(StaleOwner):
        target.resume()
    assert leaked(target) == ["deployment-1-maintenance.log"] and target.journal.read_bytes() == stored


def test_acceptance_that_carried_a_credential_is_repeated_not_adopted(target):
    target.fault(acceptance="leak-evidence")
    target.kill("acceptance")
    target.fault()
    target.resume()
    assert leaked(target) == [] and target.effects() == ["maintenance", "deploy", "acceptance", "acceptance"]
    assert target.operation()["hooks"]["acceptance"]["evidence"] == "deployment-1-acceptance-retry.json"


def test_output_that_cannot_be_checked_goes_to_the_operator(target):
    target.kill("maintenance")
    log = target.journal.parent / "release.json.evidence" / "deployment-1-maintenance.log"
    log.unlink()
    log.mkdir()
    with pytest.raises(Hold, match="cannot be checked for credentials"):
        target.resume()
    assert load_json(target.journal)["next"]["owner"] == "operator" and target.effects() == ["maintenance"]


@pytest.mark.parametrize("ship_at,holds", [("deployment", False), ("tag", True)])
def test_ship_that_landed_before_a_person_took_it_back_is_not_repeated(tmp_path, monkeypatch, ship_at, holds):
    real, server_states = Server.handler, []

    def handler(server, request):
        response = real(server, request)
        if request.method == "PUT":
            server_states.append(dict(server.releases[10]))
            server.releases[10]["status"] = "building"
            raise httpx.ReadTimeout("reply lost")
        return response

    monkeypatch.setattr(Server, "handler", handler)
    if ship_at == "tag":
        runs = []
        monkeypatch.setattr(Target, "run", lambda target, run=Target.run: (runs.append(target), run(target))[1])
        with pytest.raises(Hold, match="did not confirm"):
            Target(tmp_path, monkeypatch, ship_at=ship_at)
        target = runs[0]
    else:
        target = Target(tmp_path, monkeypatch)
        with pytest.raises(Hold, match="did not confirm"):
            target.run()
    server = target.world.server
    for _ in range(2):
        if holds:
            holds_for(target, "pm", "reconcile", "already shipped")
        else:
            target.run()
    assert len(server.puts) == 1 and server.releases[10]["status"] == "building" and server_states[0]["status"] == "shipped"
    assert target.effects() == ([] if holds else ["maintenance", "deploy", "acceptance"])


def test_output_of_a_running_hook_is_left_alone(target):
    target.fault(maintenance="leak")
    target.kill("maintenance")
    lock, = target.journal.parent.glob("*.hooks.lock")
    with lock.open("ab") as orphan:
        fcntl.flock(orphan, fcntl.LOCK_EX)
        with pytest.raises(Hold, match="still running on this host"):
            target.resume()
        assert leaked(target) == ["deployment-1-maintenance.log"]
        # A running hook does not hide who has to act.
        target.reopen()
        with pytest.raises(Hold, match="reopened after its acceptance"):
            target.resume()
        assert leaked(target) == ["deployment-1-maintenance.log"]
        target.accept_again()
    target.resume()
    assert leaked(target) == []


def test_accepted_evidence_keeps_the_bytes_its_digest_names(target):
    target.kill("deploy")
    state = target.operation()["hooks"]["maintenance"]
    evidence = target.journal.parent / "release.json.evidence" / state["evidence"]
    accepted = evidence.read_bytes()
    # This host now also knows a credential whose value happens to appear in that file, and nowhere else.
    value = accepted.decode()[accepted.index(b"1.2.0"):accepted.index(b'"backup"') + 8]
    target.host = replace(target.host, secrets=(value,))
    target.resume()
    assert evidence.read_bytes() == accepted and target.effects() == ["maintenance", "deploy", "acceptance"]


def test_ordinary_values_stay_in_the_output(target):
    # TARGET_STATE is passed, but its name marks no secret, and a very short value would garble the text.
    target.monkeypatch.setenv("TARGET_PASSWORD", "using")
    target.fault(maintenance="leak-path")
    target.run()
    log = target.journal.parent / "release.json.evidence" / "deployment-1-maintenance.log"
    assert log.read_text() == f"using {target.root}\n"
    # Output without a credential is not written again.
    written = log.stat().st_ino
    target.resume()
    assert log.stat().st_ino == written


def test_credential_that_only_the_profile_names_is_removed_from_the_output(target):
    log = target.journal.parent / "release.json.evidence" / "deployment-1-maintenance.log"
    value = str(target.root)
    target.host = replace(target.host, secrets=(value,))
    target.fault(maintenance="leak-path")
    target.run()
    assert value not in log.read_text() and "using [redacted]" in log.read_text()


@pytest.mark.parametrize("change", [
    {"verified": False}, {"verified": "true"}, "sha256", "reference", "verified", {"deployment_id": "0" * 64}, {"sha256": None}, {"sha256": "abc"}, {"reference": None},
    {"reference": "not a reference"}, {"reference": "backup:password-1"}, None])
def test_backup_evidence_counts_only_when_every_field_is_right(change):
    backup = {"reference": "backup:one", "sha256": "a" * 64, "verified": True, "deployment_id": "b" * 64}
    assert iteration_release._backup({**backup, "note": "x"}, "b" * 64) == backup
    with pytest.raises(Hold, match="No verified backup"):
        # A name stands for a field that is missing.
        iteration_release._backup({key: value for key, value in backup.items() if key != change} if isinstance(change, str)
                                  else change and {**backup, **change}, "b" * 64)


def test_unreadable_task_journal_is_named_without_its_directory(target):
    (target.journal.parent / "task-1.json").write_text("{")
    holds_for(target, "coordinator", "reconcile_and_resume", "Cannot read JSON input /.*/task-1.json")
    assert load_json(target.journal)["next"]["blocker"] == "Cannot read the journal of task 1 task-1.json (JSONDecodeError)"


def test_release_journal_that_was_damaged_since_it_was_read_is_not_overwritten(target):
    context = Context(target.journal, load_json(target.journal), target.world.client, target.world.provider, None, target.host)
    target.journal.write_text("{")
    with naming_files_beside(target.journal.parent), pytest.raises(Hold) as held:
        context.save()
    assert str(held.value) == f"Cannot read JSON input {target.journal}" and target.journal.read_text() == "{"
    assert journal_text(held.value) == "Cannot read the release journal release.json (JSONDecodeError)"


def test_task_without_a_displayed_state_is_named_by_its_status(target):
    target.world.server.tasks[1].update(status="active", displayed_state=None, is_accepted=False)
    holds_for(target, "pm", "reconcile", "Task 1 was reopened after its acceptance; it is now active")


def test_failed_task_read_stops_the_release(target):
    del target.world.server.tasks[1]
    with pytest.raises(Hold, match="refused with HTTP 404"):
        target.run()
    assert target.effects() == [] and target.world.server.puts == []
