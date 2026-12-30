"""Deliveries with fixed times, and a GitHub that answers about their workflow runs.

Facts are written with the time they happened, so a test reads exact seconds. ``FakeActions``
filters and pages its answers as GitHub does; nothing here reaches the network.
"""

from datetime import UTC, date, datetime, timedelta
import json
from pathlib import Path
from urllib.parse import parse_qs

import httpx

from app.models.agent import AgentActor, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.calendar import Calendar
from app.models.identity import Principal
from app.models.iteration import Iteration
from app.models.project import Project
from app.models.release import Release, ReleaseDeployment
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.models.task_merge_approval import TaskMergeApproval
from app.models.task_status_log import TaskStatusLog
from app.schemas.delivery_time import DeliveryStagesWrite
from app.services.delivery_time_service import STAGES_RECORDED, DeliveryTimeService
from app.services.external_link_service import ExternalLinkService
from app.services.github_reconciliation_service import GitHubReconciliationService
from app.services.github_status_service import GitHubStatusService
from tests.support.transactions import reload_session_fixture

DAY = datetime(2026, 12, 1, tzinfo=UTC)
JOBS = json.loads((Path(__file__).parents[1] / "fixtures/workflow-run-jobs.json").read_text())
REPOSITORY = "example/project"
REPO = f"https://github.com/{REPOSITORY}"
R0, R1, R2, MERGE, MERGE_2 = ("0" * 40, "1" * 40, "2" * 40, "e" * 40, "f" * 40)
CI, ACCEPTANCE = (11, ".github/workflows/ci.yml"), (12, ".github/workflows/deployment-acceptance.yml")


def at(clock, day=DAY):
    """10:30 or 10:30:01 on the fixed day; a datetime stays as it is."""
    if clock is None or isinstance(clock, datetime):
        return clock
    hour, minute, *second = (int(part) for part in clock.split(":"))
    return day + timedelta(hours=hour, minutes=minute, seconds=second[0] if second else 0)


def z(clock):
    return None if clock is None else at(clock).isoformat().replace("+00:00", "Z")


def local(external_id, start=None, end=None, *, stage="local_qualification", revision=R1, **values):
    """One reported entry; a wait has no revision."""
    entry = {"stage": stage, "source": "local-ci", "instance": "host-1", "external_id": str(external_id),
             "started_at": z(start), "finished_at": z(end), **values}
    if stage != "wait":
        entry["revision"] = revision
    return {name: value for name, value in entry.items() if value is not None}


def hold(external_id, start=None, end=None, reason="publication_hold", **values):
    return local(external_id, start, end, stage="wait", reason=reason, evidence_url=f"{REPO}/issues/7", **values)


