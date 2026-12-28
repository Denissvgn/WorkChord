"""What GitHub catch-up reads further for elapsed delivery times.

The reads go through the same gate as every other GitHub request, and only when the
server has a token. They run before any lock is taken. A bound on their number and on
their time keeps one catch-up short; what is left unread is named, and the next catch-up
goes on from what is stored.
"""

import re
import time
from typing import Any, Optional
from urllib.parse import quote

import httpx
from sqlalchemy import select

from app.admin_read import redact_text
from app.authority import internal_authority
from app.models.agent import AgentRun
from app.services.delivery_time import parse_time
from app.services.delivery_time_service import DeliveryTimeService, Recorded
from app.services.external_link_service import ExternalLinkService
from app.services.github_status_service import FetchedPullRequest, GitHubAnswerError, GitHubStatusService, provider_error_code
from app.utils.github_links import full_commit_sha, pull_request_key

MAX_FURTHER_READS = 20
MAX_FURTHER_SECONDS = 30.0
PAGE = 100
TRUNCATED = "truncated"
# The line with which a commit names the task it was made for.
_TASK_LINE = re.compile(r"(?im)^\s*WorkChord-Task:(.*)$")

# Replaceable, so that a test decides how long an answer takes.
monotonic = time.monotonic


class Stopped(Exception):
    """No further read starts in this catch-up; ``code`` says why."""


class ItemFailed(Exception):
    """GitHub does not have this one run or commit. The other reads go on."""


class FurtherReads:
    """The bounded further requests of one catch-up."""

    def __init__(self, github: GitHubStatusService, began: float):
        self.github = github
        self.began = began
        self.sent = 0
        self.stopped: Optional[str] = None

    async def get(self, path: str, *, single: bool = False) -> dict[str, Any] | list[Any]:
        if self.stopped is None and (self.sent >= MAX_FURTHER_READS or monotonic() - self.began > MAX_FURTHER_SECONDS):
            self.stopped = TRUNCATED
        if self.stopped is not None:
            raise Stopped(self.stopped)
        self.sent += 1
        try:
            return await self.github._fetch_resource(f"{self.github.api_url}{path}")
        except Exception as error:
            code = provider_error_code(error)
            if single and isinstance(error, httpx.HTTPStatusError) and error.response.status_code in {404, 422}:
                raise ItemFailed(code) from error
            self.stopped = code
            raise Stopped(code) from error

    def unusable(self) -> Stopped:
        self.stopped = provider_error_code(GitHubAnswerError("unexpected answer"))
        return Stopped(self.stopped)

    async def pages(self, path: str, name: str, *, single: bool = False) -> list[dict[str, Any]]:
        """Every page of a list, or none of it."""
        found: list[dict[str, Any]] = []
        page = 1
        while True:
            answer = await self.get(f"{path}&per_page={PAGE}&page={page}", single=single)
            rows = answer.get(name) if isinstance(answer, dict) else None
            total = answer.get("total_count") if isinstance(answer, dict) else None
            if not isinstance(rows, list) or not isinstance(total, int) or not all(isinstance(row, dict) for row in rows):
                raise self.unusable()
            found += rows
            if len(found) >= total or not rows:
                return found
            page += 1


async def read_further(db, github: GitHubStatusService, task_id: int, fetched: list[FetchedPullRequest],
                       *, began: float) -> Optional[dict[str, Any]]:
    """Read runs, first commits and containment for a task's pull requests, holding no lock."""
    if not github.token or not fetched:
        return None
    service = DeliveryTimeService(db)
    known = await service.recorded(task_id)
    deployments = await service.deployments_to_ask(task_id)
    newest = await db.scalar(select(AgentRun.pr_url).where(AgentRun.task_id == task_id, AgentRun.status == "succeeded")
                             .order_by(AgentRun.id.desc()).limit(1))
    delivered = pull_request_key(newest)
    linked = await _tasks_per_pull(db, known, fetched)
    # The provider reads need plain values only. Release the read transaction before crossing the network.
    await db.rollback()

    reads = FurtherReads(github, began)
    facts: dict[str, Any] = {"read_at": github._now_iso(), "covered": [], "unread": [], "runs": [], "commits": [], "contains": []}
    for item in sorted(fetched, key=lambda entry: entry.link_id, reverse=True):
        key = f"{item.owner}/{item.repo}#{item.number}".casefold()
        if key in facts["covered"]:
            continue
        facts["covered"].append(key)
        if item.error is not None:
            code = provider_error_code(item.error)
            reads.stopped = reads.stopped or code
            facts["unread"].append({"pull_request": key, "stage": "ci", "code": code, "runs": None})
            continue
        await _PullReads(reads, facts, known, item, key).read(
            task_id, linked.get(key, 1), deployments if delivered in {key, None} else [])
    return facts


