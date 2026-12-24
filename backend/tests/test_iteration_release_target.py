"""Exercise deployments that read their target back, on a disposable target with real hook processes."""

import base64
from dataclasses import replace
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import pytest

from app.cli import iteration_release
from app.cli.iteration_ci import Hold, load_json
from app.cli.iteration_release import AwaitingDecision, Context, Host, StaleOwner, TaskReopened, _advance, _record_decision, validate_plan
from tests.support import delivery_target
from tests.test_iteration_release import World, digest


OLD = "a" * 40
SECRET = "disposable-target-password"
KEY = base64.b64encode(Ed25519PrivateKey.from_private_bytes(bytes([7]) * 32).public_key().public_bytes_raw()).decode()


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
        self.set(commit=OLD, version="1.1.0", idle=True, healthy=True, fence=None, deployment_id=None, backup=None)
        monkeypatch.setenv("TARGET_STATE", str(self.root))
        monkeypatch.setenv("TARGET_PASSWORD", SECRET)
        monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "disposable-operator-key")
        self.hook = install_hook(root / "host-a")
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
        _advance(Context(path, load_json(path), self.world.client, self.world.provider, None, host or self.host))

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
                                          accepted_at="2026-12-05T10:00:00Z")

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


def test_verified_deployment_keeps_backup_rollback_acceptance_and_readback(target):
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    receipt = load_json(target.journal)["stages"]["deployment"]["receipt"]
    assert receipt["rollback"] == {"commit": OLD, "version": "1.1.0", "deployment_id": None, "backup": receipt["backup"]}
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
    with (target.journal.parent / "release.json.evidence" / "hooks.lock").open("ab") as orphan:
        fcntl.flock(orphan, fcntl.LOCK_EX)
        with pytest.raises(Hold, match="still running on this host"):
            target.run()
    assert target.effects() == ["maintenance"]
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]


def test_hooks_inherit_the_lock_that_shows_they_still_run(target):
    real, inherited = subprocess.run, []

    def run(argv, **kwargs):
        if "pass_fds" in kwargs:
            descriptor, = kwargs["pass_fds"]
            inherited.append(os.fstat(descriptor).st_ino)
        return real(argv, **kwargs)

    target.monkeypatch.setattr(iteration_release.subprocess, "run", run)
    target.run()
    assert inherited == [(target.journal.parent / "release.json.evidence" / "hooks.lock").stat().st_ino] * 3


@pytest.mark.parametrize("fault", ["exit", "garbage", "omits"])
def test_unreadable_target_is_uncertain_not_empty(target, fault):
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
    ({"acceptance": "leak-evidence"}, ["maintenance", "deploy", "acceptance"], "failed at the acceptance hook"),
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


def test_failed_attempt_keeps_the_build_from_before_it_as_rollback(target):
    target.fault(acceptance="exit")
    with pytest.raises(Hold, match="failed at the acceptance hook"):
        target.run()
    target.fault()
    first = target.operation()["rollback"]
    target.decide("deployment", commit=target.commit, attempt=2)
    target.run()
    receipt = load_json(target.journal)["stages"]["deployment"]["receipt"]
    assert receipt["attempt"] == 2 and receipt["rollback"] == first and first["commit"] == OLD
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
    with pytest.raises(Hold, match="no longer open"):
        target.run()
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
    with pytest.raises(Hold, match="no longer open"):
        target.run()
    assert target.effects() == []


def test_every_pass_waits_for_the_maintenance_window(tmp_path, monkeypatch):
    target = Target(tmp_path, monkeypatch, window="announced")
    for _ in range(3):
        with pytest.raises(Hold, match="maintenance window"):
            target.run()
    assert target.effects() == []
    # The target moved on while the delivery waited: the new state is what counts, not the first one read.
    target.set(commit="c" * 40, version="1.1.1", idle=False)
    target.window("in_progress")
    with pytest.raises(Hold, match="not idle"):
        target.run()
    assert target.effects() == []
    target.set(idle=True)
    target.run()
    operation = target.operation()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert operation["rollback"]["commit"] == "c" * 40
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
    assert target.effects() == effects and target.state()["commit"] == OLD


@pytest.mark.parametrize("name,before", [("deploy", False), ("acceptance", True)])
def test_window_that_ended_after_the_deploy_does_not_strand_the_build(tmp_path, monkeypatch, name, before):
    target = Target(tmp_path, monkeypatch, window="in_progress")
    target.kill(name, before=before)
    target.window("completed")
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"]
    assert target.operation()["receipt"]["maintenance_window"]["state"] == "in_progress"


def test_target_refuses_the_fence_of_another_pm_actor(target):
    target.set(fence="99:1")
    with pytest.raises(Hold, match="failed at the maintenance hook"):
        target.run()
    assert target.state()["backup"] is None and target.state()["commit"] == OLD


def test_release_shipped_at_its_tag_still_deploys(tmp_path, monkeypatch):
    target = Target(tmp_path, monkeypatch, ship_at="tag")
    assert target.world.server.releases[10]["status"] == "shipped"
    target.run()
    assert target.effects() == ["maintenance", "deploy", "acceptance"] and len(target.world.server.deployments) == 1


@pytest.mark.parametrize("stage", ["tag", "provider_release", "deployment"])
def test_reopened_task_stops_each_stage_before_its_effect(tmp_path, monkeypatch, stage):
    target = Target(tmp_path, monkeypatch, publish=True)
    provider, journal = target.world.provider, load_json(target.journal)
    # Go back to just before this stage; its decision stays recorded.
    for later in ("tag", "provider_release", "deployment")[("tag", "provider_release", "deployment").index(stage):]:
        journal["stages"].pop(later, None)
        journal["operations"].pop(later, None)
        {"tag": provider.tags, "provider_release": provider.releases}.get(later, {}).clear()
    target.save(journal)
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


def test_failed_task_read_stops_the_release(target):
    del target.world.server.tasks[1]
    with pytest.raises(Hold, match="refused with HTTP 404"):
        target.run()
    assert target.effects() == [] and target.world.server.puts == []
