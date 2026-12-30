"""Saved work on the real application: one task, its PM, worker and reviewer, and a host that runs the commands in a thread.

The commands use ordinary HTTP clients. Here each of them sends its requests to the application of the test, on the loop
that the test runs in. Quota readings and the state of the plan are scripted, because both would need a supplier.
"""

import asyncio
from contextlib import asynccontextmanager
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
from types import SimpleNamespace

import httpx
from sqlalchemy import delete, select
import yaml

from app.cli import iteration_publish, iteration_supervisor
from app.cli.iteration_ci import Hold, collect_qualification, load_json
from app.cli.iteration_ci_jobs import PYTHON
from app.cli.iteration_delivery import deliver, runner_version
from app.cli.iteration_recovery import Resumption
from app.main import app
from app.models.agent import AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.team_member import TeamMember, TeamMemberProfileSkill
from app.services.github_status_service import GitHubStatusService
from app.services.pm_harness_service import SESSION_PREFIX
from app.utils.time import utc_now
from tests.support.host_names import toml
from tests.support.merge import record_verified_merge
from tests.support.saved_work import repository_state, unwritten
from tests.test_agent_routing_wave6_qualification import _assessment_command
from tests.test_iteration_coordinator import acknowledge_runtimes, routed_task_workspace
from tests.test_iteration_release import REPO, commit, git
from tests.test_pm_harnesses_and_ownership import ADMIN, attach_installation, new_key


ORIGIN = "http://localhost:8001"
URL = f"https://github.com/{REPO}"
KIND = "desk"
SKILL = "backend-python"


class GitHub(iteration_publish.GitHubCli):
    """The real provider adapter: Git talks to a bare repository, and `gh` to pull requests in memory."""

    def __init__(self, bare, root):
        super().__init__(self._command, repository_root=root)
        self.bare, self.pulls, self.pushes = bare, [], []
        # What happens to the next push, and how many reads still show a pull request as it was before one.
        self.lose_push, self.lose_create, self.late_reads, self.before = None, False, 0, {}

    def ref(self, name):
        found = subprocess.run(["git", "rev-parse", "--verify", "-q", f"refs/heads/{name}"], cwd=self.bare, capture_output=True, text=True)
        return found.stdout.strip() or None

    def _command(self, argv, **options):
        if argv[:2] == ["git", "push"]:
            assert not any(word.startswith(("-f", "--force", "+")) for word in argv), argv
            self.pushes.append(argv)
            lost, self.lose_push = self.lose_push, None
            if lost == "request":
                raise subprocess.TimeoutExpired(argv, 60)
            self.before = {pull["number"]: dict(pull) for pull in self.pulls}
            done = subprocess.run(argv, **options)
            for pull in self.pulls:
                if pull["state"] == "OPEN" and pull["headRefOid"] != self.ref(pull["headRefName"]):
                    # GitHub reads the target again with each push to the branch.
                    pull.update(headRefOid=self.ref(pull["headRefName"]), baseRefOid=self.ref("main"))
            if lost == "answer":
                raise subprocess.TimeoutExpired(argv, 60)
            return done
        if argv[0] != "gh":
            return subprocess.run(argv, **options)
        return subprocess.CompletedProcess(argv, 0, stdout=self._gh(argv[1:], options.get("input")))

    def _gh(self, words, text):
        value = {word: following for word, following in zip(words, words[1:]) if word.startswith("--")}
        if words[:2] == ["pr", "list"]:
            pulls = [pull for pull in self.pulls if pull["headRefName"] == value["--head"]]
            if self.late_reads and self.before and any(pull["headRefOid"] != self.before[pull["number"]]["headRefOid"] for pull in pulls):
                self.late_reads -= 1
                pulls = [self.before[pull["number"]] for pull in pulls]
            return json.dumps(pulls)
        if words[:2] == ["pr", "create"]:
            pull = self.open(value["--head"], number=70 + len(self.pulls))
            if self.lose_create:
                self.lose_create = False
                raise subprocess.TimeoutExpired(words, 60)
            return pull["url"]
        if words[:2] == ["pr", "view"]:
            return json.dumps(next(pull for pull in self.pulls if pull["number"] == int(words[2])))
        path = words[-1].removeprefix(f"repos/{REPO}/")
        if path.startswith("git/ref/heads/"):
            return json.dumps({"object": {"sha": self.ref(path.removeprefix("git/ref/heads/"))}})
        older, _, newer = path.removeprefix("compare/").partition("...")
        base = subprocess.run(["git", "merge-base", older, newer], cwd=self.bare, capture_output=True, text=True, check=True).stdout.strip()
        return json.dumps({"status": "ahead" if base == older else "diverged", "merge_base_commit": {"sha": base}})

    def open(self, branch, number=7, *, draft=True, state="OPEN"):
        self.pulls.append({"number": number, "url": f"{URL}/pull/{number}", "headRefName": branch, "headRefOid": self.ref(branch),
                           "headRepository": {"nameWithOwner": REPO}, "isCrossRepository": False, "isDraft": draft, "baseRefName": "main",
                           "baseRefOid": self.ref("main"), "state": state})
        return self.pulls[-1]


