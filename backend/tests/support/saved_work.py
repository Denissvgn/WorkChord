"""A stand-in WorkChord with tasks that wait in the recovery list, a real repository, and a scripted GitHub.

It follows the server where a command depends on it: a requeue is accepted only for the state it names and raises the
task version, an assessment belongs to one version, and a repeated key gets the recorded answer.
"""

from copy import deepcopy
from datetime import timedelta
import json
import os
import re
import subprocess

import httpx

from app.cli.iteration_ci import Hold
from app.cli.iteration_delivery import deliver
from app.utils.time import utc_now
from tests.test_iteration_coordinator import workspace
from tests.test_iteration_delivery import INSTALLATIONS
from tests.test_iteration_release import ADMIN, REPO, commit, git
from tests.test_iteration_release_target import SECRET


PM, WORKER, REVIEWER = 15, 16, 17
HOURS = 1.25
SCOPES = ["assignments:write", "planning:read", "planning:write", "recovery:read", "recovery:write"]
RUNTIME = "desk"


# The only requests with which a pass may change something for a task in the recovery list.
WRITES = re.compile(r"/agent/(me/pm-harnesses/[^/]+/activate|recovery/\d+/requeue|planning/tasks/\d+/routing-assessment|"
                    r"tasks/\d+/routing-preview)")


def unwritten(asked):
    """The agent requests of a pass that are neither a read nor one of its known writes."""
    return [(method, path) for method, path in asked if method != "GET" and path.startswith("/agent/") and not WRITES.fullmatch(path)]


def repository_state(root):
    """Each reference, worktree and uncommitted change of a repository."""
    trees = [line.removeprefix("worktree ") for line in git(root, "worktree", "list", "--porcelain").splitlines() if line.startswith("worktree ")]
    return git(root, "for-each-ref"), {tree: (git(tree, "rev-parse", "HEAD"), git(tree, "--no-optional-locks", "status", "--porcelain"))
                                       for tree in trees if os.path.isdir(tree)}


def refusal(status, code):
    return httpx.Response(status, json={"detail": {"code": code, "message": "refused"}})


