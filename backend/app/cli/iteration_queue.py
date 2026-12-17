"""Role-local adapters for self-polling runtimes. Only WorkChord connects the queues."""

from dataclasses import dataclass, field
import secrets

from app.cli.iteration_coordinator import Connection, positive, require


@dataclass(frozen=True)
class Runtime:
    connection: Connection
    actor: int
    project: int
    iteration: int
    model: str
    kind: str

    async def identify(self, role, scope):
        caps = await self.connection.call("/agent/capabilities")
        actor = caps["actor"]
        require(actor["id"] == self.actor and actor["role"] == role and actor["enabled"]
                and scope in actor["scopes"] and not caps.get("access_notice")
                and self.model.strip() and self.kind.strip(), "check_role_access", role)
        return actor

    def check(self, item, purpose):
        role = "worker" if purpose == "execution" else "verifier"
        a, t = item["assignment"], item["task"]
        require(a["actor_id"] == self.actor and a["purpose"] == purpose and a["task_id"] == t["id"]
                and t["project_id"] == self.project and t["iteration_id"] == self.iteration
                and not item["blocker_codes"], "check_queue_item", role, codes=item["blocker_codes"])
        return a, t

    async def begin(self):
        await self.identify("worker", "work:execute")
        queue = await self.connection.call("/agent/me/work")
        if queue["state"] == "no_work":
            return None
        require(queue["state"] == "start_assigned", "reconcile_current_assignment", "worker")
        a, t = self.check(queue["next"], "execution")
        context = await self.connection.call(f"/agent/tasks/{t['id']}/context?assignment_id={a['id']}")
        require(context["start_ready"] and not context["started"] and context["assignment"]["id"] == a["id"]
                and context["task"]["version"] == t["version"], "refresh_assignment", "worker")
        # A competing consumer must not receive another process's begin receipt.
        route = (t.get("brief") or {}).get("routing") or {}
        expected = (route.get("first_rung") or {}).get("configured_model_alias")
        require(not expected or expected == self.model, "check_execution_model", "worker")
        nonce = secrets.token_hex(16)
        result = await self.connection.call("/agent/me/work/begin",
            dict(assignment_id=a["id"], queue_revision=queue["queue_revision"], model=self.model,
                 trace_id=nonce, tool_name=self.kind), key="begin-" + nonce)
        require(result["assignment"]["id"] == a["id"] and result["run"]["assignment_id"] == a["id"]
                and result["run"]["actor_id"] == self.actor and result["task"]["id"] == t["id"]
                and result["run"]["status"] == "running", "reconcile_begin", "worker")
        return Attempt(self, result, context)

    async def review(self):
        actor = await self.identify("verifier", "verification:write")
        queue = await self.connection.call("/agent/me/reviews")
        if not queue["items"]:
            return None
        item = queue["items"][0]
        a, t = self.check(item, "verification")
        require(t["status"] == "resolved" and not t["claimed_by"]
                and a["reviewer_profile_id"] == actor["profile_id"], "refresh_verification", "verifier")
        route = (t.get("brief") or {}).get("routing") or {}
        expected = (route.get("reviewer") or {}).get("configured_model_alias")
        require(not expected or expected == self.model, "check_review_model", "verifier")
        selection = a.get("review_selection") or {}
        require(not selection.get("review_evidence"), "inspect_required_review_packet", "verifier")
        events = await self.connection.call(f"/agent/tasks/{t['id']}/context?assignment_id={a['id']}")
        require(events["assignment"]["id"] == a["id"] and events["task"]["version"] == t["version"],
                "refresh_verification", "verifier")
        matches = [e for e in events["timeline"] if e["title"] == "agent.work_submitted"
                   and e["item_type"] == "task_event" and e["actor_type"] == "agent"
                   and e["payload"]["task_version"] == t["version"]]
        require(len(matches) == 1, "reconcile_submitted_revision", "verifier")
        author = matches[0]["actor_id"]
        require(positive(author) and author != self.actor, "independent_review_required", "verifier")
        candidate = selection.get("candidate") or {}
        require(not candidate or candidate["run_id"] == matches[0]["payload"]["run_id"], "refresh_candidate", "verifier")
        return Review(self, a["id"], t["version"], t, matches[0]["payload"], author, candidate.get("digest"))


@dataclass(frozen=True)
class Attempt:
    runtime: Runtime
    receipt: dict = field(repr=False)
    context: dict = field(repr=False)

    def fence(self):
        r = self.receipt
        return dict(assignment_id=r["assignment"]["id"], run_id=r["run"]["id"],
                    expected_task_version=r["task"]["version"], claim_id=r["claim_id"],
                    claim_generation=r["claim_generation"])

    async def renew(self):
        data = self.fence()
        result = await self.runtime.connection.call("/agent/me/work/renew", data, key="renew-" + secrets.token_hex(16))
        refreshed = Attempt(self.runtime, result, self.context)
        require(refreshed.fence() == {**data, "expected_task_version": result["task"]["version"]},
                "reconcile_renewal", "worker")
        return refreshed

    async def submit(self, *, summary, evidence, criteria, commit_url=None, pr_url=None):
        data = self.fence()
        data.update(summary=summary, evidence=evidence, criterion_progress=criteria,
                    observed_model=self.runtime.model, commit_url=commit_url, pr_url=pr_url)
        result = await self.runtime.connection.call("/agent/me/work/submit", data, key=f"submit-{data['run_id']}")
        require(result["assignment"]["state"] == "fulfilled" and result["task"]["status"] == "resolved"
                and result["run"]["id"] == data["run_id"] and not result["task"]["claimed_by"],
                "reconcile_submission", "worker")
        return result["task"]["version"]


@dataclass(frozen=True)
class Review:
    runtime: Runtime
    assignment: int
    version: int
    task: dict = field(repr=False)
    submission: dict = field(repr=False)
    author: int
    digest: str | None

    async def decide(self, verdict, *, evidence, reason, return_to=None):
        await self.runtime.identify("verifier", "verification:write")
        require(verdict in ("pass", "reject") and reason.strip() and evidence, "record_findings", "verifier")
        data = dict(assignment_id=self.assignment, expected_task_version=self.version, verdict=verdict,
                    observed_model=self.runtime.model, evidence=evidence, reason=reason)
        if self.digest:
            data["reviewed_candidate_digest"] = self.digest
        if verdict == "reject":
            require(return_to is None or return_to == self.author, "check_original_worker")
            data["rework_actor_id"] = self.author
        result = await self.runtime.connection.call("/agent/me/reviews/verdict", data,
                                                    key=f"verdict-{self.assignment}-{self.version}")
        require(result["task"]["id"] == self.task["id"] and result["review_assignment"]["id"] == self.assignment,
                "reconcile_verdict", "verifier")
        return result
