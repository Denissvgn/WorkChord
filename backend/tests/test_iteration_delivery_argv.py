"""Keep releases with argv hooks out of a supervised pass, and show that their own command can finish them afterwards."""

from argparse import Namespace
from hashlib import sha256
import json
from pathlib import Path
import sys

import httpx
import pytest

from app.cli import iteration_release
from app.cli.iteration_ci import Hold, load_json
from tests.support.host_names import tmp_path
from tests.test_iteration_delivery import fleet
from tests.test_iteration_release import ADMIN, git

__all__ = ["fleet", "tmp_path"]


class ArgvRelease:
    """A release that `workchord-iteration release` runs, with its journal in the directory of a supervised host."""

    def __init__(self, fleet, *, environment="shared", cleanup=False, relative=False):
        self.fleet, self.host, self.world = fleet, fleet.first, fleet.world
        self.host.task_journal()
        self.host.task_journal(2)
        self.journal, self.runs = self.host.journal, fleet.root / "argv-hooks.log"
        if relative:
            fleet.monkeypatch.chdir(self.host.home)
            self.journal = self.journal.relative_to(self.host.home)
        plan = load_json(fleet.plan)
        plan["tasks"] = [{"task_id": 1, "journal": str(self.host.deliveries / "task-1.json")}, {"task_id": 2}]
        plan["deployment"] = {"hooks": {name: self.hook(name) for name in ("deploy", "acceptance")},
                              **({"environment": environment} if environment else {})}
        if cleanup:
            git(self.host.checkout, "branch", "task-a", self.world.heads[1])
            plan["tasks"][0]["resources"] = [{"kind": "local_branch", "name": "task-a"}]
            plan["cleanup"] = {"repository_root": str(self.host.checkout)}
        self.plan = fleet.root / "argv-plan.json"
        self.plan.write_text(json.dumps(plan))

    def hook(self, name):
        script = ("import json, os\n"
                  f"open({str(self.runs)!r}, 'a').write({name + chr(10)!r})\n"
                  "print('ghp_' + 'A' * 36)\n"
                  "open(os.environ['WORKCHORD_RELEASE_EVIDENCE'], 'w').write(json.dumps({'commit': os.environ["
                  "'WORKCHORD_RELEASE_COMMIT'], 'version': os.environ['WORKCHORD_RELEASE_VERSION'], 'accepted': True,"
                  " 'note': 'ghp_' + 'A' * 36}))\n")
        return {"argv": [sys.executable, "-c", script], "timeout_seconds": 60}

    def release(self, *decisions, plan=None):
        client = iteration_release.ReleaseWorkChord("http://127.0.0.1:9", ADMIN)
        client.client = httpx.Client(base_url=client.origin + "/", headers={"X-Admin-API-Key": ADMIN})
        return iteration_release.release(Namespace(journal=self.journal, plan=plan, decision=list(decisions)), workchord=client,
                                         provider=self.world.provider, git=iteration_release.LocalGit(self.host.checkout))

    def decide(self, stage, **extra):
        path = self.fleet.root / f"argv-{stage}.json"
        path.write_text(json.dumps({"authorized": True, "stage": stage, "release_id": 10, "decided_by": "release owner",
                                    "plan_sha256": load_json(self.journal)["plan_sha256"], "reason": f"Approve {stage}", **extra}))
        return path

    def advance(self, state):
        """Run the release up to one state with its own command."""
        commit = self.world.merges[2]
        for arguments in ({"plan": self.plan}, *([] if state == "planned" else [
                {"decision": self.decide_later("cut")}, {"decision": self.decide_later("tag", commit=commit)}])):
            with pytest.raises(Hold, match="before"):
                self.release(*([arguments["decision"]()] if "decision" in arguments else []), plan=arguments.get("plan"))
        if state in {"planned", "tagged"}:
            return
        real = self.world.server.handler
        lost = {"recorded": "PUT", "deployed": "POST"}.get(state)

        def handler(request):
            return httpx.Response(503, json={}) if request.method == lost else real(request)

        with self.fleet.monkeypatch.context() as patch:
            patch.setattr(self.world.server, "handler", handler)
            deployment = self.decide("deployment", commit=commit, attempt=1)
            if state == "finished":
                assert self.release(deployment) == 0
            else:
                with pytest.raises(Hold):
                    self.release(deployment)

    def decide_later(self, stage, **extra):
        return lambda: self.decide(stage, **extra)

    def everything(self):
        """All that a pass could change: files, provider and server."""
        server, provider = self.world.server, self.world.provider
        files = {path: (path.read_bytes(), path.stat().st_mode) for path in self.host.home.rglob("*")
                 if path.is_file() and self.host.checkout not in path.parents}
        return (files, json.dumps(server.releases, sort_keys=True), json.dumps(server.tasks, sort_keys=True), list(server.puts),
                list(server.deployment_posts), dict(provider.created), self.runs.exists() and self.runs.read_text())

    def evidence(self):
        hooks = load_json(self.journal)["operations"]["deployment-1"]["hooks"]
        return {name: (state["evidence"], state["evidence_sha256"]) for name, state in hooks.items()}


