"""Process-loss coverage against a disposable WorkChord and provider."""

from __future__ import annotations

import asyncio
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import shlex
import shutil
import signal
from pathlib import Path
import subprocess
import time

import httpx
import pytest

from app.cli import iteration_publish, iteration_supervisor
from app.main import app
from tests.support.host_names import REVIEWS
from tests.support.unusable_input import STATES, saved, shown, unusable
from tests.support.preloaded_cli import InterpreterCli, PreloadedCli
from tests.test_agent_discovery_report import NOW, begin_as_worker, frozen_working_day
from tests.test_delivery_scenarios import delivery_store
from tests.test_iteration_publish import FakeProvider, qualification_store, setup


class DisposableProvider(FakeProvider):
    def __init__(self, head):
        super().__init__(head)
        self.published_head = None
        self.target = self.base_head
        self.counts = Counter()
        self.push_attempts = 0
        self.push_timeout = None
        self.move_target_at_merge = None
        self.attached_checkouts = set()
        self.fail_attachment = False
        self.hosted_checks_ready = True

    def push(self, remote, branch, repository_root, expected_head):
        self.push_attempts += 1
        assert self.published_head is None
        timeout, self.push_timeout = self.push_timeout, None
        if timeout != "absent":
            self.counts["push"] += 1
            self.published_head = expected_head
        if timeout:
            return {"fixture_error": "timeout"}

    def remote_head(self, root, record):
        return self.published_head

    def attach_published_branch(self, root, record):
        assert self.published_head == record["head"]
        if self.fail_attachment:
            return {"fixture_error": "fetch_failed"}
        self.attached_checkouts.add(root)

    def published_branch_attached(self, root, record):
        return root in self.attached_checkouts

    def create_pull_request(self, repository, branch, base, title, body):
        assert self.pr is None
        self.counts["create_pull_request"] += 1
        return super().create_pull_request(repository, branch, base, title, body)

    def pull_request_for_merge(self, repository, number):
        assert number == self.pr["number"]
        return self.pr

    def required_checks_passed(self, repository, number, required):
        def command(argv, **kwargs):
            assert argv[:3] == ["gh", "pr", "checks"]
            return subprocess.CompletedProcess(argv, 0, stdout=json.dumps([
                {"name": name, "bucket": "pass" if self.hosted_checks_ready else "pending"} for name in required
            ]))

        return iteration_publish.GitHubCli(command_runner=command).required_checks_passed(repository, number, required)

    def merge_exact(self, repository, number, head, base, base_head):
        assert self.pr["state"] == "OPEN" and not self.pr["isDraft"]
        assert (head, base) == (self.pr["headRefOid"], self.pr["baseRefName"])
        if self.move_target_at_merge:
            self.target = self.move_target_at_merge
        if self.target != base_head:
            return {"fixture_error": "target_moved"}
        self.counts["merge"] += 1
        self.target = "f" * 40
        self.pr.update(state="MERGED", mergeCommit={"oid": self.target}, mergedAt=NOW.isoformat())

    def current_base(self, repository, base):
        return self.target

    def merge_parents(self, repository, merge_head):
        assert merge_head == self.target
        return [self.base_head, self.head]

    def target_contains(self, repository, revision, target):
        return target == self.target and revision in {self.base_head, self.head, self.target}


@dataclass
class FixtureDriver:
    provider: DisposableProvider
    client: httpx.AsyncClient
    worker_key: str
    coordinator_key: str
    requests: Counter
    writes: list
    start_process: type[PreloadedCli] | type[InterpreterCli] = PreloadedCli

    async def cli(self, argv, *, kill_after=None, kill_before=None, kill_before_occurrence=1, fail_before=None,
                  timeout_before=None, read_delays=None, now=NOW, github_adapter=False, denied_submit=False,
                  intent_delay=None, before_work_decision=None):
        process = self.start_process(
            {"now": now.isoformat(), "github_adapter": github_adapter,
             "read_delays": read_delays or {}, "intent_delay": intent_delay}, list(argv))
        lines = []
        try:
            while line := await asyncio.wait_for(asyncio.to_thread(process.stdout.readline), timeout=30):
                if not line.startswith("@fixture "):
                    lines.append(line)
                    continue
                system, name, args = json.loads(line.removeprefix("@fixture "))
                if argv[0] == "status":
                    if system == "workchord":
                        assert name == "GET"
                    elif system == "provider":
                        assert name not in {"push", "attach_published_branch", "create_pull_request", "merge_exact"}
                boundary = None
                if system == "provider":
                    boundary = name
                    self.requests[system, name] += 1
                elif system == "workchord":
                    path = httpx.URL(args[0]).path
                    boundary = path.rsplit("/", 1)[-1] if name == "POST" else path
                if boundary is not None and boundary == kill_before:
                    kill_before_occurrence -= 1
                    if kill_before_occurrence == 0:
                        process.kill()
                        assert await asyncio.to_thread(process.wait, timeout=10) == -signal.SIGKILL
                        return -signal.SIGKILL, "", ""
                if boundary is not None and boundary == timeout_before:
                    result = "read_timeout"
                elif boundary is not None and boundary == fail_before:
                    result = [503, {"detail": "disposable service unavailable"}]
                elif system == "provider":
                    positional, keywords = args
                    result = getattr(self.provider, name)(*positional, **keywords)
                elif system == "github_cli":
                    assert args[:3] == ["gh", "pr", "view"], args
                    result = self.provider.pull_request_for_merge(self.provider.pr["url"], int(args[3]))
                else:
                    url, headers, body = args
                    assert httpx.URL(url).host == "workchord.test"
                    if "/agent/" in path:
                        assert headers["x-agent-api-key"] == self.worker_key
                        assert "x-admin-api-key" not in headers
                    else:
                        assert headers["x-admin-api-key"] == self.coordinator_key
                        assert "x-agent-api-key" not in headers
                    self.requests[name, path] += 1
                    if name == "GET" and path == "/api/agent/me/work" and before_work_decision:
                        await before_work_decision()
                    response = await self.client.request(name, url, headers=headers, content=body)
                    result = [response.status_code, response.json()]
                    if name == "POST":
                        expected = 409 if denied_submit and boundary == "submit" else 200
                        assert response.status_code == expected, response.text
                        self.writes.append((boundary, headers["idempotency-key"], json.loads(body)["expected_task_version"]))
                if kill_after and boundary == kill_after:
                    process.kill()
                    assert await asyncio.to_thread(process.wait, timeout=10) == -signal.SIGKILL
                    return -signal.SIGKILL, "", ""
                process.stdin.write(json.dumps(result) + "\n")
                process.stdin.flush()
            code = await asyncio.to_thread(process.wait, timeout=10)
            return code, "".join(lines), process.stderr.read()
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=10)
            for stream in (process.stdin, process.stdout, process.stderr):
                stream.close()


@pytest.fixture
async def runner(tmp_path, delivery_store, frozen_working_day, monkeypatch):
    from sqlalchemy import select
    from app.config import get_settings
    from app.models.identity import Principal, ProjectMembership, WorkspaceAuthorityState

    factory, scenario, _ = delivery_store
    args = setup(tmp_path, instance="http://workchord.test/api", project_id=scenario.projects[0])
    coordinator_key = "disposable-coordinator"
    worker_key = scenario.actor_keys[0]
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", coordinator_key)
    monkeypatch.setenv("WORKCHORD_BASE_URL", "http://workchord.test")
    monkeypatch.setenv("AGENT_API_KEY", worker_key)
    get_settings.cache_clear()
    async with factory() as db:
        operator = Principal(kind="system", display_name="Disposable coordinator")
        db.add(operator)
        await db.flush()
        db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
        await db.commit()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://workchord.test") as client:
        begun = await begin_as_worker(factory, scenario, frozen_working_day, client, {"X-Agent-API-Key": worker_key})
        task, assignment, run = (begun[key] for key in ("task", "assignment", "run"))
        async with factory() as db:
            principal = await db.scalar(select(Principal).where(Principal.agent_actor_id == scenario.actors[0]))
            db.add(ProjectMembership(principal_id=principal.id, project_id=task["project_id"], role="executor"))
            await db.commit()
        monkeypatch.setenv("WORKCHORD_AUTH_MODE", "managed")
        get_settings.cache_clear()
        auth = json.loads(args.authorization.read_text())
        auth.update(task_id=task["id"], assignment_id=assignment["id"], run_id=run["id"],
                    actor_id=scenario.actors[0], project_id=task["project_id"], iteration_id=task["iteration_id"])
        auth["allowed_actions"].append("workchord.work.renew")
        args.authorization.write_text(json.dumps(auth))
        submission = json.loads(args.submission.read_text())
        criteria = task["brief"]["acceptance_criteria"]
        submission.update(project_id=task["project_id"], iteration_id=task["iteration_id"],
                          criterion_ids=[item["id"] for item in criteria],
                          fence={"task_id": task["id"], "assignment_id": assignment["id"], "run_id": run["id"],
                                 "claim_id": begun["claim_id"], "claim_generation": begun["claim_generation"],
                                 "expected_task_version": task["version"]})
        submission["payload"]["criterion_progress"] = [
            {"criterion_id": item["id"], "criterion_revision": item["revision"], "state": "completed",
             "evidence": "Disposable provider readback"} for item in criteria
        ]
        args.submission.write_text(json.dumps(submission))
        driver = FixtureDriver(DisposableProvider(args.head), client, worker_key, coordinator_key, Counter(), [])
        try:
            yield driver, args, begun, factory
        finally:
            get_settings.cache_clear()


def _arguments(args):
    return ["--journal", str(args.journal), "--repository-root", str(args.repository_root)]


def _status_arguments(args):
    return ["status", *_arguments(args)]


async def _statuses(driver, args, *, now=NOW):
    original = args.journal.read_bytes()
    writes = driver.writes.copy()
    counts, pushes = driver.provider.counts.copy(), driver.provider.push_attempts
    requests = driver.requests.copy()
    results = []
    for live in (False, True):
        command = _status_arguments(args) + (["--live"] if live else [])
        code, output, error = await driver.cli(command, now=now)
        assert code == 0, (error, output)
        if not live:
            assert driver.requests == requests
        result = json.loads(output)
        saved = json.loads(original)
        assert result["revision"] == saved["head"]
        assert result["last_receipt"] == saved["supervisor"]["last_receipt"]
        assert args.journal.read_bytes() == original
        results.append(result)
    assert driver.writes == writes and driver.provider.counts == counts and driver.provider.push_attempts == pushes
    return results


def _run_arguments(args):
    return ["run", *_arguments(args), "--authorization", str(args.authorization), "--ci-receipt", str(args.ci_receipt),
            "--submission", str(args.submission), "--title", args.title, "--body", args.body,
            "--authorize-publication"]


@pytest.fixture
async def version_five_runner(runner):
    from app.models.agent import AgentTaskAssignment
    from app.models.task import Task

    _, args, begun, factory = runner
    async with factory() as db:
        task = await db.get(Task, begun["task"]["id"])
        assignment = await db.get(AgentTaskAssignment, begun["assignment"]["id"])
        task.version = assignment.task_version = 5
        task.claim_expires_at = NOW + timedelta(seconds=600)
        await db.commit()
    packet = json.loads(args.submission.read_text())
    packet["fence"]["expected_task_version"] = 5
    args.submission.write_text(json.dumps(packet))
    return runner


def _relocate(args, tmp_path, *, retain_packet=False):
    # A killed CLI process can leave its git child to release a ref lock. Git removes
    # the lock by its original path, so moving the checkout first would keep it forever.
    deadline = time.monotonic() + 10
    while locks := list((args.repository_root / ".git").rglob("*.lock")):
        assert time.monotonic() < deadline, f"git did not release {locks}"
        time.sleep(0.005)
    replacement = tmp_path / "replacement-checkout"
    shutil.move(args.repository_root, replacement)
    args.repository_root = replacement
    args.authorization.unlink()
    args.ci_receipt.unlink()
    if not retain_packet:
        args.submission.unlink()


def _authorize_merge(driver, args, tmp_path):
    driver.provider.pr["isDraft"] = False
    saved = json.loads(args.journal.read_text())
    approval = {key: saved[key] for key in ("instance", "project_id", "iteration_id", "task_id",
                                            "assignment_id", "run_id", "repository", "base", "base_head", "head")}
    approval.update(authorized=True, action="github.pull_request.merge", pr_number=saved["pr"]["number"],
                    task_version=saved["coordinator_readback"]["version"], independent_review="Retained fixture review")
    scope = tmp_path / "merge-scope.json"
    scope.write_text(json.dumps(approval))
    return ["--merge-authorization", str(scope), "--authorize-merge"]