class World:
    """One project with one iteration, its deliveries, and a person who accepts them."""

    def __init__(self, db):
        self.db = db
        self.project = self.iteration = self.reviewer = None
        self.actors = 0

    async def actor(self, **values):
        self.actors += 1
        actor = AgentActor(**{"name": f"delivery-{self.actors}", "display_name": f"Delivery {self.actors}", "role": "worker",
                              "api_key_hash": f"delivery-key-hash-{self.actors}", "scopes": json.dumps(["work:execute"]), **values})
        self.db.add(actor)
        await self.db.flush()
        return actor

    async def task(self, **values):
        """A task in the world's one project and iteration."""
        if self.project is None:
            self.project = Project(name="Delivery")
            self.reviewer = Principal(kind="human", display_name="Reviewer")
            self.db.add_all([self.project, self.reviewer])
            await self.db.flush()
        if self.iteration is None:
            self.iteration = Iteration(name="Delivery", start_date=date(2026, 12, 1), end_date=date(2026, 12, 31),
                                       project_id=self.project.id, calendar=Calendar(name=f"Delivery {self.project.id}", year=2026))
            self.db.add(self.iteration)
            await self.db.flush()
        task = Task(**{"title": "Delivery", "project_id": self.project.id, "iteration_id": self.iteration.id, **values})
        self.db.add(task)
        await self.db.commit()
        return task

    async def run(self, task, start, end=None, *, status=None, revision=None, pull=None, actor=None, assignment=None, generation=1):
        actor = actor or await self.actor()
        run = AgentRun(task_id=task.id, actor_id=actor.id, started_at=at(start), ended_at=at(end), claim_generation=generation,
                       status=status or ("succeeded" if end else "running"), assignment_id=assignment,
                       commit_url=f"{REPO}/commit/{revision}" if revision else None,
                       pr_url=f"{REPO}/pull/{pull}" if pull else None)
        self.db.add(run)
        await self.db.commit()
        return run

    async def link(self, task, number):
        link = await ExternalLinkService(self.db).create_task_github_link(task.id, f"{REPO}/pull/{number}", commit=False)
        await self.db.commit()
        return link

    async def event(self, task, kind, clock, payload=None, *, actor=None):
        self.db.add(TaskEvent(task_id=task.id, event_type=kind, created_at=at(clock), payload=json.dumps(payload or {}),
                              actor_type="agent" if actor else "user", actor_id=actor.id if actor else None))
        await self.db.commit()

    async def review(self, task, assigned, decided=None, *, verdict="pass", state=None, pull=None, revision=None, merged=False):
        """A verification assignment, and its verdict or its approval before the merge."""
        actor = await self.actor()
        row = AgentTaskAssignment(task_id=task.id, actor_id=actor.id, purpose="verification", task_version=task.version,
                                  state=state or ("fulfilled" if decided else "queued"), created_at=at(assigned))
        self.db.add(row)
        await self.db.flush()
        if decided:
            approval = verdict == "pass" and pull is not None and not merged
            if approval:
                self.db.add(TaskMergeApproval(
                    task_id=task.id, assignment_id=row.id, actor_id=actor.id, approver_kind="agent", hold_reason="open",
                    reviewed_task_version=task.version, brief_revision=0, artifact_revision=0, task_context_digest="0" * 64,
                    commit_sha=revision, pr_url=f"{REPO}/pull/{pull}", evidence={}, created_at=at(decided)))
            await self.event(task, "agent.verification_approval" if approval else "agent.verification_verdict", decided,
                             {"assignment_id": row.id, "verdict": verdict, "task_version": task.version}, actor=actor)
            if verdict == "reject":
                self.db.add(self._record(task, decided, "reject"))
        await self.db.commit()
        return row

    def _record(self, task, clock, verdict):
        return TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version, brief_revision=0,
                                artifact_revision=0, principal_id=self.reviewer.id, verdict=verdict, reason="Checked",
                                evidence="", created_at=at(clock))

    async def status(self, task, clock, new):
        self.db.add(TaskStatusLog(task_id=task.id, from_status=task.status, to_status=new, changed_at=at(clock)))
        task.status = new
        await self.db.commit()

    async def accept(self, task, clock):
        """Close the task with a recorded acceptance."""
        await self.status(task, clock, "closed")
        task.accepted_at, task.accepted_by_principal_id, task.accepted_version = at(clock), self.reviewer.id, task.version
        await self.db.commit()

    async def delivered(self, *, start="09:00", end="09:50", accepted=None, revision=R1, pull=39, **values):
        """Submitted work with a linked pull request, accepted when a time is given."""
        task = await self.task(**values)
        await self.link(task, pull)
        await self.run(task, start, end, revision=revision, pull=pull)
        await self.status(task, end, "resolved")
        if accepted:
            await self.accept(task, accepted)
        return task

    async def release(self, *tasks, environment=None):
        release = Release(name="Delivery release", project_id=self.project.id, environment=environment, tasks=list(tasks))
        self.db.add(release)
        await self.db.commit()
        return release

    async def deploy(self, release, revision, clock, decision="accepted", *, environment="production"):
        row = ReleaseDeployment(
            release_id=release.id, project_id=release.project_id, deployment_key=f"{revision}{clock}"[-64:], environment=environment,
            source_revision=revision, deployed_at=at(clock), acceptance_decision=decision, recorded_via="person",
            receipt_digest=None if decision == "not_run" else "0" * 64)
        self.db.add(row)
        await self.db.commit()
        return row

    async def report(self, task, *entries, void=(), now=None):
        receipt = await DeliveryTimeService(self.db).record(
            task.id, DeliveryStagesWrite.model_validate({"entries": list(entries), "void": list(void)}), now=now or at("23:00"))
        await self.db.commit()
        return receipt

    async def catch_up(self, task):
        view = await GitHubReconciliationService(self.db).catch_up(task.id)
        await self.db.commit()
        await reload_session_fixture(self.db)  # A catch-up releases its read transaction before each request.
        await self.db.refresh(task)
        return view

    async def read(self, task):
        await self.db.commit()
        return (await DeliveryTimeService(self.db).for_task(task.id)).model_dump(mode="json")

    async def read_iteration(self):
        await self.db.commit()
        return (await DeliveryTimeService(self.db).for_iteration(self.iteration.id)).model_dump(mode="json")

    async def stage_events(self, task):
        from sqlalchemy import select
        rows = await self.db.scalars(select(TaskEvent).where(TaskEvent.task_id == task.id, TaskEvent.event_type == STAGES_RECORDED)
                                     .order_by(TaskEvent.id))
        return [json.loads(row.payload) for row in rows.all()]


