"""Publish one authorized GitHub candidate and submit it to WorkChord."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from typing import Any, Protocol
from urllib.parse import quote

import httpx

from app.cli.iteration_ci import (
    write_json_atomic as _write_atomic, Hold, aggregate_components, collect_qualification, digest, journal_text, load_json as _load, project_ci_contract, project_ci_jobs, repeated, validate_ci_receipt, verify_qualification,
)
from app.cli.iteration_profiles import add_doctor_arguments, main as profiles_main
from app.schemas.agent import AgentWorkSubmit
from app.services.agent_service import validate_idempotency_key


PENDING = "submitted_worker_readback_pending_coordinator"
STALE = "coordinator_readback_rework_or_stale"
VERIFIED = "coordinator_readback_verified"
SUBMITTED = {PENDING, STALE, VERIFIED}
_WORKER_RUNS_PATH = "/agent/me/runs?limit=200"


class WorkChordReadUnavailable(Hold):
    """A worker read failed without spending an operation attempt."""


def _claim_may_cover_generation(claim: dict[str, Any], submitted_generation: int | None) -> bool:
    generation = claim.get("claim_generation")
    return type(generation) is not int or type(submitted_generation) is not int or generation <= submitted_generation


def _observe_task_version(record, task_id, version):
    supervisor = record.get("supervisor")
    if supervisor is not None and str(task_id) == str(record["task_id"]) and type(version) is int:
        fence = supervisor["fence"]
        fence["observed_task_version"] = max(version, fence.get("observed_task_version") or version)


class Provider(Protocol):
    def find_pull_request(self, repository: str, branch: str) -> dict[str, Any] | None: ...
    def create_pull_request(self, repository: str, branch: str, base: str, title: str, body: str) -> dict[str, Any]: ...
    def push(self, remote: str, branch: str, repository_root: Path, expected_head: str) -> None: ...
    def verify_branch(self, root: Path, record: dict, *, published: bool) -> None: ...
    def current_base(self, repository: str, base: str) -> str: ...


class GitHubCli:
    """Small GitHub adapter using the host's authenticated gh installation."""

    def __init__(self, command_runner=subprocess.run, *, repository_root: Path | None = None):
        self.repository_root = repository_root
        self.command_runner = command_runner

    def _run(self, argv: list[str], *, cwd: Path | None = None, stdin: str | None = None) -> str:
        try:
            result = self.command_runner(argv, cwd=cwd or self.repository_root, input=stdin, check=True, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            raise
        except (OSError, subprocess.SubprocessError) as exc:
            raise Hold(f"{argv[0]} {argv[1]} failed; check host access and reconcile the journal before retrying") from exc
        return result.stdout.strip()

    def pull_requests(self, repository: str, branch: str) -> list[dict[str, Any]]:
        """Every pull request of a branch, in any state."""
        output = self._run(["gh", "pr", "list", "--repo", f"github.com/{repository}", "--head", branch, "--state", "all", "--json", "number,url,headRefName,headRefOid,headRepository,headRepositoryOwner,isCrossRepository,isDraft,baseRefName,baseRefOid,state"])
        try:
            rows = json.loads(output)
        except ValueError as exc:
            raise Hold("GitHub PR lookup returned no usable response; reconcile before creation") from exc
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise Hold("GitHub PR lookup returned an invalid list")
        return rows

    def find_pull_request(self, repository: str, branch: str) -> dict[str, Any] | None:
        rows = self.pull_requests(repository, branch)
        if len(rows) > 1:
            raise Hold("More than one pull request exists for this candidate branch")
        return rows[0] if rows else None

    def read_pull_request(self, repository: str, number: int) -> dict:
        return json.loads(self._run(["gh", "api", "--hostname", "github.com", f"repos/{repository}/pulls/{number}"]))

    def create_pull_request(self, repository: str, branch: str, base: str, title: str, body: str) -> dict[str, Any]:
        created_url = self._run(["gh", "pr", "create", "--repo", f"github.com/{repository}", "--head", branch, "--base", base, "--title", title, "--body-file", "-", "--draft"], stdin=body)
        pr = self.find_pull_request(repository, branch)
        if pr is None:
            raise Hold("GitHub reported PR creation but readback found no PR; resume to reconcile")
        if pr.get("url") != created_url:
            raise Hold("GitHub PR creation and readback identify different URLs; coordinator must reconcile")
        return pr

    def push(self, remote: str, branch: str, repository_root: Path, expected_head: str) -> None:
        # Keep the named source ref at its authorized object through Git's
        # refspec resolution. A verify-only transaction aborts on EOF/crash.
        with subprocess.Popen(["git", "update-ref", "--stdin"], cwd=repository_root, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as transaction:
            transaction.stdin.write(f"start\nverify refs/heads/{branch} {expected_head}\nprepare\n")
            transaction.stdin.flush()
            if transaction.stdout.readline().strip() != "start: ok" or transaction.stdout.readline().strip() != "prepare: ok":
                raise Hold("Cannot pin the local task branch at its authorized head; reconcile before pushing")
            self._run(["git", "push", "--set-upstream", "--no-follow-tags", "--recurse-submodules=no",
                       "--", remote, f"{branch}:refs/heads/{branch}"], cwd=repository_root)

    def verify_branch(self, root: Path, record: dict, *, published: bool, earlier: str | None = None) -> None:
        """Check the local candidate and its remote branch, which may still end at the named earlier commit."""
        branch, remote = record["branch"], record["remote"]
        _check_remote(root, remote, record["repository"])
        _check_upstream(root, remote, branch, required=published)
        if _git(root, "branch", "--show-current") != branch or _git(root, "rev-parse", "HEAD") != record["head"]:
            raise Hold("Local branch or candidate head moved; refresh the scoped authorization")
        if published and _git(root, "rev-parse", "--verify", "@{upstream}^{commit}") != record["head"]:
            raise Hold("Same-name upstream does not resolve to the authorized candidate")
        remote_head = self.remote_head(root, record)
        if remote_head != record["head"] and (published or remote_head not in (None, earlier)):
            raise Hold("Remote branch is missing or points to a different candidate head")

    def remote_head(self, root: Path, record: dict) -> str | None:
        branch, remote = record["branch"], record["remote"]
        _check_remote(root, remote, record["repository"])
        refs = self._run(["git", "ls-remote", "--symref", remote, "HEAD", f"refs/heads/{branch}"], cwd=root)
        refs_by_name = {}
        default = None
        for line in refs.splitlines():
            value, name = line.split("\t")
            if name == "HEAD" and value.startswith("ref: "):
                default = value.removeprefix("ref: ")
            else:
                refs_by_name[name] = value
        if not default or default == f"refs/heads/{branch}":
            raise Hold("Cannot publish to a default branch or a remote with unknown default branch")
        return refs_by_name.get(f"refs/heads/{branch}")

    def default_branch(self, root: Path, remote: str) -> str:
        first = self._run(["git", "ls-remote", "--symref", remote, "HEAD"], cwd=root).split("\t")[0]
        if not first.startswith("ref: refs/heads/"):
            raise Hold("The remote names no default branch")
        return first.removeprefix("ref: refs/heads/")

    def published_branch_attached(self, root: Path, record: dict) -> bool:
        branch, remote = record["branch"], record["remote"]
        if not _check_upstream(root, remote, branch, required=False):
            return False
        tracking_ref = f"refs/remotes/{remote}/{branch}"
        return _git(root, "for-each-ref", "--format=%(refname) %(objectname)", tracking_ref) == f"{tracking_ref} {record['head']}"

    def attach_published_branch(self, root: Path, record: dict) -> None:
        self.verify_branch(root, record, published=False)
        branch, remote = record["branch"], record["remote"]
        if self.remote_head(root, record) != record["head"]:
            raise Hold("Cannot attach the local branch to a different remote revision")
        tracking_ref = f"refs/remotes/{remote}/{branch}"
        self._run(["git", "fetch", "--no-tags", "--no-recurse-submodules", "--refmap=", "--",
                   remote, f"refs/heads/{branch}:{tracking_ref}"], cwd=root)
        if _git(root, "rev-parse", tracking_ref) != record["head"]:
            raise Hold("Remote branch moved while attaching the replacement checkout")
        _git(root, "branch", f"--set-upstream-to={tracking_ref}", "--", branch)
        self.verify_branch(root, record, published=True)

    def pull_request_for_merge(self, repository: str, number: int) -> dict:
        return json.loads(self._run([
            "gh", "pr", "view", str(number), "--repo", f"github.com/{repository}", "--json",
            "number,url,headRefName,headRefOid,headRepository,headRepositoryOwner,isCrossRepository,"
            "isDraft,baseRefName,baseRefOid,state,mergeCommit,mergedAt",
        ]))

    def required_checks_passed(self, repository: str, number: int, required: list[str]) -> bool:
        checks = json.loads(self._run(["gh", "pr", "checks", str(number), "--repo",
                                      f"github.com/{repository}", "--json", "name,bucket"]))
        selected = set(required)
        return (bool(selected) and selected <= {check["name"] for check in checks}
                and all(check["bucket"] == "pass" or
                        (check["name"] not in selected and check["bucket"] == "skipping") for check in checks))

    def merge_parents(self, repository: str, merge_head: str) -> list[str]:
        result = json.loads(self._run(["gh", "api", "--hostname", "github.com",
                                      f"repos/{repository}/git/commits/{merge_head}"]))
        if result.get("sha") != merge_head:
            raise Hold("GitHub commit readback differs from the reported merge commit")
        return [parent["sha"] for parent in result["parents"]]

    def target_contains(self, repository: str, revision: str, target: str) -> bool:
        if revision == target:
            return True
        result = json.loads(self._run(["gh", "api", "--hostname", "github.com",
                                      f"repos/{repository}/compare/{revision}...{target}"]))
        return result.get("status") in {"ahead", "identical"} and result["merge_base_commit"]["sha"] == revision

    def current_base(self, repository: str, base: str) -> str:
        value = json.loads(self._run(["gh", "api", "--hostname", "github.com", f"repos/{repository}/git/ref/heads/{quote(base, safe='')}"]))
        try:
            return value["object"]["sha"]
        except (KeyError, TypeError) as exc:
            raise Hold("GitHub returned no current base revision") from exc


class WorkChordClient:
    """REST client pinned to the live 1.11-compatible worker contract."""

    def __init__(self, origin: str, key: str, *, client: httpx.Client | None = None):
        self.origin = _endpoint(origin, os.environ.get("WORKCHORD_API_PREFIX"))
        self.client = client or httpx.Client(timeout=20)
        self.client.headers.update({"X-Agent-API-Key": key})

    def get(self, path: str) -> Any:
        try:
            response = self.client.get(self.origin + path)
        except httpx.TransportError as exc:
            reason = "timeout" if isinstance(exc, httpx.TimeoutException) else "transport error"
            raise WorkChordReadUnavailable(f"WorkChord read failed ({reason}) at {path}") from exc
        if not response.is_success:
            message = f"WorkChord read failed ({response.status_code}) at {path}"
            if response.is_server_error or response.status_code in {408, 429}:
                raise WorkChordReadUnavailable(message)
            raise Hold(message)
        return response.json()

    def capabilities(self, *, required_features=None, required_scopes=None) -> dict[str, Any]:
        value = self.get("/agent/capabilities")
        scopes = set(value.get("scopes", []))
        features = set(value.get("features", []))
        needed_scopes = required_scopes or {"work:execute", "assignments:read"}
        needed_features = required_features or {
            "atomic-begin-submit", "fenced-claims", "complete-task-context", "canonical-task-brief-v1", "work-delivery-links-v1",
        }
        actor = value.get("actor") or {}
        if value.get("api_contract") != "workchord-agent/v1" or not actor.get("id"):
            raise Hold("Live WorkChord API contract or authenticated actor identity is unsupported")
        if (actor.get("enabled") is not True or actor.get("lifecycle_state") != "active"
                or actor.get("role") != "worker" or actor.get("work_policy") != "assigned_only"
                or actor.get("max_parallel_work") != 1):
            raise Hold("WorkChord identity must be an active assigned worker with one execution slot")
        if not needed_scopes.issubset(scopes) or not needed_features.issubset(features):
            raise Hold("Live WorkChord capabilities do not grant the required assigned-work operations")
        return value

    def submit(self, payload: dict[str, Any], key: str) -> dict[str, Any]:
        response = self.client.post(self.origin + "/agent/me/work/submit", json=payload, headers={"Idempotency-Key": key})
        if response.is_server_error:
            response.raise_for_status()
        if not response.is_success:
            raise Hold(f"WorkChord submission refused ({response.status_code}); refresh the fence and reconcile before retrying")
        return response.json()

    def renew(self, payload: dict[str, Any], key: str) -> dict[str, Any]:
        response = self.client.post(self.origin + "/agent/me/work/renew", json=payload, headers={"Idempotency-Key": key})
        if response.is_server_error:
            response.raise_for_status()
        if not response.is_success:
            raise Hold(f"WorkChord renewal refused ({response.status_code}); reconcile current worker ownership")
        return response.json()

    def worker_assignments(self, task_id, *, observe_task_version=None):
        assignments = self.get(f"/agent/assignments?task_id={task_id}")
        if observe_task_version is not None:
            for row in assignments:
                observe_task_version(row.get("task_id"), row.get("task_version"))
        return assignments

    def worker_claims(self, *, observe_task_version=None):
        value = self.get("/agent/me/claims")
        claims = value if isinstance(value, list) else value.get("claims", [])
        if observe_task_version is not None:
            for claim in claims:
                observe_task_version(claim.get("task_id"), claim.get("version"))
        return claims

    def readback(self, record: dict[str, Any], expected: dict[str, Any], receipt: dict[str, Any], *,
                 observe_task_version: Callable[[int | str | None, int | None], None] | None = None) -> dict[str, Any]:
        task_id = record["task_id"]
        assignment_id = record["assignment_id"]
        run_id = record["run_id"]
        # Submit returns the authoritative atomic receipt, including the task's
        # exact progress shape. Fulfilled assignments cannot read task context;
        # reconcile worker-visible postconditions using their own scoped routes.
        task = receipt.get("task") or {}
        receipt_assignment = receipt.get("assignment") or {}
        receipt_run = receipt.get("run") or {}
        if task.get("id") != task_id or task.get("status") != "resolved":
            raise Hold("WorkChord submission receipt does not confirm the submitted task as Implemented/resolved")
        if task.get("project_id") != record["project_id"] or task.get("iteration_id") != record["iteration_id"]:
            raise Hold("Submission receipt project or iteration differs from the authorized destination")
        if receipt_assignment.get("id") != assignment_id or receipt_assignment.get("task_id") != task_id or receipt_assignment.get("state") != "fulfilled":
            raise Hold("WorkChord submission receipt does not confirm the assignment as fulfilled")
        if receipt_run.get("id") != run_id or receipt_run.get("task_id") != task_id or receipt_run.get("assignment_id") != assignment_id or receipt_run.get("status") not in {"succeeded", "completed"}:
            raise Hold("WorkChord submission receipt does not confirm the worker run as complete")
        assignments = self.worker_assignments(task_id, observe_task_version=observe_task_version)
        assignment = next((item for item in assignments if item.get("id") == assignment_id), None)
        if assignment is None:
            raise Hold("Worker-visible assignment readback did not return the submitted assignment")
        claims = self.worker_claims(observe_task_version=observe_task_version)
        runs = self.get(_WORKER_RUNS_PATH)
        run = next((item for item in runs if item.get("id") == run_id), None)
        task_record = task
        persisted_links = {item.get("url") for item in task_record.get("external_links", []) if isinstance(item, dict)}
        required_links = {expected.get("pr_url"), expected.get("branch_url"), *expected.get("commit_urls", [])}
        required_links.discard(None)
        if not required_links.issubset(persisted_links):
            raise Hold("WorkChord task readback is missing visible PR, branch, or commit links")
        brief = task_record.get("brief") or {}
        live_criteria = {item.get("id"): item.get("revision") for item in brief.get("acceptance_criteria", [])}
        if set(live_criteria) != {item.get("criterion_id") for item in expected.get("criterion_progress", [])}:
            raise Hold("WorkChord live brief criteria differ from the submitted criterion set")
        if any(live_criteria.get(item.get("criterion_id")) != item.get("criterion_revision") or item.get("state") != "completed" or not str(item.get("evidence", "")).strip() for item in expected.get("criterion_progress", [])):
            raise Hold("Submission criterion evidence is incomplete or uses an obsolete brief revision")
        persisted_progress = task_record.get("progress") or {}
        expected_criteria = expected.get("criterion_progress", [])
        persisted_criteria = persisted_progress.get("criteria", [])
        if persisted_criteria != expected_criteria:
            raise Hold("WorkChord task readback is missing or differs from submitted criterion evidence")
        if set(expected.get("artifact_links", [])) != set(persisted_progress.get("artifacts", [])):
            raise Hold("WorkChord task readback artifact list differs from the visible submission links")
        if assignment.get("id") != assignment_id or assignment.get("task_id") != task_id or assignment.get("state") != "fulfilled":
            raise Hold("WorkChord readback does not show the submitted assignment as fulfilled")
        if run is None or run.get("id") != run_id or run.get("task_id") != task_id or run.get("assignment_id") != assignment_id or run.get("status") not in {"succeeded", "completed"}:
            raise Hold("WorkChord readback does not show the submitted run as complete")
        if run.get("pr_url") != expected.get("pr_url") or run.get("commit_url") != expected.get("commit_url"):
            raise Hold("WorkChord run readback links a different PR or candidate commit")
        if run.get("summary") != expected.get("summary"):
            raise Hold("WorkChord run readback summary differs from the exact submission")
        if expected.get("artifact_links") != run.get("artifact_links"):
            raise Hold("WorkChord run readback is missing visible artifact links")
        # A newer generation belongs to a separate assignment. The
        # coordinator determines the current canonical state independently.
        if any(str(item.get("task_id")) == str(task_id)
               and _claim_may_cover_generation(item, receipt_run.get("claim_generation")) for item in claims):
            raise Hold("WorkChord has not confirmed release of the submitted claim generation")
        for row in (receipt_assignment, receipt_run, assignment, run):
            if row.get("actor_id") != record["actor_id"]:
                raise Hold("Worker readback actor differs from the authorized worker")
        for key in ("pr_url", "commit_url", "summary", "artifact_links", "claim_generation"):
            if receipt_run.get(key) != run.get(key):
                raise Hold("Worker run differs from its atomic submission receipt")
        return {"task": task, "assignment": assignment, "run": run}

    def confirm_current_fence(self, fence: dict[str, Any]) -> None:
        context = self.get(f"/agent/tasks/{fence['task_id']}/context?assignment_id={fence['assignment_id']}")
        task = context.get("task", {})
        assignment = context.get("assignment") or {}
        claims = self.worker_claims()
        matching = next((item for item in claims if str(item.get("task_id")) == str(fence["task_id"])), None)
        if task.get("id") != fence["task_id"] or task.get("version") != fence["expected_task_version"] or task.get("status") != "active":
            raise Hold("Task version or state moved; refresh assigned context before publication submission")
        if assignment.get("id") != fence["assignment_id"] or assignment.get("state") != "accepted":
            raise Hold("Worker assignment is no longer current; ask WorkChord for recovery guidance")
        expiry = (matching or {}).get("claim_expires_at")
        if not expiry:
            raise Hold("Worker claim has no expiry; refresh WorkChord ownership before publication")
        try:
            expires_at = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
        except (AttributeError, ValueError) as exc:
            raise Hold("Worker claim expiry is invalid; refresh WorkChord ownership") from exc
        if expires_at.tzinfo is None or expires_at <= datetime.now(timezone.utc):
            raise Hold("Worker claim lease expired; refresh WorkChord ownership before provider mutation")
        if not matching or matching.get("claim_id") != fence["claim_id"] or matching.get("claim_generation") != fence["claim_generation"] or matching.get("version") != fence["expected_task_version"]:
            raise Hold("Worker claim fence is stale or absent; refresh WorkChord ownership before submitting")

        runs = self.get("/agent/me/runs?limit=100")
        if not any(row.get("id") == fence["run_id"] and row.get("task_id") == fence["task_id"]
                   and row.get("assignment_id") == fence["assignment_id"] and row.get("status") == "running"
                   and row.get("claim_generation") == fence["claim_generation"] for row in runs):
            raise Hold("Worker run differs from the active fenced assignment")

    def validate_live_brief(self, task_id: int, assignment_id: int, progress: list[dict[str, Any]], *,
                            observe_task_version: Callable[[int | str | None, int | None], None] | None = None) -> dict:
        """Check the criteria against the assigned context, and return that context."""
        context = self.get(f"/agent/tasks/{task_id}/context?assignment_id={assignment_id}")
        task = context.get("task") or {}
        if observe_task_version is not None:
            observe_task_version(task.get("id"), task.get("version"))
            assignment = context.get("assignment") or {}
            observe_task_version(assignment.get("task_id"), assignment.get("task_version"))
        if task.get("id") != task_id or not isinstance(task.get("brief"), dict):
            raise Hold("WorkChord did not return the authoritative typed task brief")
        live = {item.get("id"): item.get("revision") for item in task["brief"].get("acceptance_criteria", [])}
        supplied = {item.get("criterion_id"): item.get("criterion_revision") for item in progress}
        if not live or supplied != live:
            raise Hold("Submission criteria or revisions differ from the live WorkChord brief")
        if any(item.get("state") != "completed" or not str(item.get("evidence", "")).strip() for item in progress):
            raise Hold("Every live acceptance criterion needs completed state and durable evidence")
        return context

    def validate_live_destination(self, task_id: int, assignment_id: int, project_id: int, iteration_id: int) -> None:
        context = self.get(f"/agent/tasks/{task_id}/context?assignment_id={assignment_id}")
        task = context.get("task", {})
        if task.get("project_id") != project_id or task.get("iteration_id") != iteration_id:
            raise Hold("Live WorkChord task project or iteration differs from authorized destination")

class CoordinatorReadbackClient:
    """Separate admin-scoped canonical task read; never constructed by worker flow."""

    def __init__(self, origin: str, key: str):
        self.origin = _endpoint(origin, os.environ.get("WORKCHORD_API_PREFIX"))
        self.client = httpx.Client(headers={"X-Admin-API-Key": key}, timeout=20)

    def task(self, task_id: int) -> dict[str, Any]:
        return self._read(f"tasks/{task_id}")

    def timeline(self, task_id: int) -> list[dict[str, Any]]:
        """The task's whole history, oldest first, however long it has grown."""
        items = []
        # The server pages newest first and refuses to return a long history in one response.
        for page in self._pages(f"tasks/{task_id}/timeline/page", {"limit": 100}, "timeline"):
            if page["task_id"] != task_id:
                raise Hold("Coordinator timeline identifies a different task")
            items.extend({key: value for key, value in item.items() if key != "event_key"} for item in page["items"])
        return items[::-1]

    def verification_assignments(self, task_id: int) -> list[dict[str, Any]]:
        """Every verification assignment the server recorded for this task."""
        return self.assignments(task_id, "verification")

    def assignments(self, task_id: int, purpose: str) -> list[dict[str, Any]]:
        pages = self._pages("agent/assignments/page", {"task_id": task_id, "purpose": purpose}, "assignment")
        return [row for page in pages for row in page["items"]]

    def _pages(self, path, params, subject):
        while True:
            page = self._read(path, params=params)
            yield page
            cursor = page["next_cursor"]
            if not page["has_more"]:
                return
            if not cursor or cursor == params.get("cursor"):
                raise Hold(f"Coordinator {subject} read did not advance; verify with WorkChord PM")
            params = {**params, "cursor": cursor}

    def _read(self, path, params=None):
        response = self.client.get(f"{self.origin}/{path}", params=params)
        if not response.is_success:
            raise Hold(f"Coordinator canonical task read failed ({response.status_code}); verify with WorkChord PM")
        return response.json()


def coordinator_readback(journal: Path, *, client: CoordinatorReadbackClient | None = None) -> int:
    """Verify present canonical task state using a distinct coordinator credential."""
    with _journal_lock(journal), ExitStack() as resources:
        return _coordinator_readback(journal, client, resources)


def coordinator_client(record, client, resources):
    """The coordinator's separate admin-scoped reader for the journaled instance."""
    if client is None:
        origin = os.environ.get("WORKCHORD_BASE_URL")
        key = os.environ.get("WORKCHORD_ADMIN_API_KEY")
        if not origin or not key:
            raise Hold("Set WORKCHORD_BASE_URL and WORKCHORD_ADMIN_API_KEY in the coordinator process")
        client = CoordinatorReadbackClient(origin, key)
        resources.callback(client.client.close)
    if client.origin != _endpoint(record["instance"]):
        raise Hold("Coordinator endpoint differs from the journaled WorkChord instance")
    return client


def _coordinator_readback(journal, client, resources, *, record=None, read_only=False):
    record = _load(journal) if record is None else record
    receipt = record.get("submission_readback") or {}
    submitted_task = receipt.get("task") or {}
    if record.get("schema_version") != 2 or record.get("stage") not in SUBMITTED or not submitted_task:
        raise Hold("Coordinator readback requires the confirmed worker submission receipt")
    client = coordinator_client(record, client, resources)
    task = client.task(record["task_id"])
    supervisor = record.get("supervisor")
    previous = record.get("coordinator_readback")
    if isinstance(previous, dict):
        _observe_task_version(record, record["task_id"], previous.get("version"))
    _observe_task_version(record, task.get("id"), task.get("version"))
    try:
        if supervisor is not None and task.get("status") == "closed":
            from app.cli.iteration_supervisor import record_acceptance
            record_acceptance(record, _accepted_observation(record, task))
            if not read_only:
                _write_atomic(journal, record)
            return 0
        events = _coordinator_revision_events(record, task, lambda: client.timeline(record["task_id"]))
        if events and client.task(record["task_id"])["version"] != task["version"]:
            raise Hold("Task advanced during coordinator timeline readback; retry readback")
    except Hold as exc:
        hold = repeated(Hold, exc, before="Coordinator must reconcile rework or stale state: ")
        record["stage"] = STALE
        version = task.get("version") if task.get("id") == record["task_id"] else None
        record["coordinator_readback"] = {"required": True, "status": task.get("status"), "version": version}
        if supervisor is not None:
            supervisor.update(next_owner={"role": "coordinator", "actor_id": None}, blocked=hold.journal_text)
        if not read_only:
            _write_atomic(journal, record)
        raise hold from exc
    record["stage"] = VERIFIED
    record["coordinator_readback"] = {"required": False, "observed_at": datetime.now(timezone.utc).isoformat(),
                                      "status": "resolved", "version": task["version"],
                                      "task": task}
    if events:
        record["coordinator_readback"]["provider_revision_events"] = events
    if supervisor is not None:
        supervisor["blocked"] = None
    if not read_only:
        _write_atomic(journal, record)
    return 0


def _coordinator_revision_events(record, task, read_timeline):
    original = record["submission_readback"]["task"]
    if not _matches_submitted_evidence(record, task) or type(original.get("version")) is not int:
        raise Hold("Current task or evidence differs from the submitted candidate")
    if type(task.get("version")) is not int or task["version"] < original["version"]:
        raise Hold("Canonical task version predates submission or is missing")
    if task["version"] == original["version"]:
        return []
    links = [row for row in task["external_links"] if row["url"] == record["pr"]["url"]]
    if len(links) != 1:
        raise Hold("Canonical task does not identify the submitted PR")
    facts = links[0].get("metadata_json") or {}
    if (links[0].get("provider") != "github" or facts.get("github_type") != "pull_request"
            or facts.get("observation_source") not in {"refresh", "webhook"} or facts.get("status_refresh_error")
            or facts.get("head_sha") != record["head"] or facts.get("head_ref") != record["branch"]
            or facts.get("base_ref") != record["base"] or facts.get("number") != record["pr"]["number"]
            or (facts.get("repo_full_name") or "").casefold() != record["repository"].casefold()):
        raise Hold("Canonical provider observation differs from the submitted repository, target or head")
    return _provider_revision_events(record, task, read_timeline())


# Fields written by the GitHub refresh and webhook services. Other link
# metadata can carry submission evidence and must survive a provider revision.
_PR_OBSERVATION_FIELDS = {
    "github_state", "draft", "mergeable", "mergeable_state", "head_sha", "head_ref", "base_ref",
    "merged", "merge_commit_sha", "merged_at", "closed_at", "github_updated_at", "status_refreshed_at",
    "observed_at", "observation_source", "status_refresh_error", "status_refresh_error_code", "checks_state",
    "checks_total",
    "checks_sha", "checks_error", "webhook_delivery_id", "webhook_action", "webhook_sender", "webhook_received_at",
}


def _links_by_id(rows):
    links = {}
    for row in rows:
        link_id = row["id"]
        # A task response can include one synthetic legacy link without a database ID.
        legacy = link_id is None and row.get("is_legacy") is True
        if type(link_id) is not int and not legacy:
            raise Hold("WorkChord external link has an invalid ID")
        if link_id in links:
            raise Hold("WorkChord external link IDs are ambiguous")
        links[link_id] = row
    return links


def _link_evidence(row, observed_ids):
    if row["id"] not in observed_ids:
        return row
    evidence = {key: value for key, value in row.items() if key not in {"title", "status", "updated_at"}}
    evidence["metadata_json"] = {key: value for key, value in row["metadata_json"].items()
                                 if key not in _PR_OBSERVATION_FIELDS}
    return evidence


def _observed_link_ids(event):
    change = event["payload"]
    details = change["details"]
    if (event["actor_type"] != "system" or change["context_kind"] != "external_link"
            or change["action"] not in {"github_status_refresh", "github_webhook_update"}):
        raise Hold("WorkChord attributes an intervening revision to a different change")
    if "external_link_ids" in details:
        if change["action"] != "github_status_refresh" or "external_link_id" in details:
            raise Hold("Only a batch refresh can identify multiple PR links")
        ids = details["external_link_ids"]
    else:
        ids = [details.get("external_link_id")]
    if not isinstance(ids, list) or not ids or any(type(link_id) is not int for link_id in ids):
        raise Hold("WorkChord provider revision lacks valid PR link IDs")
    observed = set(ids)
    if len(observed) != len(ids):
        raise Hold("WorkChord provider revision repeats a PR link ID")
    return observed


def _provider_revision_events(record, task, timeline):
    """Attribute each version to observations of submitted links that include the current PR."""
    original = record["submission_readback"]["task"]
    submitted = _links_by_id(original["external_links"])
    current = _links_by_id(task["external_links"])
    if current.keys() != submitted.keys():
        raise Hold("WorkChord external link identities differ from submission")
    pr_ids = {link_id for link_id, row in submitted.items() if link_id is not None and row["provider"] == "github"
              and row["metadata_json"].get("github_type") == "pull_request"}
    candidates = [link_id for link_id, row in submitted.items() if row["url"] == record["pr"]["url"]]
    if len(candidates) != 1 or candidates[0] not in pr_ids:
        raise Hold("WorkChord does not identify the submitted PR link")
    candidate_id = candidates[0]
    observed_ids = set()
    events = []
    for event in timeline:
        if event["item_type"] != "task_event" or event["title"] != "task_context_changed":
            continue
        change = event["payload"]
        version = change["version"]
        if not original["version"] < version <= task["version"]:
            continue
        ids = _observed_link_ids(event)
        if candidate_id not in ids or not ids <= pr_ids:
            raise Hold("WorkChord attributes an intervening revision to a different PR")
        observed_ids.update(ids)
        events.append(event)
    events.sort(key=lambda event: event["payload"]["version"])
    if (len(events) != task["version"] - original["version"]
            or any(event["payload"]["version"] != original["version"] + i for i, event in enumerate(events, 1))):
        raise Hold("Task history does not attribute every version since submission to this PR")
    for link_id, row in submitted.items():
        if _link_evidence(row, observed_ids) != _link_evidence(current[link_id], observed_ids):
            raise Hold("WorkChord link identity or evidence differs from submission")
    return events


def _accepted_observation(record, task):
    """Confirm that the closed task is the reviewer's acceptance of this exact merged candidate."""
    if (not _matches_submitted_evidence(record, task, status="closed") or task.get("is_accepted") is not True
            or not task.get("accepted_at")):
        raise Hold("The closed task is not an acceptance of the submitted candidate")
    facts = [row.get("metadata_json") or {} for row in task["external_links"] if row["url"] == record["pr"]["url"]]
    if (len(facts) != 1 or facts[0].get("merged") is not True or facts[0].get("head_sha") != record["head"]
            or facts[0].get("base_ref") != record["base"]
            or (facts[0].get("repo_full_name") or "").casefold() != record["repository"].casefold()
            or not re.fullmatch("[0-9a-f]{40}", facts[0].get("merge_commit_sha") or "")):
        raise Hold("The accepted task does not record this candidate's merge")
    return {"task_version": task["version"], "accepted_at": task["accepted_at"], "head": record["head"],
            "merge_head": facts[0]["merge_commit_sha"], **{key: task[key] for key in ("brief_revision", "artifact_revision")}}


def _matches_submitted_evidence(record, task, *, status="resolved"):
    """Compare a canonical task observation with this journal's submission."""
    if not record.get("submission_readback"):
        return False
    submitted_task = record["submission_readback"]["task"]
    expected = _submission_payload(record)
    required_urls = {record["pr"]["url"], f"https://github.com/{record['repository']}/tree/{record['branch']}",
                     f"https://github.com/{record['repository']}/commit/{record['head']}", *expected["commit_urls"]}
    actual_urls = {item["url"] for item in task.get("external_links", [])}
    identities = {"id": record["task_id"], "project_id": record["project_id"], "iteration_id": record["iteration_id"]}
    submitted_criteria = expected["criterion_progress"]
    criterion_versions = {item["criterion_id"]: item["criterion_revision"] for item in submitted_criteria}
    live_criteria = (task.get("brief") or {}).get("acceptance_criteria", [])
    progress = task.get("progress") or {}
    observed_version = record.get("supervisor", {}).get("fence", {}).get("observed_task_version")
    version = task.get("version")
    return (
        all(task.get(key) == submitted_task.get(key) == value for key, value in identities.items())
        and task.get("status") == status and task.get("displayed_state") in (None, status)
        and task.get("claimed_by") is None and task.get("claim_expires_at") is None
        and all(task.get(key) == submitted_task.get(key) for key in (
            "title", "description", "owner_profile_id", "parent_id", "milestone_id", "dependencies"))
        and all(key in submitted_task and task.get(key) == submitted_task[key]
                for key in ("brief", "brief_revision", "artifact_revision", "progress"))
        and (observed_version is None or type(version) is int and version >= observed_version)
        and bool(submitted_criteria) and len(live_criteria) == len(submitted_criteria) == len(criterion_versions)
        and criterion_versions == {item["id"]: item["revision"] for item in live_criteria}
        and progress.get("criteria") == submitted_criteria
        and progress.get("artifacts") == expected["artifact_links"] and required_urls <= actual_urls
    )


def _verified_observation(record):
    observation = record.get("coordinator_readback")
    try:
        if (isinstance(observation, dict) and observation["required"] is False
                and observation["status"] == "resolved"
                and observation["version"] == observation["task"]["version"]
                and datetime.fromisoformat(observation["observed_at"]).tzinfo is not None):
            _coordinator_revision_events(record, observation["task"], lambda: observation["provider_revision_events"])
            return observation
    except (Hold, KeyError, TypeError, ValueError, AttributeError):
        pass
    raise Hold("Verified journal lacks a matching coordinator observation; run coordinator readback for this submission")


def validate_provider_candidate(pr: dict[str, Any], record: dict[str, Any]) -> None:
    _validate_provider_candidate(pr, record, mode="draft")


def _validate_provider_candidate(pr: dict[str, Any], record: dict[str, Any], *, mode: str) -> None:
    expected = (record["branch"], record["base"], record["head"])
    actual = (pr.get("headRefName"), pr.get("baseRefName"), pr.get("headRefOid"))
    if actual != expected:
        raise Hold(f"Existing PR does not match intended branch/base/head: expected {expected}, got {actual}")
    if pr.get("state") != ("MERGED" if mode == "merged" else "OPEN"):
        raise Hold("The matching pull request is closed; manual recovery is required")
    head_repo = pr.get("headRepository") or {}
    repository = record["repository"].lower()
    head_identity = head_repo.get("nameWithOwner") or f"{pr.get('headRepositoryOwner', {}).get('login', '')}/{head_repo.get('name', '')}"
    if head_identity.lower() != repository:
        raise Hold("Existing PR head repository differs from the authorized repository")
    if pr.get("isCrossRepository") is not False:
        raise Hold("Existing PR is cross-repository; authorized same-repository candidate required")
    if mode != "either" and pr.get("isDraft") is not (mode == "draft"):
        raise Hold(f"Pull request does not have the required {mode} state")
    number = pr.get("number")
    if (type(number) is not int or number < 1
            or pr.get("url", "").lower() != f"https://github.com/{repository}/pull/{number}"):
        raise Hold("Existing PR URL or number differs from the authorized repository")
    if mode != "merged" and pr.get("baseRefOid") != record.get("base_head"):
        raise Hold("Existing PR base revision differs from the authorized base head")


def _git(repo: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise Hold(f"Git inspection failed: {exc}", journal_text=f"Git inspection failed ({journal_text(exc)}); check the "
                   "checkout on the host that ran the command") from exc


def _check_remote(root: Path, remote: str, repository: str) -> None:
    if not re.fullmatch(r"[a-zA-Z0-9_][\w.-]*", remote) or remote not in _git(root, "remote").splitlines():
        raise Hold("Select a configured Git remote by name")
    for direction in ([], ["--push"]):
        urls = _git(root, "remote", "get-url", *direction, "--all", remote).splitlines()
        pattern = r"(?:git@github\.com:|ssh://git@github\.com/|https://github\.com/)" + re.escape(repository) + r"(?:\.git)?/?"
        if len(urls) != 1 or not re.fullmatch(pattern, urls[0], re.IGNORECASE):
            raise Hold("Every effective Git push destination and fetch URL must identify a single authorized GitHub repository")
    if _git(root, "config", "--type=bool", "--default=false", "--get", f"remote.{remote}.mirror") != "false":
        raise Hold("A mirror remote cannot publish one scoped branch")


def _config_values(root: Path, key: str) -> list[str]:
    result = subprocess.run(["git", "config", "--get-all", key], cwd=root, text=True, capture_output=True, timeout=15)
    if result.returncode not in (0, 1):
        raise Hold("Cannot verify local branch configuration")
    return result.stdout.splitlines()


def _check_upstream(root: Path, remote: str, branch: str, *, required: bool) -> bool:
    ref = f"refs/heads/{branch}"
    tracking = _git(root, "for-each-ref", "--format=%(upstream)", ref)
    configured = _config_values(root, f"branch.{branch}.remote"), _config_values(root, f"branch.{branch}.merge")
    if not required and not tracking and configured == ([], []):
        # Check how this remote's actual fetch refspec would map the new
        # upstream before letting Git change the destination or local config.
        tracking = _git(root, "-c", f"branch.{branch}.remote={remote}", "-c", f"branch.{branch}.merge={ref}",
                        "for-each-ref", "--format=%(upstream)", ref)
        if tracking != f"refs/remotes/{remote}/{branch}":
            raise Hold("Selected remote cannot establish the required same-name upstream")
        return False
    if tracking != f"refs/remotes/{remote}/{branch}" or configured != ([remote], [ref]):
        raise Hold("Expected the selected remote and exact same-name upstream; reconcile branch tracking")
    return True


def _endpoint(origin: str, prefix: str | None = None) -> str:
    url = httpx.URL(origin)
    if (url.scheme not in ("https", "http") or not url.host or url.userinfo or url.query or url.fragment
            or (prefix and not re.fullmatch(r"(?:/[A-Za-z0-9_-]+)+/?", prefix))):
        raise Hold("Configure a valid WorkChord HTTP(S) endpoint and API prefix")
    path = url.path.rstrip("/")
    if prefix:
        prefix = prefix.rstrip("/")
        if not path.endswith(prefix):
            path += prefix
    return str(url.copy_with(path=path or "/api")).rstrip("/")


@contextmanager
def _journal_lock(journal: Path):
    """Serialize local worker/coordinator writers; a process exit releases the lock."""
    journal.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(journal) + ".lock", timeout=0)
    try:
        try:
            db.execute("BEGIN EXCLUSIVE")
        except sqlite3.OperationalError as exc:
            raise Hold("Publication journal is busy or unavailable; resume with the same journal") from exc
        yield
    finally:
        db.close()


def publish(args: argparse.Namespace, *, provider: Provider | None = None, workchord: WorkChordClient | None = None) -> int:
    with _journal_lock(args.journal), ExitStack() as resources:
        return _publish(args, provider, workchord, resources)


def _publish(args, provider, workchord, resources):
    binding, fence, payload = _prepare_publication(args)
    root = args.repository_root.resolve()
    provider = provider or GitHubCli(repository_root=root)
    workchord = _worker_client(binding, workchord, resources)
    def check_actor():
        if workchord.capabilities()["actor"]["id"] != binding["actor_id"]:
            raise Hold("Authenticated WorkChord actor differs from the authorized worker")

    check_actor()
    return _publish_candidate(args, provider, workchord, root, binding, fence, payload, check_actor)


def _worker_client(binding, workchord, resources):
    if workchord is None:
        origin, key = os.getenv("WORKCHORD_BASE_URL"), os.getenv("AGENT_API_KEY")
        if not origin or not key:
            raise Hold("Set WORKCHORD_BASE_URL and AGENT_API_KEY in the worker process")
        workchord = WorkChordClient(origin, key)
        resources.callback(workchord.client.close)
    if binding["instance"] != workchord.origin:
        raise Hold("Configured WorkChord endpoint differs from the authorized instance")
    return workchord


def _prepare_publication(args):
    root = args.repository_root.resolve()
    authorization = _load(args.authorization)
    receipt = _load(args.ci_receipt)
    submission = _load(args.submission)
    candidate = _git(root, "rev-parse", "HEAD")
    branch = _git(root, "branch", "--show-current")
    repository, project, base, remote = (authorization[key] for key in ("repository", "project", "base", "remote"))
    if not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", repository) or repository.split("/")[1] in (".", ".."):
        raise Hold("Specify the authorized GitHub owner/repository")
    if authorization.get("authorized") is not True or authorization.get("branch") != branch or authorization.get("head") != candidate:
        raise Hold("Publication authorization does not cover this exact branch and head")
    if not branch or branch in {base, "main", "master"}:
        raise Hold("Publish from the authorized task branch")
    _check_remote(root, remote, repository)
    _check_upstream(root, remote, branch, required=False)
    _git(root, "check-ref-format", f"refs/heads/{base}")
    base_revision = authorization["base_head"]
    if not re.fullmatch("[0-9a-f]{40}", base_revision) or _git(root, "merge-base", base_revision, candidate) != base_revision:
        raise Hold("Candidate is not based on the authorized base commit")
    contract, checks = project_ci_contract(root, candidate, base_revision)
    if contract != authorization.get("ci_contract_sha256") or sorted(authorization["required_ci_checks"]) != sorted(checks):
        raise Hold("Authorization CI contract or required checks differ from the candidate project's authoritative CI workflow")
    ci_digest = validate_ci_receipt(receipt, candidate, project, checks, contract)
    if authorization.get("ci_receipt_sha256") != ci_digest:
        raise Hold("Authorization does not cover the supplied CI receipt")
    trusted_dir = os.environ.get("WORKCHORD_CI_QUALIFICATION_ROOT")
    qualification = verify_qualification(receipt, authorization, Path(trusted_dir) if trusted_dir else None, root)

    instance = _endpoint(authorization["instance"])
    actor_id = authorization["actor_id"]
    fence = submission["fence"]
    if set(fence) != {"task_id", "assignment_id", "run_id", "claim_id", "claim_generation", "expected_task_version"}:
        raise Hold("Supply the complete current worker fence separately from submission evidence")
    for key in ("task_id", "assignment_id", "run_id"):
        if authorization[key] != fence[key]:
            raise Hold(f"Publication authorization does not cover this {key}")
    if (instance != _endpoint(submission["instance"])
            or any(submission[key] != authorization[key] for key in ("project_id", "iteration_id"))):
        raise Hold("Submission destination differs from publication authorization")
    if not {"git.push", "github.pull_request.create", "workchord.work.submit"} <= set(authorization["allowed_actions"]):
        raise Hold("Publication authorization lacks a scoped Git push, PR create or WorkChord submit action")

    source_payload = submission["payload"]
    if (set(fence) | {"pr_url", "branch_url", "commit_url"}) & set(source_payload):
        raise Hold("Keep runner-owned destination and fence fields separate from submission evidence")
    progress = source_payload["criterion_progress"]
    ids = [item["criterion_id"] for item in progress]
    if (not ids or len(ids) != len(set(ids)) or sorted(ids) != sorted(submission["criterion_ids"])
            or any(item["state"] != "completed" or not item["evidence"].strip() for item in progress)):
        raise Hold("Every live criterion requires one completed result with durable evidence")
    commit_url = f"https://github.com/{repository}/commit/{candidate}"
    payload = _validated_submission({**source_payload, **{k: v for k, v in fence.items() if k != "task_id"},
                                     "commit_url": commit_url, "branch_url": f"https://github.com/{repository}/tree/{branch}"})
    if not payload.get("artifact_links") or not payload["summary"].strip():
        raise Hold("Submission requires visible artifact links and a durable summary")
    if commit_url not in payload["commit_urls"]:
        raise Hold("Submission must link the exact commit in the authorized repository")
    source_payload = {key: payload[key] for key in source_payload}
    submission_key = submission.get("idempotency_key")
    if submission_key is None:
        scope = f"{fence['task_id']}-{fence['run_id']}" if getattr(args, "command", None) == "run" else fence["task_id"]
        submission_key = f"iteration-submit-{scope}-{candidate}"
    try:
        if not isinstance(submission_key, str) or not submission_key.isascii():
            raise ValueError
        validate_idempotency_key(submission_key, required=True)
    except ValueError:
        raise Hold("Supply a printable ASCII Idempotency-Key of 1–255 characters without outer whitespace") from None
    binding = {
        "instance": instance, "repository": repository, "project": project, "project_id": authorization["project_id"],
        "iteration_id": authorization["iteration_id"], "actor_id": actor_id, "task_id": fence["task_id"],
        "assignment_id": fence["assignment_id"], "run_id": fence["run_id"], "fence_sha256": digest(fence),
        "branch": branch, "remote": remote, "base": base, "base_head": base_revision, "head": candidate,
        "authorization_sha256": digest(authorization), "ci_receipt_sha256": ci_digest, "qualification": qualification,
        "submission_key": submission_key,
        "submission_payload": source_payload, "title": args.title, "body": args.body,
    }
    if fence["claim_id"] in json.dumps(binding):
        raise Hold("Keep claim secrets out of durable evidence")
    return binding, fence, payload


def _validated_submission(payload):
    try:
        return AgentWorkSubmit.model_validate(payload).model_dump(mode="json", exclude_unset=True)
    except ValueError:
        # Validation inputs can contain the protected claim token.
        raise Hold("The submission does not satisfy the WorkChord worker submit schema") from None


def _submission_payload(record):
    # Older journals can contain the pre-validation spellings of delivery links.
    payload = record["submission_payload"]
    return {**payload, "artifact_links": AgentWorkSubmit.validate_artifact_links(payload["artifact_links"]),
            "commit_urls": AgentWorkSubmit.validate_commit_urls(payload["commit_urls"])}


def _publish_candidate(args, provider, workchord, root, binding, fence, payload, check_actor):
    candidate, repository, base, branch, remote, base_revision = (
        binding[key] for key in ("head", "repository", "base", "branch", "remote", "base_head")
    )
    progress = binding["submission_payload"]["criterion_progress"]
    journal = args.journal
    if journal.exists():
        record = _load(journal)
        if (record.get("schema_version") != 2 or "supervisor" in record
                or any(record.get(key) != value for key, value in binding.items() if key != "submission_payload")):
            raise Hold("Journal candidate mismatch; reconcile the existing journal and qualification before proceeding")
        saved_payload = record["submission_payload"]
        validated = _validated_submission({**payload, **saved_payload})
        if {key: validated[key] for key in saved_payload} != binding["submission_payload"]:
            raise Hold("Journal candidate mismatch; reconcile the existing journal and qualification before proceeding")
        record["submission_payload"] = binding["submission_payload"]
    elif getattr(args, "command", "publish") == "resume":
        raise Hold("No prior publication journal exists; start with publish")
    else:
        record = {**binding, "schema_version": 2, "stage": "prepared", "pr": None,
                  "created_at": datetime.now(timezone.utc).isoformat()}
        _write_atomic(journal, record)
    if not args.authorize_publication:
        raise Hold(f"Candidate journaled at {journal}; rerun with --authorize-publication after approval")
    stage = record["stage"]
    if stage not in {"prepared", "creating_pr", "pr_confirmed", "submitting", *SUBMITTED}:
        raise Hold("Journal stage is unknown; coordinator reconciliation is required")
    terminal = stage in {"submitting", *SUBMITTED}
    if not terminal:
        workchord.validate_live_brief(fence["task_id"], fence["assignment_id"], progress)
        workchord.validate_live_destination(fence["task_id"], fence["assignment_id"],
                                           record["project_id"], record["iteration_id"])
        workchord.confirm_current_fence(fence)
    if provider.current_base(repository, base) != base_revision:
        raise Hold("Remote base moved since authorization; refresh CI and publication authorization")

    pr = provider.find_pull_request(repository, branch)
    if pr is None:
        if stage != "prepared" or record["pr"] is not None:
            raise Hold("Journaled PR or creation attempt is missing at GitHub; coordinator must reconcile its identity")
        provider.verify_branch(root, record, published=False)
        provider.push(remote, branch, root, candidate)
        provider.verify_branch(root, record, published=True)
        workchord.confirm_current_fence(fence)
        record["stage"] = "creating_pr"
        _write_atomic(journal, record)
        pr = provider.create_pull_request(repository, branch, base, record["title"], record["body"])
    validate_provider_candidate(pr, record)
    if record["pr"] is not None:
        if any(pr[key] != record["pr"][key] for key in ("url", "number")):
            raise Hold("Journaled PR identity differs; coordinator reconciliation is required")
    elif stage not in {"prepared", "creating_pr"}:
        raise Hold("Journal is missing the original PR identity")
    provider.verify_branch(root, record, published=True)
    if not terminal:
        record.update(stage="pr_confirmed", pr=pr)
        _write_atomic(journal, record)
    payload["pr_url"] = pr["url"]
    check_actor()
    if stage == STALE:
        raise Hold(f"{STALE}: coordinator must reconcile the recorded task or evidence drift before retrying")
    if stage == VERIFIED:
        observation = _verified_observation(record)
        try:
            workchord.readback(record, payload, record["submission_readback"])
        except Hold as exc:
            raise Hold(f"{exc}; reconcile worker readback and rerun coordinator readback for current canonical state") from exc
        print(f"{VERIFIED}: canonical task version {observation['version']} observed at {observation['observed_at']}; "
              "worker readback confirmed on resume")
        return 0
    if stage == PENDING:
        workchord.readback(record, payload, record["submission_readback"])
        raise Hold("Durable submission receipt is present; run coordinator readback to verify present canonical task state")
    if not terminal:
        workchord.confirm_current_fence(fence)
    if provider.current_base(repository, base) != base_revision:
        raise Hold("Remote base moved after PR confirmation; refresh CI and publication authorization")
    current_pr = provider.find_pull_request(repository, branch)
    if current_pr is None:
        raise Hold("Confirmed PR disappeared before submission; reconcile the journaled identity")
    validate_provider_candidate(current_pr, record)
    if any(current_pr[key] != pr[key] for key in ("url", "number")):
        raise Hold("PR identity changed before submission; coordinator review is required")
    record["stage"] = "submitting"
    _write_atomic(journal, record)
    # WorkChord atomically checks a live fence or returns the original receipt
    # for an identical request. A lost response always takes this same path.
    result = workchord.submit(payload, record["submission_key"])
    verified = workchord.readback(record, payload, result)
    if fence["claim_id"] in json.dumps([result, verified]):
        raise Hold("Server evidence contains a protected claim token; coordinator reconciliation is required")
    record.update(stage=PENDING, submission_readback=result, verified_readback=verified, coordinator_readback="required")
    _write_atomic(journal, record)
    raise Hold("Durable worker submission is verified; run coordinator readback to verify current canonical task state")


def require_frozen_candidate(args) -> None:
    """Hold unless the checkout is the clean, exact candidate on the current authorized target."""
    target = (args.target_repository, args.target_branch, args.remote)
    if not all(target) or not re.fullmatch(r"[\w.-]+/[\w.-]+", args.target_repository):
        raise Hold("Supply the authorized target repository, branch and remote together")
    _check_remote(args.repository_root, args.remote, args.target_repository)
    _git(args.repository_root, "check-ref-format", "refs/heads/" + args.target_branch)
    if (_git(args.repository_root, "rev-parse", "HEAD") != args.head
            or _git(args.repository_root, "status", "--porcelain", "--untracked-files=all")):
        raise Hold("Freeze the clean exact candidate before qualification")
    if GitHubCli(repository_root=args.repository_root).current_base(*target[:2]) != args.base:
        raise Hold("Authorized target moved; refresh the base before qualification")


def _add_publication_arguments(command, *, required=True):
    command.add_argument("--repository-root", type=Path, default=Path.cwd())
    command.add_argument("--authorization", type=Path, required=required)
    command.add_argument("--ci-receipt", type=Path, required=required)
    command.add_argument("--submission", type=Path, required=required)
    command.add_argument("--journal", type=Path, required=True)
    command.add_argument("--title", required=required)
    command.add_argument("--body", required=required)


def build_parser() -> argparse.ArgumentParser:
    from app.cli import iteration_advisory, iteration_delivery, iteration_dispatch, iteration_limits, iteration_release, iteration_supervisor, iteration_watch, subscription_sources

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    from app.cli import iteration_coordinator
    iteration_coordinator.add_arguments(commands)
    iteration_advisory.add_arguments(commands)
    iteration_dispatch.add_arguments(commands)
    iteration_delivery.add_arguments(commands)
    iteration_release.add_arguments(commands)
    iteration_supervisor.add_arguments(commands)
    iteration_watch.add_arguments(commands)
    iteration_limits.add_arguments(commands)
    subscription_sources.add_arguments(commands)
    for name in ("publish", "resume"):
        command = commands.add_parser(name, help="Prepare or reconcile one exact candidate")
        _add_publication_arguments(command, required=name == "publish")
        if name == "resume":
            iteration_supervisor.add_resume_arguments(command)
        command.add_argument("--authorize-publication", action="store_true", help="Explicitly authorize the scoped Git push and PR creation")
    from app.cli.iteration_hooks import add_hook_arguments
    add_hook_arguments(commands)
    # The hook runner's own files are part of every hook receipt, so its gate and this option stay outside them.
    commands.choices["run-hooks"].add_argument("--advisory", type=Path, help="Advisory journal of this candidate, for the "
                                               "hooks that a profile names in require_advisory")
    contract = commands.add_parser("ci-contract", help="Print the candidate PR policy digest and required jobs")
    contract.add_argument("--repository-root", type=Path, default=Path.cwd())
    contract.add_argument("--base", required=True)
    contract.add_argument("--head", default="HEAD")
    contract.add_argument("--target-repository", help="Check the authorized GitHub target before allocating runners")
    contract.add_argument("--target-branch", help="Authorized branch in --target-repository")
    contract.add_argument("--remote", help="Configured remote for the authorized target")
    contract.add_argument("--advisory", type=Path, help="Hold unless this advisory journal lets the qualification start")
    export = commands.add_parser("ci-export", help="Verify local job runs and write the retained qualification")
    export.add_argument("--repository-root", type=Path, default=Path.cwd())
    export.add_argument("--bundle", type=Path, required=True)
    for arg in ("instance", "repository", "project", "branch", "base", "base-head", "head"):
        export.add_argument(f"--{arg}", required=True)
    export.add_argument("--project-id", type=int, required=True)
    readback = commands.add_parser("coordinator-readback", help="Verify current canonical task state with coordinator credentials")
    readback.add_argument("--journal", type=Path, required=True)
    doctor = commands.add_parser("doctor", help="inspect repository, live WorkChord and host profiles")
    add_doctor_arguments(doctor)
    review = commands.add_parser(
        "review", help="Record or resume independent review of a submitted PR",
        description="Run in the assigned reviewer's process with WORKCHORD_BASE_URL, AGENT_API_KEY and authenticated gh.",
        epilog="With no assessment, the reviewer journal records the candidate to inspect. "
               "Supply that candidate, reviewer_id and a WorkChord verdict with criterion and delivery trace evidence. "
               "Without an advertised non-closing approval, the assessment stays local until WorkChord records the merge. "
               "A passing assessment of the open, ready PR is recorded as its pre-merge approval; name this review "
               "journal as review_journal in the merge authorization to bind the merge to it. "
               "After catch-up or webhook ingestion, use review-renew as PM if the queued fence is stale. "
               "Resume review with the same journals, then use review-status as PM for current acceptance. "
               "Exit 2 indicates pending review or reconciliation.",
    )
    review.add_argument("--journal", type=Path, required=True, help="Coordinator-verified publication journal")
    review.add_argument("--review-journal", type=Path, required=True, help="Protected reviewer-owned receipt file")
    review.add_argument("--assessment", type=Path, help="Exact candidate, reviewer_id and revisioned verdict packet")
    review.add_argument("--require-server-approval", action="store_true",
                        help="Hold unless WorkChord advertises a non-closing approval this runner supports")
    review.add_argument("--authorize-verdict", action="store_true", help="Permit the scoped reviewer command for this assessment")
    renew = commands.add_parser("review-renew", help="PM renewal of stale queued verification after a matching provider observation",
                                description="Run with the PM agent credential after catch-up or webhook ingestion. "
                                            "Reads the canonical candidate, then cancels and replaces only its stale verification assignment.")
    renew.add_argument("--journal", type=Path, required=True)
    renew.add_argument("--review-journal", type=Path, required=True)
    status = commands.add_parser("review-status", help="Read current acceptance with a separate project PM credential")
    status.add_argument("--journal", type=Path, required=True)
    status.add_argument("--review-journal", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None, *, doctor_http_get=None) -> int:
    from app.cli import iteration_supervisor
    from app.cli.iteration_throttle import ReadThrottle

    args = build_parser().parse_args(argv)
    try:
        if args.command == "coordinate":
            from app.cli.iteration_coordinator import coordinate
            return coordinate(args)
        if args.command == "deliver":
            from app.cli.iteration_delivery import deliver
            return deliver(args)
        if args.command == "quota-capture":
            from app.cli.subscription_sources import capture
            return capture(args)
        if args.command == "quota-check":
            from app.cli.iteration_limits import quota_check
            return quota_check(args)
        if args.command == "dispatch":
            from app.cli.iteration_dispatch import dispatch
            return dispatch(args)
        if args.command == "advisory":
            from app.cli.iteration_advisory import advisory
            return advisory(args)
        if args.command == "run-hooks":
            from app.cli.iteration_advisory import check_hook_gate
            from app.cli.iteration_hooks import run_hooks
            check_hook_gate(args)
            return run_hooks(args)
        if args.command in ("api", "wait", "reviewer-check"):
            from app.cli import iteration_watch
            return getattr(iteration_watch, args.command.replace("-", "_"))(args)
        if args.command == "ci-contract":
            if any((args.target_repository, args.target_branch, args.remote)):
                require_frozen_candidate(args)
            contract, jobs = project_ci_jobs(args.repository_root, args.head, args.base)
            aggregates = aggregate_components(jobs)
            result = {"ci_contract_sha256": contract, "required_ci_checks": list(jobs),
                      "component_jobs": [name for name in jobs if name not in aggregates],
                      "derived_checks": aggregates}
            if args.advisory:
                from app.cli.iteration_advisory import check_contract_gate
                result["advisory"] = check_contract_gate(args, contract, list(jobs))
            print(json.dumps(result))
            return 0
        if args.command == "ci-export":
            bundle = args.bundle.resolve()
            if bundle.is_relative_to(args.repository_root.resolve()):
                raise Hold("Keep the qualification bundle outside the candidate")
            fields = ("instance", "repository", "project", "project_id", "branch", "base", "base_head", "head")
            receipt = collect_qualification(args.repository_root, bundle, **{k: getattr(args, k) for k in fields})
            try:
                _write_atomic(bundle / "receipt.json", receipt, create_only=True)
            except FileExistsError:
                if _load(bundle / "receipt.json") != receipt:
                    raise Hold("Qualification ID already has a different export; retain it and use a new ID")
            print(json.dumps({"ci_receipt_sha256": digest(receipt), "receipt": str(bundle / "receipt.json")}))
            return 0
        if args.command == "coordinator-readback":
            return coordinator_readback(args.journal)
        if args.command == "review-renew":
            from app.cli.iteration_review import renew_verification
            return renew_verification(args)
        if args.command == "review-status":
            from app.cli.iteration_review import review_status
            return review_status(args)
        if args.command == "review":
            from app.cli.iteration_review import review
            return review(args)
        if args.command in ("release", "release-status"):
            from app.cli import iteration_release
            return (iteration_release.release if args.command == "release" else iteration_release.release_status)(args)
        if args.command == "doctor":
            doctor_args = ["doctor", "--repository", str(args.repository), "--format", args.format]
            if args.instance_profile is not None:
                doctor_args.extend(("--instance-profile", str(args.instance_profile)))
            if args.host_profile is not None:
                doctor_args.extend(("--host-profile", str(args.host_profile)))
            if args.probe_models:
                doctor_args.append("--probe-models")
            return profiles_main(doctor_args, **({"http_get": doctor_http_get} if doctor_http_get is not None else {}))
        if args.command == "status":
            return iteration_supervisor.status(args)
        if args.command == "run":
            return iteration_supervisor.execute(args)
        if args.command == "resume":
            legacy_args = (args.authorization, args.ci_receipt, args.title, args.body)
            if all(value is None for value in legacy_args):
                return iteration_supervisor.execute(args)
            if (any(value is None for value in legacy_args) or args.submission is None
                    or args.authorize_merge or args.merge_authorization):
                raise Hold("Supply all original publication inputs for a legacy journal, or only the supervisor journal")
        return publish(args)
    except ReadThrottle:
        print("HOLD: Rate limited. Wait for the service before retrying.", file=sys.stderr)
        return 2
    except (httpx.HTTPError, OSError, sqlite3.Error, subprocess.SubprocessError):
        print("HOLD: I/O failed; check access and resume the same journal to reconcile", file=sys.stderr)
        return 2
    except Hold as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        return 2
    except (KeyError, TypeError, ValueError, AttributeError, httpx.InvalidURL):
        print("HOLD: Invalid input or service response; verify the scoped packets and journal", file=sys.stderr)
        return 2


def coordinator_readback_main(argv: list[str] | None = None) -> int:
    return main(["coordinator-readback", *(sys.argv[1:] if argv is None else argv)])


if __name__ == "__main__":
    raise SystemExit(main())
