"""Exercise release closeout stages against fixture releases, real Git and a fixture WorkChord."""

from argparse import Namespace
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import httpx
import pytest

from app.cli import iteration_publish, iteration_release
from app.cli.iteration_ci import Hold, digest
from app.cli.iteration_release import AwaitingDecision, LocalGit, ReleaseWorkChord, release
from app.schemas.release import ReleaseUpdateRequest


REPO = "acme/delivery"
ADMIN = "disposable-operator-key"
CHECKS = {"backend": "pass", "frontend": "pass"}
NOTES = "docs/releases/1.2.0.md"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class Server:
    """WorkChord's operator reads and release update, with request validation."""

    def __init__(self):
        self.releases, self.tasks, self.windows, self.puts = {}, {}, {}, []

    def handler(self, request):
        assert request.headers["X-Admin-API-Key"] == ADMIN
        path = request.url.path.removeprefix("/api/")
        if request.method == "GET" and path == "auth/me":
            return httpx.Response(200, json={"principal": {"id": 1, "kind": "system"}, "workspace_role": "operator",
                                             "features": ["postponement-agent-tools-v1"]})
        kind, _, ident = path.partition("/")
        table = {"releases": self.releases, "tasks": self.tasks, "maintenance-windows": self.windows}[kind]
        row = table.get(int(ident))
        if row is None:
            return httpx.Response(404, json={"detail": "missing"})
        if request.method == "PUT":
            assert kind == "releases" and request.headers["X-Command-Reason"]
            body = ReleaseUpdateRequest.model_validate_json(request.content).model_dump(mode="json", exclude_unset=True)
            self.puts.append(body)
            row.update(body)
        return httpx.Response(200, json=row)


class Provider:
    """The provider's view of the bare remote; tags, releases and checks are recorded in memory."""

    def __init__(self, bare):
        self.bare = bare
        self.checks, self.tags, self.releases = {}, {}, {}
        self.created = Counter()
        self.lose_response = set()

    def current_base(self, repository, base):
        assert repository == REPO
        return git(self.bare, "rev-parse", f"refs/heads/{base}")

    def target_contains(self, repository, revision, target):
        return subprocess.run(["git", "merge-base", "--is-ancestor", revision, target], cwd=self.bare).returncode == 0

    def commit_checks(self, repository, commit):
        return dict(self.checks.get(commit, {}))

    def file_bytes(self, repository, commit, path):
        return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=self.bare, check=True, capture_output=True).stdout

    def tag(self, repository, tag):
        return self.tags.get(tag)

    def create_tag(self, repository, tag, commit, message):
        self.created["tag"] += 1
        self.tags[tag] = {"commit": commit, "annotated": True}
        if "tag" in self.lose_response:
            self.lose_response.discard("tag")
            raise Hold("response lost")

    def release(self, repository, tag):
        return self.releases.get(tag)

    def create_release(self, repository, tag, name, notes):
        self.created["release"] += 1
        self.releases[tag] = {"id": 5, "url": f"https://github.com/{REPO}/releases/tag/{tag}", "tag": tag, "name": name,
                              "draft": False, "prerelease": False, "body_sha256": hashlib.sha256(notes.encode()).hexdigest()}


class FileGit(LocalGit):
    """The coordinator's Git with a local bare remote standing in for GitHub."""

    def check_remote(self, remote, repository):
        return self.remote_urls(remote)


def commit(repo, name, content="x"):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", f"Add {name}")
    return git(repo, "rev-parse", "HEAD")


def deliver(repo, branch, *, squash=False):
    """Publish a task branch and merge it into main as the provider would."""
    git(repo, "checkout", "-q", "-b", branch, "main")
    head = commit(repo, f"{branch}.txt", branch)
    git(repo, "push", "-q", "origin", branch)
    git(repo, "checkout", "-q", "main")
    if squash:
        git(repo, "merge", "-q", "--squash", branch)
        git(repo, "commit", "-q", "-m", f"Squash {branch}")
    else:
        git(repo, "merge", "-q", "--no-ff", "-m", f"Merge {branch}", branch)
    git(repo, "push", "-q", "origin", "main")
    return head, git(repo, "rev-parse", "HEAD")