@pytest.mark.parametrize("boundary", ["renew", "push", "create_pull_request", "submit", "merge"])
async def test_replacement_process_reconciles_committed_operations(runner, tmp_path, monkeypatch, boundary):
    from sqlalchemy import select
    from app.models.agent import TaskEvent

    driver, args, begun, factory = runner
    if boundary == "push":
        driver.start_process = InterpreterCli  # Keep one crash and recovery on ordinary process start-up.
    if boundary == "submit":
        packet = json.loads(args.submission.read_text())
        packet["payload"]["artifact_links"] = ["  https://example.invalid/artifact  "]
        args.submission.write_text(json.dumps(packet))
    now = NOW
    expected_cut = None if boundary == "merge" else boundary
    code, _, error = await driver.cli(_run_arguments(args), kill_after=expected_cut)
    if expected_cut:
        assert code == -signal.SIGKILL, error
        saved = json.loads(args.journal.read_text())
        assert any(op["attempts"] and op["attempts"][-1]["outcome"] == "in_flight"
                   for op in saved["supervisor"]["operations"].values()), saved
        _relocate(args, tmp_path, retain_packet=boundary == "submit")
        resume = ["resume", *_arguments(args)]
        if boundary in {"push", "create_pull_request"}:
            offline, live = await _statuses(driver, args)
            assert offline["next_owner"] == live["next_owner"] == offline["worker"]
            assert offline["next_action"] == ("reconcile_push" if boundary == "push" else "reconcile_create_pr")
            assert live["next_action"] == "attach_published_branch"
        if boundary == "renew":
            from app.services import agent_work_service

            now += timedelta(seconds=61)
            monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
            offline, live = await _statuses(driver, args, now=now)
            assert offline["next_owner"] == offline["worker"] and offline["next_action"] == "reconcile_renewal"
            assert offline["if_effect_absent"]["next_owner"]["role"] == "pm"
            assert offline["fence"]["state"] == "unconfirmed"
            assert (live["stage"], live["fence"]["state"]) == ("renewing", "live")
            assert live["next_owner"] == {"role": "worker", "actor_id": begun["assignment"]["actor_id"]}
            assert live["fence"]["observed_task_version"] == begun["task"]["version"] + 1
        if boundary == "submit":
            assert saved["submission_payload"]["artifact_links"] == ["https://example.invalid/artifact"]
            code, _, error = await driver.cli(resume)
            assert code == 2 and "original protected packet" in error
            pending = json.loads(args.journal.read_text())
            submit = pending["supervisor"]["operations"]["submit"]
            assert submit["receipt"] is None and "key" not in submit["observation"]
            assert pending["stage"] == iteration_supervisor.FULFILLMENT_OBSERVED
            resume.extend(("--submission", str(args.submission)))
        code, _, error = await driver.cli(resume, now=now)
    assert code == 2 and "separate coordinator readback" in error, error

    code, output, error = await driver.cli([*_status_arguments(args), "--live"])
    assert code == 0, error
    status = json.loads(output)
    assert status["revision"] == args.head
    assert status["assignment_id"] == begun["assignment"]["id"]
    assert status["worker"]["actor_id"] == begun["assignment"]["actor_id"]
    assert status["stage"] == iteration_publish.PENDING and status["next_owner"]["role"] == "coordinator"
    receipt = status["last_receipt"]
    assert receipt["source"] == "atomic_submission_receipt"
    assert status["fence"]["state"] == "released"
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == 0, error

    if boundary == "merge":
        for ready in await _statuses(driver, args):
            assert ready["next_action"] == "authorize_merge"
            assert ready["next_owner"]["role"] == "coordinator"
        approval = _authorize_merge(driver, args, tmp_path)
        code, _, error = await driver.cli(["resume", *_arguments(args), *approval], kill_after="merge_exact")
        assert code == -signal.SIGKILL, error
        _relocate(args, tmp_path)
        (tmp_path / "merge-scope.json").unlink()
        offline, live = await _statuses(driver, args)
        assert offline["stage"] == live["stage"] == "merging"
        assert offline["next_action"] == "reconcile_merge" and live["next_action"] == "confirm_merge"
        assert offline["next_owner"]["role"] == live["next_owner"]["role"] == "coordinator"
    code, output, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 0, error
    status = json.loads(output)
    assert status["canonical_readback"]["version"] == receipt["task_version"]
    assert status["stage"] == ("merged" if boundary == "merge" else iteration_publish.VERIFIED)
    if boundary == "merge":
        assert status["next_owner"]["role"] == "reviewer"
        merge_receipt = status["last_receipt"]
        for receipt_status in await _statuses(driver, args):
            assert receipt_status["next_owner"]["role"] == "reviewer" and receipt_status["next_action"] == "review"
        driver.provider.base_head = "e" * 40
        code, _, error = await driver.cli(["resume", *_arguments(args)])
        assert code == 2 and "merge commit parents differ" in error
        task_url = f"/api/tasks/{begun['task']['id']}"
        rework = await driver.client.put(
            f"{task_url}/status", headers={"X-Admin-API-Key": driver.coordinator_key},
            json={"status": "active", "expected_version": receipt["task_version"], "reason": "Disposable rework"},
        )
        assert rework.status_code == 200, rework.text
        code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
        assert code == 2 and "rework or stale" in error
        code, output, error = await driver.cli(_status_arguments(args))
        assert code == 0, error
        stale = json.loads(output)
        assert stale["stage"] == iteration_publish.STALE and stale["next_owner"]["role"] == "coordinator"
        assert stale["canonical_readback"]["status"] == "active" and stale["last_receipt"] == merge_receipt
    assert driver.provider.counts == Counter(push=1, create_pull_request=1, merge=int(boundary == "merge"))
    submits = [write for write in driver.writes if write[0] == "submit"]
    assert len(submits) == (2 if boundary == "submit" else 1)
    assert len(set(submits)) == 1
    renewals = [write for write in driver.writes if write[0] == "renew"]
    assert len(renewals) == (2 if boundary == "renew" else 1)
    assert len(set(renewals)) == 1
    assert driver.writes[-1][2] == begun["task"]["version"] + 1
    async with factory() as db:
        events = await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == begun["task"]["id"]))
        counts = Counter(events)
    assert counts["agent.work_renewed"] == counts["agent.work_submitted"] == 1
    assert not driver.requests["GET", f"/api/agent/runs/{begun['run']['id']}"]
    assert driver.requests["GET", f"/api/agent/tasks/{begun['task']['id']}/context"] == 1
    assert begun["claim_id"] not in args.journal.read_text()
    assert "\"claim_id\"" not in args.journal.read_text()
    assert any(attempt["outcome"] == "interrupted" for op in status["operations"].values() for attempt in op["attempts"])


@pytest.mark.parametrize("delay_readback", [False, True], ids=["renew-before-push", "hold-with-short-renewal"])
async def test_resume_near_recovered_renewal_deadline(runner, tmp_path, monkeypatch, delay_readback):
    from sqlalchemy import select
    from app.models.agent import TaskEvent
    from app.services import agent_work_service

    driver, args, begun, factory = runner
    version = begun["task"]["version"]
    code, _, error = await driver.cli([*_run_arguments(args), "--lease-seconds", "180"], kill_after="renew")
    assert code == -signal.SIGKILL, error
    assert driver.provider.push_attempts == 0
    _relocate(args, tmp_path)

    async with factory() as db:
        renewal = (await db.scalars(select(TaskEvent).where(
            TaskEvent.task_id == begun["task"]["id"], TaskEvent.event_type == "agent.work_renewed",
        ))).one()
    deadline = datetime.fromisoformat(json.loads(renewal.payload)["claim_expires_at"])
    now = deadline - timedelta(seconds=1)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    push = driver.provider.push
    versions_at_push = []

    def delayed_push(*args):
        nonlocal now
        versions_at_push.append([write[2] for write in driver.writes if write[0] == "renew"])
        now += timedelta(seconds=2)
        return push(*args)

    async def delay_fresh_renewal_readback(response):
        nonlocal now
        if (response.request.url.path.endswith("/work/renew")
                and json.loads(response.request.content)["expected_task_version"] == version + 1):
            now += timedelta(seconds=90)

    monkeypatch.setattr(driver.provider, "push", delayed_push)
    if delay_readback:
        driver.client.event_hooks["response"].append(delay_fresh_renewal_readback)
    code, _, error = await driver.cli(["resume", *_arguments(args)], now=now)

    assert code == 2, error
    assert driver.provider.push_attempts == (0 if delay_readback else 1)
    assert versions_at_push == ([] if delay_readback else [[version, version, version + 1]])
    assert ("live lease is too short" if delay_readback else "separate coordinator readback") in error
    renewals = [write for write in driver.writes if write[0] == "renew"]
    assert [write[2] for write in renewals] == [version, version, version + 1]
    assert renewals[0] == renewals[1] and renewals[1][1] != renewals[2][1]
    assert driver.provider.counts == (Counter() if delay_readback else Counter(push=1, create_pull_request=1))
    async with factory() as db:
        events = await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == begun["task"]["id"]))
        counts = Counter(events)
    assert counts["agent.work_renewed"] == 2
    assert counts["agent.work_submitted"] == (0 if delay_readback else 1)

    code, output, error = await driver.cli([*_status_arguments(args), "--live"], now=now)
    assert code == 0, error
    status = json.loads(output)
    assert status["revision"] == args.head
    assert status["next_owner"]["role"] == ("worker" if delay_readback else "coordinator")
    assert status["fence"]["task_version"] == version + 2
    assert status["fence"]["state"] == ("live" if delay_readback else "released")
    assert status["stage"] == ("prepared" if delay_readback else iteration_publish.PENDING)
    assert status["last_receipt"]["operation"] == ("renew" if delay_readback else "submit")
    assert status["last_receipt"]["task_version"] == version + (2 if delay_readback else 3)
    if delay_readback:
        for result in await _statuses(driver, args, now=now):
            assert result["next_owner"]["role"] == "worker"
            assert result["next_action"] == "renew"
        driver.client.event_hooks["response"].remove(delay_fresh_renewal_readback)
        code, _, error = await driver.cli(["resume", *_arguments(args)], now=now)
        assert code == 2 and "separate coordinator readback" in error
        assert [write[2] for write in driver.writes if write[0] == "renew"] == [version, version, version + 1, version + 2]
        assert driver.provider.counts == Counter(push=1, create_pull_request=1)


@pytest.mark.parametrize("change", ["drift", "expired", "lost"])
async def test_resume_stops_for_changed_workchord_authority(runner, tmp_path, change):
    from app.models.task import Task

    driver, args, begun, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="push")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    async with factory() as db:
        task = await db.get(Task, begun["task"]["id"])
        if change == "drift":
            task.version += 1
        elif change == "expired":
            task.claim_expires_at = NOW - timedelta(seconds=1)
        else:
            task.claimed_by = task.claim_id = task.claim_expires_at = None
        await db.commit()
    expected = "stale" if change == "drift" else change
    code, output, error = await driver.cli([*_status_arguments(args), "--live"])
    assert code == 0, error
    status = json.loads(output)
    assert status["revision"] == args.head and status["stage"] == "pushing"
    assert status["fence"]["state"] == expected and status["next_owner"]["role"] == "pm"
    if change == "drift":
        assert status["task_version"] == begun["task"]["version"] + 2
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2, error
    code, output, error = await driver.cli(_status_arguments(args))
    assert code == 0, error
    status = json.loads(output)
    assert status["fence"]["state"] == expected and status["next_owner"]["role"] == "pm"
    assert status["last_receipt"]["head"] == args.head
    assert driver.provider.counts == Counter(push=1)
    assert [name for name, _, _ in driver.writes] == ["renew"]


async def test_new_claim_generation_keeps_latest_version_without_rebinding(runner, tmp_path):
    from app.models.task import Task

    driver, args, begun, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="push")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    fence = json.loads(args.journal.read_text())["supervisor"]["fence"]
    version = fence["task_version"] + 3
    async with factory() as db:
        task = await db.get(Task, begun["task"]["id"])
        task.version = version
        task.claim_generation += 1
        task.claim_id = "disposable-replacement-claim"
        await db.commit()

    _, live = await _statuses(driver, args)
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and live["blocker"] in error
    for status in (live, *(await _statuses(driver, args))):
        assert status["next_owner"]["role"] == "pm" and status["next_action"] == "recover_fence"
        assert status["fence"]["state"] == "lost"
        assert status["task_version"] == status["fence"]["observed_task_version"] == version
        assert status["fence"]["task_version"] == fence["task_version"]
        assert status["fence"]["generation"] == fence["generation"]
        assert status["revision"] == args.head
    assert driver.provider.counts == Counter(push=1)
    assert [name for name, _, _ in driver.writes] == ["renew"]


