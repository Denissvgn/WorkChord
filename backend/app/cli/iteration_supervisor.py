"""Resume an authorized candidate using host-independent operation receipts."""

from __future__ import annotations

from contextlib import ExitStack
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from time import monotonic as _monotonic

import httpx

from app.cli import iteration_publish as publication
from app.cli.iteration_ci import Hold, digest, journal_text, load_json, naming_files_beside, repeated, verify_qualification


FULFILLMENT_OBSERVED = "fulfillment_observed_pending_submit_confirmation"
SUBMIT_CONFIRMATION = "Fulfillment observed; resume with --submission pointing to the original protected packet to confirm the exact submit"
SUBMIT_ATTEMPTS_EXHAUSTED = "Exact submission could not be confirmed within the recorded attempts; coordinator must reconcile"
ATTEMPT_ALREADY_ISSUED = "Attempt already issued; reconcile external state or request operator intervention"
PUBLICATION_AUTHORIZATION_REQUIRED = "Run is prepared; authorize the scoped publication before resuming"
MERGE_AUTHORIZATION_REQUIRED = "Coordinator must authorize the independently reviewed merge"
WORKER_IDENTITY_MISMATCH = "Authenticated WorkChord actor differs from the authorized worker"
WORKER_ROWS_UNAVAILABLE = "The original worker assignment or run is unavailable; reconcile with WorkChord"
READBACK_ERRORS = (publication.WorkChordReadUnavailable, httpx.HTTPError, OSError, subprocess.SubprocessError)


class SupervisorNextAction(Exception):
    """A read-only inspection reached an action that requires resume."""

    def __init__(self, action, blocker=None, *, if_action_fails=None):
        self.action = action
        self.blocker = blocker
        self.if_action_fails = if_action_fails


class PublicationConflict(Hold):
    """An observed publication conflict requiring coordinator reconciliation."""


class PublicationAuthorizationRequired(Hold):
    """The prepared journal has no authority to publish yet."""


class SubmissionPacketRequired(Hold):
    """A worker can retry with the original protected packet."""


class DispatchUnavailable(Hold):
    """The operation has no remaining dispatch attempt."""

    def __init__(self, action):
        super().__init__(SUBMIT_ATTEMPTS_EXHAUSTED if action == "confirm_submit" else ATTEMPT_ALREADY_ISSUED)
        self.action = action