def closed_task(task_id, head, merge, branch):
    return {"id": task_id, "project_id": 9, "version": 12, "status": "closed", "displayed_state": "closed",
            "is_accepted": True, "accepted_at": "2026-12-01T10:00:00Z",
            "external_links": [{"provider": "github", "url": f"https://github.com/{REPO}/pull/{task_id}", "status": "merged",
                                "metadata_json": {"github_type": "pull_request", "merged": True, "repo_full_name": REPO,
                                                  "base_ref": "main", "head_ref": branch, "head_sha": head,
                                                  "merge_commit_sha": merge, "merged_at": "2026-12-01T09:00:00Z",
                                                  "observation_source": "webhook"}}]}


class World:
    def __init__(self, root: Path):
        self.root = root
        self.bare = root / "origin.git"
        git(root, "init", "-q", "--bare", "-b", "main", str(self.bare))
        self.repo = root / "repo"
        git(root, "clone", "-q", str(self.bare), str(self.repo))
        git(self.repo, "config", "user.email", "release@example.test")
        git(self.repo, "config", "user.name", "Release")
        git(self.repo, "checkout", "-q", "-b", "main")
        commit(self.repo, "README.md")
        git(self.repo, "push", "-q", "-u", "origin", "main")
        self.heads, self.merges = {}, {}
        for task_id, branch in ((1, "task-a"), (2, "task-b")):
            self.heads[task_id], self.merges[task_id] = deliver(self.repo, branch)
        self.server, self.provider = Server(), Provider(self.bare)
        self.provider.checks[self.merges[2]] = dict(CHECKS)
        for task_id, branch in ((1, "task-a"), (2, "task-b")):
            self.server.tasks[task_id] = closed_task(task_id, self.heads[task_id], self.merges[task_id], branch)
        self.server.tasks[3] = {"id": 3, "project_id": 9, "version": 4, "status": "active", "displayed_state": "active",
                                "external_links": []}
        self.server.releases[10] = {"id": 10, "project_id": 9, "status": "building", "version": "1.2.0",
                                    "task_ids": [1, 2, 3], "shipped_at": None, "environment": None}
        self.journal = root / "coordinator" / "release.json"
        self.client = ReleaseWorkChord("http://wc.test", ADMIN, transport=httpx.MockTransport(self.server.handler))

    def task_journal(self, task_id=1, merge_head=None):
        path = self.root / "coordinator" / f"task-{task_id}.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({
            "schema_version": 2, "task_id": task_id, "repository": REPO, "base": "main", "branch": "task-a",
            "head": self.heads[task_id], "pr": {"url": f"https://github.com/{REPO}/pull/{task_id}"},
            "supervisor": {"operations": {"merge": {"receipt": {"merge_head": merge_head or self.merges[task_id]}}}}}))
        return str(path)

    def hook(self, name, *, fail_flag=None):
        script = (
            "import json, os, sys\n"
            f"flag = {str(fail_flag) if fail_flag else ''!r}\n"
            "if flag and os.path.exists(flag): sys.exit(1)\n"
            "evidence = {'commit': os.environ['WORKCHORD_RELEASE_COMMIT'], 'version': os.environ['WORKCHORD_RELEASE_VERSION'],\n"
            "            'environment': os.environ.get('WORKCHORD_RELEASE_ENVIRONMENT'),\n"
            "            'holds_operator_key': 'WORKCHORD_ADMIN_API_KEY' in os.environ, 'accepted': True}\n"
            "open(os.environ['WORKCHORD_RELEASE_EVIDENCE'], 'w').write(json.dumps(evidence))\n"
            f"open({str(self.root / 'hook-runs.log')!r}, 'a').write({name!r} + '\\n')\n"
        )
        return {"argv": [sys.executable, "-c", script], "timeout_seconds": 60}

    def plan(self, **overrides):
        plan = {"schema_version": 1, "instance": "http://wc.test", "project_id": 9, "release_id": 10, "version": "1.2.0",
                "tag": "1.2.0", "repository": REPO, "target": "main", "required_ci_checks": sorted(CHECKS),
                "tasks": overrides.pop("tasks", None) or [{"task_id": 1, "journal": self.task_journal()}, {"task_id": 2}],
                "closeout_tasks": [3],
                "protected_docs": {"paths": [NOTES]}, "provider_release": {"name": "WorkChord 1.2.0", "notes": NOTES},
                "deployment": {"environment": "shared", "hooks": {"deploy": self.hook("deploy"), "acceptance": self.hook("acceptance")}},
                "ship_at": "deployment"}
        plan.update(overrides)
        path = self.root / "coordinator" / "plan.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(plan))
        return path

    def land_docs(self):
        head = commit(self.repo, NOTES, "# 1.2.0\n\nNotes.\n")
        git(self.repo, "push", "-q", "origin", "main")
        self.provider.checks[head] = dict(CHECKS)
        return head

    def decision(self, stage, **extra):
        journal = json.loads(self.journal.read_text())
        packet = {"authorized": True, "stage": stage, "release_id": 10, "plan_sha256": journal["plan_sha256"],
                  "decided_by": "release owner", "reason": f"Approve {stage}", **extra}
        path = self.root / "coordinator" / f"decision-{stage}-{digest(packet)[:8]}.json"
        path.write_text(json.dumps(packet))
        return path

    def run(self, *decisions, plan=None, git_adapter=None):
        args = Namespace(journal=self.journal, plan=plan, decision=list(decisions))
        return release(args, workchord=self.client, provider=self.provider, git=git_adapter)

    def state(self):
        return json.loads(self.journal.read_text())


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)