async def test_newer_work_decision_version_survives_fence_drift(runner, tmp_path):
    from app.models.task import Task

    driver, args, begun, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="push")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    original = args.journal.read_bytes()
    fence = json.loads(original)["supervisor"]["fence"]
    version = fence["task_version"]

    async def set_version(value):
        async with factory() as db:
            task = await db.get(Task, begun["task"]["id"])
            task.version = value
            await db.commit()

    async def advance_after_claims():
        await set_version(version + 3)

    code, output, error = await driver.cli([*_status_arguments(args), "--live"],
                                          before_work_decision=advance_after_claims)
    assert code == 0, error
    assert args.journal.read_bytes() == original
    live = json.loads(output)
    await set_version(version)
    code, _, error = await driver.cli(["resume", *_arguments(args)], before_work_decision=advance_after_claims)
    assert code == 2 and "requires assignment reconciliation" in error
    offline, _ = await _statuses(driver, args)
    for status in (live, offline):
        assert status["revision"] == args.head
        assert status["task_version"] == status["fence"]["observed_task_version"] == version + 3
        assert status["fence"]["task_version"] == version
        assert status["fence"]["state"] == "stale"
        assert status["next_owner"]["role"] == "pm" and status["next_action"] == "recover_fence"
    assert driver.provider.counts == Counter(push=1)
    assert [name for name, _, _ in driver.writes] == ["renew"]


async def test_newer_task_context_holds_before_first_push(version_five_runner, monkeypatch):
    driver, args, begun, _ = version_five_runner
    command = [*_run_arguments(args)[:-1], "--lease-seconds", "180"]
    code, _, error = await driver.cli(command)
    assert code == 2 and "authorize the scoped publication" in error
    resume = ["resume", *_arguments(args), "--authorize-publication"]
    code, _, error = await driver.cli(resume, fail_before="/api/agent/me/claims")
    assert code == 2 and "WorkChord read failed (503)" in error

    task_id = begun["task"]["id"]
    context_path = f"/api/agent/tasks/{task_id}/context"
    request = driver.client.request
    observed_reads = []
    before_context = True

    async def newer_context(method, url, **kwargs):
        nonlocal before_context
        response = await request(method, url, **kwargs)
        path = response.request.url.path
        if before_context and method == "GET" and path in {"/api/agent/me/claims", "/api/agent/me/work", context_path}:
            payload = response.json()
            if path == "/api/agent/me/claims":
                task = next(claim for claim in payload if claim["task_id"] == task_id)
            else:
                task = (payload["current"] if path == "/api/agent/me/work" else payload)["task"]
            observed_reads.append((path, task["version"]))
            if path == context_path:
                before_context = False
                assert task["brief"]["acceptance_criteria"] == begun["task"]["brief"]["acceptance_criteria"]
                task["version"] = 8
                return httpx.Response(200, json=payload, request=response.request)
        return response

    monkeypatch.setattr(driver.client, "request", newer_context)
    original = args.journal.read_bytes()
    code, output, error = await driver.cli([*_status_arguments(args), "--live"])
    assert code == 0, error
    live = json.loads(output)
    assert args.journal.read_bytes() == original
    before_context = True
    code, _, error = await driver.cli(resume)
    assert driver.provider.push_attempts == 0 and driver.provider.counts == Counter()
    assert code == 2 and "Task version moved" in error
    assert observed_reads == [("/api/agent/me/claims", 5), ("/api/agent/me/work", 5), (context_path, 5)] * 2
    monkeypatch.setattr(driver.client, "request", request)

    # Subsequent older reads cannot authorize the original fence again.
    for status in (live, *(await _statuses(driver, args))):
        assert status["task_version"] == status["fence"]["observed_task_version"] == 8
        assert status["fence"]["task_version"] == 5 and status["fence"]["state"] == "stale"
        assert status["next_owner"]["role"] == "pm" and status["next_action"] == "recover_fence"
        assert status["operations"]["push"]["attempts"] == []
    code, output, error = await driver.cli([*_status_arguments(args), "--live"], fail_before="/api/agent/me/claims")
    assert code == 2, error
    unavailable = json.loads(output)
    assert unavailable["live_check"] == "unavailable" and unavailable["task_version"] == 8
    assert unavailable["fence"]["task_version"] == 5
    assert driver.provider.push_attempts == 0 and driver.provider.counts == Counter()
    assert driver.writes == []


@pytest.mark.parametrize("second_commits", [False, True], ids=["absent", "fulfilled"])
async def test_retry_budget_survives_two_interrupted_submit_attempts(runner, tmp_path, second_commits):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="submit")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    offline, live = await _statuses(driver, args)
    assert offline["next_action"] == "reconcile_submit" and live["next_action"] == "submit"
    assert offline["next_owner"] == live["next_owner"] == offline["worker"]
    code, _, error = await driver.cli(resume, **({"kill_after": "submit"} if second_commits else {"kill_before": "submit"}))
    assert code == -signal.SIGKILL, error
    for status in await _statuses(driver, args):
        assert status["next_owner"]["role"] == "coordinator"
        assert "Attempt already issued" in status["blocker"] or "within the recorded attempts" in status["blocker"]
    expected = "within the recorded attempts" if second_commits else "Attempt already issued"
    code, _, error = await driver.cli(resume)
    assert code == 2 and expected in error
    code, output, error = await driver.cli(_status_arguments(args))
    assert code == 0, error
    submit = json.loads(output)["operations"]["submit"]
    assert [attempt["outcome"] for attempt in submit["attempts"]] == ["interrupted", "interrupted"]
    assert [name for name, _, _ in driver.writes] == ["renew"] + (["submit"] if second_commits else [])
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


@pytest.mark.parametrize(("boundary", "effect_present"), [
    pytest.param("push", False, id="push-absent"),
    pytest.param("push", True, id="push-second-attempt-committed"),
    pytest.param("create_pull_request", False, id="pr-absent"),
])
async def test_provider_recovery_routes_by_observation_and_budget(runner, tmp_path, boundary, effect_present):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before=boundary)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    if boundary == "push":
        offline, live = await _statuses(driver, args)
        assert offline["next_action"] == "reconcile_push"
        assert offline["if_effect_absent"]["next_owner"] == live["next_owner"] == offline["worker"]
        assert live["next_action"] == "push"
        code, _, error = await driver.cli(resume, **({"kill_after": boundary} if effect_present else {"kill_before": boundary}))
        assert code == -signal.SIGKILL, error

    offline, live = await _statuses(driver, args)
    assert offline["next_owner"] == offline["worker"]
    assert offline["next_action"] == ("reconcile_push" if boundary == "push" else "reconcile_create_pr")
    absent = offline["if_effect_absent"]
    assert absent["next_owner"] == {"role": "coordinator", "actor_id": None}
    assert "Attempt already issued" in absent["blocker"]
    if effect_present:
        assert live["next_owner"] == live["worker"] and live["next_action"] == "attach_published_branch"
    else:
        assert live["next_owner"] == absent["next_owner"] and live["blocker"] == absent["blocker"]
    code, _, error = await driver.cli(resume)
    assert code == 2 and ("separate coordinator readback" if effect_present else live["blocker"]) in error
    assert [name for name, _, _ in driver.writes] == ["renew"] + (["submit"] if effect_present else [])
    expected = Counter(push=1, create_pull_request=1) if effect_present else Counter(push=int(boundary != "push"))
    assert driver.provider.counts == expected


@pytest.mark.parametrize("boundary", ["renew", "submit", "saved_submit"])
async def test_temporary_worker_read_failure_preserves_worker_recovery(runner, tmp_path, boundary):
    driver, args, _, _ = runner
    cut = ("/api/agent/assignments" if boundary == "saved_submit" else boundary)
    code, _, error = await driver.cli(_run_arguments(args), kill_before=cut)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    failure = "/api/agent/assignments" if boundary == "saved_submit" else "/api/agent/me/claims"
    code, _, error = await driver.cli(resume, fail_before=failure)
    assert code == 2 and "WorkChord read failed (503)" in error
    code, output, _ = await driver.cli([*_status_arguments(args), "--live"], fail_before=failure)
    assert code == 2
    unavailable = json.loads(output)
    assert unavailable["next_owner"] == unavailable["worker"]
    assert unavailable["next_action"] == "retry_readback" and unavailable["live_check"] == "unavailable"
    offline, live = await _statuses(driver, args)
    for status in (offline, live):
        assert status["next_owner"] == status["worker"]
        assert "503" not in (status["blocker"] or "")
    assert offline["next_action"] == "retry_readback" and offline["live_check"] == "required"
    assert live["next_action"] in {"renew", "submit", "confirm_submit"}
    code, _, error = await driver.cli(resume)
    assert code == 2 and "separate coordinator readback" in error
    assert [name for name, _, _ in driver.writes] == ["renew", "submit"]
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


async def test_advanced_renewal_does_not_override_publication_conflict(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="renew")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    driver.provider.target = "e" * 40
    resume = ["resume", *_arguments(args)]
    code, _, error = await driver.cli(resume)
    assert code == 2 and "Remote base moved" in error
    for status in await _statuses(driver, args):
        assert status["next_owner"]["role"] == "coordinator" and "Remote base moved" in status["blocker"]
    assert (await _statuses(driver, args))[0]["live_check"] == "required"
    code, _, error = await driver.cli(resume)
    assert code == 2 and "Remote base moved" in error
    assert [name for name, _, _ in driver.writes] == ["renew"]
    assert not driver.provider.counts
    driver.provider.target = driver.provider.base_head
    offline, live = await _statuses(driver, args)
    assert offline["next_owner"]["role"] == "coordinator" and offline["live_check"] == "required"
    assert live["next_owner"] == live["worker"] and live["next_action"] == "confirm_renewal"
    code, _, error = await driver.cli(resume)
    assert code == 2 and "separate coordinator readback" in error
    assert [name for name, _, _ in driver.writes] == ["renew", "renew", "submit"]
    assert driver.writes[0] == driver.writes[1]
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


@pytest.mark.parametrize("server_ahead", [0, 95], ids=["in-sync", "server-ahead"])
@pytest.mark.parametrize("pending_submit", [False, True], ids=["no-renewal-authority", "outstanding-submit"])
async def test_status_enforces_ninety_second_dispatch_window(runner, tmp_path, monkeypatch, pending_submit, server_ahead):
    from app.models.task import Task
    from app.services import agent_work_service

    driver, args, begun, factory = runner
    local_remaining = 180 if server_ahead else 90
    if pending_submit:
        code, _, error = await driver.cli([*_run_arguments(args), "--lease-seconds", "180"], kill_before="submit")
        assert code == -signal.SIGKILL, error
        expiry = json.loads(args.journal.read_bytes())["supervisor"]["fence"]["expires_at"]
        now = datetime.fromisoformat(expiry) - timedelta(seconds=local_remaining)
    else:
        async with factory() as db:
            task = await db.get(Task, begun["task"]["id"])
            task.claim_expires_at = NOW + timedelta(seconds=local_remaining)
            await db.commit()
        auth = json.loads(args.authorization.read_text())
        auth["allowed_actions"].remove("workchord.work.renew")
        args.authorization.write_text(json.dumps(auth))
        now = NOW
        monkeypatch.setattr(agent_work_service, "utc_now", lambda: now + timedelta(seconds=server_ahead))
        code, _, error = await driver.cli(_run_arguments(args))
        assert code == 2 and "scoped renewal authority" in error
    _relocate(args, tmp_path)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now + timedelta(seconds=server_ahead))
    expected = "finish the outstanding operation" if pending_submit else "scoped renewal authority"
    _, live = await _statuses(driver, args, now=now)
    assert live["next_owner"]["role"] == "coordinator" and expected in live["blocker"]
    code, _, error = await driver.cli(["resume", *_arguments(args)], now=now)
    assert code == 2 and expected in error
    offline, live = await _statuses(driver, args, now=now)
    if pending_submit:
        assert offline["next_owner"] == offline["worker"] and offline["next_action"] == "reconcile_submit"
        offline = offline["if_effect_absent"]
    for status in (offline, live):
        assert status["next_owner"]["role"] == "coordinator" and expected in status["blocker"]
    assert [name for name, _, _ in driver.writes] == (["renew"] if pending_submit else [])
    assert driver.provider.counts == (Counter(push=1, create_pull_request=1) if pending_submit else Counter())