def stage(read, name):
    return next(row for row in read["stages"] if row["stage"] == name)


def seconds(read, name):
    row = stage(read, name)
    return row["elapsed_seconds"], row["job_seconds"]


def parts(span):
    return tuple(span[name] for name in ("seconds", "working_seconds", "waiting_only_seconds", "unexplained_seconds"))


def codes(read, name):
    return {(item["code"], item["runs"]) for item in read["missing"] if item["stage"] == name}


def waits(read, reason):
    return [(item["seconds"], item["alone_seconds"]) for item in read["largest_waits"] if item["reason"] == reason]


def job(number, start, end, *, name="Backend", conclusion="success", created=None, attempt=1, status="completed", runner=7, steps=2):
    """A job as GitHub lists it. ``runner`` 0 or None with ``steps`` 0 is one that no runner took."""
    return {"id": number, "run_attempt": attempt, "name": name, "status": status,
            "conclusion": conclusion if status == "completed" else None, "created_at": z(created or start),
            "started_at": z(start), "completed_at": z(end), "runner_id": runner, "steps": [{} for _ in range(steps)]}


def real_shapes(prefix):
    """One job of each shape that GitHub was seen to give a completed job, with ids after ``prefix``."""
    none = {"created": "10:00", "steps": 0}
    return [
        job(prefix + 1, "10:00:10", "10:10:10", created="10:00", name="A"),
        job(prefix + 2, "10:00:10", "10:05:10", created="10:00", name="B", conclusion="failure"),
        job(prefix + 3, "10:00:10", "10:03:10", created="10:00", name="C", conclusion="cancelled"),
        job(prefix + 4, "10:00", "10:20", name="D", conclusion="cancelled", runner=0, **none),
        job(prefix + 5, "10:00", "09:59:59", name="E", conclusion="cancelled", runner=None, **none),
        job(prefix + 6, "10:00", "10:00", name="F", conclusion="skipped", runner=None, **none),
        job(prefix + 7, "10:00", "09:59:59", name="G", conclusion="skipped", runner=None, **none),
        # A rerun lists a job that passed again: created later, with its old runner, start and end.
        job(prefix + 8, "10:00:10", "10:10:10", created="10:30", name="A", attempt=2),
    ]


def is_real(item):
    """Whether GitHub was seen to give a completed job this shape: a runner always has steps and an end after its start."""
    if item["status"] != "completed":
        return True
    runner, steps, ran = bool(item["runner_id"]), bool(item["steps"]), item["completed_at"] > item["started_at"]
    return runner == steps and (ran or not runner)


