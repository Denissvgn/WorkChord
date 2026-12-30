"""Crash recovery and exact-candidate guards for local publication."""

from __future__ import annotations

import json
import os
import copy
from pathlib import Path
import subprocess
import asyncio
import shlex
import shutil
import platform
import sys

import yaml

import pytest
import httpx
import hashlib
from functools import partial
from types import SimpleNamespace

from app.cli.iteration_publish import Hold, WorkChordClient, publish, validate_ci_receipt
from app.schemas.agent import AgentWorkSubmit
from app.main import app
from tests.support.host_names import toml
from tests.test_agent_discovery_report import WORKER_SCOPES, begin_as_worker, frozen_working_day
from tests.test_delivery_scenarios import delivery_store


class FakeProvider:
    def __init__(self, head):
        self.head = head
        self.pr = None
        self.creates = 0
        self.interrupt_create = False

    def find_pull_request(self, repository, branch):
        return self.pr

    def push(self, remote, branch, repository_root, expected_head):
        pass

    def verify_branch(self, root, record, *, published):
        pass

    def current_base(self, repository, base):
        return self.base_head

    def create_pull_request(self, repository, branch, base, title, body):
        self.creates += 1
        self.pr = {"number": 8, "url": "https://github.com/acme/demo/pull/8", "headRefName": branch,
                   "headRefOid": self.head, "headRepository": {"nameWithOwner": "acme/demo", "name": "demo"},
                   "headRepositoryOwner": {"login": "acme"}, "isCrossRepository": False, "isDraft": True,
                   "baseRefName": base, "baseRefOid": self.base_head, "state": "OPEN"}
        if self.interrupt_create:
            self.interrupt_create = False
            raise RuntimeError("lost provider response after create")
        return self.pr


class FakeWorkChord:
    def __init__(self):
        self.submitted = False
        self.interrupt_submit = False
        self.stale_fence = False
        self.keys = []
        self.claim_live = True
        self.accepted_payload = None

    def capabilities(self):
        return {"features": ["atomic-begin-submit", "fenced-claims", "complete-task-context",
                             "canonical-task-brief-v1", "work-delivery-links-v1"],
                "scopes": WORKER_SCOPES, "actor": {"id": 5, "role": "worker", "enabled": True, "lifecycle_state": "active",
                          "work_policy": "assigned_only", "max_parallel_work": 1}}

    def readback(self, record, expected, receipt):
        if not self.submitted:
            raise Hold("No matching accepted submission is visible yet")
        if self.claim_live:
            raise Hold("WorkChord claim is still live")
        task = receipt["task"]
        assignment = receipt["assignment"]
        run = receipt["run"]
        assert task["id"] == 41 and task["status"] == "resolved"
        assert assignment["id"] == 22 and assignment["state"] == "fulfilled"
        assert run["id"] == 33 and run["status"] == "succeeded"
        return {"task": task, "assignment": assignment, "run": run}

    def validate_live_brief(self, task_id, assignment_id, progress):
        assert len(progress) == 2

    def validate_live_destination(self, task_id, assignment_id, project_id, iteration_id):
        assert (task_id, assignment_id, project_id, iteration_id) == (41, 22, 7, 9)

    @property
    def origin(self):
        return "https://workchord.example/api"

    def _receipt(self, payload):
        return {"task": {"id": 41, "version": 13, "brief_revision": 1, "artifact_revision": 1, "project_id": 7, "iteration_id": 9, "status": "resolved", "external_links": [
                    {"url": payload["pr_url"]}, {"url": payload["branch_url"]},
                    *[{"url": link} for link in payload["commit_urls"]]],
                         "brief": {"acceptance_criteria": [
                    {"id": "criterion-a", "revision": 1}, {"id": "criterion-b", "revision": 1}]},
                         "progress": {"criteria": payload["criterion_progress"], "artifacts": payload["artifact_links"]}},
                "assignment": {"id": 22, "actor_id": 5, "task_id": 41, "state": "fulfilled"},
                "run": {"id": 33, "actor_id": 5, "task_id": 41, "assignment_id": 22, "status": "succeeded", "pr_url": payload["pr_url"],
                        "summary": payload["summary"], "commit_url": payload["commit_url"], "artifact_links": payload["artifact_links"]}}

    def confirm_current_fence(self, fence):
        if self.stale_fence:
            raise Hold("Worker claim fence is stale or absent")

    def submit(self, payload, key):
        AgentWorkSubmit.model_validate(payload)
        self.keys.append(key)
        if self.submitted:
            assert payload == self.accepted_payload
            return self.response(payload)
        self.submitted = True
        self.claim_live = False
        self.accepted_payload = copy.deepcopy(payload)
        if self.interrupt_submit:
            self.interrupt_submit = False
            raise RuntimeError("lost WorkChord response after submit")
        return self.response(payload)

    def response(self, payload):
        return self._receipt(payload)


@pytest.fixture(autouse=True)
def qualification_store(tmp_path, monkeypatch):
    monkeypatch.setenv("WORKCHORD_CI_QUALIFICATION_ROOT", str(tmp_path / "trusted"))
    monkeypatch.delenv("WORKCHORD_API_PREFIX", raising=False)
    monkeypatch.setenv("PATH", str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"])
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts/ci"))


def test_qualification_rejects_equal_trees_with_different_ancestry(tmp_path):
    from app.cli.iteration_ci import project_ci_jobs

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "fixture@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "Fixture"], check=True)
    (tmp_path / "input").write_text("same tree\n")
    subprocess.run(["git", "-C", str(tmp_path), "add", "input"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "base"], check=True)
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True).strip()
    root = git("rev-parse", "HEAD")
    tree = git("rev-parse", "HEAD^{tree}")
    candidate = git("commit-tree", tree, "-p", root, "-m", "candidate")
    target = git("commit-tree", tree, "-p", root, "-m", "target")
    with pytest.raises(Hold, match="not an ancestor"):
        project_ci_jobs(tmp_path, candidate, target)


def setup(tmp_path: Path, *, instance: str = "https://workchord.example/api", project_id=7):
    from qualify_iteration_job import issue_job
    from app.cli.iteration_ci import collect_qualification
    from app.cli.iteration_ci_jobs import PYTHON
    from app.cli.iteration_publish import project_ci_contract
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "config").mkdir()
    (repo / "config/model-aware-routing-closeout.json").write_text("{}\n")
    subprocess.run(["git", "init", "-q", "-b", "trunk", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.email", "fixture@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "Fixture"], check=True)
    (repo / "README.md").write_text("fixture\n")
    (repo / ".github/workflows").mkdir(parents=True)
    source = Path(__file__).resolve().parents[2]
    for relative in (".github/workflows/ci.yml", ".github/workflows/client-baseline.yml",
                     "backend/app/ci_scope.py", "scripts/ci/classify_change_scope.py",
                     "scripts/ci/check_markdown_links.py", "backend/build-requirements.lock", ".gitignore"):
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / relative, target)
    # This disposable project's docs policy uses the real classifier, locked
    # Python build profile and changed-link checker on the available runtime.
    workflow_path = repo / ".github/workflows/ci.yml"
    workflow = yaml.safe_load(workflow_path.read_bytes())
    for job in ("changes", "docs"):
        workflow["jobs"][job]["runs-on"] = "self-hosted"
    docs = workflow["jobs"]["docs"]["steps"]
    docs[1] = {"uses": PYTHON, "with": {"python-version": platform.python_version(),
                                        "cache-dependency-path": "backend/build-requirements.lock"}}
    workflow_path.write_text(yaml.safe_dump(workflow, sort_keys=False))
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "fixture"], check=True)
    branch = "feature/delivery"
    subprocess.run(["git", "-C", str(repo), "switch", "--no-track", "-qc", branch, "trunk"], check=True)
    (repo / "delivery.md").write_text("[Project](README.md)\n")
    subprocess.run(["git", "-C", str(repo), "add", "delivery.md"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "candidate"], check=True)
    actual_head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    base_head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "trunk"], text=True).strip()
    subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", "https://github.com/acme/demo.git"], check=True)
    ci_contract, checks = project_ci_contract(repo, actual_head, base_head)
    bundle = tmp_path / "trusted/acme/demo/disposable-run"
    for name in ("Change scope", "Documentation checks"):
        assert issue_job(repo, bundle, base_head, actual_head, name) == 0
    ci = collect_qualification(repo, bundle, instance=instance, repository="acme/demo", project="demo",
                               project_id=project_id, branch=branch, base="trunk", base_head=base_head, head=actual_head)
    (bundle / "receipt.json").write_text(json.dumps(ci))
    ci_path = tmp_path / "ci.json"
    ci_path.write_text(json.dumps(ci))
    auth = {"authorized": True, "instance": instance, "repository": "acme/demo", "project": "demo",
            "project_id": 7, "iteration_id": 9, "branch": branch, "head": actual_head,
            "actor_id": 5, "task_id": 41, "assignment_id": 22, "run_id": 33,
            "allowed_actions": ["git.push", "github.pull_request.create", "workchord.work.submit"],
            "base": "trunk", "base_head": base_head, "remote": "origin", "required_ci_checks": checks,
            "ci_contract_sha256": ci_contract,
            "ci_receipt_sha256": validate_ci_receipt(ci, actual_head, "demo", checks, ci_contract)}
    auth_path = tmp_path / "authorization.json"
    auth_path.write_text(json.dumps(auth))
    submission = {"instance": instance, "project_id": 7, "iteration_id": 9, "criterion_ids": ["criterion-a", "criterion-b"],
                  "fence": {"task_id": 41, "assignment_id": 22, "run_id": 33, "claim_id": "x" * 32,
                            "claim_generation": 4, "expected_task_version": 12},
                  "idempotency_key": "submit-exact-candidate",
                  "payload": {"criterion_progress": [
                      {"criterion_id": "criterion-a", "criterion_revision": 1, "state": "completed", "evidence": "provider readback"},
                      {"criterion_id": "criterion-b", "criterion_revision": 1, "state": "completed", "evidence": "submission readback"}],
                      "artifact_links": ["https://example.invalid/artifact"],
                      "commit_urls": [f"https://github.com/acme/demo/commit/{actual_head}"],
                      "summary": "Candidate implementation submitted",
                      "evidence": {"checks": ["unit passed"]}}}
    sub_path = tmp_path / "submission.json"
    sub_path.write_text(json.dumps(submission))
    args = type("Args", (), {"repository_root": repo, "authorization": auth_path, "ci_receipt": ci_path,
                              "submission": sub_path, "journal": tmp_path / "journal.json", "title": "Candidate",
                              "body": "Evidence", "authorize_publication": True})()
    args.head = actual_head
    return_provider_base = base_head
    # Make provider fixtures emulate the authorized remote ref independently of local refs.
    FakeProvider.base_head = return_provider_base
    return args