@pytest.mark.parametrize("server_ahead", [0, 95, -120], ids=["in-sync", "server-ahead", "host-ahead"])
async def test_brief_read_consumes_server_lease_window(runner, tmp_path, monkeypatch, server_ahead):
    from app.models.task import Task
    from app.services import agent_work_service

    driver, args, begun, factory = runner
    auth = json.loads(args.authorization.read_text())
    auth["allowed_actions"].remove("workchord.work.renew")
    args.authorization.write_text(json.dumps(auth))
    server_now = NOW + timedelta(seconds=server_ahead)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: server_now)
    async with factory() as db:
        task = await db.get(Task, begun["task"]["id"])
        task.claim_expires_at = server_now + timedelta(seconds=95)
        await db.commit()
    code, _, error = await driver.cli(_run_arguments(args)[:-1])
    assert code == 2 and "authorize the scoped publication" in error
    options = {"read_delays": {f"/api/agent/tasks/{begun['task']['id']}/context": 10}}
    code, _, error = await driver.cli(["resume", *_arguments(args), "--authorize-publication"],
                                      fail_before="/api/agent/me/claims")
    assert code == 2 and "WorkChord read failed (503)" in error
    _relocate(args, tmp_path)

    code, output, error = await driver.cli([*_status_arguments(args), "--live"], **options)
    assert code == 0, error
    live = json.loads(output)
    assert live["next_owner"]["role"] == "coordinator"
    assert "live lease is too short" in live["blocker"]
    code, _, error = await driver.cli(["resume", *_arguments(args)], **options)
    assert code == 2 and live["blocker"] in error
    code, output, error = await driver.cli(_status_arguments(args), now=NOW + timedelta(seconds=10))
    assert code == 0, error
    offline = json.loads(output)
    assert offline["next_owner"] == live["next_owner"] and offline["blocker"] == live["blocker"]
    assert offline["fence"]["time_basis"] == "offline_estimate"

    server_now += timedelta(seconds=96)
    offline, live = await _statuses(driver, args, now=NOW + timedelta(seconds=96))
    assert offline["fence"]["time_basis"] == "offline_estimate"
    assert live["fence"]["time_basis"] == "server"
    for status in (offline, live):
        assert status["fence"]["state"] == "expired"
        assert status["next_owner"]["role"] == "pm"
    code, _, error = await driver.cli(["resume", *_arguments(args)], now=NOW + timedelta(seconds=96))
    assert code == 2 and live["blocker"] in error
    assert not driver.writes and driver.provider.push_attempts == 0


@pytest.mark.parametrize(("operation", "delay", "effects"), [
    ("renew", 96, Counter()),
    ("push", 10, Counter()),
    ("push", 96, Counter()),
    ("create_pr", 10, Counter(push=1)),
    ("create_pr", 96, Counter(push=1)),
    ("submit", 10, Counter(push=1, create_pull_request=1)),
    ("submit", 96, Counter(push=1, create_pull_request=1)),
])
async def test_durable_intent_save_consumes_dispatch_window(runner, monkeypatch, operation, delay, effects):
    from app.models.task import Task
    from app.services import agent_work_service

    driver, args, begun, factory = runner
    operation_name = operation
    if operation == "renew":
        operation_name = f"renew:{begun['task']['version']}"
    else:
        auth = json.loads(args.authorization.read_text())
        auth["allowed_actions"].remove("workchord.work.renew")
        args.authorization.write_text(json.dumps(auth))
    server_now = NOW + timedelta(seconds=95)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: server_now)
    async with factory() as db:
        task = await db.get(Task, begun["task"]["id"])
        task.claim_expires_at = server_now + timedelta(seconds=95)
        await db.commit()
    code, _, error = await driver.cli(_run_arguments(args)[:-1])
    assert code == 2 and "authorize the scoped publication" in error

    expired = delay > 95
    owner = {"role": "pm" if expired else "coordinator", "actor_id": None}
    code, _, error = await driver.cli(["resume", *_arguments(args), "--authorize-publication"],
                                      intent_delay=(operation_name, delay))
    assert code == 2 and ("expired" if expired else "live lease is too short") in error
    durable = json.loads(args.journal.read_text())["supervisor"]
    assert durable["next_owner"] == owner
    assert durable["operations"][operation_name]["attempts"] == []
    assert durable["operations"][operation_name]["receipt"] is None
    assert driver.provider.counts == effects and driver.provider.push_attempts == effects["push"]
    assert driver.requests["POST", "/api/agent/me/work/submit"] == 0
    assert driver.requests["POST", "/api/agent/me/work/renew"] == 0
    assert driver.writes == []

    server_now += timedelta(seconds=delay)
    original = args.journal.read_bytes()
    for status in await _statuses(driver, args, now=NOW + timedelta(seconds=delay)):
        assert status["next_owner"] == owner
        assert status["fence"]["state"] == ("expired" if expired else "live")
        assert status["next_action"] == ("recover_fence" if expired else "reconcile")
    assert args.journal.read_bytes() == original


@pytest.mark.parametrize("boundary", ["renew", "submit"])
async def test_saved_response_takes_precedence_over_old_lease_expiry(runner, tmp_path, monkeypatch, boundary):
    from app.services import agent_work_service

    driver, args, _, _ = runner
    read = "/api/agent/me/claims" if boundary == "renew" else "/api/agent/assignments"
    code, _, error = await driver.cli(_run_arguments(args), kill_before=read,
                                      kill_before_occurrence=2 if boundary == "renew" else 1)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    saved = json.loads(args.journal.read_bytes())
    fence = saved["supervisor"]["fence"]
    now = datetime.fromisoformat(fence["expires_at"]) + timedelta(seconds=1)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    for status in await _statuses(driver, args, now=now):
        assert status["next_owner"] == status["worker"]
        assert status["task_version"] == fence["task_version"] + 1
        assert status["next_action"] == ("confirm_renewal" if boundary == "renew" else "confirm_submit")
        assert status["stage"] == ("renewing" if boundary == "renew" else iteration_supervisor.FULFILLMENT_OBSERVED)
    code, _, error = await driver.cli(["resume", *_arguments(args)], now=now)
    assert code == 2 and "separate coordinator readback" in error
    assert [name for name, _, _ in driver.writes] == ["renew", "submit"]
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


@pytest.mark.parametrize("saved_response", [True, False], ids=["saved-response", "observed-exhaustion"])
async def test_expiry_uses_renewed_lease_deadline(runner, tmp_path, monkeypatch, saved_response):
    from sqlalchemy import select
    from app.models.agent import TaskEvent
    from app.models.task import Task
    from app.services import agent_work_service

    driver, args, begun, factory = runner
    cut = {"kill_before": "/api/agent/me/claims", "kill_before_occurrence": 2} if saved_response else {"kill_after": "renew"}
    code, _, error = await driver.cli(_run_arguments(args), **cut)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    if not saved_response:
        code, _, error = await driver.cli(resume, kill_after="renew")
        assert code == -signal.SIGKILL, error
        code, _, error = await driver.cli(resume)
        assert code == 2 and "Attempt already issued" in error
    async with factory() as db:
        task = await db.get(Task, begun["task"]["id"])
        expiry = task.claim_expires_at
    now = expiry + timedelta(seconds=1)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    for status in await _statuses(driver, args, now=now):
        assert status["next_action"] == "recover_fence" and status["next_owner"]["role"] == "pm"
        assert status["fence"]["state"] == "expired" and status["task_version"] == begun["task"]["version"] + 1
        assert datetime.fromisoformat(status["fence"]["expires_at"]) == expiry
    code, _, error = await driver.cli(resume, now=now)
    assert code == 2 and "WorkChord must recover the assignment" in error
    assert [write[0] for write in driver.writes] == ["renew"] * (1 if saved_response else 2)
    assert not driver.provider.counts
    async with factory() as db:
        events = await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == begun["task"]["id"]))
        assert Counter(events)["agent.work_renewed"] == 1


@pytest.mark.parametrize("boundary", ["push", "create_pull_request"])
@pytest.mark.parametrize("effect_present", [True, False], ids=["present", "absent"])
async def test_uncertain_publication_displays_both_paths_after_fence_expiry(runner, tmp_path, monkeypatch, boundary, effect_present):
    from app.services import agent_work_service

    driver, args, _, _ = runner
    cut = {"kill_after" if effect_present else "kill_before": boundary}
    code, _, error = await driver.cli(_run_arguments(args), **cut)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    if boundary == "push" and not effect_present:
        code, _, error = await driver.cli(["resume", *_arguments(args)], **cut)
        assert code == -signal.SIGKILL, error
    saved = json.loads(args.journal.read_bytes())
    now = datetime.fromisoformat(saved["supervisor"]["fence"]["expires_at"]) + timedelta(seconds=1)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    offline, live = await _statuses(driver, args, now=now)
    assert offline["fence"]["state"] == "expired" and offline["next_owner"] == offline["worker"]
    absent = offline["if_effect_absent"]
    assert absent["next_owner"]["role"] == ("pm" if boundary == "push" and effect_present else "coordinator")
    present = offline["if_effect_present"]
    assert present["next_owner"]["role"] == "pm" and present["next_action"] == "recover_fence"
    expected = "pm" if effect_present else "coordinator"
    assert live["next_owner"]["role"] == expected
    counts = driver.provider.counts.copy()
    code, _, error = await driver.cli(["resume", *_arguments(args)], now=now)
    assert code == 2 and ("WorkChord must recover the assignment" if effect_present else "Attempt already issued") in error
    assert driver.provider.counts == counts and [write[0] for write in driver.writes] == ["renew"]


async def test_new_base_conflict_takes_precedence_over_recorded_expiry(runner, tmp_path, monkeypatch):
    from app.services import agent_work_service

    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="push")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    saved = json.loads(args.journal.read_bytes())
    now = datetime.fromisoformat(saved["supervisor"]["fence"]["expires_at"]) + timedelta(seconds=1)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    resume = ["resume", *_arguments(args)]
    code, _, error = await driver.cli(resume, now=now)
    assert code == 2 and "WorkChord must recover the assignment" in error
    driver.provider.target = "e" * 40
    code, _, error = await driver.cli(resume, now=now)
    assert code == 2 and "Remote base moved" in error
    for status in await _statuses(driver, args, now=now):
        assert status["next_owner"]["role"] == "coordinator" and status["next_action"] == "reconcile_publication"
        assert status["fence"]["state"] == "expired" and status["last_receipt"]["operation"] == "push"
    assert driver.provider.counts == Counter(push=1)
    assert [name for name, _, _ in driver.writes] == ["renew"]


async def test_exhausted_push_can_retry_provider_readback_without_dispatch(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="push")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    code, _, error = await driver.cli(resume, kill_before="push")
    assert code == -signal.SIGKILL, error

    code, _, error = await driver.cli(resume, timeout_before="current_base")
    assert code == 2 and "I/O failed" in error
    code, output, error = await driver.cli([*_status_arguments(args), "--live"], timeout_before="current_base")
    assert code == 2, error
    failed_read = json.loads(output)
    assert failed_read["live_check"] == "unavailable"
    offline, live = await _statuses(driver, args)
    for status in (offline, failed_read):
        assert status["next_owner"] == status["worker"] and status["next_action"] == "retry_readback"
    assert live["next_owner"]["role"] == "coordinator" and "Attempt already issued" in live["blocker"]
    code, _, error = await driver.cli(resume)
    assert code == 2 and live["blocker"] in error
    for status in await _statuses(driver, args):
        assert status["next_owner"] == live["next_owner"]
        assert len(status["operations"]["push"]["attempts"]) == 2
    assert driver.provider.push_attempts == 0 and [name for name, _, _ in driver.writes] == ["renew"]


