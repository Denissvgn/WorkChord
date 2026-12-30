"""What GitHub catch-up reads further for elapsed delivery times.

The reads go through the same gate as every other GitHub request, and only when the
server has a token. They run before any lock is taken. A bound on their number and on
their time keeps one catch-up short; what is left unread is named, and the next catch-up
goes on from what is stored.

Every value is checked before it is used or stored. What cannot be used fails its own item
only, is named and is asked again; it never stops the catch-up.
"""

import logging
import re
import time
from collections.abc import Awaitable, Callable
from dataclasses import replace
from typing import Any, Optional
from urllib.parse import quote

import httpx
from sqlalchemy import select

from app.admin_read import redact_text
from app.authority import internal_authority
from app.models.agent import AgentRun
from app.models.task import Task
from app.query_limits import CollectionLimitExceededError
from app.services.delivery_checks import CheckRun, summarize
from app.services.delivery_deployment import Deployment, Work, next_to_compare
from app.services.delivery_evidence import project_deployments, task_releases
from app.services.delivery_time import parse_time
from app.services.delivery_time_service import DeliveryTimeService, Recorded
from app.services.external_link_service import ExternalLinkService
from app.services.github_status_service import FetchedPullRequest, GitHubStatusService, provider_error_code
from app.utils.github_links import full_commit_sha, pull_request_key

logger = logging.getLogger(__name__)

MAX_FURTHER_READS = 20
MAX_FURTHER_SECONDS = 30.0
PAGE = 100
TRUNCATED = "truncated"
INVALID_ANSWER = "invalid_answer"
FAILED = "failed"
# These end the further reads, and may still come from one run that GitHub cannot serve.
RUN_TROUBLE = frozenset({"server_error", "timeout"})
COMPARISONS = frozenset({"ahead", "identical", "behind", "diverged"})
# The line with which a commit names the task it was made for.
_TASK_LINE = re.compile(r"(?im)^[ \t]*WorkChord-Task:(.*)$")

# Replaceable, so that a test decides how long an answer takes.
monotonic = time.monotonic


class Unread(Exception):
    """This could not be read; its text is the code that says why."""


# What an answer states, checked where it enters. Each returns the usable value or refuses it.


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise Unread(INVALID_ANSWER)
    return value


def _number(value: Any) -> int:
    if type(value) is not int:  # A boolean is an int to isinstance.
        raise Unread(INVALID_ANSWER)
    return value


def _text(value: Any) -> str:
    """A text that both databases can store: no lone surrogate, and no NUL, which PostgreSQL's JSON cannot read back."""
    try:
        if not isinstance(value, str) or b"\0" in value.encode():
            raise Unread(INVALID_ANSWER)
    except UnicodeEncodeError:
        raise Unread(INVALID_ANSWER) from None
    return value