def stages(world):
    return {row["stage"]: row["state"] for row in iteration_release.status_view(world.state())["stages"]}


def test_cut_only_release_stops_at_the_authorized_boundary(world):
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan())
    assert world.state()["next"]["action"] == "authorize_cut"
    assert world.server.puts == [] and world.provider.created == Counter()

    with pytest.raises(AwaitingDecision) as stopped:
        world.run(world.decision("cut"))
    assert stopped.value.stage == "docs"
    journal = world.state()
    cut = journal["stages"]["cut"]["receipt"]
    assert cut["target_head"] == world.merges[2]
    assert cut["final_ci"]["checks"] == CHECKS
    assert cut["release"]["task_ids"] == [1, 2, 3]
    task_one = cut["tasks"][0]
    assert task_one["journal"]["merge_head"] == world.merges[1] and task_one["pulls"][0]["head_contained"]
    assert cut["server"]["features"] == ["postponement-agent-tools-v1"]
    assert journal["next"] == {"owner": "release approver", "action": "authorize_docs", "stage": "docs",
                               "blocker": "Stopped before docs: record an authorized docs decision to continue"}
    # Nothing past the boundary happened, and a plain resume stays there.
    with pytest.raises(AwaitingDecision):
        world.run()
    assert world.provider.tags == {} and world.server.releases[10]["status"] == "building" and world.server.puts == []
    assert stages(world) == {"cut": "complete", "docs": "pending", "tag": "pending",
                             "provider_release": "pending", "deployment": "pending"}


def test_failed_main_ci_holds_the_cut_until_the_target_is_green(world):
    world.provider.checks[world.merges[2]] = {"backend": "pass", "frontend": "fail"}
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan())
    with pytest.raises(Hold, match="Final CI failed on main"):
        world.run(world.decision("cut"))
    assert world.state()["next"]["owner"] == "coordinator" and "cut" not in world.state()["stages"]
    fix = commit(world.repo, "fix.txt")
    git(world.repo, "push", "-q", "origin", "main")
    with pytest.raises(Hold, match="pending or missing"):
        world.run()
    world.provider.checks[fix] = dict(CHECKS)
    with pytest.raises(AwaitingDecision):
        world.run()
    assert world.state()["stages"]["cut"]["receipt"]["target_head"] == fix