@pytest.mark.parametrize("relative", [False, True])
@pytest.mark.parametrize("state,environment,cleanup", [
    ("planned", "shared", False), ("tagged", "shared", False), ("tagged", None, False), ("deployed", "shared", False),
    ("recorded", "shared", False), ("recorded", None, False), ("shipped", "shared", True), ("finished", "shared", False),
    ("finished", None, False)])
def test_argv_release_is_refused_untouched_and_finished_by_its_own_command(fleet, state, environment, cleanup, relative):
    argv = ArgvRelease(fleet, environment=environment, cleanup=cleanup, relative=relative)
    host, server = argv.host, argv.world.server
    argv.advance(state)
    before = argv.everything()
    fleet.authority.writes.clear()
    for extra in ((), ("--check",)):
        code, result = host.run(*extra)
        assert code == 2 and (result["action"], result["reason"]) == ("hold", "missing_prerequisites") and "deliveries" not in result
        blocked, = (row for row in result["checks"] if row["status"] == "blocked")
        assert (blocked["check"], blocked["owner"]) == ("journal: release-10.json", "operator"), blocked
        assert "hooks by reference" in blocked["reason"] and "Move this file out" in blocked["reason"]
        assert "`workchord-iteration release`" in blocked["reason"]
        assert argv.everything() == before and fleet.authority.writes == []
    # The operator moves the journal alone; its evidence directory stays where the journal says it is.
    (host.home / "argv").mkdir()
    argv.journal = argv.journal.rename((Path() if relative else host.home) / "argv" / argv.journal.name)
    evidence = argv.evidence() if state in {"deployed", "recorded", "shipped", "finished"} else {}
    if state == "planned":
        for stage, extra in (("cut", {}), ("tag", {"commit": argv.world.merges[2]})):
            with pytest.raises(Hold, match="before"):
                argv.release(argv.decide(stage, **extra))
    if state in {"planned", "tagged"}:
        assert argv.release(argv.decide("deployment", commit=argv.world.merges[2], attempt=1)) == 0
    else:
        assert argv.release(*([argv.decide("cleanup")] if cleanup else [])) == 0
    for path, digest in argv.evidence().values():
        # Its command records what the hook wrote, as it was written.
        assert sha256(open(path, "rb").read()).hexdigest() == digest and b"ghp_" in open(path, "rb").read()
    assert not evidence or argv.evidence() == evidence
    hooks = load_json(argv.journal)["operations"]["deployment-1"]["hooks"]
    assert all(Path(hook["log"]).is_file() for hook in hooks.values())
    assert argv.runs.read_text().split() == ["deploy", "acceptance"]
    assert len(server.puts) == 1 and server.releases[10]["status"] == "shipped" and "owner" not in load_json(argv.journal)
    assert ("task-a" in git(host.checkout, "branch", "--format=%(refname:short)")) is False


def test_argv_plan_is_refused_before_any_write(fleet):
    argv = ArgvRelease(fleet)
    before = argv.everything()
    for extra in ((), ("--check",)):
        code, result = argv.host.run("--plan", argv.plan, *extra)
        blocked, = (row for row in result["checks"] if row["status"] == "blocked")
        assert code == 2 and (blocked["check"], blocked["owner"]) == ("release plan: portable", "release approver")
        assert "hooks by reference" in blocked["reason"] and "`workchord-iteration release`" in blocked["reason"]
        assert argv.everything() == before and fleet.authority.writes == []


def test_tasks_of_a_finished_argv_release_leave_with_its_journal(fleet):
    argv = ArgvRelease(fleet)
    argv.advance("finished")
    kept = argv.host.home / "argv"
    kept.mkdir()
    argv.journal.rename(kept / argv.journal.name)
    for _ in range(2):
        code, result = argv.host.run()
        assert code == 2 and len(result["deliveries"]) == 2
        for row in result["deliveries"]:
            assert (row["stage"], row["next_action"], row["next_owner"]["role"]) == ("accepted", "deliver_release", "coordinator")
            assert "No release plan on this host lists this task" in row["blocker"]
    for name in ("task-1.json", "task-2.json"):
        (argv.host.deliveries / name).rename(kept / name)
    code, result = argv.host.run()
    assert code == 0 and result["deliveries"] == [] and result["releases"] == []