@pytest.mark.parametrize("remaining", [90, -1], ids=["dispatch-deadline", "expired"])
async def test_unobserved_submit_can_be_confirmed_after_dispatch_window(runner, tmp_path, monkeypatch, remaining):
    from sqlalchemy import select
    from app.models.agent import TaskEvent
    from app.services import agent_work_service

    driver, args, begun, factory = runner
    code, _, error = await driver.cli([*_run_arguments(args), "--lease-seconds", "180"], kill_after="submit")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path, retain_packet=True)
    saved = json.loads(args.journal.read_text())
    expiry = saved["supervisor"]["fence"]["expires_at"]
    now = datetime.fromisoformat(expiry) - timedelta(seconds=remaining)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    offline, live = await _statuses(driver, args, now=now)
    assert offline["next_owner"] == live["next_owner"] == live["worker"]
    assert offline["next_action"] == "reconcile_submit" and live["next_action"] == "confirm_submit"
    assert not offline["observed_fulfillment"] and live["observed_fulfillment"]
    assert offline["if_effect_absent"]["next_owner"]["role"] == ("coordinator" if remaining == 90 else "pm")
    assert live["fence"]["state"] == "released"
    code, _, error = await driver.cli(["resume", *_arguments(args), "--submission", str(args.submission)], now=now)
    assert code == 2 and "separate coordinator readback" in error
    assert [write[0] for write in driver.writes] == ["renew", "submit", "submit"]
    assert driver.writes[1] == driver.writes[2]
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)
    async with factory() as db:
        events = await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == begun["task"]["id"]))
        assert Counter(events)["agent.work_submitted"] == 1


async def test_newer_drift_supersedes_saved_renewal_response(runner, tmp_path, monkeypatch):
    from app.models.task import Task

    driver, args, begun, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="/api/agent/me/claims", kill_before_occurrence=2)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    for status in await _statuses(driver, args):
        assert status["next_owner"] == status["worker"] and status["next_action"] == "confirm_renewal"
        assert status["task_version"] == begun["task"]["version"] + 1
    async with factory() as db:
        task = await db.get(Task, begun["task"]["id"])
        task.version += 1
        await db.commit()
    _, live = await _statuses(driver, args)
    assert live["task_version"] == begun["task"]["version"] + 2 and live["next_owner"]["role"] == "pm"
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and live["blocker"] in error
    for status in await _statuses(driver, args):
        assert status["task_version"] == status["fence"]["observed_task_version"] == live["task_version"]
        assert status["fence"]["state"] == "stale" and status["next_owner"]["role"] == "pm"
    driver.worker_key = await _other_worker_key(factory)
    monkeypatch.setenv("AGENT_API_KEY", driver.worker_key)
    _, wrong_worker = await _statuses(driver, args)
    assert wrong_worker["task_version"] == live["task_version"] and wrong_worker["fence"]["state"] == "lost"
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and "actor differs" in error
    for status in await _statuses(driver, args):
        assert status["task_version"] == live["task_version"] and status["next_owner"]["role"] == "pm"
    assert [name for name, _, _ in driver.writes] == ["renew"]
    assert not driver.provider.counts


async def test_two_pre_effect_renewal_cuts_route_actual_expiry_to_pm(runner, tmp_path, monkeypatch):
    from app.services import agent_work_service

    driver, args, begun, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="renew")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    for status in await _statuses(driver, args):
        assert status["next_owner"] == status["worker"]
        assert status["next_action"] in {"renew", "reconcile_renewal"}
    code, _, error = await driver.cli(resume, kill_before="renew")
    assert code == -signal.SIGKILL, error
    for status in await _statuses(driver, args):
        assert status["next_owner"]["role"] == "coordinator" and "Attempt already issued" in status["blocker"]
    now = datetime.fromisoformat(begun["claim_expires_at"]) + timedelta(seconds=1)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    offline, live = await _statuses(driver, args, now=now)
    assert offline["next_owner"]["role"] == "coordinator" and offline["next_action"] == "reconcile_renewal"
    assert offline["if_effect_absent"]["next_owner"] == live["next_owner"] == {"role": "pm", "actor_id": None}
    assert offline["fence"]["state"] == "unconfirmed" and live["fence"]["state"] == "expired"
    code, _, error = await driver.cli(resume, now=now)
    assert code == 2 and "WorkChord must recover the assignment" in error
    for status in await _statuses(driver, args, now=now):
        assert status["next_owner"]["role"] == "pm" and status["fence"]["state"] == "expired"
    assert not driver.writes and not driver.provider.counts


async def _other_worker_key(factory):
    from app.models.agent import AgentActor
    from app.services.agent_service import hash_api_key
    from tests.test_agent_discovery_report import WORKER_SCOPES

    key = "another-disposable-worker"
    async with factory() as db:
        db.add(AgentActor(name="another-worker", display_name="Another worker", role="worker",
                          api_key_hash=hash_api_key(key), scopes=json.dumps(WORKER_SCOPES)))
        await db.commit()
    return key


@pytest.mark.parametrize(("boundary", "failure"), [
    ("push", None), ("create_pull_request", None), ("submit", None), ("submit", "503"), ("submit", "timeout"),
])
async def test_reconnected_worker_supersedes_recorded_identity_loss(runner, tmp_path, monkeypatch, boundary, failure):
    driver, args, _, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before=boundary)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    if boundary != "create_pull_request" and failure != "503":
        code, _, error = await driver.cli(resume, kill_before=boundary)
        assert code == -signal.SIGKILL, error
    original = driver.worker_key
    driver.worker_key = await _other_worker_key(factory)
    monkeypatch.setenv("AGENT_API_KEY", driver.worker_key)
    code, _, error = await driver.cli(resume)
    assert code == 2 and "actor differs" in error
    offline, _ = await _statuses(driver, args)
    assert offline["next_owner"]["role"] == "pm"

    driver.worker_key = original
    monkeypatch.setenv("AGENT_API_KEY", original)
    writes, counts = driver.writes.copy(), driver.provider.counts.copy()
    journal = args.journal.read_bytes()
    options = {("fail_before" if failure == "503" else "timeout_before"): "/api/agent/assignments"} if failure else {}
    if failure:
        code, output, _ = await driver.cli([*_status_arguments(args), "--live"], **options)
        status = json.loads(output)
        assert code == 2 and status["live_check"] == "unavailable"
        assert status["next_owner"] == status["worker"] and status["next_action"] == "retry_readback"
    else:
        _, status = await _statuses(driver, args)
        assert status["next_owner"]["role"] == "coordinator" and status["fence"]["state"] != "lost"
    assert args.journal.read_bytes() == journal
    code, _, error = await driver.cli(resume, **options)
    assert code == 2 and (failure or "Attempt already issued") in error
    status, _ = await _statuses(driver, args)
    assert status["next_owner"]["role"] == ("worker" if failure else "coordinator")
    if failure:
        assert status["next_action"] == "retry_readback" and status["live_check"] == "required"
    assert status["fence"]["state"] != "lost"
    assert driver.writes == writes and driver.provider.counts == counts
    if failure:
        assert json.loads(args.journal.read_text())["supervisor"]["next_owner"] == status["worker"]


async def test_exhausted_submit_reconciles_when_original_running_run_is_visible_again(runner, tmp_path):
    from sqlalchemy import select
    from app.models.agent import AgentActor, AgentRun
    from app.services.agent_service import hash_api_key

    driver, args, begun, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="submit")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    code, _, error = await driver.cli(resume, kill_before="submit")
    assert code == -signal.SIGKILL, error
    other_key = await _other_worker_key(factory)

    async with factory() as db:
        other = await db.scalar(select(AgentActor.id).where(AgentActor.api_key_hash == hash_api_key(other_key)))
        run = await db.get(AgentRun, begun["run"]["id"])
        original_actor = run.actor_id
        run.actor_id = other
        await db.commit()
    code, _, error = await driver.cli(resume)
    assert code == 2 and "assignment or run is unavailable" in error
    for status in await _statuses(driver, args):
        assert status["fence"]["state"] == "lost" and status["next_owner"]["role"] == "pm"

    async with factory() as db:
        run = await db.get(AgentRun, begun["run"]["id"])
        run.actor_id = original_actor
        await db.commit()
    _, observed = await _statuses(driver, args)
    code, _, error = await driver.cli(resume)
    assert code == 2 and "Attempt already issued" in error
    for status in (observed, *(await _statuses(driver, args))):
        assert status["next_owner"]["role"] == "coordinator" and status["next_action"] == "reconcile"
        assert status["fence"]["state"] == "unconfirmed" and status["last_receipt"]["operation"] == "create_pr"
        assert len(status["operations"]["submit"]["attempts"]) == 2
    assert [name for name, _, _ in driver.writes] == ["renew"]
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


@pytest.mark.parametrize(("boundary", "missing"), [
    ("push", "actor"), ("create_pull_request", "actor"), ("submit", "actor"),
    ("submit", "run"), ("saved_submit", "assignment"),
])
async def test_status_preserves_recorded_worker_identity_loss(runner, tmp_path, monkeypatch, boundary, missing):
    from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment
    from app.services.agent_service import hash_api_key
    from tests.test_agent_discovery_report import WORKER_SCOPES

    driver, args, begun, factory = runner
    if boundary == "saved_submit":
        code, _, error = await driver.cli(_run_arguments(args), kill_before="/api/agent/assignments")
    else:
        code, _, error = await driver.cli(_run_arguments(args), kill_after=boundary)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    if boundary == "submit":
        code, _, error = await driver.cli(resume)
        assert code == 2 and "original protected packet" in error
    if boundary == "push":
        driver.provider.target = "e" * 40
        code, _, error = await driver.cli(resume)
        assert code == 2 and "Remote base moved" in error

    key = "another-disposable-worker"
    async with factory() as db:
        actor = AgentActor(name="another-worker", display_name="Another worker", role="worker",
                           api_key_hash=hash_api_key(key), scopes=json.dumps(WORKER_SCOPES))
        db.add(actor)
        await db.flush()
        if missing == "assignment":
            assignment = await db.get(AgentTaskAssignment, begun["assignment"]["id"])
            assignment.actor_id = actor.id
        elif missing == "run":
            run = await db.get(AgentRun, begun["run"]["id"])
            run.actor_id = actor.id
        await db.commit()
    original_key = driver.worker_key
    if missing == "actor":
        monkeypatch.setenv("AGENT_API_KEY", key)
        driver.worker_key = key
    offline, live = await _statuses(driver, args)
    assert offline["next_owner"]["role"] == ("coordinator" if boundary == "push" else "worker")
    assert live["next_owner"]["role"] == "pm" and live["fence"]["state"] == "lost"
    reason = "actor differs" if missing == "actor" else "assignment or run is unavailable"
    assert reason in live["blocker"] and "live_check" not in live
    writes, counts = driver.writes.copy(), driver.provider.counts.copy()
    code, _, error = await driver.cli(resume)
    assert code == 2 and live["blocker"] in error
    for status in await _statuses(driver, args):
        assert status["fence"]["state"] == "lost" and status["next_action"] == "recover_fence"
        assert status["next_owner"]["role"] == "pm" and reason in status["blocker"]
    if boundary == "push":
        monkeypatch.setenv("AGENT_API_KEY", original_key)
        driver.worker_key = original_key
        code, _, error = await driver.cli(resume)
        assert code == 2 and "Remote base moved" in error
        for status in await _statuses(driver, args):
            assert status["next_owner"]["role"] == "coordinator" and "Remote base moved" in status["blocker"]
    assert driver.writes == writes and driver.provider.counts == counts


async def test_non_draft_submit_hold_survives_offline_status(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="submit")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    driver.provider.pr["isDraft"] = False
    resume = ["resume", *_arguments(args)]
    for _ in range(2):
        code, _, error = await driver.cli(resume)
        assert code == 2 and "required draft state" in error
        for status in await _statuses(driver, args):
            assert status["next_owner"]["role"] == "coordinator" and status["next_action"] == "reconcile_publication"
            assert "required draft state" in status["blocker"]
    assert [name for name, _, _ in driver.writes] == ["renew"]
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


async def test_attachment_hold_blocks_pr_until_checkout_attached(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="push")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    offline, live = await _statuses(driver, args)
    assert offline["next_action"] == "reconcile_push"
    assert live["next_owner"] == live["worker"] and live["next_action"] == "attach_published_branch"

    driver.provider.fail_attachment = True
    for _ in range(2):
        code, _, error = await driver.cli(resume)
        assert code == 2 and "git fetch failed" in error
        for status in await _statuses(driver, args):
            assert status["next_owner"] == status["worker"] and status["next_action"] == "attach_published_branch"
            failed = status["if_action_fails"]
            assert failed["next_owner"]["role"] == "coordinator" and "git fetch failed" in failed["blocker"]
            assert status["last_receipt"]["operation"] == "push"
        assert driver.provider.counts == Counter(push=1)
    assert driver.requests["provider", "attach_published_branch"] == 2

    driver.provider.fail_attachment = False
    offline, live = await _statuses(driver, args)
    assert offline["live_check"] == "required"
    assert offline["next_owner"] == live["next_owner"] == live["worker"]
    assert live["next_action"] == "attach_published_branch" and "git fetch failed" not in live["blocker"]
    code, _, error = await driver.cli(resume, kill_before="current_base", kill_before_occurrence=2)
    assert code == -signal.SIGKILL, error
    offline, live = await _statuses(driver, args)
    assert offline["next_owner"] == offline["worker"]
    assert "live_check" not in offline
    assert live["next_owner"] == live["worker"] and live["next_action"] == "create_pr"
    code, _, error = await driver.cli(resume)
    assert code == 2 and "separate coordinator readback" in error
    assert driver.requests["provider", "attach_published_branch"] == 3
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