def test_resume_after_provider_created_pr_does_not_duplicate(tmp_path):
    args = setup(tmp_path)
    provider = FakeProvider(args.head)
    provider.interrupt_create = True
    workchord = FakeWorkChord()
    with pytest.raises(RuntimeError, match="lost provider response"):
        publish(args, provider=provider, workchord=workchord)
    assert json.loads(args.journal.read_text())["stage"] == "creating_pr"
    with pytest.raises(Hold, match="coordinator readback"):
        publish(args, provider=provider, workchord=workchord)
    with pytest.raises(Hold, match="coordinator readback"):
        publish(args, provider=provider, workchord=workchord)
    assert provider.creates == 1
    record = json.loads(args.journal.read_text())
    assert "claim_id" not in json.dumps(record)
    assert record["repository"] == "acme/demo"
    assert record["branch"] == subprocess.check_output(["git", "-C", str(args.repository_root), "branch", "--show-current"], text=True).strip()
    assert (record["base"], record["head"]) == ("trunk", subprocess.check_output(["git", "-C", str(args.repository_root), "rev-parse", "HEAD"], text=True).strip())
    assert record["stage"] == "submitted_worker_readback_pending_coordinator"
    assert record["coordinator_readback"] == "required"


def test_resume_after_workchord_submit_replays_same_key(tmp_path):
    args = setup(tmp_path)
    provider = FakeProvider(args.head)
    workchord = FakeWorkChord()
    workchord.interrupt_submit = True
    with pytest.raises(RuntimeError, match="lost WorkChord response"):
        publish(args, provider=provider, workchord=workchord)
    assert json.loads(args.journal.read_text())["stage"] == "submitting"
    with pytest.raises(Hold, match="coordinator readback"):
        publish(args, provider=provider, workchord=workchord)
    with pytest.raises(Hold, match="coordinator readback"):
        publish(args, provider=provider, workchord=workchord)
    assert workchord.keys == ["submit-exact-candidate", "submit-exact-candidate"]
    assert not workchord.claim_live
    assert json.loads(args.journal.read_text())["stage"] == "submitted_worker_readback_pending_coordinator"


def test_changed_head_or_project_ci_receipt_holds(tmp_path):
    args = setup(tmp_path)
    receipt = json.loads(args.ci_receipt.read_text())
    with pytest.raises(Hold, match="exact candidate head"):
        validate_ci_receipt({**receipt, "revision": "b" * 40}, receipt["revision"], "demo", ["unit"], "c" * 64)
    with pytest.raises(Hold, match="different WorkChord project"):
        validate_ci_receipt(receipt, receipt["revision"], "other", ["unit"], "c" * 64)


def test_stale_worker_fence_holds_after_pr_confirmation(tmp_path):
    args = setup(tmp_path)
    provider = FakeProvider(args.head)
    workchord = FakeWorkChord()
    workchord.stale_fence = True
    with pytest.raises(Hold, match="fence is stale or absent"):
        publish(args, provider=provider, workchord=workchord)
    assert provider.pr is None
    assert provider.creates == 0
    assert not workchord.submitted