def _list(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise Unread(INVALID_ANSWER)
    return value


def _time(value: Any) -> str:
    at = parse_time(_text(value))
    if at is None:
        raise Unread(INVALID_ANSWER)
    return at.isoformat().replace("+00:00", "Z")


def _commit(value: Any) -> str:
    sha = full_commit_sha(value)
    if sha is None:
        raise Unread(INVALID_ANSWER)
    return sha


def _optional(check: Callable[[Any], Any], value: Any) -> Any:
    """For what GitHub documents as null or absent."""
    return None if value is None else check(value)


def _own_failure(error: Exception) -> bool:
    """Whether the failure says something about this item only, so that the next one is worth a request."""
    return (provider_error_code(error) in {INVALID_ANSWER, FAILED}
            or isinstance(error, httpx.HTTPStatusError) and error.response.status_code in {404, 422})


class FurtherReads:
    """The bounded further requests of one catch-up."""

    def __init__(self, github: GitHubStatusService, began: float):
        self.github = github
        self.began = began
        self.sent = 0
        self.stopped: Optional[str] = None
        # The lists that ended before the number of items they said to have.
        self.cut: set[str] = set()
        # Pull request and run of every run whose own read failed, the latest failure last.
        self.failed: list[tuple[str, int]] = []

    async def get(self, path: str) -> dict[str, Any] | list[Any]:
        """One answer. A failure that is not the item's own ends the further reads."""
        if self.stopped is None and (self.sent >= MAX_FURTHER_READS or monotonic() - self.began > MAX_FURTHER_SECONDS):
            self.stopped = TRUNCATED
        if self.stopped is not None:
            raise Unread(self.stopped)
        self.sent += 1
        try:
            return await self.github._fetch_resource(f"{self.github.api_url}{path}")
        except Exception as error:
            code = provider_error_code(error)
            if code == FAILED:
                raise  # Not foreseen; ``answer`` names it.
            if not _own_failure(error):
                self.stopped = code
            raise Unread(code) from error

    async def pages(self, path: str, name: str) -> list[Any]:
        """Every page of a list, or none of it.

        A filtered list can end before the number of items it says it has, because GitHub gives only so many
        results. Such a path is noted in ``cut``.
        """
        found: list[Any] = []
        page = 1
        while True:
            answer = _object(await self.get(f"{path}&per_page={PAGE}&page={page}"))
            rows, total = _list(answer.get(name)), _number(answer.get("total_count"))
            found += rows
            if len(found) >= total:
                return found
            if not rows:
                self.cut.add(path)
                return found
            page += 1

    @staticmethod
    async def answer(key: str, read: Awaitable[Any]) -> tuple[Any, Optional[str]]:
        """What one item answers, or the code that says why it does not. No item stops the next one."""
        try:
            return await read, None
        except Unread as failure:
            return None, str(failure)
        except Exception as error:
            # No check foresaw this. Its text could quote the answer, so only its class is logged.
            logger.warning("A further GitHub read for pull request %s failed: %s", key, type(error).__name__)
            return None, FAILED


async def read_further(db, github: GitHubStatusService, task_id: int, fetched: list[FetchedPullRequest],
                       *, began: float) -> Optional[dict[str, Any]]:
    """Read runs, first commits and containment for a task's pull requests, holding no lock."""
    if not github.token or not fetched:
        return None
    service = DeliveryTimeService(db)
    try:
        known = await service.recorded(task_id)
    except CollectionLimitExceededError:
        # The times of this task are refused with this limit. The rest of the catch-up goes on.
        await db.rollback()
        return None
    deployments = await service.deployments_to_ask(task_id)
    project = await _project_deployments(db, task_id)
    newest = await db.scalar(select(AgentRun.pr_url).where(AgentRun.task_id == task_id, AgentRun.status == "succeeded")
                             .order_by(AgentRun.id.desc()).limit(1))
    delivered = pull_request_key(newest)
    linked = await _tasks_per_pull(db, known, fetched)
    # The provider reads need plain values only. Release the read transaction before crossing the network.
    await db.rollback()

    reads = FurtherReads(github, began)
    facts: dict[str, Any] = {"read_at": github._now_iso(), "covered": [], "unread": [], "failed_runs": {},
                             "runs": [], "commits": [], "contains": [], "post_merge": [], "not_found": []}
    keys = {f"{item.owner}/{item.repo}#{item.number}".casefold() for item in fetched}
    reads.failed = [(key, run) for _, key, run in sorted(
        (turn, key, run) for key in keys for run, turn in known.failed_runs.get(key, ()))]
    pulls = []
    for item in sorted(fetched, key=lambda entry: entry.link_id, reverse=True):
        key = f"{item.owner}/{item.repo}#{item.number}".casefold()
        if key in facts["covered"]:
            continue
        facts["covered"].append(key)
        if item.error is not None:
            code = provider_error_code(item.error)
            if not _own_failure(item.error):
                reads.stopped = reads.stopped or code
            facts["unread"].append({"pull_request": key, "stage": "ci", "code": code, "runs": None})
            continue
        pull = _PullReads(reads, facts, known, item, key)
        await pull.read(task_id, linked.get(key, 1), deployments if delivered in {key, None} else [])
        pulls.append(pull)
    # Last of all the runs that failed, of every pull request, the latest failure last. So a run that fails again
    # and again keeps no other from being read.
    later = [(reads.failed.index((pull.key, run["workflow_run"])), pull, run) for pull in pulls for run in pull.later]
    for _, pull, run in sorted(later, key=lambda entry: entry[0]):
        await pull.read_jobs(run)
    for pull in pulls:
        pull.name_unread()
    # Last, so that they take no request from what the elapsed times need. A failure here is no part of those.
    for pull in pulls:
        if delivered in {pull.key, None}:
            await pull.compare_environments(project)
    for turn, (key, run) in enumerate(reads.failed, 1):
        facts["failed_runs"].setdefault(key, []).append([run, turn])
    return facts


async def _project_deployments(db, task_id: int) -> list[Deployment]:
    """Every deployment of the task's project, those of releases that hold the task marked."""
    project_id = await db.scalar(select(Task.project_id).where(Task.id == task_id))
    if project_id is None:
        return []
    own = (await task_releases(db, [task_id])).get(task_id, set())
    found = (await project_deployments(db, [project_id])).get(project_id, [])
    return [replace(item, own=True) if item.release_id in own else item for item in found]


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
        # What stays unread: stage and code, with the number of runs where it is about single runs.
        self.left: dict[tuple[str, str], Optional[int]] = {}
        self.later: list[dict[str, Any]] = []
        # Whether GitHub cut the list of runs on the merge commit.
        self.merge_runs_cut = False

    def leave_run(self, stage: str, code: str) -> None:
        self.left[(stage, code)] = (self.left.get((stage, code)) or 0) + 1

    async def read(self, task_id: int, linked_tasks: int, deployments: list) -> None:
        """Everything except the runs whose last read failed."""
        _, code = await self.reads.answer(self.key, self._first_commit(task_id, linked_tasks))
        if code is not None:
            self.left[("first_commit", code)] = None
        runs: list[dict[str, Any]] = []
        for stage, read in (("ci", self._branch_runs), ("main_checks", self._merge_runs)):
            found, code = await self.reads.answer(self.key, read())
            if code is not None:
                self.left[(stage, code)] = None
            else:
                runs = found + runs
            if stage == "main_checks":
                self._post_merge(found, code)
        runs = [{name: value for name, value in run.items() if name != "conclusion"} for run in runs]
        runs = [run for run in runs if not self._stored(run)]
        for run in runs:
            if (self.key, run["workflow_run"]) in self.reads.failed:
                self.later.append(run)
            else:
                await self.read_jobs(run)
        if deployments:
            _, code = await self.reads.answer(self.key, self._containment(deployments))
            if code is not None:
                self.left[("deployment", code)] = None

    def _post_merge(self, runs: Optional[list[dict[str, Any]]], code: Optional[str]) -> None:
        """The verdict of the checks on the merge commit, from the list of its runs.

        A list that could not be read or was cut, or with a row that could not be used, proves no success.
        """
        try:
            merge = self._merge_commit()
        except Unread:
            return
        if merge is None:
            return
        state, counts = "unknown", {}
        if code is None:
            usable = not self.merge_runs_cut and not any(stage == "main_checks" for stage, _ in self.left)
            summary = summarize([CheckRun(run["workflow"], run["workflow_run"], run["status"] == "completed",
                                          run["conclusion"]) for run in runs], complete=usable)
            state, counts = summary.state, summary.counts
        self.facts["post_merge"].append({"pull_request": self.key, "merge_commit": merge, "state": state,
                                         "counts": counts, "read_at": self.facts["read_at"]})

    def name_unread(self) -> None:
        self.facts["unread"] += [{"pull_request": self.key, "stage": stage, "code": code, "runs": self.left[(stage, code)]}
                                 for stage, code in sorted(self.left)]

    def _merge_commit(self) -> Optional[str]:
        """The confirmed merge commit; None while there is none."""
        return _optional(_commit, self.observation.get("merge_commit_sha")) if self.observation.get("merged") else None

    async def _first_commit(self, task_id: int, linked_tasks: int) -> None:
        head = _commit(self.observation.get("head_sha"))
        if (self.known.commits.get(self.key) or {}).get("head") == head:
            return
        rows = _list(await self.reads.get(f"{self.path}/pulls/{self.item.number}/commits?per_page={PAGE}"))
        named: list[Any] = []
        everyone: list[Any] = []
        lines = False
        for row in rows:
            commit = _object(_object(row).get("commit"))
            author, message = _optional(_object, commit.get("author")), _text(commit.get("message"))
            tasks = [number for line in _TASK_LINE.findall(message) for number in re.findall(r"WC-(\d+)", line)]
            lines = lines or bool(tasks)
            if author is not None:
                at = _time(author.get("date"))
                everyone.append(at)
                if str(task_id) in tasks:
                    named.append(at)
        # A line that names a task separates the commits of a shared pull request; without one only a pull
        # request of this task alone says whose commits they are.
        own = named if lines else everyone if linked_tasks == 1 else []
        self.facts["commits"].append({"pull_request": self.key, "head": head, "read_at": self.facts["read_at"],
                                      "first_commit_at": min(own, default=None)})

    async def _branch_runs(self) -> list[dict[str, Any]]:
        """The runs of every head this pull request had, also heads that nobody submitted."""
        head = _object(self.payload.get("head"))
        # An empty name would ask for the runs of every branch.
        branch, source = _text(head.get("ref") or None), _optional(_object, head.get("repo"))
        target = _text(self.observation.get("base_ref"))
        opened, closed = _time(self.payload.get("created_at")), _optional(_time, self.payload.get("closed_at"))
        repository = (f"{self.item.owner}/{self.item.repo}" if source is None else _text(source.get("full_name"))).casefold()
        window = f"{opened}..{closed}" if closed else f">={opened}"
        rows = await self.reads.pages(
            f"{self.path}/actions/runs?branch={quote(branch, safe='')}&created={quote(window, safe='')}", "workflow_runs")

        def own(row: dict[str, Any]) -> bool:
            origin = _optional(_object, row.get("head_repository"))
            return origin is not None and _text(origin.get("full_name")).casefold() == repository
        return self._counted(rows, "ci", target, "pull_request", own)

    async def _merge_runs(self) -> list[dict[str, Any]]:
        merge = self._merge_commit()
        if merge is None:
            return []
        target = _text(self.observation.get("base_ref"))
        listing = f"{self.path}/actions/runs?head_sha={merge}"
        rows = await self.reads.pages(listing, "workflow_runs")
        self.merge_runs_cut = listing in self.reads.cut
        return self._counted(rows, "main_checks", target, "push",
                             lambda row: _optional(_text, row.get("head_branch")) == target)

    def _counted(self, rows: list[Any], stage: str, target: str, event: str,
                 belongs: Callable[[dict[str, Any]], bool]) -> list[dict[str, Any]]:
        """The automatic runs, and those started by hand of a workflow that also ran by itself here; newest first."""
        found, automatic, runs = [], set(), []
        for row in rows:
            try:
                _number(_object(row).get("id"))
                if not belongs(row) or (kind := _text(row.get("event"))) not in {event, "workflow_dispatch"}:
                    continue
                workflow = _number(row.get("workflow_id"))
            except Unread as failure:
                self.leave_run(stage, str(failure))
                continue
            found.append((kind, workflow, row))
            if kind == event:
                automatic.add(workflow)
        for kind, workflow, row in found:
            if workflow not in automatic:
                continue
            try:
                runs.append({
                    "workflow_run": _number(row.get("id")), "stage": stage, "pull_request": self.key, "target": target,
                    "event": kind, "workflow": _text(row.get("path")), "revision": _commit(row.get("head_sha")),
                    # Only for the verdict after the merge; a value that is no text counts as none.
                    "conclusion": value if isinstance(value := row.get("conclusion"), str) else None,
                    "status": _text(row.get("status")), "attempt": _number(row.get("run_attempt")),
                    "created_at": _time(row.get("created_at")), "updated_at": _time(row.get("updated_at"))})
            except Unread as failure:
                self.leave_run(stage, str(failure))
        return sorted(runs, key=lambda run: run["workflow_run"], reverse=True)

    def _stored(self, run: dict[str, Any]) -> bool:
        """Whether the whole answer about this run is known. One that was still going may have changed unseen."""
        held = self.known.answers.get(run["workflow_run"])
        return held is not None and run["status"] == "completed" and all(
            held[name] == run[name] for name in ("status", "attempt", "updated_at"))

    async def read_jobs(self, run: dict[str, Any]) -> None:
        failed, asked = (self.key, run["workflow_run"]), self.reads.stopped is None
        jobs, code = await self.reads.answer(self.key, self._run_jobs(run["workflow_run"]))
        own = self.reads.stopped is None or asked and code in RUN_TROUBLE
        if failed in self.reads.failed and (code is None or own):
            self.reads.failed.remove(failed)
        if code is None:
            self.facts["runs"].append({**run, "read_at": self.facts["read_at"], "jobs": jobs})
            return
        self.leave_run(run["stage"], code)
        if own:
            self.reads.failed.append(failed)

    async def _run_jobs(self, workflow_run: int) -> list[dict[str, Any]]:
        rows = await self.reads.pages(f"{self.path}/actions/runs/{workflow_run}/jobs?filter=all", "jobs")
        return [{
            "id": _number(job.get("id")), "attempt": _optional(_number, job.get("run_attempt")),
            "name": redact_text(_text(job.get("name")))[:120], "status": _text(job.get("status")),
            "conclusion": _optional(_text, job.get("conclusion")), "created_at": _time(job.get("created_at")),
            "started_at": _optional(_time, job.get("started_at")), "completed_at": _optional(_time, job.get("completed_at")),
            # Whether a runner took the job (GitHub writes null or 0 for none; null here when it does not say), and
            # whether any step is listed.
            "runner": bool(_optional(_number, job["runner_id"])) if "runner_id" in job else None,
            "steps": bool(_optional(_list, job.get("steps"))),
        } for job in map(_object, rows)]

    async def _containment(self, deployments: list) -> None:
        """Ask in order of time whether each deployment contains the merge, up to the first that does."""
        merge = self._merge_commit()
        if merge is None:
            return
        merged_at = parse_time(_time(self.observation.get("merged_at")))
        failed = None
        for row in deployments:
            revision = full_commit_sha(row.source_revision)
            if revision is None or parse_time(row.deployed_at) < merged_at:
                continue
            contained = revision == merge or self.known.contains.get((row.id, merge))
            if contained is None:
                contained, code = await self.reads.answer(self.key, self._compare(merge, revision))
                if code is not None:
                    failed = code
                    if code == "not_found":
                        self.facts["not_found"].append({"merge_commit": merge, "revision": revision})
                    continue
                self.facts["contains"].append({"deployment_id": row.id, "merge_commit": merge, "contained": contained,
                                               "revision": revision})
            if contained:
                return
        if failed is not None:
            raise Unread(failed)

    async def compare_environments(self, deployments: list[Deployment]) -> None:
        """One comparison more for each environment of the task's releases: what the task page says of it depends
        on the newest revision there."""
        try:
            merge = self._merge_commit()
        except Unread:
            return
        merged_at = parse_time(self.observation.get("merged_at"))
        if merge is None or merged_at is None or not deployments:
            return
        compared = self.known.compared
        answers = compared.answers(merge, ((item.number, item.revision) for item in deployments))
        answers |= {item["revision"]: item["contained"] for item in self.facts["contains"] if item["merge_commit"] == merge}
        not_found = compared.unfound(merge) | {
            item["revision"] for item in self.facts["not_found"] if item["merge_commit"] == merge}
        asked = {item["revision"] for name in ("contains", "not_found") for item in self.facts[name]}
        work = Work(True, merge=merge, merged_at=merged_at, answers=answers, not_found=not_found)
        for revision in next_to_compare(work, deployments):
            if revision in asked:
                continue  # Already answered, or refused, in this catch-up.
            contained, code = await self.reads.answer(self.key, self._compare(merge, revision))
            if code is None:
                newest = max((item for item in deployments if item.revision == revision),
                             key=lambda item: (item.at, item.number))
                self.facts["contains"].append({"deployment_id": newest.number, "merge_commit": merge,
                                               "contained": contained, "revision": revision})
            elif code == "not_found":
                self.facts["not_found"].append({"merge_commit": merge, "revision": revision})

    async def _compare(self, merge: str, revision: str) -> bool:
        # The second page has the status without the list of changed files.
        answer = _object(await self.reads.get(f"{self.path}/compare/{merge}...{revision}?per_page=1&page=2"))
        if (status := _text(answer.get("status"))) not in COMPARISONS:
            raise Unread(INVALID_ANSWER)
        return status in {"ahead", "identical"}