async def test_publication_authorization_precedes_expired_fence(runner, monkeypatch):
    from app.services import agent_work_service

    driver, args, begun, _ = runner
    code, _, error = await driver.cli(_run_arguments(args)[:-1])
    assert code == 2 and "authorize the scoped publication" in error
    now = datetime.fromisoformat(begun["claim_expires_at"]) + timedelta(seconds=1)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    requests = driver.requests.copy()
    for status in await _statuses(driver, args, now=now):
        assert status["stage"] == "prepared" and status["next_owner"]["role"] == "coordinator"
        assert status["next_action"] == "authorize_publication"
        assert "authorize the scoped publication" in status["blocker"]
    assert driver.requests == requests
    code, _, error = await driver.cli(["resume", *_arguments(args)], now=now)
    assert code == 2 and "authorize the scoped publication" in error
    assert not driver.writes and not driver.provider.counts


async def test_missing_merge_effect_requires_coordinator_without_second_dispatch(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and "separate coordinator readback" in error
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == 0, error
    approval = _authorize_merge(driver, args, tmp_path)
    resume = ["resume", *_arguments(args)]
    code, _, error = await driver.cli([*resume, *approval], kill_before="merge_exact")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    offline, live = await _statuses(driver, args)
    assert offline["stage"] == live["stage"] == "merging"
    assert offline["next_owner"]["role"] == live["next_owner"]["role"] == "coordinator"
    assert offline["next_action"] == "reconcile_merge" and live["next_action"] == "reconcile"
    assert "Attempt already issued" in live["blocker"]
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and live["blocker"] in error
    assert driver.requests["provider", "merge_exact"] == 1
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


async def test_authorized_merge_live_status_checks_readiness_before_dispatch(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and "separate coordinator readback" in error
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == 0, error
    approval = _authorize_merge(driver, args, tmp_path)
    resume = ["resume", *_arguments(args)]
    driver.provider.hosted_checks_ready = False
    code, _, error = await driver.cli([*resume, *approval])
    assert code == 2 and "Required hosted checks" in error
    for status in await _statuses(driver, args):
        assert status["next_owner"]["role"] == "coordinator" and "Required hosted checks" in status["blocker"]
    assert driver.requests["provider", "merge_exact"] == 0

    driver.provider.hosted_checks_ready = True
    offline, live = await _statuses(driver, args)
    assert offline["next_action"] == "check_merge" and live["next_action"] == "merge"
    assert offline["next_owner"] == live["next_owner"] == {"role": "coordinator", "actor_id": None}
    code, output, error = await driver.cli(resume)
    assert code == 0, error
    assert json.loads(output)["next_owner"]["role"] == "reviewer"
    saved = json.loads(args.journal.read_bytes())
    assert "recheck" not in saved["supervisor"]
    # Older journals could retain the hosted check failure after merge.
    saved["supervisor"]["recheck"] = {"action": "reconcile", "blocker": "Required hosted checks were pending"}
    args.journal.write_text(json.dumps(saved))
    for status in await _statuses(driver, args):
        assert status["next_owner"]["role"] == "reviewer" and status["next_action"] == "review"
        assert status["last_receipt"]["operation"] == "merge"
    assert driver.provider.counts == Counter(push=1, create_pull_request=1, merge=1)


@pytest.mark.parametrize("state,beside", [*((state, False) for state in STATES), ("missing", True), ("not JSON", True), ("not an object", True)])
async def test_unusable_submission_packet_is_saved_by_its_purpose(runner, tmp_path, state, beside):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="submit")
    assert code == -signal.SIGKILL, error
    # Only a file beside the journal is named: it moves to another host together with the journal.
    with unusable((args.journal.parent if beside else tmp_path / REVIEWS) / "protected packet.json", state) as path:
        code, _, error = await driver.cli(["resume", *_arguments(args), "--submission", str(path)])
    assert code == 2 and error == f"HOLD: {shown(path, state)}\n", error
    supervisor = json.loads(args.journal.read_text())["supervisor"]
    called = f"the submission packet {path.name}" if beside else "the submission packet"
    assert supervisor["blocked"] == saved(called, state)
    assert supervisor["next_owner"]["role"] == "worker" and "recheck" not in supervisor
    for status in await _statuses(driver, args):
        assert status["next_action"] == "confirm_submit"


@pytest.mark.parametrize("state", STATES)
async def test_unusable_merge_authorization_is_saved_by_its_purpose(runner, tmp_path, state):
    driver, args, _, _ = runner
    await driver.cli(_run_arguments(args))
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == 0, error
    with unusable(tmp_path / REVIEWS / "scope.json", state) as path:
        code, _, error = await driver.cli(["resume", *_arguments(args), "--merge-authorization", str(path), "--authorize-merge"])
    assert code == 2 and error == f"HOLD: {shown(path, state)}\n", error
    supervisor = json.loads(args.journal.read_text())["supervisor"]
    assert supervisor["blocked"] == supervisor["recheck"]["blocker"] == saved("the merge authorization", state)
    assert supervisor["next_owner"]["role"] == "coordinator" and supervisor["recheck"]["action"] == "reconcile"


async def test_reviewer_journal_beside_the_journal_is_named_by_resume_and_by_a_live_status(runner, tmp_path):
    driver, args, begun, _ = runner
    await driver.cli(_run_arguments(args))
    await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    driver.provider.hosted_checks_ready = False
    await driver.cli(["resume", *_arguments(args), *_authorize_merge(driver, args, tmp_path)])
    record = json.loads(args.journal.read_text())
    record["supervisor"]["merge_authorization"]["reviewer_id"] = 3
    record["supervisor"]["merge_review_journal"] = "review.json"
    args.journal.write_text(json.dumps(record))
    expected = saved(f"the reviewer journal of task {begun['task']['id']} review.json", "missing")
    code, output, error = await driver.cli([*_status_arguments(args), "--live"])
    assert code == 0 and json.loads(output)["blocker"] == expected, error
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and str(tmp_path / "review.json") in error, error
    assert json.loads(args.journal.read_text())["supervisor"]["blocked"] == expected


async def test_unusable_qualification_is_saved_by_its_purpose(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="push")
    assert code == -signal.SIGKILL, error
    receipt = tmp_path / "trusted/acme/demo/disposable-run/receipt.json"
    kept = receipt.read_bytes()
    receipt.write_text("{")
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and f"Cannot read JSON input {receipt}" in error, error
    state = json.loads(args.journal.read_text())["supervisor"]
    assert state["blocked"] == state["recheck"]["blocker"] == (
        "Cannot read the qualification receipt (JSONDecodeError)")
    # Its directory may not be searched: that is no hold, but the journal says which file it was.
    receipt.write_bytes(kept)
    receipt.parent.chmod(0)
    try:
        code, _, error = await driver.cli(["resume", *_arguments(args)])
    finally:
        receipt.parent.chmod(0o755)
    assert code == 2 and "I/O failed" in error, error
    state = json.loads(args.journal.read_text())["supervisor"]
    assert state["blocked"] == "Read unavailable (PermissionError EACCES for the qualification receipt); retry reconciliation"
    assert state["recheck"]["action"] == "retry_readback"
    receipt.write_bytes(kept)
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and "separate coordinator readback" in error


@pytest.mark.parametrize("saved_response", [False, True], ids=["exhausted", "saved-response"])
async def test_submit_confirmation_status_names_next_owner(runner, tmp_path, saved_response):
    from sqlalchemy import select
    from app.models.agent import TaskEvent

    driver, args, begun, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="submit")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path, retain_packet=True)
    resume = ["resume", *_arguments(args)]
    status_args = _status_arguments(args)
    worker = {"role": "worker", "actor_id": begun["assignment"]["actor_id"]}
    coordinator = {"role": "coordinator", "actor_id": None}
    code, _, error = await driver.cli(resume)
    assert code == 2 and "original protected packet" in error
    pending = args.journal.read_bytes()
    previous = json.loads(pending)["supervisor"]["last_receipt"]
    assert previous["operation"] == "create_pr"
    for command in (status_args, [*status_args, "--live"]):
        code, output, error = await driver.cli(command)
        assert code == 0, error
        status = json.loads(output)
        assert status["next_owner"] == worker
        assert "original protected packet" in status["blocker"]
    assert args.journal.read_bytes() == pending

    original_packet = json.loads(args.submission.read_text())
    bad_packet = tmp_path / "other-packet.json"
    bad_packet.write_text(json.dumps({**original_packet, "fence": {**original_packet["fence"], "claim_generation": 0}}))
    code, _, error = await driver.cli([*resume, "--submission", str(bad_packet)])
    assert code == 2 and "does not match" in error
    held = json.loads(args.journal.read_bytes())["supervisor"]
    assert held["next_owner"] == worker and len(held["operations"]["submit"]["attempts"]) == 1
    for status in await _statuses(driver, args):
        assert status["next_owner"] == worker and status["next_action"] == "confirm_submit"

    confirm = [*resume, "--submission", str(args.submission)]
    if saved_response:
        # The first assignment read observes fulfillment. The second starts
        # verifying the saved atomic response against worker-visible state.
        code, _, error = await driver.cli(confirm, kill_before="/api/agent/assignments", kill_before_occurrence=2)
    else:
        code, _, error = await driver.cli(confirm, kill_after="submit")
    assert code == -signal.SIGKILL, error
    interrupted = args.journal.read_bytes()
    journal = json.loads(interrupted)
    assert bool(journal.get("submission_readback")) == saved_response
    submit = journal["supervisor"]["operations"]["submit"]
    assert [attempt["outcome"] for attempt in submit["attempts"]] == [
        "interrupted", "returned" if saved_response else "in_flight",
    ]
    last_version = submit["intent"]["task_version"]
    for command in (status_args, [*status_args, "--live"]):
        code, output, error = await driver.cli(command)
        assert code == 0, error
        status = json.loads(output)
        assert status["revision"] == args.head and status["stage"] == iteration_supervisor.FULFILLMENT_OBSERVED
        assert status["fence"]["state"] == "released" and status["task_version"] == last_version + 1
        assert status["last_receipt"] == previous and not status["operations"]["submit"]["verified"]
        assert status["next_owner"] == (worker if saved_response else coordinator)
        blocker = "saved atomic submission receipt" if saved_response else "within the recorded attempts"
        assert blocker in status["blocker"]
    assert args.journal.read_bytes() == interrupted

    code, _, error = await driver.cli(resume if saved_response else confirm)
    expected = "separate coordinator readback" if saved_response else "within the recorded attempts"
    assert code == 2 and expected in error
    completed = json.loads(args.journal.read_text())
    assert completed["supervisor"]["next_owner"] == coordinator
    assert completed["stage"] == (iteration_publish.PENDING if saved_response else iteration_supervisor.FULFILLMENT_OBSERVED)
    assert completed["supervisor"]["last_receipt"]["operation"] == ("submit" if saved_response else "create_pr")
    assert [write for write in driver.writes if write[0] == "submit"] == [("submit", submit["key"], last_version)] * 2
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)
    async with factory() as db:
        events = await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == begun["task"]["id"]))
        assert Counter(events)["agent.work_submitted"] == 1


