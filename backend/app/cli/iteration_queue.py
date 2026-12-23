"""Role-local adapters for self-polling runtimes. Only WorkChord connects the queues."""

from contextlib import asynccontextmanager
from dataclasses import dataclass, field
import secrets

from app.cli.iteration_coordinator import (
    Connection, Pause, _AccessPause, _AGENT_CONTRACT, _CONTEXT_READ, _WORK_READ, _diagnostic_contact,
    _latest_diagnostic_contact, _matches_ids, _token_list, positive, require, utcnow,
)
from app.cli.iteration_ci import Hold
from app.cli.iteration_publish import _observed_link_ids
from app.project_access import NO_PROJECT_MEMBERSHIP


def _hold(reason, role, action, contact=None):
    hold = Pause(reason, role, contact)
    hold.corrective_action = action
    return hold


def _context_matches(context, assignment, task):
    if not isinstance(context, dict):
        return False
    a, t = context.get("assignment"), context.get("task")
    return (isinstance(a, dict) and isinstance(t, dict)
            and _matches_ids(a, id=assignment["id"], actor_id=assignment["actor_id"], task_id=task["id"])
            and _matches_ids(t, id=task["id"], version=task["version"]))


def _latest_submission(timeline, task):
    """Return the submission under review, or None when the task changed in any other way since.

    WorkChord gives every recorded pull request observation its own task version. Those
    observations leave the submitted work as it was. Each version since the submission must
    be one of them, on a pull request linked to this task.
    """
    try:
        submissions = [e for e in timeline if e["title"] == "agent.work_submitted"
                       and e["item_type"] == "task_event" and e["actor_type"] == "agent"]
        latest = max(e["payload"]["task_version"] for e in submissions)
        submission, = [e for e in submissions if e["payload"]["task_version"] == latest]
        if latest == task["version"]:
            return submission
        pulls = {row["id"] for row in task["external_links"] if row["provider"] == "github"
                 and row["metadata_json"].get("github_type") == "pull_request"}
        changes = [e for e in timeline if e["title"] == "task_context_changed" and e["item_type"] == "task_event"
                   and latest < e["payload"]["version"] <= task["version"]]
        if (sorted(e["payload"]["version"] for e in changes) == list(range(latest + 1, task["version"] + 1))
                and all(_observed_link_ids(e) <= pulls for e in changes)):
            return submission
    except (Hold, KeyError, TypeError, ValueError, AttributeError):
        pass
    return None