def test_moved_candidate_head_holds_before_provider_mutation(tmp_path):
    args = setup(tmp_path)
    (args.repository_root / "README.md").write_text("moved candidate\n")
    subprocess.run(["git", "-C", str(args.repository_root), "add", "README.md"], check=True)
    subprocess.run(["git", "-C", str(args.repository_root), "commit", "-qm", "move candidate"], check=True)
    provider = FakeProvider(args.head)
    with pytest.raises(Hold, match="exact branch and head"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.pr is None
    assert provider.creates == 0


def test_moved_remote_base_holds_before_provider_mutation(tmp_path):
    args = setup(tmp_path)
    provider = FakeProvider(args.head)
    provider.base_head = "c" * 40
    with pytest.raises(Hold, match="Remote base moved since authorization"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.creates == 0
    assert provider.pr is None


def test_remote_base_moving_after_pr_confirmation_holds_before_submit(tmp_path):
    args = setup(tmp_path)
    provider = FakeProvider(args.head)
    authorized_base = provider.base_head
    calls = 0
    def current_base(repository, base):
        nonlocal calls
        calls += 1
        return authorized_base if calls == 1 else "c" * 40
    provider.current_base = current_base
    workchord = FakeWorkChord()
    with pytest.raises(Hold, match="Remote base moved after PR confirmation"):
        publish(args, provider=provider, workchord=workchord)
    assert provider.creates == 1
    assert not workchord.submitted


def test_push_destination_and_required_ci_contract_are_enforced(tmp_path):
    args = setup(tmp_path)
    subprocess.run(["git", "-C", str(args.repository_root), "remote", "set-url", "--push", "origin",
                    "https://github.com/other/demo.git"], check=True)
    provider = FakeProvider(args.head)
    with pytest.raises(Hold, match="effective Git push destination"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.creates == 0
    receipt = json.loads(args.ci_receipt.read_text())
    with pytest.raises(Hold, match="every required project CI check"):
        validate_ci_receipt({**receipt, "checks": ["unit"]}, args.head, "demo", ["unit", "backend-contract"], "c" * 64)


def test_multiple_push_urls_are_all_validated_and_only_one_explicit_target_is_used(tmp_path):
    args = setup(tmp_path)
    subprocess.run(["git", "-C", str(args.repository_root), "remote", "set-url", "--add", "--push", "origin",
                    "https://evil.example/acme/demo.git"], check=True)
    provider = FakeProvider(args.head)
    with pytest.raises(Hold, match="Every effective Git push destination"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.creates == 0

def test_pr_head_is_revalidated_immediately_before_submission(tmp_path):
    args = setup(tmp_path)
    provider = FakeProvider(args.head)
    original_find = provider.find_pull_request
    lookups = {"count": 0}

    def moved_on_final_read(repository, branch):
        lookups["count"] += 1
        pr = original_find(repository, branch)
        if lookups["count"] == 2:
            pr["headRefOid"] = "f" * 40
        return pr

    provider.find_pull_request = moved_on_final_read
    with pytest.raises(Hold, match="branch/base/head"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert lookups["count"] == 2


def test_existing_pr_head_mismatch_holds():
    from app.cli.iteration_publish import validate_provider_candidate

    with pytest.raises(Hold, match="does not match intended"):
        validate_provider_candidate({"headRefName": "candidate", "baseRefName": "main",
                                     "headRefOid": "b" * 40, "state": "OPEN"},
                                    {"branch": "candidate", "base": "main", "head": "a" * 40})


def test_existing_fork_head_collision_is_rejected():
    from app.cli.iteration_publish import validate_provider_candidate

    pr = {"headRefName": "candidate", "baseRefName": "trunk", "headRefOid": "a" * 40, "state": "OPEN",
          "headRepository": {"owner": {"login": "attacker"}, "name": "demo"},
          "baseRepository": {"owner": {"login": "acme"}, "name": "demo"}}
    with pytest.raises(Hold, match="head repository"):
        validate_provider_candidate(pr, {"repository": "acme/demo", "branch": "candidate", "base": "trunk", "head": "a" * 40})


@pytest.mark.asyncio
async def test_normal_publish_path_uses_real_worker_scoped_workchord_app(tmp_path, delivery_store, frozen_working_day, monkeypatch, capsys):
    """Only GitHub is represented by a fixture; every WorkChord call hits the app."""
    from app.models.identity import Principal, WorkspaceAuthorityState

    factory, scenario, _ = delivery_store
    args = setup(tmp_path, instance="http://test/api", project_id=scenario.projects[0])
    coordinator_key = "disposable-coordinator-readback"
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", coordinator_key)
    from app.config import get_settings
    get_settings.cache_clear()
    async with factory() as db:
        operator = Principal(kind="system", display_name="Disposable coordinator")
        db.add(operator)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
        await db.commit()
    # Validate the lease on the same clock as the disposable server.
    from datetime import datetime as RealDateTime, timezone
    from app.cli import iteration_publish
    class ServerClock:
        @staticmethod
        def fromisoformat(value):
            return RealDateTime.fromisoformat(value)
        @staticmethod
        def now(tz=None):
            return RealDateTime(2026, 1, 20, 10, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(iteration_publish, "datetime", ServerClock)
    worker_headers = {"X-Agent-API-Key": scenario.actor_keys[0]}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as async_client:
        begun = await begin_as_worker(factory, scenario, frozen_working_day, async_client, worker_headers)
        from sqlalchemy import select
        from app.models.identity import ProjectMembership
        async with factory() as db:
            principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == scenario.actors[0]))
            db.add(ProjectMembership(principal_id=principal.id, project_id=scenario.projects[0], role="executor"))
            await db.commit()
        monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
        get_settings.cache_clear()
        caps = await async_client.get("/api/agent/capabilities", headers=worker_headers)
        assert set(caps.json()["scopes"]) == set(WORKER_SCOPES)
        for forbidden in (f"/api/agent/runs/{begun['run']['id']}", f"/api/tasks/{begun['task']['id']}"):
            denied = await async_client.get(forbidden, headers=worker_headers)
            assert denied.status_code == 403, denied.text
        task = begun["task"]
        criteria = task["brief"]["acceptance_criteria"]
        auth = json.loads(args.authorization.read_text())
        auth.update({"task_id": task["id"], "assignment_id": begun["assignment"]["id"],
                     "run_id": begun["run"]["id"], "actor_id": scenario.actors[0],
                     "project_id": task["project_id"], "iteration_id": task["iteration_id"]})
        args.authorization.write_text(json.dumps(auth))
        submission = json.loads(args.submission.read_text())
        submission.update({"project_id": task["project_id"], "iteration_id": task["iteration_id"],
                           "criterion_ids": [item["id"] for item in criteria],
                           "fence": {"task_id": task["id"], "assignment_id": begun["assignment"]["id"],
                                     "run_id": begun["run"]["id"], "claim_id": begun["claim_id"],
                                     "claim_generation": begun["claim_generation"],
                                     "expected_task_version": task["version"]},
                           "payload": {"criterion_progress": [
                               {"criterion_id": item["id"], "criterion_revision": item["revision"],
                                "state": "completed", "evidence": "Verified against disposable WorkChord app"}
                               for item in criteria],
                               "artifact_links": ["https://example.invalid/disposable-artifact"],
                               "commit_urls": [f"https://github.com/acme/demo/commit/{args.head}"],
                               "summary": "Real API acceptance response fixture", "evidence": {"checks": ["fixture"]}}})
        args.submission.write_text(json.dumps(submission))

        loop = asyncio.get_running_loop()
        replies = []
        requests = []
        calls = []

        class LoopbackASGITransport(httpx.BaseTransport):
            def handle_request(self, request):
                calls.append((request.method, request.url.path))
                async def send():
                    return await async_client.request(request.method, str(request.url), headers=request.headers,
                                                      content=request.read())
                response = asyncio.run_coroutine_threadsafe(send(), loop).result(timeout=20)
                if "/agent/" in request.url.path:
                    assert "X-Admin-API-Key" not in request.headers
                    assert request.headers["X-Agent-API-Key"] == scenario.actor_keys[0]
                else:
                    assert "X-Agent-API-Key" not in request.headers
                    assert request.headers["X-Admin-API-Key"] == coordinator_key
                if request.url.path.endswith("/agent/me/work/submit"):
                    assert response.status_code == 200
                    replies.append(response.json())
                    requests.append((request.headers["Idempotency-Key"], request.read()))
                    if len(replies) == 1:
                        raise httpx.ReadTimeout("disposable response lost after server commit", request=request)
                return httpx.Response(response.status_code, headers=response.headers, content=response.content,
                                      request=request, extensions=response.extensions)

        monkeypatch.setattr(httpx, "Client", partial(httpx.Client, transport=LoopbackASGITransport()))
        monkeypatch.setenv("WORKCHORD_BASE_URL", "http://test")
        monkeypatch.setenv("AGENT_API_KEY", scenario.actor_keys[0])
        provider = FakeProvider(args.head)
        monkeypatch.setattr(iteration_publish, "GitHubCli", lambda **_: provider)
        argv = ["--repository-root", str(args.repository_root), "--authorization", str(args.authorization),
                "--ci-receipt", str(args.ci_receipt), "--submission", str(args.submission), "--journal", str(args.journal),
                "--title", args.title, "--body", args.body, "--authorize-publication"]
        assert await asyncio.to_thread(iteration_publish.main, ["publish", *argv]) == 2
        assert "I/O failed" in capsys.readouterr().err
        assert json.loads(args.journal.read_text())["stage"] == "submitting"
        for _ in range(2):
            assert await asyncio.to_thread(iteration_publish.main, ["resume", *argv]) == 2
            assert "coordinator readback" in capsys.readouterr().err
        assert len(requests) == 2 and requests[0] == requests[1]
        assert replies[0] == replies[1]
        assert provider.creates == 1
        saved = json.loads(args.journal.read_text())
        assert begun["claim_id"] not in args.journal.read_text()
        assert '"claim_id"' not in args.journal.read_text()
        receipt = saved["submission_readback"]
        assert receipt == replies[0]
        assert receipt["task"]["progress"]["criteria"] == submission["payload"]["criterion_progress"]
        assert receipt["task"]["progress"]["artifacts"] == submission["payload"]["artifact_links"]
        visible_run = saved["verified_readback"]["run"]
        assert visible_run["id"] == begun["run"]["id"]
        assert visible_run["pr_url"] == provider.pr["url"]
        assert visible_run["commit_url"].endswith(args.head)
        assert set(submission["payload"]["artifact_links"]).issubset(visible_run["artifact_links"])
        assert saved["verified_readback"]["assignment"]["state"] == "fulfilled"
        assert saved["stage"] == "submitted_worker_readback_pending_coordinator"
        assert saved["coordinator_readback"] == "required"
        visible_claims = (await async_client.get("/api/agent/me/claims", headers=worker_headers)).json()
        assert not any(str(item["task_id"]) == str(task["id"]) for item in visible_claims)
        monkeypatch.delenv("AGENT_API_KEY")
        readback_args = ["--journal", str(args.journal)]
        assert await asyncio.to_thread(iteration_publish.coordinator_readback_main, readback_args) == 0
        canonical = json.loads(args.journal.read_text())
        assert canonical["stage"] == "coordinator_readback_verified"
        assert canonical["coordinator_readback"]["status"] == "resolved"
        assert canonical["coordinator_readback"]["task"]["progress"]["criteria"] == submission["payload"]["criterion_progress"]
        assert canonical["coordinator_readback"]["task"]["external_links"]
        monkeypatch.delenv("WORKCHORD_ADMIN_API_KEY")
        monkeypatch.setenv("AGENT_API_KEY", scenario.actor_keys[0])
        for _ in range(2):
            calls.clear()
            assert await asyncio.to_thread(iteration_publish.main, ["resume", *argv]) == 0
            message = capsys.readouterr().out
            assert canonical["stage"] in message and canonical["coordinator_readback"]["observed_at"] in message
            assert set(calls) == {("GET", path) for path in (
                "/api/agent/capabilities", "/api/agent/assignments", "/api/agent/me/runs", "/api/agent/me/claims",
            )}
            assert json.loads(args.journal.read_text()) == canonical
        assert provider.creates == 1 and len(requests) == 2
        # This is the documented 1.11 boundary: fulfilled task context is denied.
        denied = await async_client.get(f"/api/agent/tasks/{task['id']}/context?assignment_id={begun['assignment']['id']}", headers=worker_headers)
        assert denied.status_code == 403
        rework = await async_client.put(f"/api/tasks/{task['id']}/status", headers={"X-Admin-API-Key": coordinator_key},
            json={"status": "active", "expected_version": receipt["task"]["version"], "reason": "Fixture rework"})
        assert rework.status_code == 200, rework.text
        monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", coordinator_key)
        monkeypatch.delenv("AGENT_API_KEY")
        assert await asyncio.to_thread(iteration_publish.coordinator_readback_main, readback_args) == 2
        assert "rework or stale" in capsys.readouterr().err
        stale = json.loads(args.journal.read_text())
        assert stale["coordinator_readback"]["status"] == "active"
        assert stale["submission_readback"] == receipt
        monkeypatch.delenv("WORKCHORD_ADMIN_API_KEY")
        monkeypatch.setenv("AGENT_API_KEY", scenario.actor_keys[0])
        assert await asyncio.to_thread(iteration_publish.main, ["resume", *argv]) == 2
        assert stale["stage"] == "coordinator_readback_rework_or_stale"
        assert stale["stage"] in capsys.readouterr().err
        assert provider.creates == 1 and len(requests) == 2
        assert json.loads(args.journal.read_text()) == stale
        get_settings.cache_clear()


def test_github_cli_uses_supported_pr_shape_and_exact_draft_argv():
    from app.cli.iteration_publish import GitHubCli

    pr = {"number": 182, "url": "https://github.com/Denissvgn/WorkChord/pull/182",
          "headRefName": "codex/candidate", "headRefOid": "a" * 40,
          "headRepository": {"nameWithOwner": "Denissvgn/WorkChord"},
          "headRepositoryOwner": {"login": "Denissvgn"}, "isCrossRepository": False,
          "isDraft": True, "baseRefName": "main", "baseRefOid": "b" * 40, "state": "OPEN"}
    calls = []
    def runner(argv, **kwargs):
        calls.append(argv)
        if argv[1:3] == ["pr", "create"]:
            assert kwargs["input"] == "b"
            return SimpleNamespace(stdout=pr["url"])
        return SimpleNamespace(stdout=json.dumps([pr]))
    cli = GitHubCli(runner)
    assert cli.find_pull_request("Denissvgn/WorkChord", "codex/candidate") == [pr][0]
    assert calls == [["gh", "pr", "list", "--repo", "github.com/Denissvgn/WorkChord", "--head", "codex/candidate",
                      "--state", "all", "--json", "number,url,headRefName,headRefOid,headRepository,headRepositoryOwner,isCrossRepository,isDraft,baseRefName,baseRefOid,state"]]
    cli.create_pull_request("Denissvgn/WorkChord", "codex/candidate", "main", "t", "b")
    assert calls[1] == ["gh", "pr", "create", "--repo", "github.com/Denissvgn/WorkChord", "--head", "codex/candidate",
                        "--base", "main", "--title", "t", "--body-file", "-", "--draft"]


def test_github_cli_missing_pr_readback_is_actionable():
    from app.cli.iteration_publish import GitHubCli
    calls = []
    def runner(argv, **kwargs):
        calls.append(argv)
        return SimpleNamespace(stdout="[]")
    with pytest.raises(Hold, match="readback found no PR"):
        GitHubCli(runner).create_pull_request("acme/demo", "candidate", "main", "t", "b")
    assert calls == [
        ["gh", "pr", "create", "--repo", "github.com/acme/demo", "--head", "candidate", "--base", "main",
         "--title", "t", "--body-file", "-", "--draft"],
        ["gh", "pr", "list", "--repo", "github.com/acme/demo", "--head", "candidate", "--state", "all", "--json",
         "number,url,headRefName,headRefOid,headRepository,headRepositoryOwner,isCrossRepository,isDraft,baseRefName,baseRefOid,state"],
    ]


def test_github_current_base_uses_exact_remote_ref_lookup():
    from app.cli.iteration_publish import GitHubCli
    calls = []
    def runner(argv, **kwargs):
        calls.append(argv)
        return SimpleNamespace(stdout='{"object":{"sha":"' + "b" * 40 + '"}}')
    cli = GitHubCli(runner)
    assert cli.current_base("acme/demo", "release/1.11") == "b" * 40
    assert calls == [["gh", "api", "--hostname", "github.com", "repos/acme/demo/git/ref/heads/release%2F1.11"]]


def test_internally_consistent_but_obsolete_ci_contract_holds(tmp_path):
    args = setup(tmp_path)
    obsolete_digest = "d" * 64
    receipt = json.loads(args.ci_receipt.read_text())
    receipt["ci_contract_sha256"] = obsolete_digest
    args.ci_receipt.write_text(json.dumps(receipt))
    authorization = json.loads(args.authorization.read_text())
    authorization["ci_contract_sha256"] = obsolete_digest
    authorization["ci_receipt_sha256"] = validate_ci_receipt(
        receipt, args.head, "demo", authorization["required_ci_checks"], obsolete_digest)
    args.authorization.write_text(json.dumps(authorization))
    provider = FakeProvider(args.head)
    with pytest.raises(Hold, match="authoritative CI workflow"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.creates == 0


def test_ci_contract_selects_conditional_docs_and_full_jobs(tmp_path):
    from app.cli.iteration_publish import project_ci_contract
    args = setup(tmp_path)
    repo = args.repository_root
    subprocess.run(["git", "-C", str(repo), "switch", "--no-track", "-qc", "docs-check"], check=True)
    (repo / "docs").mkdir()
    (repo / "docs" / "note.md").write_text("note\n")
    subprocess.run(["git", "-C", str(repo), "add", "docs/note.md"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "docs"], check=True)
    docs_head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    _, docs_checks = project_ci_contract(repo, docs_head, args.head)
    assert docs_checks == ["Change scope", "Documentation checks", "Source and build checks"]
    (repo / "backend" / "change.py").parent.mkdir(parents=True, exist_ok=True)
    (repo / "backend" / "change.py").write_text("value = 1\n")
    subprocess.run(["git", "-C", str(repo), "add", "backend/change.py"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "code"], check=True)
    code_head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    _, full_checks = project_ci_contract(repo, code_head, args.head)
    assert full_checks == ["Change scope", "Packaging and contracts", "Backend (sqlite, heavy)",
                           "Backend (sqlite, rest)", "Backend (postgresql, heavy)", "Backend (postgresql, rest)",
                           "Backend (sqlite)", "Backend (postgresql)",
                           "Frontend checks (1 of 3)", "Frontend checks (2 of 3)", "Frontend checks (3 of 3)",
                           "Browser and Android checks / Browser (trusted-local)",
                           "Browser and Android checks / Browser (managed)", "Source and build checks"]


def test_the_aggregate_check_is_the_one_the_local_planner_pins():
    import yaml
    from app.cli.iteration_ci_jobs import SHARDED_AGGREGATE, digest

    workflow = yaml.safe_load((Path(__file__).resolve().parents[2] / ".github/workflows/ci.yml").read_text())
    assert digest(workflow["jobs"]["build"]) == SHARDED_AGGREGATE


def _committed_jobs(docs_only, change=None):
    """The jobs that a pull request with the committed workflows runs."""
    import yaml
    from app.cli.iteration_ci import _workflow_checks

    root = Path(__file__).resolve().parents[2]

    def read(path):
        if not change or path != ".github/workflows/ci.yml":
            return (root / path).read_bytes()
        workflow = yaml.safe_load((root / path).read_bytes())
        change(workflow["jobs"]["packaging"]["steps"])
        return yaml.safe_dump(workflow, sort_keys=False).encode()

    return _workflow_checks(read, ".github/workflows/ci.yml", lambda: docs_only)


def _plan_committed_job(spec):
    from app.cli.iteration_ci_jobs import execution_plan

    root = Path(__file__).resolve().parents[2]
    return execution_plan(spec, "b" * 40, "a" * 40, lambda path: (root / path).read_bytes())


@pytest.mark.parametrize(("docs_only", "components"), [(False, 11), (True, 2)])
def test_the_local_planner_plans_every_job_of_the_committed_workflows(docs_only, components):
    from app.cli.iteration_ci_jobs import aggregate_components

    jobs = _committed_jobs(docs_only)
    plans = {name: _plan_committed_job(spec) for name, spec in jobs.items() if name not in aggregate_components(jobs)}
    assert len(plans) == components
    if not docs_only:
        # A branch name of its own would let the local job fall back where the hosted one does not.
        [roles] = [command.argv for command in plans["Packaging and contracts"].commands
                   if any("build_agent_skills.py validate" in part for part in command.argv)]
        assert "BRANCH_NAME=main" in roles


@pytest.mark.parametrize(("change", "message"), [
    (lambda steps: steps[2].update(uses="actions/setup-node@" + "0" * 40), "Unsupported local CI action"),
    (lambda steps: steps[-1].update({"if": "failure()"}), "Unsupported step condition"),
    (lambda steps: steps[-1].update(env={"WHO": "${{ github.actor }}"}), "Unsupported local CI expression"),
])
def test_the_local_planner_refuses_what_it_does_not_know(change, message):
    with pytest.raises(Hold, match=message):
        _plan_committed_job(_committed_jobs(False, change)["Packaging and contracts"])


def _committed_classifier_job():
    import yaml
    from app.cli.iteration_ci_jobs import WorkflowJob

    path = ".github/workflows/ci.yml"
    workflow = yaml.safe_load((Path(__file__).resolve().parents[2] / path).read_text())
    return WorkflowJob(path, "changes", workflow["jobs"]["changes"], {}, "changes")


def test_local_plan_runs_the_committed_classifier_as_a_pull_request_without_a_token():
    from app.cli.iteration_ci_jobs import execution_plan

    spec = _committed_classifier_job()
    assert spec.definition["permissions"] == {"contents": "read", "actions": "read"}
    plan = execution_plan(spec, "b" * 40, "a" * 40, lambda _path: b"")
    [classify] = [command for command in plan.commands if command.capture_scope]
    env = dict(item.split("=", 1) for item in classify.argv[1:classify.argv.index("bash")])
    assert env == {"EVENT_NAME": "pull_request", "BASE_SHA": "b" * 40, "HEAD_SHA": "a" * 40,
                   "GITHUB_TOKEN": "", "GITHUB_WORKFLOW_REF": ""}


@pytest.mark.parametrize(("change", "message"), [
    (lambda job: job.update(permissions={"contents": "write"}), "Unsupported local CI job permissions"),
    (lambda job: job.update(permissions="read-all"), "Unsupported local CI job permissions"),
    (lambda job: job.update(environment="production"), "Unsupported local CI job configuration"),
    (lambda job: job["steps"][1]["env"].update(ACTOR="${{ github.actor }}"), "Unsupported local CI expression"),
])
def test_local_plan_refuses_unknown_classifier_job_shapes(change, message):
    from app.cli.iteration_ci_jobs import execution_plan

    spec = _committed_classifier_job()
    change(spec.definition)
    with pytest.raises(Hold, match=message):
        execution_plan(spec, "b" * 40, "a" * 40, lambda _path: b"")


def test_local_plan_keeps_the_hosted_token_out_of_other_jobs():
    from app.cli.iteration_ci_jobs import execution_plan

    spec = _committed_classifier_job()
    spec.top_level_id = spec.job_id = "docs"
    with pytest.raises(Hold, match="Unsupported local CI expression .*github.token"):
        execution_plan(spec, "b" * 40, "a" * 40, lambda _path: b"")


def test_expired_claim_lease_holds_before_provider_mutation():
    from app.cli.iteration_publish import WorkChordClient
    def handler(request):
        if request.url.path.endswith("/context"):
            return httpx.Response(200, json={"task": {"id": 41, "version": 12, "status": "active"},
                "assignment": {"id": 22, "state": "accepted"}})
        if request.url.path == "/api/agent/me/claims":
            return httpx.Response(200, json=[{"task_id": 41, "claim_id": "x" * 32, "claim_generation": 4,
                "version": 12, "claim_expires_at": "2000-01-01T00:00:00Z"}])
        return httpx.Response(404)
    client = WorkChordClient("http://workchord.local/api", "test-key")
    client.client.close()
    client.client = httpx.Client(base_url="http://workchord.local", headers={"X-Agent-API-Key": "test-key"}, transport=httpx.MockTransport(handler))
    with pytest.raises(Hold, match="lease expired"):
        client.confirm_current_fence({"task_id": 41, "assignment_id": 22, "claim_id": "x" * 32,
            "claim_generation": 4, "expected_task_version": 12})


@pytest.mark.parametrize(("claim", "released"), [
    (None, True),
    ({"task_id": 41, "claim_generation": 5}, True),
    ({"task_id": 41, "claim_generation": 4}, False),
    ({"task_id": 41, "claim_generation": 3}, False),
    ({"task_id": 41}, False),
])
def test_worker_readback_requires_release_of_submitted_generation(claim, released):
    from app.cli.iteration_publish import WorkChordClient
    seen = []
    def handler(request):
        seen.append((request.url.path, request.url.query.decode()))
        if request.url.path == "/api/agent/assignments":
            return httpx.Response(200, json=[{"id": 22, "actor_id": 5, "task_id": 41, "state": "fulfilled"}])
        if request.url.path == "/api/agent/me/claims":
            return httpx.Response(200, json=[claim] if claim is not None else [])
        if request.url.path == "/api/agent/me/runs":
            return httpx.Response(200, json=[{"id": 33, "actor_id": 5, "task_id": 41, "assignment_id": 22, "status": "succeeded", "claim_generation": 4,
                "pr_url": "https://github.com/acme/demo/pull/8", "commit_url": "https://github.com/acme/demo/commit/" + "a" * 40,
                "summary": "done", "artifact_links": ["https://example.invalid/a"]}])
        return httpx.Response(404)
    client = WorkChordClient("http://workchord.local/api", "test-key")
    client.client.close()
    client.client = httpx.Client(base_url="http://workchord.local", headers={"X-Agent-API-Key": "test-key"}, transport=httpx.MockTransport(handler))
    links = {"pr_url": "https://github.com/acme/demo/pull/8", "branch_url": "https://github.com/acme/demo/tree/candidate",
             "commit_url": "https://github.com/acme/demo/commit/" + "a" * 40,
             "commit_urls": ["https://github.com/acme/demo/commit/" + "a" * 40], "summary": "done",
             "artifact_links": ["https://example.invalid/a"],
             "criterion_progress": [{"criterion_id": "a", "criterion_revision": 1, "state": "completed", "evidence": "e"}]}
    task = {"id": 41, "project_id": 7, "iteration_id": 9, "status": "resolved",
            "external_links": [{"url": links["pr_url"]}, {"url": links["branch_url"]}, {"url": links["commit_url"]}],
            "brief": {"acceptance_criteria": [{"id": "a", "revision": 1}]},
            "progress": {"criteria": links["criterion_progress"], "artifacts": links["artifact_links"]}}
    receipt = {"task": task, "assignment": {"id": 22, "actor_id": 5, "task_id": 41, "state": "fulfilled"},
               "run": {"id": 33, "actor_id": 5, "task_id": 41, "assignment_id": 22, "status": "succeeded", "pr_url": links["pr_url"], "claim_generation": 4,
                       "commit_url": links["commit_url"], "summary": "done", "artifact_links": links["artifact_links"]}}
    record = {"actor_id": 5, "task_id": 41, "assignment_id": 22, "run_id": 33, "project_id": 7, "iteration_id": 9}
    if released:
        assert client.readback(record, links, receipt)["run"]["id"] == 33
    else:
        with pytest.raises(Hold, match="release of the submitted claim generation"):
            client.readback(record, links, receipt)
    assert not any(path == "/api/agent/tasks/41/context" for path, _ in seen)
    assert ("/api/agent/me/runs", "limit=200") in seen


def test_post_submit_readback_rejects_changed_live_task_and_run():
    from app.cli.iteration_publish import WorkChordClient
    payload = {"pr_url": "https://github.com/acme/demo/pull/8", "branch_url": "https://github.com/acme/demo/tree/candidate",
        "commit_urls": ["https://github.com/acme/demo/commit/" + "a" * 40], "commit_url": "https://github.com/acme/demo/commit/" + "a" * 40,
        "summary": "done", "artifact_links": ["https://example.invalid/a"],
        "criterion_progress": [{"criterion_id": "a", "criterion_revision": 1, "state": "completed", "evidence": "e"}]}
    old_receipt = {"task": {"id": 41, "project_id": 7, "iteration_id": 9, "status": "resolved",
                            "external_links": [{"url": payload["pr_url"]}, {"url": payload["branch_url"]},
                                               *[{"url": value} for value in payload["commit_urls"]]],
                            "brief": {"acceptance_criteria": [{"id": "a", "revision": 1}]},
                            "progress": {"criteria": payload["criterion_progress"], "artifacts": payload["artifact_links"]}},
                   "assignment": {"id": 22, "actor_id": 5, "task_id": 41, "state": "fulfilled"},
                   "run": {"id": 33, "actor_id": 5, "task_id": 41, "assignment_id": 22, "status": "succeeded"}}
    def handler(request):
        if request.url.path == "/api/agent/assignments":
            return httpx.Response(200, json=[{"id": 22, "actor_id": 5, "task_id": 41, "state": "fulfilled"}])
        if request.url.path == "/api/agent/me/claims":
            return httpx.Response(200, json=[])
        if request.url.path == "/api/agent/me/runs":
            return httpx.Response(200, json=[{"id": 33, "actor_id": 5, "task_id": 41, "assignment_id": 22, "status": "failed"}])
        return httpx.Response(404)
    client = WorkChordClient("http://workchord.local/api", "test-key")
    client.client.close()
    client.client = httpx.Client(base_url="http://workchord.local", headers={"X-Agent-API-Key": "test-key"}, transport=httpx.MockTransport(handler))
    with pytest.raises(Hold, match="submitted run as complete"):
        client.readback({"actor_id": 5, "task_id": 41, "assignment_id": 22, "run_id": 33, "project_id": 7, "iteration_id": 9}, payload, old_receipt)


@pytest.mark.parametrize("field,value,reason", [
    ("instance", "https://wrong.example/api", "endpoint"),
    ("actor_id", 99, "actor"),
])
def test_wrong_instance_or_actor_holds_before_provider_mutation(tmp_path, field, value, reason):
    args = setup(tmp_path, instance=value if field == "instance" else FakeWorkChord().origin)
    authorization = json.loads(args.authorization.read_text())
    authorization[field] = value
    args.authorization.write_text(json.dumps(authorization))
    provider = FakeProvider(args.head)
    with pytest.raises(Hold, match=reason):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.creates == 0


def test_rest_client_uses_workchord_111_paths_headers_and_submit_schema():
    seen = []
    def handler(request):
        seen.append(request)
        if request.url.path == "/api/agent/capabilities":
            return httpx.Response(200, json={"api_contract": "workchord-agent/v1", "actor": {"id": 5, "role": "worker", "enabled": True, "lifecycle_state": "active",
                          "work_policy": "assigned_only", "max_parallel_work": 1},
                "scopes": WORKER_SCOPES, "features": [
                "atomic-begin-submit", "fenced-claims", "complete-task-context",
                "canonical-task-brief-v1", "work-delivery-links-v1"]})
        if request.url.path == "/api/agent/me/work/submit":
            AgentWorkSubmit.model_validate_json(request.read())
            return httpx.Response(200, json={"task": {}, "assignment": {}, "run": {}})
        return httpx.Response(404)
    client = WorkChordClient("http://workchord.local/api", "fixture-secret")
    client.client.close()
    client.client = httpx.Client(base_url="http://workchord.local", headers={"X-Agent-API-Key": "fixture-secret"},
                                 transport=httpx.MockTransport(handler))
    assert client.capabilities()["scopes"] == WORKER_SCOPES
    client.submit({"assignment_id": 22, "run_id": 33, "claim_id": "x" * 32,
                   "claim_generation": 4, "expected_task_version": 12, "summary": "done",
                   "evidence": {"result": "done"}, "criterion_progress": [], "artifact_links": []}, "idem")
    assert [request.url.path for request in seen] == ["/api/agent/capabilities", "/api/agent/me/work/submit"]
    assert all(request.headers["X-Agent-API-Key"] == "fixture-secret" for request in seen)
    assert seen[1].headers["Idempotency-Key"] == "idem"
    assert "Authorization" not in seen[0].headers


def test_worker_readback_uses_receipt_assignments_and_claims_not_forbidden_reads():
    seen = []
    payload = {"pr_url": "https://github.com/acme/demo/pull/8", "branch_url": "https://github.com/acme/demo/tree/candidate",
               "commit_urls": ["https://github.com/acme/demo/commit/" + "a" * 40],
               "commit_url": "https://github.com/acme/demo/commit/" + "a" * 40,
               "summary": "done", "artifact_links": ["https://example.invalid/artifact"],
               "criterion_progress": [{"criterion_id": "criterion-a", "criterion_revision": 1, "state": "completed", "evidence": "a"},
                                       {"criterion_id": "criterion-b", "criterion_revision": 1, "state": "completed", "evidence": "b"}]}
    receipt = {"task": {"id": 41, "project_id": 7, "iteration_id": 9, "status": "resolved",
                         "external_links": [{"url": payload["pr_url"]}, {"url": payload["branch_url"]},
                                            *[{"url": value} for value in payload["commit_urls"]]],
                         "brief": {"acceptance_criteria": [{"id": "criterion-a", "revision": 1}, {"id": "criterion-b", "revision": 1}]},
                         "progress": {"criteria": payload["criterion_progress"], "artifacts": payload["artifact_links"]}},
               "assignment": {"id": 22, "actor_id": 5, "task_id": 41, "state": "fulfilled"},
               "run": {"id": 33, "actor_id": 5, "task_id": 41, "assignment_id": 22, "status": "succeeded", "pr_url": payload["pr_url"],
                       "commit_url": payload["commit_url"], "summary": payload["summary"], "artifact_links": payload["artifact_links"]}}
    task = {"id": 41, "project_id": 7, "iteration_id": 9, "status": "resolved",
            "external_links": [{"url": payload["pr_url"]}, {"url": payload["branch_url"]},
                               *[{"url": value} for value in payload["commit_urls"]]],
            "brief": {"acceptance_criteria": [{"id": "criterion-a", "revision": 1}, {"id": "criterion-b", "revision": 1}]},
            "progress": {"criteria": payload["criterion_progress"], "artifacts": payload["artifact_links"]}}
    assignment = {"id": 22, "actor_id": 5, "task_id": 41, "state": "fulfilled"}
    run = {"id": 33, "actor_id": 5, "task_id": 41, "assignment_id": 22, "status": "succeeded", "pr_url": payload["pr_url"],
           "commit_url": payload["commit_url"], "summary": payload["summary"], "artifact_links": payload["artifact_links"]}
    receipt = {"task": task, "assignment": assignment, "run": run}
    def handler(request):
        seen.append((request.url.path, request.url.query.decode()))
        if request.url.path == "/api/agent/assignments":
            return httpx.Response(200, json=[assignment])
        if request.url.path == "/api/agent/me/claims":
            return httpx.Response(200, json=[])
        if request.url.path == "/api/agent/me/runs":
            return httpx.Response(200, json=[run])
        return httpx.Response(404)
    client = WorkChordClient("http://workchord.local/api", "fixture-secret")
    client.client.close()
    client.client = httpx.Client(base_url="http://workchord.local", headers={"X-Agent-API-Key": "fixture-secret"},
                                 transport=httpx.MockTransport(handler))
    result = client.readback({"actor_id": 5, "task_id": 41, "assignment_id": 22, "run_id": 33, "project_id": 7, "iteration_id": 9}, payload, receipt)
    assert result["assignment"]["state"] == "fulfilled"
    assert {path for path, _ in seen} == {"/api/agent/assignments", "/api/agent/me/claims", "/api/agent/me/runs"}
    assert ("/api/agent/me/runs", "limit=200") in seen


def test_coordinator_readback_holds_when_current_task_is_rework_and_uses_admin_header(tmp_path):
    from app.cli.iteration_publish import CoordinatorReadbackClient, coordinator_readback
    journal = tmp_path / "journal.json"
    journal.write_text(json.dumps({"schema_version": 2, "stage": "submitted_worker_readback_pending_coordinator", "task_id": 41,
        "instance": "http://workchord.local/api", "head": "a" * 40,
        "project_id": 7, "iteration_id": 9, "repository": "acme/demo", "branch": "candidate",
        "pr": {"url": "https://github.com/acme/demo/pull/8"},
        "submission_payload": {"criterion_progress": [], "artifact_links": [], "commit_urls": []},
        "submission_readback": {"task": {"id": 41}}}))
    seen = []
    def handler(request):
        seen.append(request)
        return httpx.Response(200, json={"id": 41, "project_id": 7, "iteration_id": 9,
                                         "status": "active", "version": 12})
    client = CoordinatorReadbackClient("http://workchord.local/api", "admin-secret")
    client.client.close()
    client.client = httpx.Client(base_url="http://workchord.local", headers={"X-Admin-API-Key": "admin-secret"},
                                 transport=httpx.MockTransport(handler))
    with pytest.raises(Hold, match="rework or stale"):
        coordinator_readback(journal, client=client)
    assert seen[0].url.path == "/api/tasks/41"
    assert seen[0].headers["X-Admin-API-Key"] == "admin-secret"
    assert "X-Agent-API-Key" not in seen[0].headers
    assert json.loads(journal.read_text())["stage"] == "coordinator_readback_rework_or_stale"


def test_coordinator_reads_a_long_task_history_through_every_page():
    from app.cli.iteration_publish import CoordinatorReadbackClient
    history = [{"item_type": "task_event", "title": f"event-{number}", "payload": {}} for number in range(1, 6)]
    newest_first = [{**item, "event_key": f"0:{number}"} for number, item in reversed(list(enumerate(history, 1)))]
    seen = []
    stalled = False
    def handler(request):
        # The single-response read refuses a history this long.
        if request.url.path.endswith("/timeline"):
            return httpx.Response(413, json={"detail": "task timeline exceeds the response limit"})
        assert request.url.path in {"/api/tasks/41/timeline/page", "/api/tasks/42/timeline/page"}
        assert request.url.params["limit"] == "100"
        start = int(request.url.params.get("cursor", 0))
        seen.append(start)
        more = start + 2 < len(newest_first)
        return httpx.Response(200, json={"task_id": 41, "items": newest_first[start:start + 2], "has_more": more,
                                         "next_cursor": str(start if stalled else start + 2) if more else None})
    client = CoordinatorReadbackClient("http://workchord.local/api", "admin-secret")
    client.client.close()
    client.client = httpx.Client(headers={"X-Admin-API-Key": "admin-secret"}, transport=httpx.MockTransport(handler))
    assert client.timeline(41) == history
    assert seen == [0, 2, 4]
    stalled = True
    with pytest.raises(Hold, match="timeline read did not advance"):
        client.timeline(41)
    with pytest.raises(Hold, match="different task"):
        client.timeline(42)


def test_live_task_project_and_iteration_must_match_authorized_destination():
    def handler(request):
        return httpx.Response(200, json={"task": {"id": 41, "project_id": 99, "iteration_id": 9}})
    client = WorkChordClient("http://workchord.local/api", "fixture-secret")
    client.client.close()
    client.client = httpx.Client(base_url="http://workchord.local", headers={"X-Agent-API-Key": "fixture-secret"},
                                 transport=httpx.MockTransport(handler))
    with pytest.raises(Hold, match="project or iteration"):
        client.validate_live_destination(41, 22, 7, 9)



@pytest.mark.parametrize("changed", ["absent", "replaced"])
@pytest.mark.parametrize("lost_submit", [True, False])
def test_missing_or_replaced_journaled_pr_holds_without_mutation(tmp_path, changed, lost_submit):
    args = setup(tmp_path)
    provider, worker = FakeProvider(args.head), FakeWorkChord()
    worker.interrupt_submit = lost_submit
    with pytest.raises((RuntimeError, Hold)):
        publish(args, provider=provider, workchord=worker)
    journal = args.journal.read_bytes()
    keys = worker.keys.copy()
    provider.pr = None if changed == "absent" else {**provider.pr, "number": 9, "url": "https://github.com/acme/demo/pull/9"}
    args.command = "resume"
    for _ in range(2):
        with pytest.raises(Hold, match="Journaled PR"):
            publish(args, provider=provider, workchord=worker)
    assert args.journal.read_bytes() == journal
    assert provider.creates == 1 and worker.keys == keys


def test_ci_export_requires_independent_retained_receipt_and_exact_artifacts(tmp_path):
    from app.cli.iteration_ci import digest

    args = setup(tmp_path)
    ci = json.loads(args.ci_receipt.read_text())
    authorization = json.loads(args.authorization.read_text())
    bundle = tmp_path / "trusted" / ci["repository"] / ci["qualification_id"]
    provider = FakeProvider(args.head)
    # An internally consistent worker copy plus its new authorization digest
    # still cannot replace the project-issued qualification.
    altered = {**ci, "jobs": {}}
    args.ci_receipt.write_text(json.dumps(altered))
    args.authorization.write_text(json.dumps({**authorization, "ci_receipt_sha256": digest(altered)}))
    with pytest.raises(Hold, match="trusted project qualification"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    args.ci_receipt.write_text(json.dumps(ci))
    args.authorization.write_text(json.dumps(authorization))
    first_job = bundle / ci["jobs"][ci["checks"][0]]["path"]
    log = first_job.parent / "step-1.log"
    log.write_text("replaced after qualification")
    with pytest.raises(Hold, match="evidence digest mismatch"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    first_job.unlink()
    with pytest.raises(Hold, match="inside the retained export"):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.creates == 0 and not args.journal.exists()


def test_scope_policy_uses_committed_inventory_and_reusable_workflow(tmp_path):
    from app.cli.iteration_ci import project_ci_contract

    args = setup(tmp_path)
    root = args.repository_root
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()
    inventory = root / "config/model-aware-routing-closeout.json"
    inventory.write_text('{"required": ["docs/contract.md"]}')
    reusable = root / ".github/workflows/client-baseline.yml"
    reusable.write_text(reusable.read_text().replace("Browser (", "Web ("))
    git("commit", "-qam", "scope inputs")
    base = git("rev-parse", "HEAD")
    (root / "docs").mkdir()
    (root / "docs/contract.md").write_text("required input")
    git("add", "docs")
    git("commit", "-qm", "update required document")
    head = git("rev-parse", "HEAD")
    inventory.write_text("{}")
    reusable.unlink()
    contract, checks = project_ci_contract(root, head, base)
    assert "Documentation checks" not in checks
    assert "Browser and Android checks / Web (managed)" in checks
    git("restore", str(reusable))
    git("commit", "-qam", "new policy")
    changed, _ = project_ci_contract(root, "HEAD", base)
    assert changed != contract


def test_coordinator_rejects_wrong_effective_endpoint_before_sending_credential(tmp_path, monkeypatch):
    from app.cli.iteration_publish import coordinator_readback

    args = setup(tmp_path)
    with pytest.raises(Hold, match="coordinator readback"):
        publish(args, provider=FakeProvider(args.head), workchord=FakeWorkChord())
    journal = args.journal.read_bytes()
    monkeypatch.setenv("WORKCHORD_BASE_URL", "https://workchord.example")
    monkeypatch.setenv("WORKCHORD_API_PREFIX", "/another/api")
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "disposable")
    monkeypatch.setattr(httpx.Client, "get", lambda *_: pytest.fail("sent credential to wrong endpoint"))
    with pytest.raises(Hold, match="Coordinator endpoint differs"):
        coordinator_readback(args.journal)
    assert args.journal.read_bytes() == journal


@pytest.mark.parametrize("change", ["criterion", "version", "progress", "claim", "links", "brief_revision", "artifact_revision"])
def test_coordinator_rechecks_current_implemented_task(tmp_path, change):
    from app.cli.iteration_publish import coordinator_readback

    args = setup(tmp_path)
    with pytest.raises(Hold, match="coordinator readback"):
        publish(args, provider=FakeProvider(args.head), workchord=FakeWorkChord())
    task = json.loads(args.journal.read_text())["submission_readback"]["task"]
    client = SimpleNamespace(origin=FakeWorkChord().origin, task=lambda _: task)
    assert coordinator_readback(args.journal, client=client) == 0
    if change == "criterion":
        task["brief"]["acceptance_criteria"].append({"id": "added", "revision": 1})
    elif change == "progress":
        task["progress"]["criteria"][0]["evidence"] = "changed"
    elif change == "claim":
        task["claimed_by"] = {"id": 5}
    elif change == "links":
        task["external_links"] = []
    else:
        task[change] += 1
    with pytest.raises(Hold, match="rework or stale"):
        coordinator_readback(args.journal, client=client)
    assert json.loads(args.journal.read_text())["stage"] == "coordinator_readback_rework_or_stale"


def test_verified_resume_rejects_incomplete_receipt_and_worker_drift(tmp_path):
    from app.cli.iteration_publish import coordinator_readback

    args = setup(tmp_path)
    provider = FakeProvider(args.head)
    worker = FakeWorkChord()
    with pytest.raises(Hold, match="coordinator readback"):
        publish(args, provider=provider, workchord=worker)
    task = json.loads(args.journal.read_text())["submission_readback"]["task"]
    client = SimpleNamespace(origin=worker.origin, task=lambda _: task)
    assert coordinator_readback(args.journal, client=client) == 0
    verified = json.loads(args.journal.read_text())
    args.command = "resume"
    observation = verified["coordinator_readback"]
    for invalid in (None, "required", {**observation, "required": True}, {**observation, "observed_at": ""},
                    {**observation, "version": task["version"] + 1}, {**observation, "status": "active"},
                    {**observation, "task": {**task, "progress": {}}}):
        args.journal.write_text(json.dumps({**verified, "coordinator_readback": invalid}))
        with pytest.raises(Hold, match="lacks a matching coordinator observation"):
            publish(args, provider=provider, workchord=worker)
    worker.claim_live = True
    args.journal.write_text(json.dumps(verified))
    with pytest.raises(Hold, match="claim is still live"):
        publish(args, provider=provider, workchord=worker)
    assert provider.creates == len(worker.keys) == 1
    assert json.loads(args.journal.read_text()) == verified


def test_actual_git_push_uses_authorized_named_remote_across_restarts(tmp_path, monkeypatch):
    from app.cli.iteration_publish import GitHubCli

    args = setup(tmp_path)
    root = args.repository_root
    def git(*argv):
        return subprocess.check_output(["git", *argv], cwd=root, text=True).strip()
    bare = tmp_path / "delivery.git"
    git("init", "--bare", "-b", "trunk", str(bare))
    git("push", str(bare), "trunk:refs/heads/trunk")
    git("remote", "add", "delivery", "git@github.com:acme/demo.git")
    git("remote", "set-url", "origin", "git@github.com:other/project.git")
    git("config", "remote.pushDefault", "origin")
    authorization = json.loads(args.authorization.read_text())
    authorization["remote"] = "delivery"
    args.authorization.write_text(json.dumps(authorization))
    # Transport shim accepts only this fixture URL. Git itself performs the
    # ref negotiation, transfer, upstream configuration and remote readback.
    ssh = tmp_path / "fixture-ssh"
    ssh.write_text("""#!/bin/sh
set -eu
[ "$1" = "git@github.com" ]
case "$2" in
  "git-receive-pack 'acme/demo.git'") exec git receive-pack "$FIXTURE_BARE" ;;
  "git-upload-pack 'acme/demo.git'") exec git upload-pack "$FIXTURE_BARE" ;;
  *) exit 1 ;;
esac
""")
    ssh.chmod(0o700)
    monkeypatch.setenv("GIT_SSH_COMMAND", shlex.quote(str(ssh)))
    monkeypatch.setenv("GIT_SSH_VARIANT", "simple")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "ssh")
    monkeypatch.setenv("FIXTURE_BARE", str(bare))
    provider = FakeProvider(args.head)
    def runner(argv, **kwargs):
        if argv[:2] == ["git", "push"]:
            assert argv[-2:] == ["delivery", f"{authorization['branch']}:refs/heads/{authorization['branch']}"]
            moved = subprocess.run(["git", "-c", "core.filesRefLockTimeout=0", "update-ref",
                                    f"refs/heads/{authorization['branch']}", authorization["base_head"]],
                                   cwd=root, capture_output=True)
            assert moved.returncode != 0
        return subprocess.run(argv, **kwargs)
    cli = GitHubCli(runner)
    provider.push = cli.push
    provider.verify_branch = cli.verify_branch
    worker = FakeWorkChord()
    branch = authorization["branch"]
    git("config", f"branch.{branch}.remote", "origin")
    git("config", f"branch.{branch}.merge", "refs/heads/trunk")
    with pytest.raises(Hold, match="same-name upstream"):
        publish(args, provider=provider, workchord=worker)
    assert git("--git-dir", str(bare), "for-each-ref", "--format=%(refname)") == "refs/heads/trunk"
    git("branch", "--unset-upstream", branch)
    provider.interrupt_create = True
    with pytest.raises(RuntimeError, match="lost provider response"):
        publish(args, provider=provider, workchord=worker)
    args.command = "resume"
    for _ in range(2):
        with pytest.raises(Hold, match="coordinator readback"):
            publish(args, provider=provider, workchord=worker)
    assert git("config", "--get", f"branch.{branch}.remote") == "delivery"
    assert git("config", "--get", f"branch.{branch}.merge") == f"refs/heads/{branch}"
    assert git("rev-parse", "--symbolic-full-name", "@{u}") == f"refs/remotes/delivery/{branch}"
    assert git("--git-dir", str(bare), "rev-parse", f"refs/heads/{branch}") == args.head
    assert git("--git-dir", str(bare), "rev-parse", "refs/heads/trunk") == authorization["base_head"]
    assert provider.creates == 1 and len(worker.keys) == 1
    git("branch", "--unset-upstream", branch)
    with pytest.raises(Hold, match="same-name upstream"):
        publish(args, provider=provider, workchord=worker)


@pytest.mark.parametrize("fault,reason", [
    ("wrong_source", "tested candidate source"),
    ("failed_command", "failed CI command"),
    ("wrong_job", "distinct result"),
    ("substituted_command", "committed execution contract"),
    ("wrong_runtime", "runtime, dependency or checkout"),
    ("wrong_scope", "Executed change scope disagrees"),
    ("wrong_job_id", "committed execution contract"),
    ("wrong_dependency", "runtime, dependency or checkout"),
    ("aggregate_command", "derive from every selected component"),
    ("missing_job", "each selected job"),
])
def test_incomplete_or_misbound_project_qualification_holds(tmp_path, fault, reason):
    from app.cli.iteration_ci import digest

    args = setup(tmp_path)
    ci = json.loads(args.ci_receipt.read_text())
    bundle = tmp_path / "trusted" / ci["repository"] / ci["qualification_id"]
    check = "Change scope" if fault == "wrong_scope" else "Documentation checks"
    job = ci["jobs"][check]
    path = bundle / job["path"]
    if fault == "wrong_source":
        ci["source_sha256"] = "b" * 64
    elif fault in {"failed_command", "substituted_command", "wrong_runtime", "wrong_dependency", "wrong_scope", "wrong_job_id"}:
        run = json.loads(path.read_text())
        if fault == "failed_command":
            run["commands"][0]["exit_code"] = 1
        elif fault == "wrong_job_id":
            run["workflow_job"]["job"] = "packaging"
        elif fault == "wrong_scope":
            log = path.parent / "job-outputs.txt"
            log.write_text("docs_only=false\n")
            run["artifacts"][log.name] = hashlib.sha256(log.read_bytes()).hexdigest()
        elif fault == "substituted_command":
            command = run["commands"][-1]
            command["argv"] = ["git", "rev-parse", "HEAD"]
            log = path.parent / command["log"]
            log.write_bytes(subprocess.check_output(command["argv"], cwd=args.repository_root))
            run["artifacts"][log.name] = hashlib.sha256(log.read_bytes()).hexdigest()
        else:
            command = next(c for c in run["commands"] if c["argv"][0] == ("python" if fault == "wrong_runtime" else "shasum"))
            log = path.parent / command["log"]
            log.write_text("different profile")
            run["artifacts"][log.name] = hashlib.sha256(log.read_bytes()).hexdigest()
        path.write_text(json.dumps(run))
        job["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    elif fault == "aggregate_command":
        ci["jobs"]["Source and build checks"] = job
    elif fault == "wrong_job":
        job["check"] = "other"
    else:
        del ci["jobs"][check]
    args.ci_receipt.write_text(json.dumps(ci))
    shutil.copyfile(args.ci_receipt, bundle / "receipt.json")
    auth = json.loads(args.authorization.read_text())
    args.authorization.write_text(json.dumps({**auth, "ci_receipt_sha256": digest(ci)}))
    provider = FakeProvider(args.head)
    with pytest.raises(Hold, match=reason):
        publish(args, provider=provider, workchord=FakeWorkChord())
    assert provider.creates == 0 and not args.journal.exists()


def test_ambiguous_create_with_no_discoverable_pr_never_creates_again(tmp_path):
    args = setup(tmp_path)
    provider, worker = FakeProvider(args.head), FakeWorkChord()
    provider.interrupt_create = True
    with pytest.raises(RuntimeError, match="lost provider response"):
        publish(args, provider=provider, workchord=worker)
    provider.pr = None
    args.command = "resume"
    with pytest.raises(Hold, match="creation attempt is missing"):
        publish(args, provider=provider, workchord=worker)
    assert provider.creates == 1 and not worker.submitted


def test_invalid_github_lookup_cannot_be_treated_as_no_pr():
    from app.cli.iteration_publish import GitHubCli

    for output in ("", "{}", "[null]"):
        cli = GitHubCli(lambda *_args, **_kwargs: SimpleNamespace(stdout=output))
        with pytest.raises(Hold, match="GitHub PR lookup"):
            cli.find_pull_request("acme/demo", "feature")


def test_cli_exports_a_real_disposable_database_job(tmp_path):
    from app.cli.iteration_ci import digest
    from app.cli.iteration_ci_jobs import CHECKOUT, PYTHON, UPLOAD
    from qualify_iteration_job import issue_job
    import tempfile

    source = Path(__file__).resolve().parents[2]
    repo = tmp_path / "project"
    bundle = tmp_path / "ci-store/acme/demo/database-run"
    for relative in (".gitignore", "scripts/ci/run_disposable_checks.py", "scripts/ci/ci_runtime.py", "scripts/ci/lane_report.py",
                     "scripts/ci/shared_frontend_files.json"):
        target = repo / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / relative, target)
    tests = repo / "backend/tests"
    tests.mkdir(parents=True)
    (tests / "test_database.py").write_text(
        "import sqlite3\n\ndef test_readback():\n"
        "    with sqlite3.connect(':memory:') as db:\n"
        "        assert db.execute('select 42').fetchone() == (42,)\n"
    )
    (repo / "test.lock").write_text(f"pytest=={pytest.__version__}\n")
    subprocess.run(["git", "init", "-qb", "trunk"], cwd=repo, check=True)
    subprocess.run(["git", "add", "."], cwd=repo, check=True)
    def commit(message):
        subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                        "commit", "-qm", message], cwd=repo, check=True)
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()

    base = commit("database check")
    remote = tmp_path / "provider.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(repo), str(remote)], check=True)
    subprocess.run(["git", "-C", str(remote), "update-ref", "refs/heads/base", base], check=True)
    subprocess.run(["git", "remote", "add", "origin", str(remote)], cwd=repo, check=True)
    (repo / ".workchord").mkdir()
    (repo / ".workchord/repository.toml").write_text(
        f'remote = "origin"\nremote_url = "{toml(remote)}"\nbase_branch = "base"\nauthorized_stages = ["verify"]\n'
        'require_ci_export = true\n[hooks.verify]\nargv = ["runtime", "--version"]\nworkdir = "backend"\n'
        'inputs = ["backend/tests/test_database.py"]\nlockfiles = ["test.lock"]\ntimeout_seconds = 5\nreceipt = "checks"\n')
    host = tmp_path / "host.toml"
    host.write_text(
        f'target_url = "{toml(remote)}"\ntarget_branch = "base"\nauthorized_stages = ["verify"]\n'
        f'state_root = "{toml(tmp_path / "state")}"\nevidence_root = "{toml(tmp_path / "evidence")}"\n'
        f'max_jobs = 1\nqueue_timeout_seconds = 10\n[tools]\nruntime = "{sys.executable}"\n'
        '[toolchain_probes]\nruntime = ["--version"]\n'
        f'[qualification]\nroot = "{toml(tmp_path / "ci-store")}"\nrepository = "acme/demo"\n'
        'project = "demo"\nproject_id = 7\ninstance = "http://test/api"\n')
    cli = str(Path(sys.executable).with_name("workchord-iteration"))
    with tempfile.TemporaryDirectory(dir="/tmp") as temp:
        dest = temp + "/results"
        job = {"name": "Backend (${{ matrix.scope }})", "runs-on": "self-hosted",
               "strategy": {"matrix": {"include": [{"scope": "sqlite"}]}},
               "steps": [{"uses": CHECKOUT},
                         {"uses": PYTHON, "with": {"python-version": platform.python_version(),
                                                   "cache-dependency-path": "test.lock"}},
                         {"run": "python scripts/ci/run_disposable_checks.py --scope ${{ matrix.scope }}"
                                 f" --timeout-seconds 60 --output {dest}"},
                         {"uses": UPLOAD, "with": {"path": dest, "if-no-files-found": "error"}}]}
        path = repo / ".github/workflows/ci.yml"
        path.parent.mkdir(parents=True)
        path.write_text(yaml.safe_dump({"on": "pull_request", "jobs": {"database": job}}))
        subprocess.run(["git", "add", "."], cwd=repo, check=True)
        head = commit("qualify database")
        assert issue_job(repo, bundle, base, head, "Backend (sqlite)") == 0
        args = ["ci-export", "--repository-root", str(repo), "--bundle", str(bundle), "--instance", "http://test/api",
                "--repository", "acme/demo", "--project", "demo", "--project-id", "7", "--branch", "trunk",
                "--base", "base", "--base-head", base, "--head", head]
        exported = subprocess.check_output([cli, *args], text=True)
        assert subprocess.check_output([cli, *args], text=True) == exported
        manifest = json.loads((bundle / "receipt.json").read_bytes())
        assert json.loads(exported)["ci_receipt_sha256"] == digest(manifest)
        entry = manifest["jobs"]["Backend (sqlite)"]
        child = json.loads((bundle / entry["path"]).with_name("upload-1").joinpath("native-receipt.json").read_bytes())
        assert child["checks"] == ["sqlite"] and child["junit"]["sqlite.xml"]["tests"] == 1
        assert child["revision"] == head
        hooks = [cli, "run-hooks", "--repository", str(repo), "--host-profile", str(host),
                 "--base-head", base, "--head", head, "--ci-receipt", str(bundle / "receipt.json")]
        row = json.loads(subprocess.check_output(hooks, text=True))["hooks"]["verify"]
        assert json.loads(Path(row["receipt"]).read_bytes())["identity"]["ci_export"] == digest(manifest)
        # Keep the exported head but replace its underlying component with a parent receipt.
        altered = tmp_path / "altered-store"
        shutil.copytree(tmp_path / "ci-store", altered)
        altered_bundle = altered / "acme/demo/database-run"
        component = altered_bundle / entry["path"]
        old = json.loads(component.read_bytes())
        old["revision"] = base
        component.write_text(json.dumps(old))
        entry["sha256"] = hashlib.sha256(component.read_bytes()).hexdigest()
        altered_manifest = altered_bundle / "receipt.json"
        altered_manifest.write_text(json.dumps(manifest))
        altered_host = tmp_path / "altered-host.toml"
        altered_host.write_text(host.read_text().replace(toml(tmp_path / "ci-store"), toml(altered)))
        hooks[hooks.index(str(host))] = str(altered_host)
        hooks[-1] = str(altered_manifest)
        rejected = subprocess.run(hooks, capture_output=True, text=True)
        assert rejected.returncode == 2 and "unsuccessful project run evidence" in rejected.stderr


def test_completed_qualification_still_requires_side_effect_authorization(tmp_path):
    args = setup(tmp_path)
    auth = json.loads(args.authorization.read_text())
    auth["allowed_actions"].remove("github.pull_request.create")
    args.authorization.write_text(json.dumps(auth))
    provider = FakeProvider(args.head)
    worker = FakeWorkChord()
    with pytest.raises(Hold, match="authorization lacks a scoped"):
        publish(args, provider=provider, workchord=worker)
    assert provider.creates == 0 and not worker.submitted and not args.journal.exists()


def test_ci_contract_checks_authorized_target_before_planning_jobs(tmp_path, monkeypatch, capsys):
    from app.cli.iteration_publish import GitHubCli, main

    candidate = setup(tmp_path)
    auth = json.loads(candidate.authorization.read_bytes())
    observed = []
    def current_base(_client, repository, branch):
        observed.append((repository, branch))
        return target_head
    monkeypatch.setattr(GitHubCli, "current_base", current_base)
    args = ["ci-contract", "--repository-root", str(candidate.repository_root), "--base",
            auth["base_head"], "--head", candidate.head, "--target-repository", "acme/demo",
            "--target-branch", "trunk", "--remote", "origin"]
    target_head = candidate.head
    assert main(args) == 2 and "Authorized target moved" in capsys.readouterr().err
    target_head = auth["base_head"]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["ci_contract_sha256"] == auth["ci_contract_sha256"]
    assert observed == [("acme/demo", "trunk")] * 2