@pytest.mark.parametrize("resume_before_status", [True, False], ids=["persisted-hold", "before-resume"])
async def test_exhausted_renewal_status_names_coordinator(runner, tmp_path, monkeypatch, resume_before_status):
    from sqlalchemy import select
    from app.models.agent import TaskEvent
    from app.services import agent_work_service

    driver, args, begun, factory = runner
    version = begun["task"]["version"]
    code, _, error = await driver.cli(_run_arguments(args), kill_after="renew")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path)
    resume = ["resume", *_arguments(args)]
    code, _, error = await driver.cli(resume, kill_after="renew")
    assert code == -signal.SIGKILL, error

    now = NOW + timedelta(seconds=61)
    monkeypatch.setattr(agent_work_service, "utc_now", lambda: now)
    if resume_before_status:
        code, _, error = await driver.cli(resume, now=now)
        assert code == 2 and "Attempt already issued" in error

    original = args.journal.read_bytes()
    saved = json.loads(original)["supervisor"]
    renewal = saved["operations"][f"renew:{version}"]
    assert renewal.get("response") is None and renewal["receipt"] is None
    assert [attempt["outcome"] for attempt in renewal["attempts"]] == [
        "interrupted", "interrupted" if resume_before_status else "in_flight",
    ]
    if resume_before_status:
        assert saved["next_owner"] == {"role": "coordinator", "actor_id": None}

    for live in (True, False):
        status_args = _status_arguments(args)
        code, output, error = await driver.cli([*status_args, "--live"] if live else status_args, now=now)
        assert code == 0, error
        status = json.loads(output)
        assert status["revision"] == args.head and status["stage"] == "renewing"
        assert status["next_owner"] == {"role": "coordinator", "actor_id": None}
        assert "Attempt already issued" in status["blocker"]
        if resume_before_status and live:
            assert status["blocker"] == saved["blocked"]
        assert status["last_receipt"] is None
        assert status["fence"]["task_version"] == version
        if live:
            assert status["fence"]["state"] == "live"
            assert status["task_version"] == status["fence"]["observed_task_version"] == version + 1
        else:
            assert status["fence"]["state"] == "unconfirmed"
            if not resume_before_status:
                assert status["if_effect_absent"]["next_owner"]["role"] == "pm"
            else:
                assert status["task_version"] == version + 1
    assert args.journal.read_bytes() == original

    assert driver.writes == [("renew", renewal["key"], version)] * 2
    assert driver.provider.push_attempts == 0 and driver.provider.counts == Counter()
    async with factory() as db:
        events = await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == begun["task"]["id"]))
        counts = Counter(events)
    assert counts["agent.work_renewed"] == 1 and counts["agent.work_submitted"] == 0


async def test_failed_receipt_is_retained_after_same_key_retry(runner, tmp_path):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), fail_before="submit")
    assert code == 2 and "I/O failed" in error
    before = json.loads(args.journal.read_text())["supervisor"]["operations"]["submit"]
    _relocate(args, tmp_path)
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and "separate coordinator readback" in error
    after = json.loads(args.journal.read_text())["supervisor"]["operations"]["submit"]
    assert before["key"] == after["key"] == driver.writes[-1][1]
    assert after["attempts"][0] == before["attempts"][0]
    assert after["attempts"][0]["outcome"] == "unconfirmed"
    assert after["attempts"][0]["error"]["http_status"] == 503
    assert after["attempts"][1]["outcome"] == "returned" and after["receipt"]["source"] == "atomic_submission_receipt"


@pytest.mark.parametrize("action", ["renew", "submit", "confirm_submit"])
async def test_final_dispatch_timeout_persists_exhausted_owner(runner, tmp_path, action):
    driver, args, _, _ = runner
    boundary = "renew" if action == "renew" else "submit"
    confirming = action == "confirm_submit"
    cut = {"kill_after" if confirming else "kill_before": boundary}
    code, _, error = await driver.cli(_run_arguments(args), **cut)
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path, retain_packet=confirming)
    resume = ["resume", *_arguments(args)]
    if confirming:
        resume += ["--submission", str(args.submission)]
    for status in await _statuses(driver, args):
        assert status["next_owner"] == status["worker"]

    code, _, error = await driver.cli(resume, timeout_before=boundary)
    assert code == 2 and "I/O failed" in error
    original = args.journal.read_bytes()
    saved = json.loads(original)["supervisor"]
    operation_name = next(name for name in saved["operations"] if name.split(":")[0] == boundary)
    attempts = saved["operations"][operation_name]["attempts"]
    assert [attempt["outcome"] for attempt in attempts] == ["interrupted", "unconfirmed"]
    assert attempts[-1]["error"] == {"type": "ReadTimeout"}
    assert saved["next_owner"] == {"role": "coordinator", "actor_id": None}
    offline, live = await _statuses(driver, args)
    for status in (offline, live):
        assert status["next_owner"] == saved["next_owner"]
        assert status["next_action"] == "reconcile"
    assert offline["blocker"] == saved["blocked"]
    assert args.journal.read_bytes() == original
    writes = driver.writes.copy()
    code, _, error = await driver.cli(resume)
    assert code == 2 and live["blocker"] in error
    after = json.loads(args.journal.read_text())["supervisor"]
    assert after["operations"][operation_name]["attempts"] == attempts
    assert after["next_owner"] == saved["next_owner"] and after["blocked"] == live["blocker"]
    assert driver.writes == writes


async def test_fulfillment_readback_does_not_claim_current_canonical_state(runner, tmp_path):
    driver, args, begun, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="submit")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path, retain_packet=True)
    task_id = begun["task"]["id"]
    rework = await driver.client.put(
        f"/api/tasks/{task_id}/status",
        headers={"X-Admin-API-Key": driver.coordinator_key},
        json={"status": "active", "expected_version": driver.writes[-1][2] + 1, "reason": "Disposable rework"},
    )
    assert rework.status_code == 200, rework.text
    code, _, error = await driver.cli(["resume", *_arguments(args), "--submission", str(args.submission)])
    assert code == 2 and "separate coordinator readback" in error
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == 2 and "rework or stale" in error
    code, output, error = await driver.cli(_status_arguments(args))
    assert code == 0, error
    status = json.loads(output)
    assert status["stage"] == iteration_publish.STALE
    assert status["canonical_readback"]["status"] == "active"
    assert status["last_receipt"]["source"] == "atomic_submission_receipt"
    assert status["last_receipt"]["task_version"] < status["canonical_readback"]["version"]
    assert [name for name, _, _ in driver.writes] == ["renew", "submit", "submit"]


async def test_second_claim_read_preserves_newer_version_during_submit_confirmation(version_five_runner, monkeypatch):
    driver, args, begun, _ = version_five_runner
    code, _, error = await driver.cli([*_run_arguments(args), "--lease-seconds", "180"],
                                      kill_before="/api/agent/assignments")
    assert code == -signal.SIGKILL, error
    original = args.journal.read_bytes()
    saved = json.loads(original)
    assert saved["submission_readback"]["task"]["version"] == 6
    assert saved["supervisor"]["operations"]["submit"]["receipt"] is None
    writes = driver.writes.copy()
    assert writes == [("submit", saved["submission_key"], 5)]

    request = driver.client.request
    claims_reads = 0

    async def rework_on_second_claim_read(method, url, **kwargs):
        nonlocal claims_reads
        response = await request(method, url, **kwargs)
        if method == "GET" and response.request.url.path == "/api/agent/me/claims":
            assert response.json() == []
            claims_reads += 1
            if claims_reads == 2:
                claim = {"task_id": saved["task_id"], "claim_generation": begun["claim_generation"] + 1, "version": 8}
                return httpx.Response(200, json=[claim, {**claim, "task_id": saved["task_id"] + 1, "version": 99}],
                                      request=response.request)
        return response

    monkeypatch.setattr(driver.client, "request", rework_on_second_claim_read)
    code, output, error = await driver.cli([*_status_arguments(args), "--live"])
    assert code == 0 and claims_reads == 2, error
    live = json.loads(output)
    assert args.journal.read_bytes() == original

    claims_reads = 0
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and "separate coordinator readback" in error
    assert claims_reads == 2
    confirmed = json.loads(args.journal.read_text())
    assert confirmed["submission_readback"] == saved["submission_readback"]
    assert confirmed["stage"] == iteration_publish.PENDING
    statuses = await _statuses(driver, args)
    for status in (live, *statuses):
        assert status["task_version"] == status["fence"]["observed_task_version"] == 8
        assert status["fence"]["task_version"] == 5 and status["fence"]["state"] == "released"
        assert status["observed_fulfillment"]["task_version"] == 6
    for status in statuses:
        assert status["last_receipt"]["task_version"] == 6
        assert status["next_owner"]["role"] == "coordinator" and status["next_action"] == "coordinator_readback"
    command = ["coordinator-readback", "--journal", str(args.journal)]
    code, _, error = await driver.cli(command)
    assert code == 2 and "rework or stale" in error
    stale, _ = await _statuses(driver, args)
    assert stale["canonical_readback"]["version"] == 6 and stale["task_version"] == 8

    async def unversioned_canonical_read(method, url, **kwargs):
        response = await request(method, url, **kwargs)
        if response.request.url.path == f"/api/tasks/{saved['task_id']}":
            task = response.json()
            del task["version"]
            return httpx.Response(200, json=task, request=response.request)
        return response

    monkeypatch.setattr(driver.client, "request", unversioned_canonical_read)
    code, _, error = await driver.cli(command)
    assert code == 2 and "rework or stale" in error
    for status in await _statuses(driver, args):
        assert status["canonical_readback"]["version"] is None and status["task_version"] == 8
    assert driver.writes == writes
    assert driver.provider.push_attempts == 1 and driver.provider.counts == Counter(push=1, create_pull_request=1)


@pytest.mark.parametrize("change", ["new_claim", "new_claim_after_lost_response", "older_run"])
async def test_saved_submission_receipt_recovers_after_worker_state_advances(runner, tmp_path, change):
    from sqlalchemy import select
    from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent

    driver, args, begun, factory = runner
    lost_response = change == "new_claim_after_lost_response"
    cut = {"kill_after": "submit"} if lost_response else {"kill_before": "/api/agent/assignments"}
    code, _, error = await driver.cli(_run_arguments(args), **cut)
    assert code == -signal.SIGKILL, error
    saved = json.loads(args.journal.read_text())
    atomic = saved.get("submission_readback")
    assert (atomic is None) == lost_response
    fulfilled_version = driver.writes[-1][2] + 1
    if atomic is not None:
        assert atomic["assignment"]["state"] == "fulfilled" and atomic["task"]["version"] == fulfilled_version
    assert saved["supervisor"]["operations"]["submit"]["receipt"] is None
    _relocate(args, tmp_path, retain_packet=lost_response)

    task_id, actor_id = saved["task_id"], saved["actor_id"]
    worker_headers = {"X-Agent-API-Key": driver.worker_key}
    rework_claims = None
    if change != "older_run":
        rework = await driver.client.put(
            f"/api/tasks/{task_id}/status", headers={"X-Admin-API-Key": driver.coordinator_key},
            json={"status": "active", "expected_version": fulfilled_version, "reason": "Disposable rework"},
        )
        assert rework.status_code == 200, rework.text
        async with factory() as db:
            assignment = AgentTaskAssignment(task_id=task_id, actor_id=actor_id, state="queued",
                                             queue_class="rework", task_version=rework.json()["task"]["version"])
            db.add(assignment)
            await db.commit()
        work = await driver.client.get("/api/agent/me/work", headers=worker_headers)
        assert work.status_code == 200, work.text
        assert work.json()["next"]["assignment"]["id"] == assignment.id
        restarted = await driver.client.post(
            "/api/agent/me/work/begin", headers={**worker_headers, "Idempotency-Key": "begin-rework"},
            json={"assignment_id": assignment.id, "queue_revision": work.json()["queue_revision"], "lease_seconds": 60},
        )
        assert restarted.status_code == 200, restarted.text
        assert restarted.json()["claim_generation"] == begun["claim_generation"] + 1
        rework_claims = (await driver.client.get("/api/agent/me/claims", headers=worker_headers)).json()
        assert any(claim["task_id"] == task_id and claim["claim_generation"] == restarted.json()["claim_generation"]
                   for claim in rework_claims)
    else:
        later = datetime.fromisoformat(atomic["run"]["started_at"]) + timedelta(seconds=1)
        async with factory() as db:
            db.add_all(AgentRun(task_id=task_id, actor_id=actor_id, status="succeeded", started_at=later)
                       for _ in range(100))
            await db.commit()
        for limit in (100, 200):
            runs = await driver.client.get(f"/api/agent/me/runs?limit={limit}", headers=worker_headers)
            assert runs.status_code == 200, runs.text
            assert [index for index, run in enumerate(runs.json()) if run["id"] == saved["run_id"]] == (
                [100] if limit == 200 else []
            )

    if rework_claims is not None:
        rework_version = restarted.json()["task"]["version"]
        _, live = await _statuses(driver, args)
        assert live["next_owner"] == live["worker"] and live["next_action"] == "confirm_submit"
        assert live["task_version"] == live["fence"]["observed_task_version"] == rework_version
        assert live["fence"]["task_version"] == fulfilled_version - 1
        assert live["observed_fulfillment"]["task_version"] == fulfilled_version
        if lost_response:
            code, _, error = await driver.cli(["resume", *_arguments(args)])
            assert code == 2 and "original protected packet" in error
            offline, _ = await _statuses(driver, args)
            assert offline["task_version"] == rework_version and offline["next_owner"] == live["worker"]
            assert offline["observed_fulfillment"]["task_version"] == fulfilled_version

    packet = ["--submission", str(args.submission)] if lost_response else []
    code, _, error = await driver.cli(["resume", *_arguments(args), *packet])
    assert code == 2 and "separate coordinator readback" in error, error
    confirmed = json.loads(args.journal.read_text())
    if atomic is not None:
        assert confirmed["submission_readback"] == atomic
    assert confirmed["submission_readback"]["task"]["version"] == fulfilled_version
    assert confirmed["stage"] == iteration_publish.PENDING
    assert confirmed["verified_readback"]["run"]["id"] == saved["run_id"]
    assert confirmed["supervisor"]["last_receipt"]["source"] == "atomic_submission_receipt"
    assert confirmed["supervisor"]["fence"]["state"] == "released"
    if rework_claims is not None:
        for status in await _statuses(driver, args):
            assert status["next_owner"]["role"] == "coordinator" and status["next_action"] == "coordinator_readback"
            assert status["task_version"] == status["fence"]["observed_task_version"] == rework_version
            assert status["observed_fulfillment"]["task_version"] == fulfilled_version
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == (2 if rework_claims is not None else 0), error
    canonical = json.loads(args.journal.read_text())
    assert canonical["stage"] == (iteration_publish.STALE if rework_claims is not None else iteration_publish.VERIFIED)
    if rework_claims is not None:
        assert (await driver.client.get("/api/agent/me/claims", headers=worker_headers)).json() == rework_claims
    assert [name for name, _, _ in driver.writes] == ["renew", "submit"] + (["submit"] if lost_response else [])
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)
    async with factory() as db:
        events = await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == task_id))
        assert Counter(events)["agent.work_submitted"] == 1