SSH = """#!/bin/sh
case "$2" in
  "git-receive-pack '{name}.git'") exec git receive-pack "$FIXTURE_BARE" ;;
  "git-upload-pack '{name}.git'") exec git upload-pack "$FIXTURE_BARE" ;;
  *) exit 1 ;;
esac
"""


class LiveWorld:
    def __init__(self, team, task, project, iteration, client, factory, root, monkeypatch, capsys):
        self.team, self.task_id, self.project, self.iteration = team, task.id, project.id, iteration.id
        self.client, self.factory, self.root, self.monkeypatch, self.capsys = client, factory, root, monkeypatch, capsys
        manifest = team.manifest
        self.specs = SimpleNamespace(pm=manifest.controller, worker=manifest.workers[0], second=manifest.workers[1], reviewer=manifest.verifiers[0])
        self.keys = {role: team.sink.keys[spec.actor_key] for role, spec in vars(self.specs).items()}
        self.actors = {role: team.actors[spec.actor_key] for role, spec in vars(self.specs).items()}
        self.member = task.assignee_id
        self.loop = asyncio.get_running_loop()
        self.lost, self.stops, self.requests, self.capacity, self.plan = [], [], [], {}, {}
        self.generation, self.sequence = 0, 0
        # Set by a test that expects a pass without a row.
        self.quiet = False
        self._make_repository()

    # -- the host ---------------------------------------------------------------------------------------

    def _make_repository(self):
        self.bare, self.checkout = self.root / "origin.git", self.root / "checkout"
        git(self.root, "init", "-q", "--bare", "-b", "main", str(self.bare))
        git(self.root, "clone", "-q", str(self.bare), str(self.checkout))
        for name, value in (("user.email", "worker@example.test"), ("user.name", "Worker")):
            git(self.checkout, "config", name, value)
        git(self.checkout, "checkout", "-q", "-b", "main")
        self._copy_checks()
        commit(self.checkout, "README.md")
        git(self.checkout, "push", "-q", "origin", "main")
        git(self.checkout, "remote", "set-url", "origin", f"git@github.com:{REPO}.git")
        self.github = GitHub(self.bare, self.checkout)
        tools = self.root / "bin"
        tools.mkdir()
        for name, text in (("gh", "#!/bin/sh\nexit 0\n"), ("ssh", SSH.format(name=REPO))):
            (tools / name).write_text(text)
            (tools / name).chmod(0o755)
        for name, value in (("PATH", f"{tools}:{os.environ['PATH']}"), ("GIT_SSH_COMMAND", shlex.quote(str(tools / "ssh"))),
                            ("GIT_SSH_VARIANT", "simple"), ("GIT_ALLOW_PROTOCOL", "ssh:file"),
                            ("FIXTURE_BARE", str(self.bare))):
            self.monkeypatch.setenv(name, value)

    def _copy_checks(self):
        """The candidate policy that a publication qualifies against, small enough to run here."""
        source = Path(__file__).resolve().parents[3]
        for relative in (".github/workflows/ci.yml", ".github/workflows/client-baseline.yml", "backend/app/ci_scope.py",
                         "scripts/ci/classify_change_scope.py", "scripts/ci/check_markdown_links.py", "backend/build-requirements.lock",
                         ".gitignore"):
            target = self.checkout / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / relative, target)
        (self.checkout / "config").mkdir()
        (self.checkout / "config/model-aware-routing-closeout.json").write_text("{}\n")
        path = self.checkout / ".github/workflows/ci.yml"
        workflow = yaml.safe_load(path.read_bytes())
        for job in ("changes", "docs"):
            workflow["jobs"][job]["runs-on"] = "self-hosted"
        workflow["jobs"]["docs"]["steps"][1] = {"uses": PYTHON, "with": {
            "python-version": platform.python_version(), "cache-dependency-path": "backend/build-requirements.lock"}}
        path.write_text(yaml.safe_dump(workflow, sort_keys=False))
        git(self.checkout, "add", ".")
        git(self.checkout, "commit", "-q", "-m", "Policy")

    def write_host(self, name, installation, credential):
        """The profiles and the state directory of one host."""
        home = self.root / name
        home.mkdir()
        self.monkeypatch.setenv(f"PM_{name.upper()}", credential)
        self.monkeypatch.setenv("OPERATOR_KEY", ADMIN["X-Admin-API-Key"])
        stages = '["plan", "execute", "merge", "deploy"]'
        (home / "instance.toml").write_text(f'''base_url = "{ORIGIN}"
secret_refs = {{ pm = "PM_{name.upper()}", operator = "OPERATOR_KEY" }}
authorized_stages = {stages}
requested_stages = {stages}
[dispatch]
project_id = {self.project}
iteration_id = {self.iteration}
repository = "{REPO}"
[coordinator]
actor_id = {self.actors["pm"].id}
installation_id = "{installation}"
secret_ref = "pm"
[delivery]
runner_version = "{runner_version()}"
operator_secret_ref = "operator"
''')
        (home / "host.toml").write_text(f'state_root = "{toml(home / "state")}"\nauthorized_stages = {stages}\n'
                                        f'[runtime.{KIND}]\nresume = "queue"\n[runtime.cloud]\nresume = "queue"\n')
        return home

    def branch(self, name="work", *files, start="main"):
        tree = self.root / f"tree-{name}"
        git(self.checkout, "worktree", "add", "-q", "--no-track", "-b", name, str(tree), start)
        for file in files or (f"{name}.md",):
            commit(tree, file, f"{name} of {file}\n")
        return tree, git(tree, "rev-parse", "HEAD")

    def publish(self, name, head=None):
        git(self.checkout, "push", "-q", str(self.bare), f"{head or name}:refs/heads/{name}")

    def move_target(self, *files):
        for file in files or ("landed.md",):
            commit(self.checkout, file, "target\n")
        git(self.checkout, "push", "-q", str(self.bare), "main:refs/heads/main")

    # -- requests of the commands ---------------------------------------------------------------------------

    async def serve(self, request):
        path = request.url.path
        self.requests.append((request.method, path))
        for stop in list(self.stops):
            if (answer := await stop(request)) is not None:
                return answer
        if self.lost and self.lost[0][:2] == (request.method, path.rsplit("/", 1)[-1]) and not self.lost[0][2]:
            self.lost.pop(0)
            raise httpx.ReadTimeout("The request was lost")
        response = await httpx.ASGITransport(app=app).handle_async_request(request)
        body = await response.aread()
        if self.lost and self.lost[0][:2] == (request.method, path.rsplit("/", 1)[-1]):
            self.lost.pop(0)
            raise httpx.ReadTimeout("The answer was lost")
        if response.is_success and path.endswith("/supplier-capacity"):
            answer = json.loads(body)
            row, = answer["agents"]
            row.update({"account_id": 3, "account_kind": "subscription", "status": "available", "available_units": "14",
                        "observation": {"state": "current"}, "windows": [{"stale": False, "remaining": "14", "reset_pending": False,
                                                                          "observed_at": utc_now().isoformat()}],
                        **self.capacity.get(row["actor_id"], {})})
            body = json.dumps(answer).encode()
        if response.is_success and f"/planning/iterations/{self.iteration}/readiness" in path:
            body = json.dumps({
                **json.loads(body), "checkpoints_done": 6, "risk_count": 0, "supplier_quota_issues": [], "has_schedule": True,
                "inverted_dependencies": [], **self.plan}).encode()
        return httpx.Response(response.status_code, content=body, headers={"content-type": response.headers.get("content-type", "")})

    def lose(self, name, *, committed, method="POST"):
        """Lose the next request whose path ends so, or only its answer."""
        self.lost.append((method, name, committed))

    def connect(self):
        """Send what the commands' own HTTP clients send to the application of this test."""
        world = self

        def submit(request, content):
            copy = httpx.Request(request.method, request.url, headers=request.headers, content=content)
            return asyncio.run_coroutine_threadsafe(world.serve(copy), world.loop)

        class Blocking(httpx.BaseTransport):
            def handle_request(self, request):
                return submit(request, request.read()).result(60)

        class Waiting(httpx.AsyncBaseTransport):
            async def handle_async_request(self, request):
                return await asyncio.wrap_future(submit(request, await request.aread()))

        def through(real, bridge):
            return lambda **options: real(**{**options, "transport": bridge()})

        self.monkeypatch.setattr(httpx, "Client", through(httpx.Client, Blocking))
        self.monkeypatch.setattr(httpx, "AsyncClient", through(httpx.AsyncClient, Waiting))

    # -- the people ----------------------------------------------------------------------------------------------

    async def call(self, role, method, path, body=None, *, status=None):
        """A request of one role, sent past the commands."""
        self.sequence += 1
        key = f"{role}-{self.sequence}"
        headers = ADMIN if role == "admin" else {"X-Agent-API-Key": self.keys[role]}
        response = await self.client.request(method, f"/api{path}", json=body, headers={
            **headers, "Idempotency-Key": key, "X-Correlation-ID": key, "X-Agent-Rationale": "A person's own step"})
        assert response.status_code == status if status else response.is_success, (path, response.status_code, response.text)
        return response.json()

    async def by_hand(self, method, path, body=None, *, status=None):
        """A step of the PM at another desk, which takes the writer session like every PM that writes."""
        identifier, credential = self.desk
        token = new_key(SESSION_PREFIX)
        writer = await self.client.get("/api/agent/me/pm-harnesses", headers={"X-Agent-API-Key": credential})
        self.generation = writer.json()["generation"]
        taken = await self.client.post(f"/api/agent/me/pm-harnesses/{identifier}/activate", headers={"X-Agent-API-Key": credential},
                                       json={"expected_generation": self.generation, "credential": token})
        assert taken.is_success, taken.text
        self.generation += 1
        self.keys["pm session"] = token
        return await self.call("pm session", method, path, body, status=status)

    async def task(self):
        return await self.call("admin", "GET", f"/tasks/{self.task_id}")

    async def history(self, title=None):
        """The task's timeline, oldest first."""
        items, cursor = [], ""
        while True:
            page = await self.call("admin", "GET", f"/tasks/{self.task_id}/timeline/page?limit=100{cursor}")
            items += page["items"]
            if not page["has_more"]:
                break
            cursor = f"&cursor={page['next_cursor']}"
        return [item for item in reversed(items) if title is None or item["title"] == title]

    async def assignments(self, purpose="execution"):
        return (await self.call("admin", "GET", f"/agent/assignments/page?task_id={self.task_id}&purpose={purpose}"))["items"]

    async def reason(self, number):
        async with self.factory() as db:
            return (await db.get(AgentTaskAssignment, number)).reason

    async def entry(self):
        return next(iter((await self.by_hand("GET", "/agent/recovery"))["items"]), None)

    async def assign(self, purpose="execution"):
        role = "worker" if purpose == "execution" else "reviewer"
        body = {"task_id": self.task_id, "actor_id": self.actors[role].id, "purpose": purpose,
                "expected_task_version": (await self.task())["version"], "reviewer_profile_id": self.actors["reviewer"].profile_id}
        if purpose == "execution":
            body["team_member_id"] = self.member
        return await self.by_hand("POST", "/agent/assignments", body)

    def model(self, role):
        return f"runtime-{getattr(self.specs, role).default_model_binding_key}"

    async def begin(self, role="worker", kind=KIND, session=None):
        work = await self.call(role, "GET", "/agent/me/work")
        assert work["state"] == "start_assigned", (work["state"], [
            item["blocker_codes"] for item in (work.get("next"), *work.get("blocked_assigned", [])) if item])
        body = {"assignment_id": work["next"]["assignment"]["id"], "queue_revision": work["queue_revision"], "model": self.model(role),
                "tool_name": kind}
        begun = await self.call(role, "POST", "/agent/me/work/begin", body)
        if session:
            await self.call(role, "POST", f"/agent/me/runs/{begun['run']['id']}/harness-sessions", {"kind": kind, "session_id": session})
        return begun

    @staticmethod
    def fence(begun, version=None):
        return {"assignment_id": begun["assignment"]["id"], "run_id": begun["run"]["id"], "claim_id": begun["claim_id"],
                "claim_generation": begun["claim_generation"], "expected_task_version": version or begun["task"]["version"]}

    async def seal(self, begun, commits=()):
        return await self.call("worker", "POST", "/agent/me/work/renew", {**self.fence(begun), "interruption_checkpoint": {
            "observed_model": self.model("worker"), "output_state": "retained", "commit_urls": [f"{URL}/commit/{head}" for head in commits]}})

    async def tuple(self):
        entry = await self.entry()
        return {"expected_task_version": entry["task"]["version"], "expected_claim_generation": entry["claim_generation"],
                "expected_live_assignment_ids": [row["id"] for row in entry["live_assignments"]],
                "expected_running_run_ids": entry["running_run_ids"], "reason": "The attempt has ended"}

    async def release(self):
        return await self.by_hand("POST", f"/agent/recovery/{self.task_id}/release", await self.tuple())

    async def estimate(self, run, head, hours=1.25, kind="local_commit"):
        return await self.by_hand("POST", f"/agent/recovery/{self.task_id}/estimate", {
            "expected_task_version": (await self.task())["version"], "run_id": run, "kind": kind, "evidence_revision": head,
            "remaining_hours": hours})

    async def assess(self, **levels):
        command = _assessment_command(task_version=(await self.task())["version"], required_skill_levels=levels, review_mode="independent")
        return (await self.by_hand("POST", f"/agent/planning/tasks/{self.task_id}/routing-assessment",
                                   command.model_dump(mode="json")))["assessment"]

    async def save(self, *files, kind=KIND, session=None, listed=True, published=None, **levels):
        """An attempt that was sealed, released, estimated and assessed; its run and its commit.

        ``published`` names what `run` lost of the attempt's first push, so that its journal stays on the first host.
        """
        await self.assign()
        self.begun = begun = await self.begin(kind=kind, session=session)
        self.tree, head = self.branch("work", *files)
        if published:
            self.github.lose_push = published
            await self.publish_run(begun, self.tree)
            self.keep(begun, "first")
        await self.seal(begun, [head] if listed else [])
        await self.release()
        await self.estimate(begun["run"]["id"], head)
        await self.assess(**levels)
        return begun["run"]["id"], head

    async def link(self, *places):
        """The PM links branches or pull requests to the task, each named as in its address, and assesses the new version."""
        links = [await self.by_hand("POST", f"/tasks/{self.task_id}/external-links/github", {"url": f"{URL}/{place}"}) for place in places]
        await self.assess()
        return [link["id"] for link in links]

    async def replace_worker(self, reviewer=None):
        """The PM plans the task for the second worker: its row in the iteration, its model and its skill."""
        second, task = self.actors["second"], await self.task()
        member, = await self.add(TeamMember(iteration_id=self.iteration, profile_id=second.profile_id, name="Second worker", position="Worker"))
        await self.grant_skill("second", 3)
        route = {**task["brief"]["routing"], "first_rung": {"catalog_key": self.specs.second.default_model_binding_key}}
        if reviewer:
            route["reviewer"] = {**route["reviewer"], "catalog_key": getattr(self.specs, reviewer).default_model_binding_key,
                                 "profile_id": self.actors[reviewer].profile_id}
        await self.by_hand("PATCH", f"/agent/planning/tasks/{self.task_id}", {
            "expected_version": task["version"], "assignee_id": member, "brief": {**task["brief"], "routing": route}})
        await self.confirm_runtimes()

    async def grant_skill(self, role, level):
        """Set the level of a member of the team in one skill. Each runtime has to confirm a changed profile."""
        profile = self.actors[role].profile_id
        async with self.factory() as db:
            await db.execute(delete(TeamMemberProfileSkill).where(TeamMemberProfileSkill.profile_id == profile,
                                                                  TeamMemberProfileSkill.skill_key == SKILL))
            db.add(TeamMemberProfileSkill(profile_id=profile, skill_key=SKILL, skill_name=SKILL, level=level))
            await db.commit()

    async def confirm_runtimes(self):
        await self.by_hand("GET", "/agent/recovery")
        self.team.sink.keys[self.specs.pm.actor_key] = self.keys["pm session"]
        await acknowledge_runtimes(self.client, self.team, self.specs.worker, self.specs.second, self.specs.reviewer)

    def show_commits(self, *commits):
        """Let WorkChord's own GitHub reads see the pull request with these commits, the last one as its head."""
        listing = [{"sha": head, "commit": {"author": {"email": "worker@example.test"}, "message": "Update"}} for head in commits]

        def respond(request):
            return httpx.Response(200, json=listing if request.url.path.endswith("/commits") else {
                "head": {"sha": commits[-1]}, "commits": len(commits)})

        async def github(cls, session):
            return GitHubStatusService(session, transport=httpx.MockTransport(respond))
        self.monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(github))

    async def submit(self, begun, head, number=7, role="worker"):
        criteria = begun["task"]["brief"]["acceptance_criteria"]
        return await self.call(role, "POST", "/agent/me/work/submit", {
            **self.fence(begun), "observed_model": self.model(role), "summary": "The guide is ready", "evidence": {"checks": "passed"},
            "criterion_progress": [{"criterion_id": row["id"], "criterion_revision": row["revision"], "state": "completed",
                                    "evidence": "Repeated"} for row in criteria],
            "commit_url": f"{URL}/commit/{head}", "commit_urls": [f"{URL}/commit/{head}"], "pr_url": f"{URL}/pull/{number}"})

    async def ask_review(self):
        """The PM's own step after a submission: assessment, verification preview, assignment."""
        assessment = await self.assess()
        reviewer = self.actors["reviewer"]
        await self.by_hand("POST", f"/agent/tasks/{self.task_id}/routing-preview", {
            "expected_task_version": assessment["task_version"], "assessment_id": assessment["id"], "purpose": "verification",
            "reviewer_profile_id": reviewer.profile_id})
        return await self.assign("verification")

    async def judge(self, verdict="pass", *, status=None, **body):
        """The reviewer's verdict on the queued review."""
        item, = (await self.call("reviewer", "GET", "/agent/me/reviews"))["items"]
        candidate = (item["assignment"]["review_selection"] or {}).get("candidate") or {}
        return await self.call("reviewer", "POST", "/agent/me/reviews/verdict", {
            "assignment_id": item["assignment"]["id"], "expected_task_version": item["task"]["version"], "verdict": verdict,
            "observed_model": self.model("reviewer"), "evidence": {"checks": "repeated"}, "reason": "Read and repeated",
            **({"reviewed_candidate_digest": candidate["digest"]} if candidate else {}), **body}, status=status)

    async def merge(self):
        """The provider confirms the merge of the task's pull request."""
        async with self.factory() as db:
            await record_verified_merge(db, self.task_id)
            for link in await db.scalars(select(ExternalLink).where(ExternalLink.entity_id == self.task_id, ExternalLink.status == "merged")):
                link.metadata_json = {**link.metadata_json, "merge_commit_sha": link.github_merge_observation["merge_commit_sha"]}
            await db.commit()

    async def close(self, approval):
        """The provider confirms the merge, and the reviewer closes the task from its approval."""
        await self.merge()
        return await self.call("reviewer", "POST", "/agent/me/reviews/merge-close", {
            "assignment_id": approval["assignment_id"], "approval_id": approval["id"]})

    async def change(self, model, number, **facts):
        """Change stored facts that no person can change by a request of one step."""
        async with self.factory() as db:
            row = await db.get(model, number)
            for name, value in facts.items():
                setattr(row, name, value)
            await db.commit()

    async def add(self, *rows):
        async with self.factory() as db:
            db.add_all(rows)
            await db.commit()
            return [getattr(row, "id", None) for row in rows]

    async def begin_recovery(self, commit, branch, *, run=1, reason=None, queue_class="recovery", event=True, assignment=None, **saved):
        """A begun attempt whose assignment WorkChord records as a recovery of saved work."""
        await self.assign()
        begun = await self.begin()
        mark = Resumption(commit, run, branch, "d" * 64, 1, KIND)
        payload = {"assignment_id": assignment or begun["assignment"]["id"], "actor_id": self.actors["worker"].id,
                   "reason": f"{mark.line()}\nFinish it" if reason is None else reason, "retained_work": {
                       "run_id": run, "kind": "local_commit", "evidence_revision": commit, "remaining_hours": 1, "estimate_state": "current",
                       **saved} if saved.get("kind", "local_commit") else None}
        async with self.factory() as db:
            (await db.get(AgentTaskAssignment, begun["assignment"]["id"])).queue_class = queue_class
            if event:
                db.add(TaskEvent(task_id=self.task_id, event_type="agent.recovery_requeued", actor_type="agent", actor_id=self.actors["pm"].id,
                                 payload=json.dumps(payload)))
            await db.commit()
        return begun

    # -- passes -----------------------------------------------------------------------------------------------------

    async def deliver(self, *extra, host="first"):
        """One pass in a thread of its own; its exit code, its output and the row of the task."""
        home = self.root / host
        self.requests.clear()
        self.capsys.readouterr()
        args = iteration_publish.build_parser().parse_args([
            "deliver", "--instance-profile", str(home / "instance.toml"), "--host-profile", str(home / "host.toml"), "--repository-root",
            str(self.checkout), "--expected-generation", str(self.generation), "--handover", *map(str, extra)])
        before, pushes = repository_state(self.checkout), len(self.github.pushes)
        code = await asyncio.to_thread(deliver, args, provider=self.github)
        assert unwritten([(method, path.removeprefix("/api")) for method, path in self.requests]) == []
        assert repository_state(self.checkout) == before and len(self.github.pushes) == pushes
        out = self.capsys.readouterr().out
        result = json.loads(out)
        # A person can have taken the writer session while the pass ran.
        self.generation = max(result.get("generation", 0), self.generation)
        assert not any(secret in out for secret in ("wcpm-", *self.keys.values())), out
        row = next((row for row in result.get("retained", ()) if row["task_id"] in (self.task_id, None)), None)
        assert row is not None or self.quiet, result
        return code, result, row

    async def step(self, *extra, **options):
        return (await self.deliver(*extra, **options))[2]

    async def decide(self, name="decision", **changes):
        row = await self.step()
        assert "proposal" in row, row
        packet = {**row["proposal"], "authorized": True, "decided_by": "the PM", "reason": "Finish the saved work", **changes}
        path = self.root / f"{name}.json"
        path.write_text(json.dumps(packet, ensure_ascii=False), encoding="utf-8")
        return "--decision", path

    # -- the worker's publication ---------------------------------------------------------------------------------------

    def packets(self, begun, tree):
        """The files that `run` needs for the candidate in this worktree, qualified by the project's own checks."""
        from qualify_iteration_job import issue_job

        self.monkeypatch.setenv("AGENT_API_KEY", self.keys["worker"])
        self.monkeypatch.setenv("WORKCHORD_BASE_URL", ORIGIN)
        self.monkeypatch.setenv("WORKCHORD_CI_QUALIFICATION_ROOT", str(self.root / "trusted"))
        head, branch, base = git(tree, "rev-parse", "HEAD"), git(tree, "branch", "--show-current"), self.github.ref("main")
        instance, run = f"{ORIGIN}/api", begun["run"]["id"]
        contract, checks = iteration_publish.project_ci_contract(tree, head, base)
        self.sequence += 1
        bundle, files = self.root / f"trusted/{REPO}/qualification-{self.sequence}", self.root / f"run-{run}"
        for name in ("Change scope", "Documentation checks"):
            assert issue_job(tree, bundle, base, head, name) == 0
        receipt = collect_qualification(tree, bundle, instance=instance, repository=REPO, project="demo", project_id=self.project,
                                        branch=branch, base="main", base_head=base, head=head)
        fence = {**self.fence(begun), "task_id": self.task_id}
        criteria = begun["task"]["brief"]["acceptance_criteria"]
        packets = {"receipt": receipt, "authorization": {
            "authorized": True, "instance": instance, "repository": REPO, "project": "demo", "project_id": self.project,
            "iteration_id": self.iteration, "branch": branch, "head": head, "actor_id": begun["run"]["actor_id"], "task_id": self.task_id,
            "assignment_id": fence["assignment_id"], "run_id": run, "base": "main", "base_head": base, "remote": "origin",
            "allowed_actions": ["git.push", "github.pull_request.create", "workchord.work.submit", "workchord.work.renew"],
            "required_ci_checks": checks, "ci_contract_sha256": contract,
            "ci_receipt_sha256": iteration_publish.validate_ci_receipt(receipt, head, "demo", checks, contract)},
            "submission": {
                "instance": instance, "project_id": self.project, "iteration_id": self.iteration,
                "criterion_ids": [row["id"] for row in criteria], "fence": fence, "payload": {
                    "criterion_progress": [{"criterion_id": row["id"], "criterion_revision": row["revision"], "state": "completed",
                                            "evidence": "The example was repeated"} for row in criteria],
                    "artifact_links": [f"{URL}/commit/{head}"], "commit_urls": [f"{URL}/commit/{head}"], "summary": "The guide is ready",
                    "evidence": {"checks": ["links passed"]}, "observed_model": self.model("worker")}}}
        files.mkdir(exist_ok=True)
        (bundle / "receipt.json").write_text(json.dumps(receipt))
        for name, packet in packets.items():
            (files / f"{name}.json").write_text(json.dumps(packet))
        return files

    def keep(self, begun, name, host="first"):
        """Put the journal of an attempt's `run` where the passes of a host read it."""
        place = self.root / host / "state" / "deliveries"
        place.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self.root / f"run-{begun['run']['id']}" / "journal.json", place / f"{name}.json")

    def status(self, journal, tree):
        """What `status` says about a saved journal."""
        self.capsys.readouterr()
        args = iteration_publish.build_parser().parse_args(["status", "--journal", str(journal), "--repository-root", str(tree)])
        iteration_supervisor.status(args)
        return json.loads(self.capsys.readouterr().out)

    async def publish_run(self, begun, tree, *, resume=False, journal=None):
        """`run` or `resume` for a begun attempt; the hold that ended it, and its journal."""
        files = self.root / f"run-{begun['run']['id']}"
        journal = journal or files / "journal.json"
        if resume:
            words = ["resume", "--submission", files / "submission.json"]
        else:
            files = self.packets(begun, tree)
            words = ["run", "--authorization", files / "authorization.json", "--ci-receipt", files / "receipt.json", "--submission",
                     files / "submission.json", "--title", "Update guide", "--body", "Evidence", "--authorize-publication"]
        self.requests.clear()
        args = iteration_publish.build_parser().parse_args([*map(str, words), "--journal", str(journal), "--repository-root", str(tree)])
        try:
            await asyncio.to_thread(iteration_supervisor.execute, args, provider=self.github)
            held = None
        except (Hold, httpx.HTTPError, OSError, subprocess.SubprocessError) as exc:
            held = exc
        self.capsys.readouterr()
        return held, load_json(journal) if journal.exists() else None

    def sent(self, *names):
        """The recovery writes that the last pass sent, in order."""
        names = names or ("requeue", "routing-assessment", "routing-preview")
        return [path.rsplit("/", 1)[-1] for method, path in self.requests if method == "POST" and path.rsplit("/", 1)[-1] in names]


@asynccontextmanager
async def live_world(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys):
    secrets = tmp_path / "secrets"
    secrets.mkdir(mode=0o700)
    team, task, project, iteration = await routed_task_workspace(
        db_session, db_session_factory, team_member_factory, task_factory, secrets, monkeypatch)
    async with httpx.AsyncClient(base_url=ORIGIN, transport=httpx.ASGITransport(app=app)) as client:
        manifest = team.manifest
        await acknowledge_runtimes(client, team, *manifest.workers, *manifest.verifiers)
        world = LiveWorld(team, task, project, iteration, client, db_session_factory, tmp_path, monkeypatch, capsys)
        pm, key, model = world.actors["pm"], world.keys["pm"], manifest.controller.default_model_binding_key
        world.desk = await attach_installation(client, pm, key, model, secrets, "desk")
        for name in ("first", "second"):
            world.write_host(name, *await attach_installation(client, pm, key, model, secrets, name))
        world.connect()
        yield world