@dataclass(frozen=True)
class Runtime:
    connection: Connection
    actor: int
    project: int
    iteration: int
    model: str
    kind: str

    async def identify(
        self, role, scope, *alternative_scopes, features=(), operation="queue access", prior_contact=None,
    ):
        """Authorize from a fresh advertisement and use prior contact only for diagnostics."""
        try:
            caps = await self.connection.call("/agent/capabilities")
        except _AccessPause:
            raise Pause("check_role_access", role, prior_contact) from None
        except (Pause, RecursionError):
            raise _hold(
                "check_queue_contract", role,
                "Have the operator restore the WorkChord capability read before retrying.", prior_contact,
            ) from None
        now = utcnow()
        if not isinstance(caps, dict) or caps.get("api_contract") != _AGENT_CONTRACT:
            raise _hold("check_queue_contract", role,
                        f"Have the operator verify the WorkChord capability response and {_AGENT_CONTRACT} contract.",
                        prior_contact if not isinstance(caps, dict) else None)
        actor = caps.get("actor")
        require(isinstance(actor, dict) and _matches_ids(actor, id=self.actor) and actor.get("role") == role
                and actor.get("enabled") is True and actor.get("lifecycle_state", "active") == "active"
                and isinstance(self.model, str) and self.model.strip() and isinstance(self.kind, str) and self.kind.strip(),
                "check_role_access", role)
        contact = _latest_diagnostic_contact(prior_contact, _diagnostic_contact(actor, now))
        notice = caps.get("access_notice")
        if notice is not None:
            action = "Have the operator verify project access for this role."
            if isinstance(notice, dict) and notice.get("code") == NO_PROJECT_MEMBERSHIP:
                principal = notice.get("principal_id")
                subject = f"principal {principal}" if positive(principal) else "this role's principal"
                action = f"Ask the PM or workspace owner to restore project membership for {subject}."
            raise _hold("check_role_access", role, action, contact)
        actor_scopes = actor.get("scopes")
        advertised_scopes = caps.get("scopes")
        advertised_features = caps.get("features")
        if not all(_token_list(value) for value in (actor_scopes, advertised_scopes, advertised_features)):
            raise _hold("check_queue_contract", role,
                        "Have the operator restore valid WorkChord scope and feature lists.", contact)
        if set(advertised_scopes) != set(actor_scopes):
            raise _hold("check_queue_contract", role,
                        "Have the operator reconcile the capability scopes with the authenticated actor's scopes.", contact)
        scopes = (scope, *alternative_scopes)
        if not any(scope in actor_scopes for scope in scopes):
            raise _hold("actor_scope_mismatch", role,
                        f"Have the operator verify {' or '.join(scopes)} permission for {operation}.", contact)
        missing = [feature for feature in features if feature not in advertised_features]
        if missing:
            raise _hold("check_queue_capabilities", role,
                        f"Have the operator restore {' and '.join(missing)} before {operation}.", contact)
        return actor, contact

    @asynccontextmanager
    async def _authorize(self, role, *scopes, features, operation, prior_contact=None):
        actor, contact = await self.identify(role, *scopes, features=features, operation=operation,
                                             prior_contact=prior_contact)
        try:
            yield actor, contact
        except _AccessPause:
            raise _hold(
                "check_access", role,
                f"Have the operator verify the {role} credential, project access and "
                f"{' or '.join(scopes)} permission for {operation}.", contact,
            ) from None

    def check(self, item, purpose):
        role = "worker" if purpose == "execution" else "verifier"
        require(isinstance(item, dict), "check_queue_item", role)
        a, t, codes = item.get("assignment"), item.get("task"), item.get("blocker_codes")
        require(isinstance(a, dict) and isinstance(t, dict) and positive(a.get("id")) and positive(t.get("version"))
                and _matches_ids(a, actor_id=self.actor, task_id=t.get("id")) and a.get("purpose") == purpose
                and _matches_ids(t, project_id=self.project, iteration_id=self.iteration)
                and codes == [], "check_queue_item", role, codes=codes if isinstance(codes, list) else ())
        return a, t

    async def begin(self):
        async with self._authorize("worker", *_WORK_READ, features=("my-work-v1",),
                                   operation="reading the work queue") as (_, contact):
            queue = await self.connection.call("/agent/me/work")
        require(isinstance(queue, dict), "reconcile_current_assignment", "worker")
        if queue.get("state") == "no_work":
            return None
        require(queue.get("state") == "start_assigned" and queue.get("current") is None
                and positive(queue.get("queue_revision")), "reconcile_current_assignment", "worker")
        a, t = self.check(queue.get("next"), "execution")
        async with self._authorize("worker", *_CONTEXT_READ, features=("complete-task-context",),
                                   operation="reading task context", prior_contact=contact) as (_, contact):
            context = await self.connection.call(f"/agent/tasks/{t['id']}/context?assignment_id={a['id']}")
        require(isinstance(context, dict) and context.get("start_ready") is True and context.get("started") is False
                and _context_matches(context, a, t), "refresh_assignment", "worker")
        # A competing consumer must not receive another process's begin receipt.
        route = (t.get("brief") or {}).get("routing") or {}
        expected = (route.get("first_rung") or {}).get("configured_model_alias")
        require(not expected or expected == self.model, "check_execution_model", "worker", contact)
        nonce = secrets.token_hex(16)
        async with self._authorize("worker", "work:execute", features=("atomic-begin-submit", "fenced-claims"),
                                   operation="beginning work", prior_contact=contact):
            result = await self.connection.call("/agent/me/work/begin",
                dict(assignment_id=a["id"], queue_revision=queue["queue_revision"], model=self.model,
                     trace_id=nonce, tool_name=self.kind), key="begin-" + nonce)
        attempt = Attempt(self, result, context)
        require(attempt.fence()["assignment_id"] == a["id"] and _matches_ids(result["task"], id=t["id"]),
                "reconcile_begin", "worker")
        return attempt

    async def review(self):
        async with self._authorize("verifier", "verification:read", "verification:write",
                                   features=("verification-v1",), operation="reading the review queue") as (actor, contact):
            queue = await self.connection.call("/agent/me/reviews")
        require(isinstance(queue, dict) and isinstance(queue.get("items"), list), "refresh_verification", "verifier")
        if not queue["items"]:
            return None
        item = queue["items"][0]
        a, t = self.check(item, "verification")
        require(t["status"] == "resolved" and not t["claimed_by"]
                and _matches_ids(a, reviewer_profile_id=actor.get("profile_id")), "refresh_verification", "verifier")
        route = (t.get("brief") or {}).get("routing") or {}
        expected = (route.get("reviewer") or {}).get("configured_model_alias")
        require(not expected or expected == self.model, "check_review_model", "verifier", contact)
        selection = a.get("review_selection") or {}
        require(not selection.get("review_evidence"), "inspect_required_review_packet", "verifier")
        async with self._authorize("verifier", *_CONTEXT_READ, features=("complete-task-context",),
                                   operation="reading review context", prior_contact=contact) as (actor, _):
            require(_matches_ids(a, reviewer_profile_id=actor.get("profile_id")), "refresh_verification", "verifier")
            events = await self.connection.call(f"/agent/tasks/{t['id']}/context?assignment_id={a['id']}")
        require(_context_matches(events, a, t), "refresh_verification", "verifier")
        submission = _latest_submission(events.get("timeline"), events["task"])
        if submission is None:
            raise _hold("reconcile_submitted_revision", "verifier",
                        "Have the PM check what changed on the task after the worker's submission, "
                        "then arrange a new submission or verification assignment.", contact)
        author = submission["actor_id"]
        require(positive(author) and author != self.actor, "independent_review_required", "verifier")
        candidate = selection.get("candidate") or {}
        require(not candidate or candidate["run_id"] == submission["payload"]["run_id"], "refresh_candidate", "verifier")
        return Review(self, a["id"], t["version"], t, submission["payload"], author, candidate.get("digest"))