async def test_legacy_status_restores_last_verified_receipt(runner):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_after="submit")
    assert code == -signal.SIGKILL, error
    status_args = _status_arguments(args)
    code, output, error = await driver.cli([*status_args, "--live"])
    assert code == 0, error
    observed = json.loads(output)["observed_fulfillment"]
    saved = json.loads(args.journal.read_text())
    state = saved["supervisor"]
    operations = state["operations"]
    submit = operations["submit"]
    previous = operations["create_pr"]["receipt"]
    assert state["last_receipt"] == previous
    submit["receipt"] = {"operation": "submit", "key": submit["key"], "observed_at": previous["observed_at"],
                         "source": "fulfilled_claim_readback", **observed}
    state["last_receipt"] = submit["receipt"]
    saved["stage"] = iteration_publish.PENDING
    original = json.dumps(saved, sort_keys=True)
    args.journal.write_text(original)
    code, output, error = await driver.cli(status_args)
    assert code == 0, error
    status = json.loads(output)
    assert status["revision"] == args.head
    assert status["stage"] == iteration_supervisor.FULFILLMENT_OBSERVED
    assert status["fence"]["state"] == "released"
    assert status["next_owner"] == {"role": "worker", "actor_id": saved["actor_id"]}
    assert status["last_receipt"] == previous
    assert all(status["operations"][name]["verified"] for name in operations if name != "submit")
    assert not status["operations"]["submit"]["verified"] and "key" not in status["observed_fulfillment"]
    assert args.journal.read_text() == original
    # A previous process may have already persisted the observation with a
    # null last receipt. That journal must recover the same verified receipt.
    submit.update(receipt=None, observation=status["observed_fulfillment"])
    state.update(last_receipt=None, next_owner=status["next_owner"])
    saved["stage"] = status["stage"]
    args.journal.write_text(json.dumps(saved, sort_keys=True))
    code, output, error = await driver.cli(status_args)
    assert code == 0, error
    assert json.loads(output)["last_receipt"] == previous


@pytest.mark.parametrize("same_key", [False, True])
async def test_competing_fulfillment_cannot_confirm_journaled_submit(runner, tmp_path, same_key):
    from sqlalchemy import select
    from app.models.agent import TaskEvent

    driver, args, begun, factory = runner
    code, _, error = await driver.cli(_run_arguments(args), kill_before="submit")
    assert code == -signal.SIGKILL, error
    _relocate(args, tmp_path, retain_packet=True)
    saved = json.loads(args.journal.read_text())
    operation = saved["supervisor"]["operations"]["submit"]
    competing_evidence = {"checks": ["different evidence"]}
    key = operation["key"] if same_key else "competing-submit"
    competing = await driver.client.post(
        "/api/agent/me/work/submit",
        headers={"X-Agent-API-Key": driver.worker_key, "Idempotency-Key": key},
        json={**iteration_supervisor._expected_submission(saved), "evidence": competing_evidence,
              "assignment_id": saved["assignment_id"], "run_id": saved["run_id"], "claim_id": begun["claim_id"],
              "claim_generation": begun["claim_generation"], "expected_task_version": operation["intent"]["task_version"]},
    )
    assert competing.status_code == 200, competing.text
    resume = ["resume", *_arguments(args)]
    code, _, error = await driver.cli(resume)
    assert code == 2 and "original protected packet" in error
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == 2 and "confirmed worker submission receipt" in error
    code, _, error = await driver.cli([*resume, "--submission", str(args.submission)], denied_submit=True)
    assert code == 2 and "submission refused (409)" in error
    code, output, error = await driver.cli([*_status_arguments(args), "--live"])
    assert code == 0, error
    status = json.loads(output)
    assert status["stage"] == iteration_supervisor.FULFILLMENT_OBSERVED
    assert status["fence"]["state"] == "released" and status["next_owner"]["role"] == "coordinator"
    assert not status["operations"]["submit"]["verified"] and "key" not in status["observed_fulfillment"]
    assert status["last_receipt"]["operation"] == "create_pr"
    async with factory() as db:
        event = (await db.scalars(select(TaskEvent).where(
            TaskEvent.task_id == begun["task"]["id"], TaskEvent.event_type == "agent.work_submitted",
        ))).one()
        assert event.idempotency_key == key and json.loads(event.payload)["evidence"] == competing_evidence


def test_failed_attachment_is_remembered_for_its_own_checkout_only(tmp_path):
    from types import SimpleNamespace

    def step(recheck, root):
        journal = SimpleNamespace(state={"recheck": recheck}, record={"actor_id": 16})
        found = iteration_supervisor._attachment_step(journal, root)
        return found.recheck, found.if_action_fails.blocker

    here, failed = tmp_path / "checkout", {"action": "attach_published_branch", "blocker": "no upstream"}
    # The journal names the checkout by a digest; an earlier journal holds its path.
    for name in (iteration_supervisor.digest(str(here)), str(here)):
        for root in (here, None):
            assert step({**failed, "checkout": name}, root) == (True, "Last attachment attempt failed: no upstream")
        assert step({**failed, "checkout": name}, tmp_path / "other")[0] is False
    for recheck in (None, failed):
        assert step(recheck, None) == (False, "Coordinator must resolve the checkout attachment failure")


@pytest.mark.parametrize("github_adapter", [False, True])
async def test_merge_holds_without_exact_target_at_dispatch(runner, tmp_path, github_adapter):
    driver, args, _, _ = runner
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and "separate coordinator readback" in error
    code, _, error = await driver.cli(["coordinator-readback", "--journal", str(args.journal)])
    assert code == 0, error
    approval = _authorize_merge(driver, args, tmp_path)
    moved = "e" * 40
    driver.provider.move_target_at_merge = moved
    code, _, error = await driver.cli(["resume", *_arguments(args), *approval], github_adapter=github_adapter)
    assert code == 2, error
    assert ("cannot enforce the authorized target" if github_adapter else "rejected a moved target") in error
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)
    assert driver.provider.target == (driver.provider.base_head if github_adapter else moved)
    assert driver.provider.pr["state"] == "OPEN"
    merge = json.loads(args.journal.read_text())["supervisor"]["operations"].get("merge")
    if github_adapter:
        assert merge is None
    else:
        assert merge["attempts"][0]["outcome"] == "failed" and merge["receipt"] is None


@pytest.mark.parametrize(("checks", "expected"), [
    ([{"name": "build", "bucket": "skipping"}], False),
    ([{"name": "docs", "bucket": "skipping"}], False),
    ([{"name": "build", "bucket": "pass"}, {"name": "docs", "bucket": "skipping"}], True),
    ([{"name": "build", "bucket": "pass"}, {"name": "docs", "bucket": "pending"}], False),
    ([{"name": "build", "bucket": "pass"}, {"name": "build", "bucket": "skipping"}], False),
])
def test_required_hosted_check_results(checks, expected):
    def command(argv, **kwargs):
        assert argv == ["gh", "pr", "checks", "7", "--repo", "github.com/acme/demo", "--json", "name,bucket"]
        return subprocess.CompletedProcess(argv, 0, stdout=json.dumps(checks))

    assert iteration_publish.GitHubCli(command_runner=command).required_checks_passed("acme/demo", 7, ["build"]) is expected


@pytest.mark.parametrize("remote", ["committed", "absent"])
async def test_git_push_timeout_reconciles_remote_before_retry(runner, tmp_path, remote):
    driver, args, _, _ = runner
    driver.provider.push_timeout = remote
    code, _, error = await driver.cli(_run_arguments(args))
    assert code == 2 and "I/O failed" in error
    before = json.loads(args.journal.read_text())["supervisor"]["operations"]["push"]
    assert before["attempts"][0]["outcome"] == "unconfirmed"
    assert before["attempts"][0]["error"] == {"type": "TimeoutExpired"}
    assert before["receipt"] is None
    _relocate(args, tmp_path)
    code, _, error = await driver.cli(["resume", *_arguments(args)])
    assert code == 2 and "separate coordinator readback" in error
    after = json.loads(args.journal.read_text())["supervisor"]["operations"]["push"]
    assert len(after["attempts"]) == driver.provider.push_attempts == (1 if remote == "committed" else 2)
    assert after["key"] == before["key"] and after["attempts"][0] == before["attempts"][0]
    assert after["receipt"]["head"] == args.head
    assert driver.provider.counts == Counter(push=1, create_pull_request=1)


def test_git_reattaches_relocated_checkout_without_a_second_push(tmp_path, monkeypatch):
    args = setup(tmp_path)
    record = json.loads(args.authorization.read_text())
    root = args.repository_root
    bare = tmp_path / "provider.git"

    def git(*argv, cwd=root):
        return subprocess.check_output(["git", *argv], cwd=cwd, text=True).strip()

    git("init", "--bare", "-b", "trunk", str(bare))
    git("push", str(bare), "trunk:refs/heads/trunk")
    git("remote", "set-url", "origin", "git@github.com:acme/demo.git")
    ssh = tmp_path / "ssh"
    receive_log = tmp_path / "receive.log"
    ssh.write_text("""#!/bin/sh
set -eu
[ "$1" = "git@github.com" ]
case "$2" in
  "git-receive-pack 'acme/demo.git'") echo receive >> "$FIXTURE_RECEIVE"; exec git receive-pack "$FIXTURE_BARE" ;;
  "git-upload-pack 'acme/demo.git'") exec git upload-pack "$FIXTURE_BARE" ;;
  *) exit 1 ;;
esac
""")
    ssh.chmod(0o700)
    monkeypatch.setenv("GIT_SSH_COMMAND", shlex.quote(str(ssh)))
    monkeypatch.setenv("GIT_SSH_VARIANT", "simple")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "ssh")
    monkeypatch.setenv("FIXTURE_BARE", str(bare))
    monkeypatch.setenv("FIXTURE_RECEIVE", str(receive_log))
    provider = iteration_publish.GitHubCli()
    provider.push("origin", record["branch"], root, record["head"])
    _relocate(args, tmp_path)
    replacement = args.repository_root
    git("branch", "--unset-upstream", record["branch"], cwd=replacement)
    git("update-ref", "-d", f"refs/remotes/origin/{record['branch']}", cwd=replacement)
    assert provider.remote_head(replacement, record) == record["head"]
    assert not provider.published_branch_attached(replacement, record)
    provider.attach_published_branch(replacement, record)
    assert provider.published_branch_attached(replacement, record)
    assert git("rev-parse", "--symbolic-full-name", "@{upstream}", cwd=replacement) == f"refs/remotes/origin/{record['branch']}"
    assert receive_log.read_text() == "receive\n"