class FakeActions:
    """A repository on GitHub: pull requests, commits, workflow runs, jobs and comparisons."""

    def __init__(self):
        self.pulls, self.commits, self.runs, self.jobs, self.compare = {}, {}, [], {}, {}
        self.requests = []
        # A path, a path with its page (".../jobs#2") or with its branch, and what GitHub answers there instead.
        self.failing: dict[str, httpx.Response | Exception] = {}
        # What the list of runs shows for a run in place of its row, for an answer with a wrong value.
        self.shown = {}
        self.token = "fixture-token"
        self.now, self.seconds_per_answer = 0.0, 0.0

    def pull(self, number=39, *, head=R1, branch="feature", opened="08:00", merged=None, merge=MERGE, repository=REPOSITORY,
             base="main", updated=None):
        self.pulls[number] = {
            "number": number, "title": "Add export", "state": "closed" if merged else "open", "draft": False, "merged": bool(merged),
            "merged_at": z(merged), "closed_at": z(merged), "created_at": z(opened), "updated_at": z(updated or merged or "09:55"),
            "merge_commit_sha": merge if merged else None, "head": {"sha": head, "ref": branch, "repo": {"full_name": repository}},
            "base": {"ref": base, "repo": {"full_name": REPOSITORY}}}
        self.commits.setdefault(number, [self.commit(head, opened)])

    @staticmethod
    def commit(sha, authored, *, committed=None, message="Work"):
        return {"sha": sha, "commit": {"message": message, "author": {"date": z(authored)},
                                       "committer": {"date": z(committed or authored)}}}

    def run(self, number, *jobs, revision=R1, branch="feature", event="pull_request", workflow=CI, created=None, status="completed",
            conclusion="success", attempt=1, updated=None, repository=REPOSITORY, real=True):
        """Add a workflow run, or replace the one with this number. ``real=False`` allows a job of a shape never seen."""
        assert not real or all(map(is_real, jobs)), "GitHub gives no completed job this shape."
        self.runs = [run for run in self.runs if run["id"] != number]
        self.runs.append({
            "id": number, "workflow_id": workflow[0], "path": workflow[1], "event": event, "head_branch": branch, "head_sha": revision,
            "run_attempt": attempt, "status": status, "conclusion": conclusion if status == "completed" else None,
            "created_at": z(created) or (jobs[0]["created_at"] if jobs else z("09:00")), "updated_at": z(updated or "12:00"),
            "head_repository": {"full_name": repository}})
        self.jobs[number] = list(jobs)

    def _listed(self, query):
        found = sorted(self.runs, key=lambda run: run["id"], reverse=True)
        if "branch" in query:
            window = query["created"][0]
            first, _, last = window.removeprefix(">=").partition("..")
            found = [run for run in found if run["head_branch"] == query["branch"][0] and run["created_at"] >= first
                     and (not last or run["created_at"] <= last)]
        if "head_sha" in query:
            found = [run for run in found if run["head_sha"] == query["head_sha"][0]]
        return [self.shown.get(run["id"], run) for run in found]

    @staticmethod
    def _page(rows, query, name):
        size, page = int(query["per_page"][0]), int(query["page"][0])
        return _json({"total_count": len(rows), name: rows[(page - 1) * size:page * size]})

    def _respond(self, request):
        path, query = request.url.path, parse_qs(request.url.query.decode())
        short = path.removeprefix(f"/repos/{REPOSITORY}")
        self.requests.append(short)
        self.now += self.seconds_per_answer
        failure = (self.failing.get(f"{short}#{query.get('page', ['1'])[0]}") or self.failing.get(short)
                   or self.failing.get(f"{short}?branch={query.get('branch', [''])[0]}"))
        if isinstance(failure, Exception):
            raise failure
        if failure is not None:
            return httpx.Response(failure.status_code, headers=failure.headers, content=failure.content)
        part = short.strip("/").split("/")
        if part[0] == "pulls":
            number = int(part[1])
            return _json(self.commits[number] if part[-1] == "commits" else self.pulls[number])
        if part[0] == "commits":
            return httpx.Response(200, json={"total_count": 1, "check_runs": [{"status": "completed", "conclusion": "success"}]})
        if part[0] == "compare":
            assert query["page"] == ["2"]  # The first page would bring every changed file.
            status = self.compare[part[1].split("...")[1]]
            return _json({} if status is None else {"status": status})
        assert part[:2] == ["actions", "runs"], short
        if len(part) == 2:
            return self._page(self._listed(query), query, "workflow_runs")
        assert part[3] == "jobs" and query["filter"] == ["all"], short
        return self._page(self.jobs[int(part[2])], query, "jobs")

    def install(self, monkeypatch):
        from app.services import delivery_time_github
        fake = self

        async def from_runtime(cls, session, transport=None):
            service = GitHubStatusService(session, transport=httpx.MockTransport(fake._respond))
            service.token = fake.token
            return service

        monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(from_runtime))
        monkeypatch.setattr(delivery_time_github, "monotonic", lambda: fake.now)
        return self

    def sent(self, part=""):
        """The requests since the last call that hold ``part``; the list starts again."""
        found = [path for path in self.requests if part in path]
        self.requests.clear()
        return found