def test_cut_reads_back_tasks_release_and_merges(world):
    world.plan()
    world.server.tasks[2]["status"] = "resolved"
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan())
    with pytest.raises(Hold, match="Required task 2 is not accepted and closed"):
        world.run(world.decision("cut"))
    world.server.tasks[2]["status"] = "closed"
    world.server.releases[10]["task_ids"] = [1, 2]
    with pytest.raises(Hold, match="release tasks differ"):
        world.run()
    world.server.releases[10]["task_ids"] = [1, 2, 3]
    world.server.tasks[2]["external_links"][0]["metadata_json"]["merge_commit_sha"] = "e" * 40
    with pytest.raises(Hold):
        world.run()
    world.server.tasks[2] = closed_task(2, world.heads[2], world.merges[2], "task-b")
    with pytest.raises(AwaitingDecision):
        world.run()
    assert world.state()["stages"]["cut"]["state"] == "complete"


def test_task_journal_must_match_the_workchord_merge(world):
    plan = world.plan(tasks=[{"task_id": 1, "journal": world.task_journal(merge_head="d" * 40)}, {"task_id": 2}])
    with pytest.raises(AwaitingDecision):
        world.run(plan=plan)
    with pytest.raises(Hold, match="differs from its journaled merge"):
        world.run(world.decision("cut"))


def test_tag_authorized_release_tags_once_and_stops_before_provider_release(world):
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan())
    with pytest.raises(AwaitingDecision):
        world.run(world.decision("cut"))
    docs = world.land_docs()
    world.provider.lose_response.add("tag")
    # A tag decision for another commit is refused; the docs commit becomes the release commit.
    with pytest.raises(Hold, match="not the release commit"):
        world.run(world.decision("docs", commit=docs), world.decision("tag", commit=world.merges[2]))
    with pytest.raises(Hold, match="did not confirm"):
        world.run(world.decision("tag", commit=docs))
    assert world.provider.created["tag"] == 1
    with pytest.raises(AwaitingDecision) as stopped:
        world.run()
    assert stopped.value.stage == "provider_release"
    journal = world.state()
    assert journal["stages"]["docs"]["receipt"]["files"] == {NOTES: digest_bytes(world.provider.file_bytes(REPO, docs, NOTES))}
    assert journal["stages"]["tag"]["receipt"]["commit"] == docs
    assert [row["outcome"] for row in journal["operations"]["tag"]["attempts"]] == ["unconfirmed"]
    assert world.provider.created == Counter(tag=1)
    assert world.server.releases[10]["status"] == "building" and world.server.puts == []
    with pytest.raises(AwaitingDecision):
        world.run()
    assert world.provider.created == Counter(tag=1)


def test_interrupted_tag_creation_reconciles_without_a_second_tag(world):
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan(ship_at="tag"))
    with pytest.raises(AwaitingDecision):
        world.run(world.decision("cut"))
    docs = world.land_docs()
    journal = world.state()
    journal["stages"]["docs"] = {"state": "complete", "completed_at": "2026-12-02T08:00:00+00:00", "decision_sha256": "x",
                                 "receipt": {"commit": docs, "files": {NOTES: digest_bytes(world.provider.file_bytes(REPO, docs, NOTES))}}}
    # A crash after the intent was written but before any provider effect.
    journal["operations"]["tag"] = {"intent": {"tag": "1.2.0", "commit": docs}, "receipt": None,
                                    "attempts": [{"number": 1, "outcome": "in_flight", "started_at": "2026-12-02T08:01:00+00:00"}]}
    world.journal.write_text(json.dumps(journal))
    with pytest.raises(AwaitingDecision):
        world.run(world.decision("tag", commit=docs))
    attempts = world.state()["operations"]["tag"]["attempts"]
    assert [row["outcome"] for row in attempts] == ["interrupted", "returned"]
    assert world.provider.created == Counter(tag=1)
    # ship_at = tag: the release ships at the tag boundary, exactly once.
    assert world.server.releases[10]["status"] == "shipped" and len(world.server.puts) == 1