class CheckoutAttachmentFailed(Hold):
    """The checkout still needs its authorized upstream attached."""


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _date(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _owner(role: str, actor_id: int | None = None) -> dict:
    return {"role": role, "actor_id": actor_id}


@dataclass(frozen=True)
class NextStep:
    owner: dict
    action: str
    blocker: str | None = None
    if_effect_absent: NextStep | None = None
    if_effect_present: NextStep | None = None
    if_action_fails: NextStep | None = None
    recheck: bool = False


class Intervention(Hold):
    def __init__(self, message: str, fence_state: str):
        super().__init__(message)
        self.fence_state = fence_state


def _retry_read_step(record, blocker):
    owner = (_owner("coordinator") if record["stage"] in publication.SUBMITTED else
             _owner("worker", record["actor_id"]))
    return NextStep(owner, "retry_readback", blocker)


def _hold_step(record, exc):
    """Who acts next, with the reason as the journal keeps it."""
    reason = journal_text(exc)
    if isinstance(exc, Intervention) and exc.fence_state in {"expired", "lost", "stale"}:
        return NextStep(_owner("pm"), "recover_fence", reason)
    if isinstance(exc, PublicationAuthorizationRequired):
        return NextStep(_owner("coordinator"), "authorize_publication", reason)
    if isinstance(exc, PublicationConflict):
        return NextStep(_owner("coordinator"), "reconcile_publication", reason)
    if isinstance(exc, CheckoutAttachmentFailed):
        return NextStep(_owner("coordinator"), "attach_published_branch", reason)
    if isinstance(exc, SubmissionPacketRequired):
        return NextStep(_owner("worker", record["actor_id"]), "confirm_submit", reason)
    if isinstance(exc, READBACK_ERRORS):
        own = isinstance(exc, publication.WorkChordReadUnavailable)
        return _retry_read_step(record, reason if own else f"Read unavailable ({reason}); retry reconciliation")
    if owner := getattr(exc, "owner", None):
        # The caller that confirms a merge knows who has to act.
        return NextStep(_owner(owner), exc.action, reason)
    return NextStep(_owner("coordinator"), "reconcile", reason)


@dataclass(frozen=True)
class LeaseDeadline:
    expiry: str
    server_time: datetime
    sampled_at: float | None = None

    @property
    def remaining(self) -> timedelta:
        elapsed = timedelta(seconds=_monotonic() - self.sampled_at) if self.sampled_at is not None else timedelta()
        return _date(self.expiry) - self.server_time - elapsed


@dataclass(frozen=True)
class ServerSample:
    time: datetime
    sent_at: float
    received_at: float
    host_time: datetime | None

    def deadline(self, expiry):
        return LeaseDeadline(expiry, self.time, self.sent_at)


@dataclass(frozen=True)
class LiveOwnership:
    fence: dict
    version: int
    deadline: LeaseDeadline
    task_basis: dict
    reviewer_profile: int | None


class Journal:
    def __init__(self, path: Path, record: dict, *, read_only=False):
        self.path, self.record = path, record
        self.state = record["supervisor"]
        self.read_only = read_only
        self.server_clock = None
        self.dispatch_io_failed = False
        if record["schema_version"] != 2 or self.state["schema_version"] != 1:
            raise Hold("Unsupported supervisor journal format")
        if record["stage"] not in {"prepared", "pushing", "creating_pr", "pr_confirmed", "submitting",
                                   FULFILLMENT_OBSERVED, *publication.SUBMITTED}:
            raise Hold("Unknown supervisor journal stage; coordinator must reconcile")
        submit = self.state["operations"].get("submit", {})
        receipt = submit.get("receipt") or {}
        if receipt.get("source") == "fulfilled_claim_readback":
            submit["observation"] = {key: value for key, value in receipt.items() if key not in {"operation", "key"}}
            submit["receipt"] = None
            if self.state["last_receipt"] == receipt:
                self.state["last_receipt"] = None
            if record["stage"] in {publication.PENDING, publication.VERIFIED}:
                if self.state["fence"]["state"] in {"expired", "lost", "stale"}:
                    record.update(stage=FULFILLMENT_OBSERVED, coordinator_readback="required")
                else:
                    self.observe_fulfillment(submit, submit["observation"])
        if self.state["last_receipt"] is None and submit.get("observation"):
            # The journal sorts operation names on disk. For equal
            # timestamps, prefer the furthest confirmed publication step.
            order = {"renew": 0, "push": 1, "create_pr": 2, "merge": 3, "acceptance": 4}
            previous = (item["receipt"] for item in self.state["operations"].values() if item["receipt"])
            self.state["last_receipt"] = max(previous, default=None, key=lambda item: (
                _date(item["observed_at"]), order.get(item["operation"], -1), item.get("task_version", 0),
            ))

    def observe_fulfillment(self, operation, observation):
        operation["observation"] = observation
        self.observe_task_version(self.record["task_id"], observation.get("task_version"))
        self.record.update(stage=FULFILLMENT_OBSERVED, coordinator_readback="required")
        self.state.update(next_owner=_owner("worker", self.record["actor_id"]), blocked=SUBMIT_CONFIRMATION)
        self.state["fence"]["state"] = "released"
        self.state["fence"].pop("blocker", None)
        self.state.pop("recheck", None)
        self.state.pop("dispatch_blocker", None)
        self.state.pop("publication_blocker", None)

    def lease_deadline(self, *, confirmed=False):
        fence = self.state["fence"]
        observation = fence.get("lease_observation") or {}
        expiry = fence["expires_at"]
        if not confirmed:
            if observation:
                expiry = observation["expires_at"]
            response = (_pending_renewal(self.state) or {}).get("response")
            if response and response["task_version"] >= observation.get("task_version", fence["task_version"]):
                expiry = response["expires_at"]
        if expiry is None:
            return None
        if self.server_clock is not None:
            return self.server_clock.deadline(expiry)
        # A portable journal can estimate elapsed wall time across commands.
        # Only a fresh server sample can establish the deadline on a new host.
        server_time = _now()
        if observation:
            last_server_time = _date(observation["server_time"])
            if host_time := observation.get("host_time"):
                server_time = last_server_time + max(timedelta(), server_time - _date(host_time))
            else:
                server_time = max(last_server_time, server_time)
        return LeaseDeadline(expiry, server_time)

    def observe_task_version(self, task_id, version):
        publication._observe_task_version(self.record, task_id, version)

    def require_live_version(self, version):
        observed = self.state["fence"].get("observed_task_version")
        if observed is not None and observed > version:
            raise Intervention("Task version moved; WorkChord must reconcile the issued assignment", "stale")

    def observe_intervention(self, exc):
        self.state["fence"].update(state=exc.fence_state, blocker=journal_text(exc))

    def save(self):
        if not self.read_only:
            publication._write_atomic(self.path, self.record)

    def operation(self, name: str, intent: dict, *, key: str | None = None) -> dict:
        operations = self.state["operations"]
        if name not in operations:
            operations[name] = {
                "intent": intent, "key": key or "iteration-" + digest({
                    "candidate": self.record["head"], "instance": self.record["instance"],
                    "run": self.record["run_id"], "operation": name, "intent": intent,
                }),
                "attempts": [], "receipt": None,
            }
        operation = operations[name]
        if operation["intent"] != intent or (key is not None and operation["key"] != key):
            raise Hold("Operation no longer matches its persisted intent")
        return operation

    def interrupted(self):
        for operation in self.state["operations"].values():
            attempts = operation["attempts"]
            if attempts and attempts[-1]["outcome"] == "in_flight":
                attempts[-1].update(outcome="interrupted", finished_at=_now().isoformat())
        self.save()

    def check_dispatch(self, name, operation, *, after_restart=False):
        attempts = operation["attempts"]
        confirming = name in {"confirm_renewal", "confirm_submit"}
        if operation["receipt"] is None:
            if not attempts and not confirming:
                return
            if name in {"push", "renew", "submit", "confirm_renewal", "confirm_submit"} and len(attempts) == 1:
                outcome = attempts[0]["outcome"]
                if outcome in {"interrupted", "unconfirmed"} or (after_restart and outcome == "in_flight"):
                    return
        raise DispatchUnavailable(name)

    def dispatch(self, name, operation: dict, action, *, blocker=None, check_fence=None):
        self.check_dispatch(name, operation)
        if check_fence is not None:
            check_fence()
        if self.read_only:
            raise SupervisorNextAction(name, blocker)
        attempts = operation["attempts"]
        attempt = {"number": len(attempts) + 1, "outcome": "in_flight", "started_at": _now().isoformat()}
        attempts.append(attempt)
        self.save()
        if check_fence is not None:
            try:
                check_fence()
            except Intervention:
                # The intent is durable, but this process never issued it.
                attempts.pop()
                raise
        try:
            result = action(operation["key"])
        except (Hold, OSError, httpx.HTTPError, subprocess.SubprocessError) as exc:
            self.dispatch_io_failed = not isinstance(exc, Hold)
            uncertain = (isinstance(exc, (httpx.TransportError, OSError, subprocess.SubprocessError))
                         or isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code >= 500)
            error = {"type": type(exc).__name__}
            if isinstance(exc, httpx.HTTPStatusError):
                error["http_status"] = exc.response.status_code
            cause = exc.__cause__ or exc
            if isinstance(cause, subprocess.CalledProcessError):
                error["exit_code"] = cause.returncode
            attempt.update(outcome="unconfirmed" if uncertain else "failed",
                           error=error, finished_at=_now().isoformat())
            if self.dispatch_io_failed:
                self.state.pop("recheck", None)
                self.state.pop("dispatch_blocker", None)
                self.state.pop("publication_blocker", None)
                step = _offline_step(self)
                self.state.update(next_owner=step.owner, blocked=step.blocker)
                self.save()
            raise
        attempt.update(outcome="returned", finished_at=_now().isoformat())
        return result

    def receipt(self, name: str, operation: dict, evidence: dict):
        if operation["receipt"] is None:
            operation["receipt"] = {"operation": name, "key": operation["key"],
                                    "observed_at": _now().isoformat(), **evidence}
            self.state["last_receipt"] = operation["receipt"]
        self.save()


def _claim(workchord, journal):
    claims = workchord.worker_claims(observe_task_version=journal.observe_task_version)
    return next((claim for claim in claims if claim["task_id"] == journal.record["task_id"]), None)


def _worker_rows(workchord, journal):
    record = journal.record
    assignments = workchord.worker_assignments(record["task_id"], observe_task_version=journal.observe_task_version)
    runs = workchord.get(publication._WORKER_RUNS_PATH)
    match = {"task_id": record["task_id"], "actor_id": record["actor_id"]}
    assignment = next((row for row in assignments if row["id"] == record["assignment_id"]), {})
    run = next((row for row in runs if row["id"] == record["run_id"]), {})
    if not all(assignment.get(key) == run.get(key) == value for key, value in match.items()) or run.get(
        "assignment_id"
    ) != record["assignment_id"]:
        raise Intervention(WORKER_ROWS_UNAVAILABLE, "lost")
    return assignment, run


def _task_basis(task):
    return {"brief_sha256": digest(task["brief"]), "brief_revision": task["brief_revision"],
            "artifact_revision": task["artifact_revision"]}


def _live_fence(workchord, journal, *, pending_renewal=False):
    record, state = journal.record, journal.state
    claim = _claim(workchord, journal)
    saved = state["fence"]
    if claim is None:
        if journal.lease_deadline() is not None:
            _work_decision(workchord, journal)
        deadline = journal.lease_deadline()
        fence_state = "expired" if deadline and deadline.remaining <= timedelta() else "lost"
        raise Intervention("The worker claim is absent; WorkChord must recover the assignment", fence_state)
    if claim["claim_generation"] != saved["generation"] or digest(claim["claim_id"]) != saved["claim_sha256"]:
        raise Intervention("The worker fence changed; WorkChord must recover the assignment", "lost")
    claim_version = claim.get("version")
    expiry = claim["claim_expires_at"]
    expires_at = _date(expiry)
    version = saved["task_version"]
    # Only an already journaled renewal can explain an advanced version.
    # Its exact idempotency receipt is still required before adopting it.
    recovering = (pending_renewal and claim_version == version + 1
                  and expires_at > _date(saved["expires_at"]))
    decision = _work_decision(workchord, journal)
    sample = journal.server_clock
    deadline = sample.deadline(expiry)
    if deadline.remaining <= timedelta():
        raise Intervention("The worker fence expired; WorkChord must recover the assignment", "expired")
    item = decision.get("current") or {}
    task, assignment, run = (item.get(key) or {} for key in ("task", "assignment", "run"))
    if decision.get("state") != "resume":
        codes = [code for code in decision.get("recovery_codes", []) if re.fullmatch("[a-z0-9_]+", code)]
        detail = ", ".join(codes) or decision.get("state", "unknown")
        raise Intervention(f"WorkChord requires assignment reconciliation ({detail})", "stale")
    if type(claim_version) is not int or (claim_version != version and not recovering):
        raise Intervention("Task version moved; WorkChord must reconcile the issued assignment", "stale")
    identities = {"id": record["task_id"], "version": claim_version, "status": "active",
                  "project_id": record["project_id"], "iteration_id": record["iteration_id"]}
    if (any(task.get(key) != value for key, value in identities.items())
            or assignment.get("id") != record["assignment_id"] or assignment.get("state") != "accepted"
            or assignment.get("actor_id") != record["actor_id"] or assignment.get("task_id") != record["task_id"]
            or assignment.get("task_version") != claim_version
            or run.get("id") != record["run_id"] or run.get("status") != "running"
            or run.get("assignment_id") != record["assignment_id"] or run.get("actor_id") != record["actor_id"]
            or run.get("task_id") != record["task_id"] or run.get("claim_generation") != saved["generation"]):
        raise Intervention("Current WorkChord assignment, task or run differs from the journal", "stale")
    journal.require_live_version(claim_version)

    basis = _task_basis(task)
    if state["task_basis"] is not None and state["task_basis"] != basis:
        raise Intervention("WorkChord brief or artifact revision moved; refresh authorization", "stale")
    fence = {"assignment_id": record["assignment_id"], "run_id": record["run_id"],
             "claim_id": claim["claim_id"], "claim_generation": saved["generation"]}
    saved["lease_observation"] = {
        "task_version": claim_version, "expires_at": expiry, "server_time": sample.time.isoformat(),
    }
    if sample.host_time is not None:
        saved["lease_observation"]["host_time"] = sample.host_time.isoformat()
    saved.update(state="live", blocker=None)
    return LiveOwnership(fence, claim_version, deadline, basis, assignment.get("reviewer_profile_id"))


def _work_decision(workchord, journal):
    # Anchor at request start so time spent in WorkChord and in subsequent
    # checks consumes the safety window even when the host clock is behind.
    host_time, sent_at = _now(), _monotonic()
    decision = workchord.get("/agent/me/work")
    received_at = _monotonic()
    server_time = _date(decision["server_time"])
    previous = journal.server_clock
    if previous is not None:
        elapsed = server_time - previous.time
        # A clock step between samples makes the offset unreliable offline.
        # The server timestamps must fit between the two request windows.
        if (previous.host_time is None
                or not timedelta(seconds=sent_at - previous.received_at) <= elapsed
                <= timedelta(seconds=received_at - previous.sent_at)):
            host_time = None
    journal.server_clock = ServerSample(server_time, sent_at, received_at, host_time)
    items = (decision.get("current"), decision.get("next"), *decision.get("queue", []),
             *decision.get("blocked_assigned", []))
    for item in filter(None, items):
        task, assignment = (item.get(key) or {} for key in ("task", "assignment"))
        journal.observe_task_version(task.get("id"), task.get("version"))
        journal.observe_task_version(assignment.get("task_id"), assignment.get("task_version"))
    return decision


def _renew(workchord, journal, ownership):
    state = journal.state
    saved = state["fence"]
    operation = journal.operation(f"renew:{saved['task_version']}", {
        "task_version": saved["task_version"], "expires_at": saved["expires_at"],
        "lease_seconds": state["lease_seconds"],
    })
    intent = operation["intent"]
    fence = ownership.fence
    returned = operation.get("response")
    if returned is None:
        payload = {**fence, "expected_task_version": intent["task_version"], "lease_seconds": intent["lease_seconds"]}
        confirming = ownership.version != intent["task_version"]
        try:
            result = journal.dispatch(
                "confirm_renewal" if confirming else "renew", operation, lambda key: workchord.renew(payload, key),
                blocker="Renewal observed; resume to verify its receipt" if confirming else None,
                check_fence=lambda: _check_known_expiry(ownership.deadline),
            )
        except (DispatchUnavailable, Intervention):
            raise
        except Hold as exc:
            raise repeated(Intervention, exc, "unconfirmed") from exc
        version, expiry = result["task"]["version"], result["claim_expires_at"]
        if (result["claim_id"] != fence["claim_id"] or result["claim_generation"] != fence["claim_generation"]
                or result["assignment"]["id"] != fence["assignment_id"] or result["run"]["id"] != fence["run_id"]
                or result["task"]["id"] != journal.record["task_id"]
                or version != intent["task_version"] + 1 or version < ownership.version
                or _date(expiry) <= _date(intent["expires_at"]) or _task_basis(result["task"]) != state["task_basis"]):
            raise Intervention("Renewal response does not bind the original live assignment", "stale")
        operation["response"] = returned = {"task_version": version, "expires_at": expiry}
        journal.save()
    # Recheck the version and expiry against the live claim and work decision.
    observed = _live_fence(workchord, journal, pending_renewal=True)
    if observed.version != returned["task_version"] or _date(observed.deadline.expiry) != _date(returned["expires_at"]):
        raise Intervention("Returned renewal receipt differs from live WorkChord ownership", "stale")
    if journal.read_only:
        raise SupervisorNextAction("confirm_renewal", "Resume to verify the saved renewal receipt")
    state["fence"].update(**returned, state="live")
    journal.receipt("renew", operation, returned)
    return observed


def _pending_renewal(state):
    return state["operations"].get(f"renew:{state['fence']['task_version']}")


def _known_renewed_lease(state, renewal):
    fence = state["fence"]
    observation = fence.get("lease_observation") or {}
    return bool(renewal.get("response")) or observation.get("task_version", 0) > fence["task_version"]


def _can_renew(state):
    return "workchord.work.renew" in state["allowed_actions"]


def _require_renewal_authority(state):
    if not _can_renew(state):
        raise Intervention("Scoped renewal authority is required to confirm the outstanding renewal", "unconfirmed")


def _renewal_due(record, remaining, renewal_allowed):
    state = record["supervisor"]
    # Stagger renewals across workers while keeping at least half the requested lease.
    threshold = state["lease_seconds"] * (0.5 + (record["run_id"] % 11) / 66)
    return renewal_allowed and _can_renew(state) and remaining <= timedelta(seconds=threshold)


def _require_dispatch_window(state, remaining, renewal_allowed):
    _check_expiry(remaining)
    if remaining <= timedelta(seconds=90):
        if renewal_allowed and not _can_renew(state):
            raise Intervention("The live lease is too short; scoped renewal authority is required", "live")
        raise Intervention("The live lease is too short to safely finish the outstanding operation", "live")


def _live_worker(workchord, journal, *, renewal_allowed=True):
    record, state = journal.record, journal.state
    pending_renewal = _pending_renewal(state) is not None
    ownership = _live_fence(workchord, journal, pending_renewal=pending_renewal)
    if state["task_basis"] is None:
        try:
            context = workchord.validate_live_brief(record["task_id"], record["assignment_id"],
                                                    record["submission_payload"]["criterion_progress"],
                                                    observe_task_version=journal.observe_task_version)
            _note_saved_work(journal, context)
        finally:
            # The context read can move past the fence even if brief validation fails.
            journal.require_live_version(ownership.version)
    state["task_basis"] = ownership.task_basis
    state["reviewer_profile_id"] = ownership.reviewer_profile
    # Retain the original expiry in an outstanding intent until its receipt
    # is verified. Provider commands are bounded at 60 seconds.
    if not pending_renewal:
        state["fence"]["expires_at"] = ownership.deadline.expiry
    journal.save()

    _check_known_expiry(ownership.deadline)
    if pending_renewal:
        _require_renewal_authority(state)
        ownership = _renew(workchord, journal, ownership)

    if _renewal_due(record, ownership.deadline.remaining, renewal_allowed):
        ownership = _renew(workchord, journal, ownership)
    _require_dispatch_window(state, ownership.deadline.remaining, renewal_allowed)
    return ownership


def _expected_submission(record):
    return {**publication._submission_payload(record), "pr_url": record["pr"]["url"],
            "commit_url": f"https://github.com/{record['repository']}/commit/{record['head']}",
            "branch_url": f"https://github.com/{record['repository']}/tree/{record['branch']}"}


def _worker_observation(workchord, journal, operation):
    record = journal.record
    assignment, run = _worker_rows(workchord, journal)
    if assignment["state"] != "fulfilled":
        if assignment["state"] == "accepted" and run["status"] == "running":
            fence = journal.state["fence"]
            if fence.get("blocker") == WORKER_ROWS_UNAVAILABLE:
                # The scoped rows are visible again. A separate fence check
                # is still required before any new submit.
                fence.update(state="unconfirmed", blocker=None)
            return None
        raise Intervention("Original assignment is neither live nor fulfilled; WorkChord must reconcile", "lost")
    expected = _expected_submission(record)
    version = assignment.get("task_version")
    claim = _claim(workchord, journal)
    if (run["status"] not in {"succeeded", "completed"}
            or run.get("claim_generation") != journal.state["fence"]["generation"]
            or any(run.get(key) != expected[key] for key in ("pr_url", "commit_url", "summary", "artifact_links"))
            or type(version) is not int or version != operation["intent"]["task_version"] + 1
            or claim is not None and publication._claim_may_cover_generation(claim, run.get("claim_generation"))):
        raise Intervention("Fulfilled worker assignment does not match the journaled submission", "lost")
    return {"assignment_id": assignment["id"], "run_id": run["id"], "actor_id": record["actor_id"],
            "task_version": version, "assignment_state": assignment["state"], "run_status": run["status"],
            "pr_url": run["pr_url"], "commit_url": run["commit_url"]}


def _submit(workchord, journal):
    record, state = journal.record, journal.state
    operation = state["operations"].get("submit")
    renewal_allowed = operation is None
    ownership = _live_worker(workchord, journal, renewal_allowed=renewal_allowed)
    fence = {**ownership.fence, "expected_task_version": ownership.version}
    operation = journal.operation("submit", {"task_version": fence["expected_task_version"],
                                             "pr_number": record["pr"]["number"]},
                                  key=record["submission_key"])
    record["stage"] = "submitting"
    _dispatch_submit(workchord, journal, operation, fence, check_fence=lambda: _require_dispatch_window(
        state, ownership.deadline.remaining, renewal_allowed,
    ))


def _dispatch_submit(workchord, journal, operation, fence, *, confirming=False, check_fence=None):
    record = journal.record
    payload = publication._validated_submission({**_expected_submission(record), **fence})
    record["submission_payload"] = {key: payload[key] for key in record["submission_payload"]}
    action = "confirm_submit" if confirming else "submit"
    result = journal.dispatch(action, operation, lambda key: workchord.submit(payload, key), check_fence=check_fence)
    if fence["claim_id"] in json.dumps(result):
        raise Hold("Server response contains a protected claim token; coordinator must reconcile")
    record["submission_readback"] = result
    journal.save()
    _confirm_submission(workchord, journal, operation, result)


def _confirm_submission(workchord, journal, operation, result):
    record = journal.record
    version = result["task"]["version"]
    if (version != operation["intent"]["task_version"] + 1
            or result["run"]["claim_generation"] != journal.state["fence"]["generation"]):
        raise Hold("Atomic submission receipt differs from the journaled fence")
    readback = workchord.readback(record, _expected_submission(record), result,
                                 observe_task_version=journal.observe_task_version)
    if journal.read_only:
        raise SupervisorNextAction("confirm_submit", "Resume to verify the saved atomic submission receipt")
    record["verified_readback"] = readback
    record.update(stage=publication.PENDING, coordinator_readback="required")
    journal.state.update(next_owner=_owner("coordinator"), blocked=None)
    journal.state["fence"]["state"] = "released"
    journal.receipt("submit", operation, {"task_version": version, "source": "atomic_submission_receipt"})


def _recover_submission(workchord, journal, operation, observed, packet):
    journal.observe_fulfillment(operation, observed)
    if result := journal.record.get("submission_readback"):
        _confirm_submission(workchord, journal, operation, result)
        return
    # Scoped assignment/run reads omit the submission key and evidence. Only
    # the exact same-key request can recover the server's atomic receipt.
    journal.check_dispatch("confirm_submit", operation)
    if journal.read_only:
        raise SupervisorNextAction("confirm_submit", SUBMIT_CONFIRMATION)
    journal.save()
    if packet is None:
        return
    try:
        fence = load_json(packet, "the submission packet").get("fence")
    except Hold as exc:
        raise repeated(SubmissionPacketRequired, exc) from exc
    if not isinstance(fence, dict) or digest(fence) != journal.record["fence_sha256"]:
        raise SubmissionPacketRequired("Protected submission packet does not match the journaled original fence")
    _dispatch_submit(workchord, journal, operation, {
        "assignment_id": fence["assignment_id"], "run_id": fence["run_id"],
        "claim_id": fence["claim_id"], "claim_generation": fence["claim_generation"],
        "expected_task_version": operation["intent"]["task_version"],
    }, confirming=True)


def _attach_published_branch(provider, journal, root):
    try:
        attached = provider.published_branch_attached(root, journal.record)
        if not attached and not journal.read_only:
            provider.attach_published_branch(root, journal.record)
            attached = True
    except (Hold, OSError, subprocess.SubprocessError) as exc:
        raise repeated(CheckoutAttachmentFailed, exc, before="Cannot attach the published branch: ") from exc
    if attached:
        if journal.state.pop("recheck", None) is not None:
            journal.save()
        return
    step = _attachment_step(journal, root)
    raise SupervisorNextAction(step.action, step.blocker, if_action_fails=step.if_action_fails)


def _note_saved_work(journal, context):
    """Keep which saved work a recovery assignment continues, when `deliver` requeued it for that work."""
    from app.cli.iteration_recovery import resumption

    record, state = journal.record, journal.state
    if (context.get("assignment") or {}).get("queue_class") != "recovery" or "resumed_from" in state:
        return
    event = next((item["payload"] for item in context.get("timeline", []) if item["title"] == "agent.recovery_requeued"
                  and item["payload"].get("assignment_id") == record["assignment_id"]), None)
    if event is None:
        raise PublicationConflict("WorkChord names no requeue for this recovery assignment; coordinator must reconcile before publication")
    saved, mark = event.get("retained_work"), resumption(event.get("reason"))
    if saved and mark:
        state["resumed_from"] = {"run_id": saved["run_id"], "commit": saved["evidence_revision"], "branch": mark.branch}


def _in_history(root, older, newer):
    """Whether this repository shows one commit in the history of another."""
    return subprocess.run(["git", "merge-base", "--is-ancestor", older, newer], cwd=root, capture_output=True, timeout=15).returncode == 0


def _confirm_saved_work(journal, root):
    """Hold a candidate that does not continue the saved commit on the branch of the ended attempt."""
    resumed, record = journal.state.get("resumed_from"), journal.record
    if resumed is None:
        return
    commit, branch, way_out = resumed["commit"], resumed["branch"], (
        "or end this run, and the PM requeues the task by hand for a fresh start")
    if branch and branch != record["branch"]:
        raise PublicationConflict(f"This attempt continues branch {branch}. Publish from it, {way_out}")
    if not _in_history(root, commit, commit):
        raise PublicationConflict(f"This repository does not have the saved commit {commit}. Fetch it before publication")
    if not _in_history(root, commit, record["head"]):
        raise PublicationConflict(f"The candidate does not contain commit {commit}, the saved work of run {resumed['run_id']}. "
                                  f"Merge that commit into the candidate, {way_out}")


def _earlier_head(workchord, provider, journal, root):
    """The remote head that a resumed attempt may move forward: the saved commit, or one before it, on its own branch."""
    record, state = journal.record, journal.state
    if "resumed_from" not in state:
        try:
            _note_saved_work(journal, workchord.get(
                f"/agent/tasks/{record['task_id']}/context?assignment_id={record['assignment_id']}"))
        except Hold:
            # The caller reports what it met first.
            return None
    resumed = state.get("resumed_from")
    if resumed is None or resumed["branch"] != record["branch"]:
        return None
    head = provider.remote_head(root, record)
    return head if head is not None and _in_history(root, head, resumed["commit"]) else None


def _publish_candidate(workchord, provider, journal, root, prerequisites=None):
    record, state = journal.record, journal.state
    repository, branch, base = (record[key] for key in ("repository", "branch", "base"))
    if record["stage"] == "submitting":
        provider.verify_branch(root, record, published=False)
        _check_pr(provider, record)
        journal.check_dispatch("submit", state["operations"]["submit"])
        _confirm_prerequisite_merges(prerequisites, provider, record)
        _submit(workchord, journal)
        return
    if provider.current_base(repository, base) != record["base_head"]:
        raise PublicationConflict("Remote base moved; refresh candidate qualification and publication authority")
    earlier = None
    try:
        provider.verify_branch(root, record, published=False)
    except Hold as exc:
        if (earlier := _earlier_head(workchord, provider, journal, root)) is None:
            if "resumed_from" not in state:
                raise
            _confirm_saved_work(journal, root)
            raise repeated(PublicationConflict, exc) from exc
        provider.verify_branch(root, record, published=False, earlier=earlier)
    pr = provider.find_pull_request(repository, branch)
    remote_head = provider.remote_head(root, record)
    if remote_head not in {None, record["head"]}:
        earlier = earlier or _earlier_head(workchord, provider, journal, root)
        if remote_head != earlier:
            raise PublicationConflict("Remote branch points to a different candidate")
    if pr is not None:
        # GitHub keeps the old base of a pull request until its next push, so that base is checked after the push.
        _validate_publication_pr(pr, record if remote_head != earlier or earlier is None else {
            **record, "head": earlier, "base_head": pr.get("baseRefOid")})
        if remote_head is None:
            raise PublicationConflict("Provider reports a PR without its authorized remote branch")
    elif record["pr"] is not None:
        raise PublicationConflict("Journaled PR is missing; coordinator must reconcile its identity")

    push = journal.operation("push", {"ref": f"refs/heads/{branch}"})
    if remote_head != record["head"]:
        if push["receipt"] is not None or "create_pr" in state["operations"]:
            raise PublicationConflict(f"Previously published branch is {'absent' if remote_head is None else 'behind its candidate'}; "
                                      "coordinator must reconcile")
        journal.check_dispatch("push", push)
        _confirm_prerequisite_merges(prerequisites, provider, record)
        ownership = _live_worker(workchord, journal)
        _confirm_saved_work(journal, root)
        record["stage"] = "pushing"
        journal.dispatch("push", push, lambda _: provider.push(record["remote"], branch, root, record["head"]),
                         check_fence=lambda: _require_dispatch_window(state, ownership.deadline.remaining, True))
    if provider.remote_head(root, record) != record["head"]:
        raise Hold("Provider has not confirmed the authorized branch revision")
    if pr is not None and earlier is not None:
        pr = provider.find_pull_request(repository, branch)
        if pr is None:
            raise PublicationConflict("The pull request of the continued branch is missing; coordinator must reconcile")
        _validate_publication_pr(pr, record)
    journal.receipt("push", push, {"head": record["head"], "ref": push["intent"]["ref"]})
    if pr is None and (create := state["operations"].get("create_pr")) is not None:
        journal.check_dispatch("create_pr", create)
    _live_worker(workchord, journal)
    _confirm_saved_work(journal, root)
    _attach_published_branch(provider, journal, root)

    create = journal.operation("create_pr", {"branch": branch, "base": base, "head": record["head"]})
    if pr is None:
        if provider.current_base(repository, base) != record["base_head"]:
            raise PublicationConflict("Remote base moved after push; refresh qualification before opening a PR")
        _confirm_prerequisite_merges(prerequisites, provider, record)
        ownership = _live_worker(workchord, journal)
        record["stage"] = "creating_pr"
        pr = journal.dispatch("create_pr", create, lambda _: provider.create_pull_request(
            repository, branch, base, record["title"], record["body"],
        ), check_fence=lambda: _require_dispatch_window(state, ownership.deadline.remaining, True))
        _validate_publication_pr(pr, record)
    if record["pr"] is not None and any(pr[key] != record["pr"][key] for key in ("url", "number")):
        raise PublicationConflict("Provider PR identity changed; coordinator must reconcile")
    record.update(stage="pr_confirmed", pr=pr)
    journal.receipt("create_pr", create, {"number": pr["number"], "url": pr["url"], "head": record["head"]})
    _check_pr(provider, record)
    _confirm_prerequisite_merges(prerequisites, provider, record)
    _submit(workchord, journal)


def _validate_publication_pr(pr, record):
    try:
        publication.validate_provider_candidate(pr, record)
    except Hold as exc:
        raise repeated(PublicationConflict, exc) from exc


def _check_pr(provider, record):
    # For a new or retried submit require the exact live draft and base.
    repository = record["repository"]
    if provider.current_base(repository, record["base"]) != record["base_head"]:
        raise PublicationConflict("Remote base moved before submission; refresh candidate qualification")
    pr = provider.find_pull_request(repository, record["branch"])
    if pr is None or any(pr[key] != record["pr"][key] for key in ("url", "number")):
        raise PublicationConflict("Confirmed PR disappeared or was replaced; reconcile the journaled identity")
    _validate_publication_pr(pr, record)


def acceptance_receipt(state):
    return (state["operations"].get("acceptance") or {}).get("receipt")


def record_acceptance(record, observation):
    """Keep the delivery discoverable after its task closed: a coordinator still has to release and deploy it."""
    journal = Journal(Path(), record, read_only=True)
    merge = journal.state["operations"].get("merge", {}).get("receipt")
    if merge and merge["merge_head"] != observation["merge_head"]:
        raise Hold("The accepted merge differs from the journaled merge")
    operation = journal.operation("acceptance", {"task_id": record["task_id"], "head": record["head"]})
    journal.receipt("acceptance", operation, observation)
    record["stage"] = publication.VERIFIED
    journal.state.update(next_owner=_owner("coordinator"), blocked=None)
    journal.state.pop("recheck", None)


def _merge(provider, journal, coordinator, resources, *, authorization=None, authorize=False, confirm_owner=None):
    record, state = journal.record, journal.state
    repository, head, base = (record[key] for key in ("repository", "head", "base"))
    number = record["pr"]["number"]
    if acceptance_receipt(state):
        if authorization or authorize:
            raise Hold("The candidate is already merged and accepted; no merge authorization applies")
        _record_merge(provider, journal, provider.pull_request_for_merge(repository, number))
        return
    canonical = publication._verified_observation(record)
    approval = state.get("merge_authorization")
    if bool(authorization) != authorize:
        raise Hold("Supply both --merge-authorization and --authorize-merge to authorize a merge")
    if authorization:
        supplied = load_json(authorization, "the merge authorization")
        binding = {key: record[key] for key in ("instance", "project_id", "iteration_id", "task_id",
                                               "assignment_id", "run_id", "repository", "base", "base_head", "head")}
        if (supplied.get("authorized") is not True or supplied.get("action") != "github.pull_request.merge"
                or supplied.get("pr_number") != number or supplied.get("task_version") != canonical["version"]
                or any(supplied.get(key) != value for key, value in binding.items())):
            raise Hold("Merge authorization must cover this exact reviewed PR, target, and WorkChord submission")
        approval = {**binding, "pr_number": number, "task_version": canonical["version"],
                    "action": supplied["action"], "authorization_sha256": digest(supplied),
                    **_independent_review(supplied, record, authorization,
                                          lambda: publication.coordinator_client(record, coordinator, resources))}
        if state.get("merge_authorization") not in (None, approval):
            raise Hold("Merge authorization differs from the persisted scope")
        state["merge_authorization"] = approval
        # Keep where the reviewer journal lives, so a later resume can check the review again.
        state.pop("merge_review_journal", None)
        if "reviewer_id" in approval:
            # Relative to the operation journal, so both can move to another host together.
            state["merge_review_journal"] = os.path.relpath(_review_journal_path(supplied, authorization).resolve(),
                                                            journal.path.resolve().parent)
        journal.save()

    pr = provider.pull_request_for_merge(repository, number)
    if pr.get("number") != number or pr.get("url") != record["pr"]["url"]:
        raise Hold("Provider PR identity differs from the journaled pull request")
    if pr.get("state") == "MERGED":
        _record_merge(provider, journal, pr)
        return
    if state["operations"].get("merge", {}).get("receipt") is not None:
        raise Hold("GitHub no longer confirms the journaled merge; coordinator must reconcile")
    publication._validate_provider_candidate(pr, record, mode="either")
    if approval is None:
        if journal.read_only:
            raise SupervisorNextAction("authorize_merge", MERGE_AUTHORIZATION_REQUIRED)
        return
    if approval["task_version"] != canonical["version"]:
        raise Hold("Canonical task version differs from the authorized merge")
    merge_exact = getattr(provider, "merge_exact", None)
    if not callable(merge_exact):
        raise Hold("Provider cannot enforce the authorized target revision during merge; coordinator must reconcile")
    intent = {"pr_number": number, "head": head, "base_head": record["base_head"]}
    operation = journal.operation("merge", intent)
    journal.check_dispatch("merge", operation)
    # Refresh canonical state with the separate coordinator client before a
    # new mutation. Recovery of a provider receipt only issues provider reads.
    publication._coordinator_readback(journal.path, coordinator, resources, record=record, read_only=journal.read_only)
    if not authorization:
        _revalidate_review(record, state, approval,
                           lambda: publication.coordinator_client(record, coordinator, resources), journal.path.resolve().parent)
    if provider.current_base(repository, base) != record["base_head"] or pr.get("isDraft") is not False:
        raise Hold("Merge requires the authorized base and a pull request ready for review")
    if not provider.required_checks_passed(repository, number, state["required_ci_checks"]):
        raise Hold("Required hosted checks are missing, pending, or failed")
    current_pr = provider.pull_request_for_merge(repository, number)
    publication._validate_provider_candidate(current_pr, record, mode="ready")
    if current_pr["number"] != number or current_pr["url"] != pr["url"]:
        raise Hold("Provider PR identity changed before the merge")
    if confirm_owner is not None:
        confirm_owner()
    journal.dispatch("merge", operation, lambda _: merge_exact(repository, number, head, base, record["base_head"]))
    _record_merge(provider, journal, provider.pull_request_for_merge(repository, number))


def _independent_review(supplied, record, authorization, coordinator):
    """Bind a merge to an independent review: a reviewer journal or a retained review text.

    A reviewer journal is reviewer-written; its reviewer is confirmed with the
    coordinator's own WorkChord read of the task's verification assignments.
    """
    if "review_journal" in supplied:
        if "independent_review" in supplied or not isinstance(supplied["review_journal"], str):
            raise Hold("Name either the reviewer journal or the independent review, not both")
        return _journal_review(record, _review_journal_path(supplied, authorization), coordinator)
    from app.cli.iteration_advisory import MARK as ADVISORY_MARK

    text = supplied.get("independent_review")
    if not isinstance(text, str) or not text.strip():
        raise Hold("Merge authorization must cover this exact reviewed PR, target, and WorkChord submission")
    if ADVISORY_MARK in text:
        raise Hold("An advisory is not an independent review; name the formal review of the published candidate")
    return {"independent_review_sha256": digest(text)}


def _review_journal_path(supplied, authorization):
    path = Path(supplied["review_journal"])
    return path if path.is_absolute() else Path(authorization).parent / path


def _journal_review(record, path, coordinator):
    from app.cli.iteration_review import pre_merge_review

    review = pre_merge_review(record, path,
                              lambda task_id: coordinator().verification_assignments(task_id),
                              lambda task_id: coordinator().timeline(task_id))
    return {"independent_review_sha256": review["assessment_sha256"], "reviewer_id": review["reviewer_id"]}


def _revalidate_review(record, state, approval, coordinator, directory):
    """Hold a resumed merge whose reviewer journal no longer stands.

    The authorization was checked when it was supplied. A merge that waited
    since then, for hosted checks say, must still rest on the same passing
    assessment and on a verification assignment WorkChord still confirms.
    """
    if "reviewer_id" not in approval:
        return
    path = state.get("merge_review_journal")
    if not path:
        raise Hold("Supply the merge authorization again; its reviewer journal must be checked before this merge")
    if _journal_review(record, directory / path, coordinator) != {
            key: approval[key] for key in ("independent_review_sha256", "reviewer_id")}:
        raise Hold("Reviewer journal differs from the independent review bound to the merge authorization")


def _record_merge(provider, journal, pr):
    record, state = journal.record, journal.state
    publication._validate_provider_candidate(pr, record, mode="merged")
    number = record["pr"]["number"]
    if pr["number"] != number or pr["url"] != record["pr"]["url"]:
        raise Hold("Merged PR differs from the journaled PR")
    merge_head = (pr.get("mergeCommit") or {}).get("oid", "")
    if not re.fullmatch("[0-9a-f]{40}", merge_head) or not pr.get("mergedAt"):
        raise Hold("GitHub did not return a usable merge commit")
    repository = record["repository"]
    if provider.merge_parents(repository, merge_head) != [record["base_head"], record["head"]]:
        raise Hold("Provider merge commit parents differ from the authorized base and candidate")
    target = provider.current_base(repository, record["base"])
    if not re.fullmatch("[0-9a-f]{40}", target) or not provider.target_contains(repository, merge_head, target):
        raise Hold("Provider target does not contain the verified merge commit")
    operation = journal.operation("merge", {"pr_number": number, "head": record["head"], "base_head": record["base_head"]})
    if operation["receipt"] and operation["receipt"]["merge_head"] != merge_head:
        raise Hold("Provider merge commit differs from the journaled receipt")
    if journal.read_only and operation["receipt"] is None:
        raise SupervisorNextAction("confirm_merge", "Coordinator can resume to record the verified provider merge")
    if accepted := acceptance_receipt(state):
        if accepted["merge_head"] != merge_head:
            raise Hold("The accepted merge differs from the provider's merge")
        state.update(next_owner=_owner("coordinator"), blocked=None)
    else:
        state.update(next_owner=_owner("reviewer"), blocked=None)
        state["next_owner"]["profile_id"] = state.get("reviewer_profile_id")
    state.pop("recheck", None)
    state.pop("dispatch_blocker", None)
    journal.receipt("merge", operation, {"pr_number": number, "head": record["head"],
                                        "merge_head": merge_head, "target_head": target})


def _prepare(args):
    binding, fence, _ = publication._prepare_publication(args)
    authorization = load_json(args.authorization)
    if binding["authorization_sha256"] != digest(authorization):
        raise Hold("Authorization changed while preparing the run")
    receipt = load_json(args.ci_receipt)
    if binding["ci_receipt_sha256"] != digest(receipt):
        raise Hold("CI receipt changed while preparing the run")
    state = {"schema_version": 1, "operations": {}, "last_receipt": None, "blocked": None,
             "allowed_actions": sorted(set(authorization["allowed_actions"])),
             "required_ci_checks": authorization["required_ci_checks"], "ci_receipt": receipt,
             "publication_authorized": args.authorize_publication, "lease_seconds": args.lease_seconds,
             "next_owner": _owner("worker", binding["actor_id"]) if args.authorize_publication else _owner("coordinator"),
             "fence": {"generation": fence["claim_generation"], "task_version": fence["expected_task_version"],
                       "claim_sha256": digest(fence["claim_id"]), "state": "unconfirmed", "expires_at": None},
             "task_basis": None}
    if not (180 <= args.lease_seconds <= 86400):
        raise Hold("Use a lease duration between 180 and 86400 seconds for provider commands")
    if fence["claim_id"] in json.dumps(state):
        raise Hold("Keep claim secrets out of authorization and CI receipts")
    record = {**binding, "schema_version": 2, "stage": "prepared", "pr": None, "supervisor": state,
              "created_at": _now().isoformat()}
    if "prerequisite_merges" in authorization:
        record["prerequisite_merges"] = _authorized_prerequisite_merges(authorization["prerequisite_merges"])
    return record


def _authorized_prerequisite_merges(merges):
    """Keep the verified prerequisite merges a dispatched lane started from."""
    sha = re.compile(r"[0-9a-f]{40}")
    if (not isinstance(merges, list) or any(
            not isinstance(m, dict) or set(m) != {"task_id", "pr_url", "head", "merge_commit"}
            or type(m["task_id"]) is not int or m["task_id"] < 1 or not isinstance(m["pr_url"], str)
            or not all(isinstance(m[k], str) and sha.fullmatch(m[k]) for k in ("head", "merge_commit"))
            for m in merges)):
        raise Hold("Authorization prerequisite_merges must be the dispatched lane's verified merges")
    return merges


def _confirm_prerequisite_merges(read, provider, record):
    """Hold publication when the server's prerequisite decision no longer matches the dispatched merges."""
    from app.cli.iteration_dispatch import _merge_decision

    expected = record.get("prerequisite_merges")
    if expected is None:
        return
    if read is None:
        raise PublicationConflict("Prerequisite decision reader unavailable; coordinator must reconcile")
    lane = {}
    policy = {"repository": record["repository"], "branch": record["base"], "unavailable": None}
    edges = read(f"/tasks/{record['task_id']}/delivery-dependencies")
    try:
        current = _merge_decision(edges, policy, lane)
    except Hold as exc:
        owner = lane.get("next_owner", "pm")
        raise repeated(PublicationConflict, exc, before="Prerequisite evidence changed (", after=(
            f"); the prerequisite owner ({owner}) must resolve it and the coordinator must reconcile this run before "
            "publication")) from exc
    if current != expected:
        raise PublicationConflict("Prerequisite merges changed since dispatch (prerequisite_evidence_changed); "
                                  "the coordinator must reconcile this run before publication")
    if any(not provider.target_contains(record["repository"], merge["merge_commit"], record["base_head"])
           for merge in expected):
        raise PublicationConflict("The candidate base does not contain every verified prerequisite merge "
                                  "(prerequisite_merge_not_in_target); the coordinator must reconcile")


def _prerequisite_reader(record, resources):
    """Read the server's prerequisite decision with the coordinator's read credential.

    Worker credentials need not reach task routes. Only a run whose
    authorization names prerequisite merges needs this reader.
    """
    if record.get("prerequisite_merges") is None:
        return None
    origin, key = os.environ.get("WORKCHORD_BASE_URL"), os.environ.get("WORKCHORD_ADMIN_API_KEY")
    if not origin or not key:
        raise PublicationConflict("Set WORKCHORD_BASE_URL and WORKCHORD_ADMIN_API_KEY so publication can recheck "
                                  "the dispatched prerequisite merges")
    client = publication.CoordinatorReadbackClient(origin, key)
    resources.callback(client.client.close)
    if client.origin != publication._endpoint(record["instance"]):
        raise PublicationConflict("Coordinator endpoint differs from the journaled WorkChord instance")

    def read(path):
        try:
            response = client.client.get(client.origin + path)
        except httpx.TransportError as exc:
            raise publication.WorkChordReadUnavailable(f"WorkChord read failed at {path}") from exc
        if response.is_server_error or response.status_code in {408, 429}:
            raise publication.WorkChordReadUnavailable(f"WorkChord read failed ({response.status_code}) at {path}")
        if not response.is_success:
            raise PublicationConflict(f"Prerequisite decision read failed ({response.status_code}); coordinator must reconcile")
        return response.json()
    return read


def _worker(journal, workchord, resources):
    record, state = journal.record, journal.state
    client = publication._worker_client(record, workchord, resources)
    capabilities = client.capabilities()
    if capabilities["actor"]["id"] != record["actor_id"]:
        raise Intervention(WORKER_IDENTITY_MISMATCH, "lost")
    fence = state["fence"]
    if fence.get("blocker") == WORKER_IDENTITY_MISMATCH:
        # Authentication recovered; a separate read still needs to verify the claim.
        fence.update(state="unconfirmed", blocker=None)
    needed = {"my-work-v1"}
    if _can_renew(state):
        needed.add("atomic-renew-v1")
    if not needed <= set(capabilities["features"]):
        raise Hold("WorkChord does not advertise the required live supervisor capabilities")
    return client


def _require_publication_authority(state):
    if not state["publication_authorized"]:
        raise PublicationAuthorizationRequired(PUBLICATION_AUTHORIZATION_REQUIRED)


def _advance_worker(journal, provider, root, workchord, resources, packet=None):
    record, state = journal.record, journal.state
    _require_publication_authority(state)
    # Submit reconciliation only needs the worker's scoped reads. A new
    # publication write still needs the checkout and retained qualification.
    client = _worker(journal, workchord, resources)
    pending = state["operations"].get("submit")
    observed = _worker_observation(client, journal, pending) if pending else None
    if observed:
        _recover_submission(client, journal, pending, observed, packet)
        return
    if record["stage"] == FULFILLMENT_OBSERVED:
        raise Hold("WorkChord no longer confirms the observed fulfillment; coordinator must reconcile")
    if journal.path.resolve().is_relative_to(root):
        raise Hold("Keep the operation journal outside the candidate checkout")
    if digest(state["ci_receipt"]) != record["ci_receipt_sha256"]:
        raise Hold("Stored qualification differs from publication authorization")
    trusted = os.getenv("WORKCHORD_CI_QUALIFICATION_ROOT")
    verify_qualification(state["ci_receipt"], record, Path(trusted) if trusted else None, root)
    state.update(next_owner=_owner("worker", record["actor_id"]), blocked=None)
    if "checkout" not in state.get("recheck", {}):
        state.pop("recheck", None)
    state.pop("dispatch_blocker", None)
    state.pop("publication_blocker", None)
    _publish_candidate(client, provider, journal, root, _prerequisite_reader(record, resources))


def _remember_hold(journal, exc, root):
    state = journal.state
    step = _hold_step(journal.record, exc)
    state.pop("recheck", None)
    state.pop("dispatch_blocker", None)
    state.pop("publication_blocker", None)
    if isinstance(exc, Intervention):
        journal.observe_intervention(exc)
    elif isinstance(exc, DispatchUnavailable):
        state["dispatch_blocker"] = exc.action
    elif isinstance(exc, READBACK_ERRORS):
        state["recheck"] = {"action": step.action, "owner": step.owner,
                            "blocker": "Resume to retry the unavailable read"}
    elif step.owner["role"] == "coordinator" and not isinstance(exc, PublicationAuthorizationRequired):
        state["recheck"] = {"action": step.action, "blocker": step.blocker}
        if isinstance(exc, CheckoutAttachmentFailed):
            state["recheck"]["checkout"] = digest(str(root))
    state.update(next_owner=step.owner, blocked=step.blocker)
    journal.save()
    return step


def execute(args, *, provider=None, workchord=None, coordinator=None):
    root = args.repository_root.resolve()
    if args.command == "run" and args.journal.resolve().is_relative_to(root):
        raise Hold("Keep the operation journal outside the candidate checkout")
    with (naming_files_beside(args.journal.parent), publication._journal_lock(args.journal), ExitStack() as resources):
        if args.command == "run":
            if args.journal.exists():
                raise Hold("This journal already exists; use resume")
            journal = Journal(args.journal, _prepare(args))
            journal.save()
        else:
            journal = Journal(args.journal, load_json(args.journal))
            journal.interrupted()
        record, state = journal.record, journal.state
        provider = provider or publication.GitHubCli(repository_root=root)
        try:
            if record["stage"] == publication.STALE:
                raise Intervention("Coordinator must reconcile rework or changed canonical evidence", "released")
            if record["stage"] == publication.VERIFIED:
                _merge(provider, journal, coordinator, resources, authorization=args.merge_authorization,
                       authorize=args.authorize_merge)
            elif record["stage"] != publication.PENDING:
                if args.merge_authorization or args.authorize_merge:
                    raise Hold("Merge authorization requires verified canonical submission readback")
                if args.authorize_publication:
                    state["publication_authorized"] = True
                    journal.save()
                _advance_worker(journal, provider, root, workchord, resources, args.submission)
        except Hold as exc:
            _remember_hold(journal, exc, root)
            raise
        except (httpx.HTTPError, OSError, subprocess.SubprocessError) as exc:
            if not journal.dispatch_io_failed:
                _remember_hold(journal, exc, root)
            raise
        if record["stage"] == publication.PENDING:
            raise Hold("Worker fulfillment verified; run separate coordinator readback for current canonical task state")
        if record["stage"] == FULFILLMENT_OBSERVED:
            raise Hold(SUBMIT_CONFIRMATION)
        print(json.dumps(_status(journal)))
        return 0


def coordinate_delivery(path, root, *, provider, coordinator, claim, confirm_merge):
    """Take the coordinator's recorded step of one delivery and return its status.

    A worker's step is only reported: the coordinator holds no worker
    credential and cannot publish, submit or implement in the worker's place.
    """
    with publication._journal_lock(path), ExitStack() as resources:
        journal = Journal(path, load_json(path))
        record, state = journal.record, journal.state
        if record["stage"] not in publication.SUBMITTED:
            return _status(journal)
        claim(record)
        journal.interrupted()
        try:
            if record["stage"] != publication.VERIFIED:
                publication._coordinator_readback(path, coordinator, resources, record=record)
            if not (acceptance_receipt(state) and state["operations"].get("merge", {}).get("receipt")):
                _merge(provider, journal, coordinator, resources, confirm_owner=confirm_merge)
            if not acceptance_receipt(state):
                publication._coordinator_readback(path, coordinator, resources, record=record)
        except (Hold, *READBACK_ERRORS) as exc:
            step = _remember_hold(journal, exc, root)
            return {**_status(journal), "next_owner": step.owner, "next_action": step.action, "blocker": step.blocker}
        journal.save()
        return _status(journal)


def _attachment_step(journal, root=None):
    recheck = journal.state.get("recheck") or {}
    # Earlier journals name the checkout itself.
    known = root is None or recheck.get("checkout") in {str(root), digest(str(root))}
    previous = recheck if "checkout" in recheck and known else {}
    failure = (f"Last attachment attempt failed: {previous['blocker']}" if previous else
               "Coordinator must resolve the checkout attachment failure")
    return NextStep(
        _owner("worker", journal.record["actor_id"]), "attach_published_branch",
        "Resume to attach this checkout to the exact published branch",
        if_action_fails=NextStep(_owner("coordinator"), "attach_published_branch", failure),
        recheck=bool(previous),
    )


def _recorded_step(journal):
    state = journal.state
    recheck = state.get("recheck") or {}
    if recheck.get("action") == "retry_readback":
        return NextStep(recheck["owner"], recheck["action"], recheck["blocker"], recheck=True)
    if recheck:
        if "checkout" in recheck:
            return _offline_fenced_step(journal, _attachment_step(journal))
        return NextStep(_owner("coordinator"), recheck["action"], recheck["blocker"], recheck=True)
    if blocker := state.get("publication_blocker"):
        return NextStep(_owner("coordinator"), "reconcile_publication", blocker, recheck=True)
    # A publication or submit refusal can be observed before checking the
    # fence. Project that result through the attempt gate for the operation.
    if state.get("dispatch_blocker") not in {"push", "create_pr", "submit", "confirm_submit"}:
        return _recorded_fence_step(journal)
    return None


def _recorded_fence_step(journal):
    fence = journal.state["fence"]
    if fence["state"] in {"expired", "lost", "stale"}:
        return NextStep(_owner("pm"), "recover_fence", fence.get("blocker") or "WorkChord must recover the assignment")
    return None


def _check_known_expiry(deadline):
    if deadline:
        _check_expiry(deadline.remaining)


def _check_expiry(remaining):
    if remaining <= timedelta():
        raise Intervention("Last observed worker lease expired; WorkChord must recover the assignment", "expired")


def _offline_dispatch_step(journal, ready, operation, *, fenced=False, renewal_allowed=True):
    try:
        journal.check_dispatch(ready.action, operation, after_restart=True)
    except DispatchUnavailable as exc:
        return _hold_step(journal.record, exc)
    return _offline_fenced_step(journal, ready, renewal_allowed=renewal_allowed) if fenced else ready


def _offline_fenced_step(journal, ready, *, renewal_allowed=True):
    record, state = journal.record, journal.state
    if recorded := _recorded_fence_step(journal):
        return recorded
    try:
        if renewal := _pending_renewal(state):
            return _offline_renewal_step(journal, ready.owner, renewal)
        deadline = journal.lease_deadline()
        _check_known_expiry(deadline)
        if deadline:
            remaining = deadline.remaining
            if _renewal_due(record, remaining, renewal_allowed):
                return NextStep(ready.owner, "renew", "Check whether the last observed lease needs renewal")
            _require_dispatch_window(state, remaining, renewal_allowed)
    except Hold as exc:
        return _hold_step(record, exc)
    return ready


def _offline_renewal_step(journal, worker, renewal):
    record, state = journal.record, journal.state
    confirmed = journal.lease_deadline(confirmed=True)
    renewed = _known_renewed_lease(state, renewal)
    if renewed:
        _check_known_expiry(journal.lease_deadline())
    _require_renewal_authority(state)
    if renewal.get("response"):
        return NextStep(worker, "confirm_renewal", "Resume to verify the saved renewal receipt")
    if not renewal["attempts"]:
        _check_known_expiry(confirmed)
        return NextStep(worker, "renew", "Check the live fence before renewing")
    present = _offline_dispatch_step(journal, NextStep(worker, "confirm_renewal", "Verify the renewal receipt"), renewal)
    try:
        _check_known_expiry(confirmed)
        absent = _offline_dispatch_step(journal, NextStep(worker, "renew", "Retry with the original live fence"), renewal)
    except Intervention as exc:
        absent = _hold_step(record, exc)
    if present.owner["role"] == "coordinator" and absent.owner == present.owner:
        return present
    return NextStep(present.owner, "reconcile_renewal", present.blocker if present.owner != worker else
                    "Read the live fence to determine whether the renewal committed",
                    if_effect_absent=absent, if_effect_present=present)


def _offline_publication_step(journal, worker, submit):
    state = journal.state
    worker_ready = "Check the live fence before continuing"
    if submit:
        absent = _offline_dispatch_step(journal, NextStep(worker, "submit", worker_ready), submit,
                                        fenced=True, renewal_allowed=False)
        if not submit["attempts"]:
            return absent
        present = _offline_dispatch_step(journal, NextStep(worker, "confirm_submit", SUBMIT_CONFIRMATION), submit)
        if present.owner == absent.owner and present.owner != worker:
            return absent if state.get("dispatch_blocker") == "submit" else present
        return NextStep(worker, "reconcile_submit", "Read WorkChord to determine whether the original submit committed",
                        if_effect_absent=absent, if_effect_present=present)
    for name, label in (("create_pr", "pull request"), ("push", "remote branch")):
        operation = state["operations"].get(name)
        if operation and operation["attempts"] and not operation["receipt"]:
            present = _offline_fenced_step(journal, NextStep(worker, "continue_publication", worker_ready))
            absent = _offline_dispatch_step(journal, NextStep(worker, name, worker_ready), operation, fenced=True)
            exhausted = state.get("dispatch_blocker") == name
            return NextStep(absent.owner if exhausted else worker, f"reconcile_{name}",
                            absent.blocker if exhausted else f"Check whether the exact {label} exists",
                            if_effect_absent=absent, if_effect_present=present, recheck=exhausted)
    return _offline_fenced_step(journal, NextStep(worker, "check_publication", worker_ready))


def _offline_step(journal):
    record, state = journal.record, journal.state
    stage = record["stage"]
    coordinator, worker = _owner("coordinator"), _owner("worker", record["actor_id"])
    if stage == publication.STALE:
        return NextStep(coordinator, "reconcile", "Coordinator must reconcile rework or changed canonical evidence")
    if stage == publication.PENDING:
        return NextStep(coordinator, "coordinator_readback", "Run separate coordinator readback for current canonical task state")
    if stage == publication.VERIFIED:
        merge = state["operations"].get("merge", {})
        recheck = state.get("recheck") or {}
        if recheck.get("action") == "retry_readback":
            return _recorded_step(journal)
        if acceptance_receipt(state):
            if merge.get("receipt"):
                return NextStep(coordinator, "deliver_release", "Accepted; its release and deployment are not finished")
            return NextStep(coordinator, "confirm_merge", "Accepted; record the verified provider merge")
        if merge.get("receipt"):
            if state["next_owner"]["role"] == "reviewer":
                return NextStep(state["next_owner"], "review")
            return _recorded_step(journal) or NextStep(coordinator, "reconcile_merge", state["blocked"])
        if merge.get("attempts"):
            absent = _offline_dispatch_step(journal, NextStep(coordinator, "merge"), merge)
            return NextStep(coordinator, "reconcile_merge", "Check whether the exact authorized merge exists",
                            if_effect_absent=absent, if_effect_present=NextStep(coordinator, "confirm_merge"))
        if state.get("merge_authorization"):
            return NextStep(coordinator, "check_merge", state["blocked"])
        return NextStep(coordinator, "authorize_merge", MERGE_AUTHORIZATION_REQUIRED)
    submit = state["operations"].get("submit")
    try:
        _require_publication_authority(state)
        if recorded := _recorded_step(journal):
            return recorded
        if submit and record.get("submission_readback"):
            return NextStep(worker, "confirm_submit", "Resume to verify the saved atomic submission receipt")
        if submit and stage == FULFILLMENT_OBSERVED:
            return _offline_dispatch_step(journal, NextStep(worker, "confirm_submit", SUBMIT_CONFIRMATION), submit)
        return _offline_publication_step(journal, worker, submit)
    except Hold as exc:
        return _hold_step(record, exc)


def _fence_status(journal):
    state = journal.state
    fence = {key: state["fence"].get(key) for key in (
        "state", "generation", "task_version", "expires_at", "observed_task_version",
    )}
    deadline = journal.lease_deadline()
    if deadline:
        fence["expires_at"] = deadline.expiry
        if fence["state"] != "released" and not journal.record.get("submission_readback"):
            fence["time_basis"] = "server" if journal.server_clock is not None else "offline_estimate"
    if fence["state"] in {"expired", "lost", "stale"}:
        return fence
    if journal.record.get("submission_readback") or fence["state"] == "released":
        fence["state"] = "released"
    elif deadline:
        renewal = _pending_renewal(state)
        submit = state["operations"].get("submit") or {}
        known_renewed = renewal and _known_renewed_lease(state, renewal)
        confirmed = journal.lease_deadline(confirmed=True)
        if deadline.remaining <= timedelta():
            uncertain = (renewal and not known_renewed) or submit.get("attempts")
            fence["state"] = "unconfirmed" if uncertain else "expired"
        elif (journal.server_clock is None and renewal and not renewal.get("response")
              and confirmed and confirmed.remaining <= timedelta()):
            fence["state"] = "unconfirmed"
    return fence


@dataclass(frozen=True)
class LiveStatus:
    step: NextStep
    fence: dict
    record: dict
    available: bool


def _live_step(journal, provider, root, resources):
    # Reuse resume's ordering and validation against an in-memory journal.
    # Reads can complete. Dispatch, checkout attachment and coordinator writes
    # are kept outside the read-only path.
    record = journal.record
    stage = record["stage"]
    probe = Journal(journal.path, deepcopy(record), read_only=True)
    probe.interrupted()
    worker, coordinator = _owner("worker", record["actor_id"]), _owner("coordinator")
    actor = coordinator if stage in publication.SUBMITTED else worker
    available = True
    try:
        if stage == publication.VERIFIED:
            _merge(provider, probe, None, resources)
        if stage in publication.SUBMITTED:
            step = _offline_step(probe)
        else:
            _advance_worker(probe, provider, root, None, resources)
    except SupervisorNextAction as exc:
        step = NextStep(actor, exc.action, exc.blocker, if_action_fails=exc.if_action_fails)
    except (Hold, *READBACK_ERRORS) as exc:
        step = _remember_hold(probe, exc, root)
        available = not isinstance(exc, READBACK_ERRORS)
    return LiveStatus(step, _fence_status(probe), probe.record, available)


def _status(journal, *, live=None):
    record, state = journal.record, journal.state
    stage = record["stage"]
    observed_record = live.record if live else record
    canonical = observed_record.get("coordinator_readback")
    submit = state["operations"].get("submit", {})
    renewal = _pending_renewal(state)
    if live is None:
        fence = _fence_status(journal)
        step, observed = _offline_step(journal), submit.get("observation")
    else:
        step, fence = live.step, live.fence
        observed = live.record["supervisor"]["operations"].get("submit", {}).get("observation")
    if observed_record["stage"] == publication.STALE:
        stage = publication.STALE
    atomic = record.get("submission_readback") or {}
    if stage == publication.VERIFIED:
        merge = state["operations"].get("merge", {})
        if acceptance_receipt(state):
            stage = "accepted"
        elif merge.get("receipt"):
            stage = "merged"
        elif merge.get("attempts"):
            stage = "merging"
    elif stage not in publication.SUBMITTED:
        if observed or atomic:
            stage = FULFILLMENT_OBSERVED
        elif renewal and renewal["attempts"] and not renewal["receipt"]:
            stage = "renewing"
    operations = {name: {"key": op["key"], "attempts": op["attempts"], "verified": op["receipt"] is not None}
                  for name, op in state["operations"].items()}
    submission = submit.get("receipt") or observed or {}
    renewal_response = (renewal or {}).get("response") or {}
    task_version = max(version for version in (
        canonical.get("version") if isinstance(canonical, dict) else None,
        fence["observed_task_version"], submission.get("task_version"), (atomic.get("task") or {}).get("version"),
        renewal_response.get("task_version"), fence["task_version"],
    ) if type(version) is int)
    result = {"revision": record["head"], "base_revision": record["base_head"], "repository": record["repository"],
              "branch": record["branch"], "task_id": record["task_id"], "assignment_id": record["assignment_id"],
              "task_version": task_version,
              "run_id": record["run_id"], "worker": _owner("worker", record["actor_id"]), "stage": stage,
              "next_owner": step.owner, "next_action": step.action, "blocker": step.blocker, "fence": fence,
              "last_receipt": state["last_receipt"], "operations": operations, "observed_fulfillment": observed,
              "canonical_readback": ({key: canonical.get(key) for key in ("version", "status", "observed_at")}
                                     if isinstance(canonical, dict) else None)}
    if resumed := (live.record if live else record)["supervisor"].get("resumed_from"):
        result["resumed_from"] = resumed
    for name in ("if_effect_absent", "if_effect_present", "if_action_fails"):
        if condition := getattr(step, name):
            result[name] = {"next_owner": condition.owner, "next_action": condition.action, "blocker": condition.blocker}
    if step.recheck and live is None:
        result["live_check"] = "required"
    return result


def status(args):
    journal = Journal(args.journal, load_json(args.journal), read_only=True)
    live = None
    with naming_files_beside(args.journal.parent), ExitStack() as resources:
        if args.live:
            root = args.repository_root.resolve()
            provider = publication.GitHubCli(repository_root=root)
            live = _live_step(journal, provider, root, resources)
    result = _status(journal, live=live)
    unavailable = live is not None and not live.available
    if unavailable:
        result["live_check"] = "unavailable"
    print(json.dumps(result))
    return 2 if unavailable else 0


def add_arguments(commands):
    run = commands.add_parser("run", help="Journal and run one qualified, scoped candidate")
    publication._add_publication_arguments(run)
    run.add_argument("--authorize-publication", action="store_true", help="Explicitly authorize the scoped publication")
    run.add_argument("--lease-seconds", type=int, default=3600)
    run.set_defaults(merge_authorization=None, authorize_merge=False)
    inspect = commands.add_parser("status", help="Show the current revision, receipts and owner")
    inspect.add_argument("--journal", type=Path, required=True)
    inspect.add_argument("--repository-root", type=Path, default=Path.cwd(),
                         help="Candidate checkout for live publication checks")
    inspect.add_argument("--live", action="store_true", help="Check WorkChord and provider state without mutations")


def add_resume_arguments(command):
    command.add_argument("--merge-authorization", type=Path)
    command.add_argument("--authorize-merge", action="store_true",
                         help="Approve the independently reviewed exact PR merge scope")