@dataclass(frozen=True)
class Attempt:
    runtime: Runtime
    receipt: dict = field(repr=False)
    context: dict = field(repr=False)

    def fence(self):
        r = self.receipt
        action = "Have the PM reconcile the current WorkChord run and claim before any further work writes."
        try:
            assignment, run, task = r["assignment"], r["run"], r["task"]
            data = dict(assignment_id=assignment["id"], run_id=run["id"], expected_task_version=task["version"],
                        claim_id=r["claim_id"], claim_generation=r["claim_generation"])
            claim = data["claim_id"]
            if (isinstance(claim, str) and 16 <= len(claim) <= 64 and claim == claim.strip()
                    and all(positive(data[field]) for field in
                            ("assignment_id", "run_id", "expected_task_version", "claim_generation"))
                    and _matches_ids(run, assignment_id=assignment["id"], actor_id=self.runtime.actor)
                    and ("actor_id" not in assignment or _matches_ids(assignment, actor_id=self.runtime.actor))
                    and ("task_id" not in assignment or _matches_ids(assignment, task_id=task.get("id")))
                    and ("task_id" not in run or _matches_ids(run, task_id=task.get("id")))
                    and ("claim_generation" not in run or _matches_ids(run, claim_generation=data["claim_generation"]))
                    and run["status"] == "running"):
                return data
        except (KeyError, TypeError, AttributeError):
            pass
        raise _hold("reconcile_claim", "worker", action)

    async def renew(self):
        data = self.fence()
        async with self.runtime._authorize("worker", "work:execute", features=("atomic-renew-v1",),
                                           operation="renewing work"):
            # Repeating a renewal whose reply was lost returns the receipt WorkChord already recorded.
            result = await self.runtime.connection.call("/agent/me/work/renew", data,
                                                        key=f"renew-{data['run_id']}-{data['expected_task_version']}")
        refreshed = Attempt(self.runtime, result, self.context)
        require(refreshed.fence() == {**data, "expected_task_version": result["task"]["version"]},
                "reconcile_renewal", "worker")
        return refreshed

    async def submit(self, *, summary, evidence, criteria, commit_url=None, pr_url=None):
        data = self.fence()
        data.update(summary=summary, evidence=evidence, criterion_progress=criteria,
                    observed_model=self.runtime.model, commit_url=commit_url, pr_url=pr_url)
        async with self.runtime._authorize("worker", "work:execute", features=("atomic-begin-submit",),
                                           operation="submitting work"):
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
        require(verdict in ("pass", "reject") and reason.strip() and evidence, "record_findings", "verifier")
        data = dict(assignment_id=self.assignment, expected_task_version=self.version, verdict=verdict,
                    observed_model=self.runtime.model, evidence=evidence, reason=reason)
        if self.digest:
            data["reviewed_candidate_digest"] = self.digest
        if verdict == "reject":
            require(return_to is None or return_to == self.author, "check_original_worker")
            data["rework_actor_id"] = self.author
        async with self.runtime._authorize("verifier", "verification:write", features=("verification-v1",),
                                           operation="recording a verdict"):
            # A rejection after a pass that awaits its merge is a new decision, not a repeat of the pass.
            result = await self.runtime.connection.call("/agent/me/reviews/verdict", data,
                                                        key=f"verdict-{self.assignment}-{self.version}-{verdict}")
        require(result["task"]["id"] == self.task["id"] and result["review_assignment"]["id"] == self.assignment,
                "reconcile_verdict", "verifier")
        return result