def test_deployment_authorized_release_ships_only_after_acceptance(world):
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan())
    with pytest.raises(AwaitingDecision):
        world.run(world.decision("cut"))
    docs = world.land_docs()
    with pytest.raises(AwaitingDecision) as stopped:
        world.run(world.decision("docs", commit=docs), world.decision("tag", commit=docs),
                  world.decision("provider_release", commit=docs))
    assert stopped.value.stage == "deployment"
    # Tagged and published, but not yet at the deployment acceptance boundary.
    assert world.provider.created == Counter(tag=1, release=1)
    assert world.server.releases[10]["status"] == "building" and world.server.puts == []

    world.run(world.decision("deployment", commit=docs, attempt=1))
    journal = world.state()
    deployment = journal["stages"]["deployment"]["receipt"]
    assert deployment["commit"] == docs and deployment["environment"] == "shared"
    for name in ("deploy", "acceptance"):
        evidence = Path(deployment["hooks"][name]["evidence"])
        assert evidence.parent == world.journal.with_name("release.json.evidence")
        value = json.loads(evidence.read_text())
        assert value["commit"] == docs and value["holds_operator_key"] is False
        assert deployment["hooks"][name]["evidence_sha256"] == digest_bytes(evidence.read_bytes())
        assert not os.access(evidence, os.W_OK)
    assert world.server.puts == [{"status": "shipped", "shipped_at": world.server.puts[0]["shipped_at"], "environment": "shared"}]
    assert world.server.releases[10]["status"] == "shipped"
    assert journal["operations"]["ship"]["receipt"]["boundary"] == "deployment"
    assert journal["next"] is None
    # Replay changes nothing.
    world.run()
    assert len(world.server.puts) == 1 and world.provider.created == Counter(tag=1, release=1)
    assert (world.root / "hook-runs.log").read_text().split() == ["deploy", "acceptance"]


def test_failed_deployment_is_not_shipped_and_retries_only_after_a_new_decision(world):
    flag = world.root / "deploy-fails"
    flag.write_text("")
    hooks = {"deploy": world.hook("deploy", fail_flag=flag), "acceptance": world.hook("acceptance")}
    plan = world.plan(deployment={"environment": "shared", "maintenance_window_id": 2, "hooks": hooks})
    world.server.windows[2] = {"id": 2, "state": "announced", "release_label": "1.2.0"}
    with pytest.raises(AwaitingDecision):
        world.run(plan=plan)
    with pytest.raises(AwaitingDecision):
        world.run(world.decision("cut"))
    docs = world.land_docs()
    approvals = [world.decision(stage, commit=docs) for stage in ("docs", "tag", "provider_release")]
    with pytest.raises(Hold, match="maintenance window"):
        world.run(*approvals, world.decision("deployment", commit=docs, attempt=1))
    world.server.windows[2]["state"] = "in_progress"
    with pytest.raises(Hold, match="failed at the deploy hook"):
        world.run()
    assert world.server.releases[10]["status"] == "building" and world.server.puts == []
    flag.unlink()
    # Recovery alone does not redeploy: the failed attempt needs a new decision.
    with pytest.raises(Hold, match="attempt 2"):
        world.run()
    with pytest.raises(Hold, match="Record a deployment decision for attempt 2"):
        world.run(world.decision("deployment", commit=docs, attempt=3))
    world.run(world.decision("deployment", commit=docs, attempt=2))
    journal = world.state()
    assert journal["operations"]["deployment-1"]["hooks"]["deploy"]["outcome"] == "failed"
    assert journal["stages"]["deployment"]["receipt"]["attempt"] == 2
    assert journal["stages"]["deployment"]["receipt"]["maintenance_window"]["state"] == "in_progress"
    assert world.server.releases[10]["status"] == "shipped" and len(world.server.puts) == 1
    assert (world.root / "hook-runs.log").read_text().split() == ["deploy", "acceptance"]