class SavedWorld:
    """The fleet of the delivery tests with a server that also answers the PM's reads and recovery writes."""

    def __init__(self, fleet):
        self.fleet, self.host, self.root = fleet, fleet.first, fleet.first.checkout
        _, views, self.capacity, _, _ = workspace()
        self.views = {path: deepcopy(view) for path, view in views.items() if "31" not in path and "/tasks" not in path}
        self.pattern = deepcopy(views["/tasks/31"])
        self.feasibility = deepcopy(views["/agent/tasks/31/reviewer-feasibility"])
        self.preview = deepcopy(views["/agent/tasks/31/routing-preview"])
        self.scopes = list(SCOPES)
        self.iteration = self.views["/iterations/9"]
        self.iteration["project_id"] = 9
        self.project = self.views.pop("/projects/4")
        self.project["id"] = 9
        self.tasks, self.entries, self.runs, self.assignments, self.events = {}, {}, {}, {}, {}
        self.assessments, self.receipts, self.stages = {}, {}, {}
        # Tasks of the project that no recovery entry names, as the project's tree shows them, and numbers that no task has.
        self.elsewhere, self.missing = [], set()
        # Every request of a pass, and what a test does before one is answered.
        self.asked, self.writes, self.hooks = [], [], []
        self.pulls, self.unreadable = [], set()
        # The delivery prerequisites of a task. WorkChord answers them at a path of their own.
        self.edges = {}
        # What no output, journal or reason may name.
        self.private = [str(fleet.root)]
        self.numbers = iter(range(100, 10_000))
        self.real, fleet.authority.handler = fleet.authority.handler, self.handler
        self._script_provider()
        self.host.write_profiles(stages='["plan", "execute", "merge", "deploy"]', runtimes=f'[runtime.{RUNTIME}]\nresume = "queue"\n')
        git(self.root, "config", "user.email", "worker@example.test")
        git(self.root, "config", "user.name", "Worker")

    # -- Git and GitHub ------------------------------------------------------------------------

    def _script_provider(self):
        provider = self.provider = self.fleet.world.provider
        contains = provider.target_contains

        def reading(name, answer):
            def read(*args):
                if name in self.unreadable:
                    raise Hold(f"gh {name} failed; check host access and reconcile the journal before retrying")
                return answer(*args)
            setattr(provider, name, read)

        reading("current_base", provider.current_base)
        reading("default_branch", lambda root, remote: "main")
        reading("remote_head", lambda root, record: self.remote_head(record["branch"]))
        reading("pull_requests", lambda repository, branch: [deepcopy(row) for row in self.pulls if row["headRefName"] == branch])
        reading("pull_request_for_merge", lambda repository, number: deepcopy(next(row for row in self.pulls if row["number"] == number)))
        reading("target_contains", contains)

    @property
    def bare(self):
        return self.fleet.world.bare

    def remote_head(self, branch):
        found = subprocess.run(["git", "rev-parse", "--verify", "-q", f"refs/heads/{branch}"], cwd=self.bare, capture_output=True,
                               text=True).stdout.strip()
        return found or None

    def branch(self, name, *files, start="origin/main"):
        """A worktree of the host's repository on a new branch with one commit for each file."""
        tree = self.host.home / f"tree {name}"
        git(self.root, "worktree", "add", "-q", "--no-track", "-b", name, str(tree), start)
        for file in files or (f"{name}.txt",):
            commit(tree, file, name)
        return tree, git(tree, "rev-parse", "HEAD")

    def publish(self, name, head=None):
        """Put a branch at the remote, as the ended attempt did."""
        source = head or git(self.root, "rev-parse", name)
        git(self.root, "push", "-q", str(self.bare), f"{source}:refs/heads/{name}")

    def pull(self, number, branch, head, *, state="OPEN", draft=True, link=None):
        self.pulls.append({
            "number": number, "url": f"https://github.com/{REPO}/pull/{number}", "headRefName": branch, "headRefOid": head,
            "headRepository": {"nameWithOwner": REPO}, "isCrossRepository": False, "isDraft": draft, "baseRefName": "main",
            "baseRefOid": git(self.bare, "rev-parse", "main"), "state": state})
        if link is not None:
            self.link(link, "pull_request", number=number)

    def link(self, task_id, kind, **facts):
        self.tasks[task_id]["external_links"].append(self.linked(kind, **facts))

    def linked(self, kind, **facts):
        return {"id": next(self.numbers), "provider": "github", "url": f"https://github.com/{REPO}/{kind}/{len(facts)}",
                "metadata_json": {"github_type": kind, "repo_full_name": REPO, **facts}}

    def settle(self, task_id=41, *, branches=(), without=(), pulls=()):
        """The PM links branches to the task, takes links of branches and pull requests away, and assesses the new version."""
        kept = [row for row in self.tasks[task_id]["external_links"] if row["metadata_json"].get("branch") not in without
                and row["metadata_json"].get("number") not in pulls]
        self.edit(task_id, external_links=[*kept, *(self.linked("branch", branch=name) for name in branches)])
        self.assess(task_id)

    def move_target(self, *files):
        """Land something else on the target branch."""
        for file in files or ("landed.txt",):
            commit(self.fleet.world.repo, file, "target")
        git(self.fleet.world.repo, "push", "-q", "origin", "main")
        git(self.root, "fetch", "-q", str(self.bare), "+refs/heads/main:refs/remotes/origin/main")

    # -- WorkChord -------------------------------------------------------------------------------

    def save(self, task_id=41, *, worker=WORKER, seal=None, session=None, tree=True, kind=RUNTIME, **saved):
        """A task whose attempt was released with a sealed commit, reviewed and assessed by the PM."""
        head = saved.pop("commit", None)
        if head is None:
            self.tree, head = self.branch(f"work-{task_id}")
        run = 1000 + task_id
        row = {**deepcopy(self.pattern), "id": task_id, "version": 5, "project_id": 9, "status": "active", "external_links": [], "children": [],
               "dependencies": [], "min_start_date": None, "claim_expires_at": None, "displayed_state": "active", "is_accepted": False,
               "retained_work": {"run_id": run, "kind": "local_commit", "evidence_revision": head, "remaining_hours": HOURS,
                                 "estimate_state": "current", "previous_hours": None, "review_reason": None, **saved}}
        row["routing_check"]["assignee_profile_id"] = worker + 10
        self.tasks[task_id] = row
        self.runs[run] = {
            "id": run, "task_id": task_id, "actor_id": worker, "assignment_id": 2000 + task_id, "claim_generation": 1, "status": "canceled",
            "tool_name": kind, "model": "m", "harness_sessions": [{"kind": kind, "session_id": session}] if session else [],
            "execution_provenance": {"interruption_checkpoint": {
                "source": "sealed_worker_checkpoint", "output_state": "retained", "run_id": run, "actor_id": worker,
                "assignment_id": 2000 + task_id, "claim_generation": 1,
                "commit_urls": [f"https://github.com/{REPO}/commit/{head}"] if seal is None else seal}}}
        self.events[task_id] = []
        self.assess(task_id)
        self.list_entry(task_id)
        return head

    def list_entry(self, task_id, codes=("retained_output_pending_delivery",), **facts):
        """Show the task in the recovery list with these codes."""
        self.entries[task_id] = {"recovery_codes": list(codes), "live_assignments": [], "running_run_ids": [], "recent_runs": [],
                                 "claim_generation": 1, "claim_present": False, **facts}

    def assess(self, task_id):
        """The PM assesses the task at its present version."""
        row = {"id": next(self.numbers), "task_id": task_id, "task_version": self.tasks[task_id]["version"], "policy_conformant": True,
               "review_mode": "independent", "band": "standard", "axes": {"reasoning": 2, "ambiguity": 2, "context": 2, "risk": 2,
                                                                          "verification": 2},
               "required_skill_levels": {"python": 3}, "required_model": {}, "confidence": 0.9, "reason_codes": [],
               "rationale": "The PM's judgement"}
        self.assessments.setdefault(task_id, []).insert(0, row)
        return row

    def edit(self, task_id, **changes):
        """Any change of a task gives it a new version."""
        self.tasks[task_id].update(changes)
        self.tasks[task_id]["version"] += 1

    def add_worker(self, actor, account=3):
        """One more connected worker with the model of the first."""
        roster, team = self.views["/agent/actors"], self.views["/agent/team-setup/status"]["members"]
        row, member = deepcopy(roster[1]), deepcopy(team[1])
        row.update(id=actor, profile_id=actor + 10)
        row["eligible_model_bindings"][0]["id"] = actor + 30
        member.update(actor_id=actor, profile_key=f"worker-{actor}-profile")
        roster.append(row)
        team.append(member)
        self.capacity[actor] = {**deepcopy(self.capacity[WORKER]), "actor_id": actor, "account_id": account}

    def actor(self, actor):
        return next(row for row in self.views["/agent/actors"] if row["id"] == actor)

    def member(self, actor):
        return next(row for row in self.views["/agent/team-setup/status"]["members"] if row["actor_id"] == actor)

    # -- requests ----------------------------------------------------------------------------------

    def handler(self, request):
        path = request.url.path.removeprefix("/api")
        self.asked.append((request.method, path))
        for hook in list(self.hooks):
            if (answer := hook(request, path)) is not None:
                return answer
        operator = request.headers.get("X-Admin-API-Key") == ADMIN
        body = json.loads(request.content) if request.content else None
        answer = self.operator(path, request.url.params) if operator else self.agent(path, request.url.params, body, request)
        return self.real(request) if answer is None else answer

    def operator(self, path, params):
        parts = path.strip("/").split("/")
        if parts[0] == "tasks" and int(parts[1]) in self.tasks:
            if parts[2:] == ["timeline", "page"]:
                return self.page(params, list(reversed(self.events[int(parts[1])])), task_id=int(parts[1]))
            if parts[2:] == ["delivery-dependencies"]:
                return httpx.Response(200, json=self.edges.get(int(parts[1]), []))
            return httpx.Response(200, json=self.tasks[int(parts[1])])
        if parts[0] == "tasks" and int(parts[1]) in self.missing:
            return httpx.Response(404, json={})
        if path == "/agent/assignments/page" and int(params["task_id"]) in self.tasks:
            return self.page(params, [row for row in self.assignments.values() if row["task_id"] == int(params["task_id"])
                                      and row["purpose"] == params["purpose"]])
        if path == "/projects/9/tasks":
            return httpx.Response(200, json=list(self.tasks.values()) + self.elsewhere)
        if parts[:2] == ["agent", "runs"] and int(parts[2]) in self.runs:
            return httpx.Response(200, json=self.runs[int(parts[2])])
        if path == "/iterations/9":
            return httpx.Response(200, json=self.iteration)
        if path == "/agent/pipeline/page":
            return httpx.Response(200, json={"stage": params["stage"], "next_cursor": None, "items": [
                {"id": task} for task, stage in self.stages.items() if stage == params["stage"]]})
        return None

    @staticmethod
    def page(params, rows, **extra):
        start, size = int(params.get("cursor") or 0), 50
        more = start + size < len(rows)
        return httpx.Response(200, json={"items": rows[start:start + size], "has_more": more,
                                         "next_cursor": str(start + size) if more else None, **extra})

    def agent(self, path, params, body, request):
        parts = path.strip("/").split("/")
        if path == "/agent/me/pm-harnesses":
            status = self.fleet.authority.status()
            for row in status["installations"]:
                row["model_binding_key"] = "pm"
            return httpx.Response(200, json=status)
        if path.endswith("/activate"):
            return None
        if request.headers.get("X-Agent-API-Key") != self.fleet.authority.session and path not in (
                "/agent/capabilities", "/iterations/9"):
            return httpx.Response(401, json={})
        if path == "/agent/capabilities":
            view = deepcopy(self.views[path])
            view["scopes"] = view["actor"]["scopes"] = list(self.scopes)
            return httpx.Response(200, json=view)
        if path == "/supplier-capacity":
            return httpx.Response(200, json={"agents": [self.capacity[int(params["actor_id"])]]})
        if path == "/agent/assignments/page":
            return self.page(params, [row for row in self.assignments.values() if row["task_id"] == int(params["task_id"])
                                      and row["purpose"] == params["purpose"]])
        if path == "/projects/9":
            return httpx.Response(200, json=self.project)
        if path == "/agent/recovery":
            rows = [{"task": self.tasks[task], **entry} for task, entry in self.entries.items()]
            page = json.loads(self.page(params, rows).content)
            return httpx.Response(200, json={"items": page["items"], "pagination": {
                "has_more": page["has_more"], "next_cursor": page["next_cursor"]}})
        if path in self.views:
            return httpx.Response(200, json=self.views[path])
        task_id = next((int(part) for part in parts if part.isdigit()), None)
        if task_id not in self.tasks:
            return None
        task = self.tasks[task_id]
        if parts[0] == "tasks" and len(parts) == 2:
            return httpx.Response(200, json=task)
        if parts[-1] == "approvals":
            return httpx.Response(200, json={"task_id": task_id, "waiting_on": task.get("waiting_on", [])})
        if parts[-1] == "reviewer-feasibility":
            return self.judge_reviewer(task, params)
        if parts[-1] == "routing-assessments":
            return httpx.Response(200, json={"task_id": task_id, "assessments": self.assessments[task_id]})
        if parts[-1] == "routing-assessment" and body is None:
            newest = self.assessments[task_id][0]
            current = newest["task_version"] == task["version"]
            return httpx.Response(200, json={"state": "current" if current else "stale", "assessment": newest})
        self.writes.append((path, body, request.headers.get("Idempotency-Key")))
        return self.write(task, parts[-1], body, request)

    def judge_reviewer(self, task, params):
        answer = deepcopy(self.feasibility)
        worker, reviewer = (self.actor(int(params["executor_actor_id"])), self.actor(REVIEWER))
        answer.update(task_id=task["id"], task_version=task["version"], assessment_id=int(params["assessment_id"]),
                      executor_actor_id=worker["id"], executor_binding_id=int(params["executor_binding_id"]))
        answer["revisions"].update(task=str(task["version"]), assessment=params["assessment_id"], team=self.project["team_revision"],
                                   executor_queue=str(worker["queue_revision"]), reviewer_queue=str(reviewer["queue_revision"]))
        if codes := task.get("feasibility_codes"):
            answer.update(status="blocked", blocker_codes=codes)
        return httpx.Response(200, json=answer)

    def write(self, task, name, body, request):
        """A write that WorkChord knows from before gets the recorded answer."""
        key = request.headers.get("Idempotency-Key")
        if key in self.receipts:
            assert self.receipts[key][0] == body, "A repeated key came with another request"
            return httpx.Response(200, json=self.receipts[key][1])
        answer = getattr(self, {"requeue": "requeue", "routing-assessment": "add_assessment", "routing-preview": "add_preview"}[name])(
            task, body)
        if key is not None and answer.is_success:
            self.receipts[key] = body, json.loads(answer.content)
        return answer

    def requeue(self, task, body):
        entry = self.entries.get(task["id"])
        if task["version"] != body["expected_task_version"]:
            return refusal(409, "task_version_conflict")
        if entry is None or ([], [], entry["claim_generation"]) != (
                body["expected_live_assignment_ids"], body["expected_running_run_ids"], body["expected_claim_generation"]):
            return refusal(409, "agent_state_conflict")
        task["version"] += 1
        row = {"id": next(self.numbers), "task_id": task["id"], "actor_id": body["actor_id"], "purpose": "execution",
               "queue_class": "recovery", "state": "queued", "not_before": None, "task_version": task["version"], "reason": body["reason"]}
        self.assignments[row["id"]] = row
        self.actor(body["actor_id"])["queued_assignments"] += 1
        self.actor(body["actor_id"])["queue_revision"] += 1
        self.note(task["id"], "agent.recovery_requeued", assignment_id=row["id"], actor_id=body["actor_id"], task_version=task["version"],
                  reason=body["reason"], retained_work=task["retained_work"])
        self.kept = task["retained_work"]
        task["retained_work"] = None
        self.stages[task["id"]] = "start_ready"
        del self.entries[task["id"]]
        return httpx.Response(200, json={"task": task, "assignment": row, "cancelled_assignment_ids": [], "cancelled_run_ids": []})

    def add_assessment(self, task, body):
        if body["expected_task_version"] != task["version"]:
            return refusal(409, "task_version_conflict")
        row = self.assess(task["id"])
        row.update({key: value for key, value in body.items() if key != "expected_task_version"})
        return httpx.Response(201, json={"assessment": row})

    def add_preview(self, task, body):
        if self.assessments[task["id"]][0]["id"] != body["assessment_id"] or body["expected_task_version"] != task["version"]:
            return refusal(409, "routing_assessment_stale")
        if self.stages.get(task["id"]) is None:
            return httpx.Response(200, json={"hard_blocker_codes": ["task_status_incompatible"]})
        actor = self.actor(body["focus_actor_id"])
        answer, now = deepcopy(self.preview), utc_now()
        codes = task.get("preview_codes", [])
        row = {**answer["eligible_candidates"][0], "actor_id": actor["id"], "profile_id": actor["profile_id"],
               "model_binding_id": body["focus_model_binding_id"], "actor_queue_revision": actor["queue_revision"],
               "eligible": not codes, "hard_blocker_codes": codes}
        digest = f"{next(self.numbers):064d}"
        answer.update(task_id=task["id"], assessment_id=body["assessment_id"], current_task_version=task["version"],
                      assessment_task_version=task["version"], generated_at=now.isoformat(), expires_at=(now + timedelta(minutes=5)).isoformat(),
                      eligible_candidates=[] if codes else [row], exclusions=[row] if codes else [],
                      hard_blocker_codes=["no_eligible_candidate"] if codes else [], preview_digest=digest)
        listed = {"excluded_candidates": [{"actor_id": row["actor_id"], "model_binding_id": row["model_binding_id"],
                                           "hard_blocker_codes": codes}] if codes else []}
        self.note(task["id"], "agent.routing.preview_recorded", purpose="execution", task_version=task["version"],
                  assessment_id=body["assessment_id"], routing_preview_digest=digest, hard_blocker_codes=answer["hard_blocker_codes"],
                  recommended_actor_id=None if codes else actor["id"], **listed, **({"excluded_candidate_count": 1} if codes else {}))
        return httpx.Response(200, json=answer)

    def note(self, task_id, title, **payload):
        self.events[task_id].append({"item_type": "task_event", "title": title, "payload": payload, "actor_type": "agent", "actor_id": PM,
                                     "event_key": f"{len(self.events[task_id])}"})

    # -- passes --------------------------------------------------------------------------------------

    def run(self, *extra, host=None):
        """One pass; its exit code, the whole output, and the rows of the recovery list by task."""
        host = host or self.host
        self.writes.clear()
        self.asked.clear()
        self.fleet.monkeypatch.setenv("PM_INSTALLATION", INSTALLATIONS[host.installation])
        self.fleet.capsys.readouterr()
        before = None if self.hooks else repository_state(host.checkout)
        code = deliver(host.args(*extra), provider=self.provider)
        assert unwritten(self.asked) == [] and (before is None or repository_state(host.checkout) == before)
        out = self.fleet.capsys.readouterr().out
        assert not any(secret in out for secret in ("wcpm-", ADMIN, SECRET, *self.private)), out
        result = json.loads(out)
        rows = result.get("retained", ())
        for row in rows:
            assert {"next_action", "next_owner", "blocker", "retry_at", "retry_when"} <= set(row), row
            assert (row["next_action"] is None) is (row["next_owner"] is None), row
            assert row["next_action"] is None or row["blocker"] and row["retry_when"], row
        everything = (*result.get("deliveries", ()), *result.get("releases", ()), *rows)
        assert code == (2 if result["action"] == "hold" or any(row.get("next_action") for row in everything) else 0), result
        return code, result, {row["task_id"]: row for row in rows}

    def decide(self, task_id=41, name="decision", **changes):
        """The PM's file: the proposal of a pass with the approval, and what a test changes in it."""
        packet = {**self.step(task_id)["proposal"], "authorized": True, "decided_by": "the PM", "reason": "Finish the saved work", **changes}
        return self.file(name, {key: value for key, value in packet.items() if value is not ...})

    def file(self, name, packet):
        path = self.host.home / f"{name}.json"
        path.write_text(packet if isinstance(packet, str) else json.dumps(packet, ensure_ascii=False), encoding="utf-8")
        return "--decision", path

    def kinds(self):
        """The recovery writes of the last pass, in order."""
        return [path.rsplit("/", 1)[1] for path, _, _ in self.writes]

    def step(self, task_id=41, *extra):
        _, _, rows = self.run(*extra)
        return rows[task_id]


def said(row):
    """Who has to do what, in one tuple."""
    return row["next_action"], (row["next_owner"] or {}).get("role")