def _json(body):
    """An answer as GitHub writes it: other characters escaped, so a lone surrogate can be sent."""
    return httpx.Response(200, content=json.dumps(body), headers={"Content-Type": "application/json"})


def rate_limited():
    return httpx.Response(403, headers={"x-ratelimit-remaining": "0"}, json={})


def broken(status=500):
    return httpx.Response(status, json={})


def moment(text):
    return datetime.fromisoformat(text).replace(tzinfo=UTC)


async def recorded_delivery(world, github):
    """A real delivery: saved, held for three days, then checked, merged, accepted and deployed within hours."""
    head, merge = "2" * 40, "9" * 40
    task = await world.task()
    await world.link(task, 39)
    await world.run(task, moment("2026-12-12T21:34:16"), moment("2026-12-12T21:54:07"), status="canceled")
    await world.run(task, moment("2026-12-16T05:21:14"), moment("2026-12-16T05:23:31"), revision=head, pull=39, generation=2)
    await world.status(task, moment("2026-12-16T05:23:31"), "resolved")
    await world.review(task, moment("2026-12-16T05:23:59"), moment("2026-12-16T05:24:45"), pull=39, revision=head)
    github.pull(head=head, opened=moment("2026-12-16T05:23:04"), merged=moment("2026-12-16T06:30:27"), merge=merge)
    github.commits[39] = [github.commit("1" * 40, moment("2026-12-12T22:13:09"), message=f"Fix\n\nWorkChord-Task: WC-{task.id}"),
                          github.commit(head, moment("2026-12-16T00:57:33"))]
    github.run(1, *JOBS["pull_request"], revision=head)
    github.run(2, *JOBS["merge"], revision=merge, event="push", branch="main")
    await world.catch_up(task)
    await world.accept(task, moment("2026-12-16T06:30:51"))
    await world.deploy(await world.release(task), merge, moment("2026-12-16T07:57:00"))
    return task


async def ranked_waits(world, github):
    """An iteration with four waits for a merge, one of them while checks ran, one for a worker and one that still lasts."""
    owners = {}
    for index, end in enumerate(("10:50", "10:20", "10:10")):  # 3000, 1200 and 600 seconds
        task = await world.delivered(pull=60 + index)
        await world.review(task, "09:50", "10:00", pull=60 + index, revision=R1)
        github.pull(60 + index, merged=end, merge=f"{index + 1:040x}", branch=f"branch-{index}")
        await world.catch_up(task)
        owners[int((at(end) - at("10:00")).total_seconds())] = task.id
    busy = await world.delivered(pull=70)
    await world.review(busy, "09:50", "10:00", pull=70, revision=R1)
    github.pull(70, merged="11:06:40", merge="9" * 40, branch="busy")
    github.run(701, job(1, "10:00", "11:05"), branch="busy")
    await world.catch_up(busy)
    late = await world.task()
    await world.run(late, "08:00", "09:00", status="failed")
    await world.run(late, "11:00", "11:10", revision=R1)
    blocked = await world.task()
    await world.event(blocked, "task_block", "10:00", {"reason": "Waiting"})
    return {**owners, 100: busy.id, 7200: late.id, "blocked": blocked.id}