async def _tasks_per_pull(db, known: Recorded, fetched: list[FetchedPullRequest]) -> dict[str, int]:
    """How many tasks link each pull request whose commits are read, tasks hidden from the caller included."""
    wanted = {key for item in fetched if item.error is None
              and (known.commits.get(key := f"{item.owner}/{item.repo}#{item.number}".casefold()) or {}).get("head")
              != (item.observation or {}).get("head_sha")}
    found: dict[str, set[int]] = {}
    if wanted:
        with internal_authority(db):
            async for link, key in ExternalLinkService(db).iter_task_pull_links():
                if key in wanted:
                    found.setdefault(key, set()).add(link.entity_id)
    return {key: len(tasks) for key, tasks in found.items()}


class _PullReads:
    """The further reads of one pull request, most useful first."""

    def __init__(self, reads: FurtherReads, facts: dict[str, Any], known: Recorded, item: FetchedPullRequest, key: str):
        self.reads, self.facts, self.known, self.item, self.key = reads, facts, known, item, key
        self.payload: dict[str, Any] = item.payload or {}
        self.observation: dict[str, Any] = item.observation or {}
        self.path = f"/repos/{item.owner}/{item.repo}"
        self.base = self.observation.get("base_ref")
        self.merge = full_commit_sha(self.observation.get("merge_commit_sha")) if self.observation.get("merged") else None

    def unread(self, stage: str, code: str, runs: Optional[int] = None) -> None:
        self.facts["unread"].append({"pull_request": self.key, "stage": stage, "code": code, "runs": runs})

    async def read(self, task_id: int, linked_tasks: int, deployments: list) -> None:
        try:
            await self._first_commit(task_id, linked_tasks)
        except Stopped as stopped:
            self.unread("first_commit", str(stopped))
        runs: list[tuple[str, dict[str, Any]]] = []
        try:
            runs += [("ci", run) for run in await self._branch_runs()]
        except Stopped as stopped:
            self.unread("ci", str(stopped))
        if self.merge is not None:
            try:
                runs = [("main_checks", run) for run in await self._merge_runs()] + runs
            except Stopped as stopped:
                self.unread("main_checks", str(stopped))
        await self._jobs(runs)
        if self.merge is not None and deployments:
            await self._containment(deployments)

    async def _first_commit(self, task_id: int, linked_tasks: int) -> None:
        head = self.observation.get("head_sha")
        if (self.known.commits.get(self.key) or {}).get("head") == head:
            return
        rows = await self.reads.get(f"{self.path}/pulls/{self.item.number}/commits?per_page={PAGE}")
        if not isinstance(rows, list):
            raise self.reads.unusable()
        named: list[Any] = []
        everyone: list[Any] = []
        lines = False
        for row in rows:
            commit = row.get("commit") if isinstance(row, dict) else None
            commit = commit if isinstance(commit, dict) else {}
            at = parse_time((commit.get("author") or {}).get("date"))
            tasks = [number for line in _TASK_LINE.findall(commit.get("message") or "") for number in re.findall(r"WC-(\d+)", line)]
            lines = lines or bool(tasks)
            if at is not None:
                everyone.append(at)
                if str(task_id) in tasks:
                    named.append(at)
        # A line that names a task separates the commits of a shared pull request; without one only a pull
        # request of this task alone says whose commits they are.
        own = named if lines else everyone if linked_tasks == 1 else []
        self.facts["commits"].append({
            "pull_request": self.key, "head": head, "read_at": self.facts["read_at"],
            "first_commit_at": min(own).isoformat().replace("+00:00", "Z") if own else None})

    async def _branch_runs(self) -> list[dict[str, Any]]:
        """The runs of every head this pull request had, also heads that nobody submitted."""
        head = self.payload.get("head") if isinstance(self.payload.get("head"), dict) else {}
        branch, opened = head.get("ref"), self.payload.get("created_at")
        if not branch or parse_time(opened) is None:
            return []
        repository = ((head.get("repo") or {}).get("full_name") or f"{self.item.owner}/{self.item.repo}").casefold()
        closed = self.payload.get("closed_at")
        window = f"{opened}..{closed}" if parse_time(closed) else f">={opened}"
        rows = await self.reads.pages(
            f"{self.path}/actions/runs?branch={quote(branch, safe='')}&created={quote(window, safe='')}", "workflow_runs")
        return _counted([row for row in rows if _repository(row) == repository], "pull_request")

    async def _merge_runs(self) -> list[dict[str, Any]]:
        rows = await self.reads.pages(f"{self.path}/actions/runs?head_sha={self.merge}", "workflow_runs")
        return _counted([row for row in rows if row.get("head_branch") == self.base], "push")

    async def _jobs(self, runs: list[tuple[str, dict[str, Any]]]) -> None:
        left: dict[tuple[str, str], int] = {}
        for stage, run in runs:
            stored = self.known.answers.get(run["id"])
            if (stored is not None and stored["status"] == run.get("status") == "completed"
                    and (stored["attempt"], stored["updated_at"]) == (run.get("run_attempt"), run.get("updated_at"))):
                continue
            try:
                jobs = await self.reads.pages(f"{self.path}/actions/runs/{run['id']}/jobs?filter=all", "jobs", single=True)
            except (Stopped, ItemFailed) as failure:
                left[(stage, str(failure))] = left.get((stage, str(failure)), 0) + 1
                continue
            self.facts["runs"].append({
                "workflow_run": run["id"], "stage": stage, "pull_request": self.key, "target": self.base,
                "event": run.get("event"), "workflow": run.get("path"), "revision": full_commit_sha(run.get("head_sha")),
                "status": run.get("status"), "attempt": run.get("run_attempt"), "created_at": run.get("created_at"),
                "updated_at": run.get("updated_at"), "read_at": self.facts["read_at"],
                "jobs": [{
                    "id": job["id"], "attempt": job.get("run_attempt"), "name": redact_text(str(job.get("name") or ""))[:120],
                    "status": job.get("status"), "conclusion": job.get("conclusion"), "created_at": job.get("created_at"),
                    "started_at": job.get("started_at"), "completed_at": job.get("completed_at"),
                } for job in jobs if isinstance(job.get("id"), int)]})
        for (stage, code), count in left.items():
            self.unread(stage, code, count)

    async def _containment(self, deployments: list) -> None:
        """Ask in order of time whether each deployment contains the merge, up to the first that does."""
        merged_at = parse_time(self.observation.get("merged_at"))
        failed = None
        for row in deployments:
            revision = full_commit_sha(row.source_revision)
            if merged_at is None or revision is None or parse_time(row.deployed_at) < merged_at:
                continue
            contained = revision == self.merge or self.known.contains.get((row.id, self.merge))
            if contained is None:
                try:
                    # The second page has the status without the list of changed files.
                    answer = await self.reads.get(
                        f"{self.path}/compare/{self.merge}...{revision}?per_page=1&page=2", single=True)
                except ItemFailed as failure:
                    failed = str(failure)
                    continue
                except Stopped as stopped:
                    self.unread("deployment", str(stopped))
                    return
                contained = isinstance(answer, dict) and answer.get("status") in {"ahead", "identical"}
                self.facts["contains"].append({"deployment_id": row.id, "merge_commit": self.merge, "contained": contained})
            if contained:
                return
        if failed is not None:
            self.unread("deployment", failed)


def _repository(run: dict[str, Any]) -> str:
    return str((run.get("head_repository") or {}).get("full_name") or "").casefold()


def _counted(runs: list[dict[str, Any]], event: str) -> list[dict[str, Any]]:
    """The automatic runs, and those started by hand of a workflow that also ran by itself here; newest first."""
    runs = [run for run in runs if isinstance(run.get("id"), int)]
    automatic = {run.get("workflow_id") for run in runs if run.get("event") == event}
    return sorted((run for run in runs if run.get("event") == event
                   or run.get("event") == "workflow_dispatch" and run.get("workflow_id") in automatic),
                  key=lambda run: run["id"], reverse=True)