def test_failed_acceptance_leaves_the_release_unshipped(world):
    flag = world.root / "acceptance-fails"
    flag.write_text("")
    hooks = {"deploy": world.hook("deploy"), "acceptance": world.hook("acceptance", fail_flag=flag)}
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan(deployment={"hooks": hooks}))
    with pytest.raises(AwaitingDecision):
        world.run(world.decision("cut"))
    docs = world.land_docs()
    with pytest.raises(Hold, match="failed at the acceptance hook"):
        world.run(*[world.decision(stage, commit=docs) for stage in ("docs", "tag", "provider_release")],
                  world.decision("deployment", commit=docs, attempt=1))
    assert world.server.releases[10]["status"] == "building"
    assert "deployment" not in world.state()["stages"]


def test_decisions_bind_the_exact_plan_and_stage(world):
    with pytest.raises(AwaitingDecision):
        world.run(plan=world.plan())
    bad = world.decision("cut")
    packet = json.loads(bad.read_text())
    for change in ({"plan_sha256": "0" * 64}, {"release_id": 11}, {"authorized": False}, {"stage": "publish"},
                   {"commit": "a" * 40}, {"decided_by": " "}):
        bad.write_text(json.dumps({**packet, **change}))
        with pytest.raises(Hold):
            world.run(bad)
    with pytest.raises(Hold, match="attempt number"):
        world.run(world.decision("deployment", commit="a" * 40))
    assert world.state()["decisions"] == []
    with pytest.raises(Hold, match="different release plan"):
        world.run(plan=world.plan(version="1.3.0"))


def test_plan_validation_rejects_unsupported_shapes(world):
    base = json.loads(world.plan().read_text())
    for change in ({"ship_at": "cleanup"}, {"provider_release": {"name": "x", "notes": "README.md"}},
                   {"deployment": {"hooks": {"deploy": {"argv": ["true"]}}}},
                   {"tasks": [{"task_id": 1, "resources": [{"kind": "remote_branch", "name": "main"}]}],
                    "cleanup": {"repository_root": "/srv/repo", "remote": "origin"}},
                   {"tasks": [{"task_id": 1, "resources": [{"kind": "worktree", "path": "relative"}]}],
                    "cleanup": {"repository_root": "/srv/repo"}},
                   {"closeout_tasks": [1]}):
        with pytest.raises(Hold):
            iteration_release.validate_plan({**base, **change})
    without_deployment = {key: value for key, value in base.items() if key != "deployment"}
    plan = iteration_release.validate_plan({**without_deployment, "ship_at": "provider_release"})
    assert iteration_release._stages(plan) == ["cut", "docs", "tag", "provider_release"]


def inventory(world, worktree_root):
    refs = git(world.repo, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")
    remote = git(world.bare, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")
    trees = sorted(line for line in git(world.repo, "worktree", "list", "--porcelain").splitlines()
                   if line.startswith("worktree "))
    return {"local": sorted(refs.splitlines()), "remote": sorted(remote.splitlines()), "worktrees": trees}


def test_cleanup_removes_only_recorded_owned_and_merged_resources_on_replay(world, tmp_path):
    repo, trees = world.repo, tmp_path / "trees"
    world.heads[4], world.merges[4] = deliver(repo, "task-c", squash=True)
    world.heads[5], world.merges[5] = deliver(repo, "task-d")
    head = git(repo, "rev-parse", "main")
    world.provider.checks[head] = dict(CHECKS)
    for task_id, branch in ((4, "task-c"), (5, "task-d")):
        world.server.tasks[task_id] = closed_task(task_id, world.heads[task_id], world.merges[task_id], branch)
    world.server.releases[10]["task_ids"] = [1, 2, 3, 4, 5]
    # Task worktrees: task-a is clean, task-b holds uncommitted work.
    git(repo, "worktree", "add", "-q", str(trees / "a"), "task-a")
    git(repo, "worktree", "add", "-q", str(trees / "b"), "task-b")
    (trees / "b" / "scratch.txt").write_text("in progress")
    # task-d moved on locally after its merge.
    git(repo, "checkout", "-q", "task-d")
    commit(repo, "more.txt")
    git(repo, "checkout", "-q", "main")
    # Unrelated work the plan never records.
    git(repo, "branch", "other-work", "task-a")
    git(repo, "worktree", "add", "-q", str(trees / "other"), "-b", "other-tree", "main")
    git(repo, "push", "-q", "origin", "task-a:refs/heads/other-remote")
    resources = {
        1: [{"kind": "worktree", "path": str(trees / "a")}, {"kind": "local_branch", "name": "task-a"},
            {"kind": "remote_branch", "name": "task-a"}],
        2: [{"kind": "worktree", "path": str(trees / "b")}, {"kind": "local_branch", "name": "task-b"},
            {"kind": "remote_branch", "name": "task-b"}],
        4: [{"kind": "local_branch", "name": "task-c"}, {"kind": "remote_branch", "name": "task-c"}],
        5: [{"kind": "local_branch", "name": "task-d"}, {"kind": "remote_branch", "name": "task-d"}],
    }
    plan = world.plan(tasks=[{"task_id": task_id, "resources": items} for task_id, items in resources.items()],
                      cleanup={"repository_root": str(repo), "remote": "origin"}, ship_at="tag")
    for key in ("protected_docs", "provider_release", "deployment"):
        plan_value = json.loads(plan.read_text())
        plan_value.pop(key)
        plan.write_text(json.dumps(plan_value))
    adapter = FileGit(repo)
    with pytest.raises(AwaitingDecision):
        world.run(plan=plan, git_adapter=adapter)
    with pytest.raises(AwaitingDecision) as stopped:
        world.run(world.decision("cut"), world.decision("tag", commit=head), git_adapter=adapter)
    assert stopped.value.stage == "cleanup"
    before = inventory(world, trees)

    with pytest.raises(Hold, match="active resources"):
        world.run(world.decision("cleanup"), git_adapter=adapter)
    first = inventory(world, trees)
    removed_local = {f"refs/heads/task-a {world.heads[1]}"}
    # task-d's published branch is still its merged head, although the local branch moved on.
    removed_remote = {f"refs/heads/task-a {world.heads[1]}", f"refs/heads/task-b {world.heads[2]}",
                      f"refs/heads/task-d {world.heads[5]}"}
    assert set(before["local"]) - set(first["local"]) == removed_local
    assert set(before["remote"]) - set(first["remote"]) == removed_remote
    assert set(before["worktrees"]) - set(first["worktrees"]) == {f"worktree {(trees / 'a').resolve()}"}
    assert set(first["local"]) - set(before["local"]) == set() and set(first["remote"]) <= set(before["remote"])
    results = {(row["kind"], row.get("name") or row.get("path")): row["result"]
               for row in world.state()["cleanup_runs"][0]["results"]}
    assert results == {
        ("worktree", str(trees / "a")): "removed", ("worktree", str(trees / "b")): "skipped_active",
        ("local_branch", "task-a"): "removed", ("local_branch", "task-b"): "skipped_active",
        ("local_branch", "task-c"): "skipped_unmerged", ("local_branch", "task-d"): "skipped_changed",
        ("remote_branch", "task-a"): "removed", ("remote_branch", "task-b"): "removed",
        ("remote_branch", "task-c"): "skipped_unmerged", ("remote_branch", "task-d"): "removed",
    }

    # Replaying while work is still active changes nothing.
    with pytest.raises(Hold, match="active resources"):
        world.run(git_adapter=adapter)
    assert inventory(world, trees) == first
    assert {row["result"] for row in world.state()["cleanup_runs"][1]["results"]
            if row["kind"] == "remote_branch" and row["name"] in {"task-a", "task-b", "task-d"}} == {"absent"}

    # A reopened task makes its resources active again.
    (trees / "b" / "scratch.txt").unlink()
    world.server.tasks[2]["status"] = "active"
    with pytest.raises(Hold, match="active resources"):
        world.run(git_adapter=adapter)
    assert inventory(world, trees) == first
    world.server.tasks[2]["status"] = "closed"
    world.run(git_adapter=adapter)
    final = inventory(world, trees)
    assert set(first["local"]) - set(final["local"]) == {f"refs/heads/task-b {world.heads[2]}"}
    assert set(first["worktrees"]) - set(final["worktrees"]) == {f"worktree {(trees / 'b').resolve()}"}
    for line in (f"refs/heads/other-work {world.heads[1]}", f"refs/heads/task-c {world.heads[4]}"):
        assert line in final["local"]
    assert f"refs/heads/other-remote {world.heads[1]}" in final["remote"]
    assert f"worktree {(trees / 'other').resolve()}" in final["worktrees"]
    assert world.state()["stages"]["cleanup"]["state"] == "complete"
    world.run(git_adapter=adapter)
    assert inventory(world, trees) == final and len(world.state()["cleanup_runs"]) == 4


def test_cli_entry_point_reports_boundary_and_status(world, monkeypatch, capsys):
    monkeypatch.setattr(iteration_release, "_clients", lambda plan, closers: (world.client, world.provider, None))
    plan = world.plan()
    assert iteration_publish.main(["release", "--journal", str(world.journal), "--plan", str(plan)]) == 2
    assert "HOLD: Stopped before cut" in capsys.readouterr().err
    cut = world.decision("cut")
    assert iteration_publish.main(["release", "--journal", str(world.journal), "--decision", str(cut)]) == 2
    capsys.readouterr()
    assert iteration_publish.main(["release-status", "--journal", str(world.journal)]) == 0
    status = json.loads(capsys.readouterr().out)
    assert status["next"]["action"] == "authorize_docs" and status["release_commit"] is None
    assert [row["state"] for row in status["stages"]][:2] == ["complete", "pending"]


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def test_github_adapter_reads_checks_tags_and_releases():
    responses = {
        f"repos/{REPO}/commits/{'a' * 40}/check-runs?per_page=100&filter=latest": {"total_count": 3, "check_runs": [
            {"name": "backend", "status": "completed", "conclusion": "success"},
            {"name": "frontend", "status": "in_progress", "conclusion": None},
            {"name": "lint", "status": "completed", "conclusion": "failure"}]},
        f"repos/{REPO}/git/matching-refs/tags/1.2.0": [{"ref": "refs/tags/1.2.0", "object": {"type": "tag", "sha": "b" * 40}},
                                                        {"ref": "refs/tags/1.2.0-rc", "object": {"type": "commit", "sha": "c" * 40}}],
        f"repos/{REPO}/git/tags/{'b' * 40}": {"object": {"type": "commit", "sha": "a" * 40}},
        f"repos/{REPO}/releases?per_page=100": [{"id": 5, "html_url": f"https://github.com/{REPO}/releases/tag/1.2.0",
                                                  "tag_name": "1.2.0", "name": "1.2.0", "draft": False, "prerelease": False,
                                                  "body": "Notes"}],
    }
    calls = []

    def runner(argv, **kwargs):
        calls.append((argv, kwargs.get("input")))
        assert argv[:6] == ["gh", "api", "--hostname", "github.com", "--method", "GET"]
        return subprocess.CompletedProcess(argv, 0, stdout=json.dumps(responses[argv[6]]))

    adapter = iteration_release.ReleaseGitHub()
    adapter.cli = iteration_publish.GitHubCli(command_runner=runner)
    assert adapter.commit_checks(REPO, "a" * 40) == {"backend": "pass", "frontend": "pending", "lint": "fail"}
    assert adapter.tag(REPO, "1.2.0") == {"commit": "a" * 40, "annotated": True, "object": "b" * 40}
    assert adapter.release(REPO, "1.2.0")["body_sha256"] == hashlib.sha256(b"Notes").hexdigest()
    assert all(stdin is None for _, stdin in calls)
