"""One independently hosted PM writer using WorkChord's server-side generation fence."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import secrets
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import httpx

from app.cli.iteration_profiles import _read, _service_origin
from app.cli.reviewer_preflight import check_reviewer
from app.services.agent_routing_policy import RoutingBlockerCode
from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX


_MEMBER_BLOCKERS = (
    ("check_registered_actor", {"member_not_configured"}),
    ("check_team_membership", {"actor_role_mismatch", "actor_profile_mismatch"}),
    ("check_team_contract", {"stored_contract_outdated"}),
    ("actor_scope_mismatch", {"actor_scope_mismatch"}),
    ("check_role_access", {"actor_not_active"}),
    ("verify_binding", {"model_binding_missing_or_disabled", "default_model_binding_mismatch"}),
    ("check_role_credentials", {"credential_not_delivered", "credential_delivery_uncertain"}),
    ("configure_runtime", {"runtime_instance_not_issued"}),
)
_RUNTIME_BLOCKERS = {
    "runtime_stale", "runtime_unobserved", "runtime_acknowledgement_stale",
    "role_package_not_acknowledged", "pm_harness_session_required",
}
_KNOWN_BLOCKERS = {code.value for code in RoutingBlockerCode} | {
    "assignment_missing", "assignment_task_version_stale", "assignment_actor_ineligible",
    "routing_selection_pending", "model_aware_assignment_inactive", "not_before_future",
    "assignment_not_queued_execution", "execution_interrupted",
} | {code for _, codes in _MEMBER_BLOCKERS for code in codes} | _RUNTIME_BLOCKERS
_SCOPES = {"pm": {"planning:read", "assignments:write"}, "worker": {"work:execute", "runs:write"},
           "verifier": {"verification:read", "verification:write"}}
_GLOBAL_STOPS = {"check_access", "retry_read", "reconcile_write", "writer_changed",
                 "review_plan", "finish_current_work", "check_team"}
_ROLE_ACTIONS = {
    "check_registered_actor": "Have the PM verify that the planned profile has one registered actor for this role.",
    "check_team_membership": "Have the PM reconcile the registered actor's role and profile with the installed team.",
    "check_team_contract": "Have the operator update the installed team member to the current role contract.",
    "check_role_access": (
        "Have the operator verify that the actor is active and check project access, required scopes and team topology."
    ),
    "actor_scope_mismatch": "Have the operator verify the registered actor's required scopes for this role.",
    "check_role_credentials": "Have the operator reconcile credential delivery for this role.",
    "configure_runtime": (
        "Have the operator issue a runtime instance for the registered actor and complete its acknowledgement."
    ),
    "reconnect_runtime": "Reconnect the role's runtime and verify its current acknowledgement and last contact.",
    "verify_binding": "Have the PM verify the role's planned model binding, alias and revision.",
    "independent_review_required": "Have the PM verify that the reviewer profile is independent of the PM and worker.",
    "check_independent_reviewer": "Have the PM verify the proposed reviewer's independence, skills and eligibility.",
    "review_routing_preview": (
        "Refresh the routing preview and verify that the role's planned binding meets the task's "
        "required tools and capabilities."
    ),
}


class Pause(Exception):
    """Only locally defined, credential-free diagnostics may cross the host boundary."""

    def __init__(self, reason, owner="pm", contact=None, codes=()):
        super().__init__(reason)
        self.owner = owner
        self.contact = contact
        self.task = None
        self.codes = sorted({c for c in codes if isinstance(c, str) and c in _KNOWN_BLOCKERS})
        self.corrective_action = _ROLE_ACTIONS.get(reason) if owner in _SCOPES else None


class _ProfileReadPause(Pause):
    _ACTIONS = {
        "check_access": "Have the operator verify the PM session can read the planned profile for this role.",
        "retry_read": "Check service connectivity and retry the planned profile read on a new poll.",
    }

    def __init__(self, reason, role):
        super().__init__(reason, role)
        self.corrective_action = self._ACTIONS.get(reason, self.corrective_action)


class _CapacityPause(Pause):
    """Stop selection for this poll when required capacity evidence is unusable."""

    _ACTIONS = {
        "check_access": "Have the operator verify the PM session can read supplier capacity.",
        "retry_read": "Check service connectivity and retry the capacity read on a new poll.",
        "reconcile_server_state": "Have the operator check the capacity endpoint before retrying.",
        "check_server_data": "Have the operator check that the capacity endpoint returns valid JSON.",
        "check_capacity_source": (
            "Verify that the capacity source returns one valid record for the role's actor and model binding "
            "with valid quantities and window fields."
        ),
        "check_capacity_account": "Have the PM verify the supplier account configured for this role.",
        "check_capacity_availability": "Have the PM check the role's supplier quota measurements and capacity settings.",
        "check_capacity_units": "Have the PM check the role's remaining quota and allocation.",
        "refresh_capacity": (
            "Refresh the role's quota observations and verify that the current windows have remaining capacity."
        ),
    }

    def __init__(self, reason, role, contact):
        if reason not in self._ACTIONS:
            reason = "check_capacity_source"
        super().__init__(reason, role, contact)
        self.corrective_action = self._ACTIONS[reason]


def require(condition, reason, owner="pm", contact=None, codes=()):
    if not condition:
        raise Pause(reason, owner, contact, codes)


def positive(value):
    return type(value) is int and value > 0


def instant(value):
    parsed = datetime.fromisoformat(value)
    require(parsed.tzinfo is not None, "check_clock", "operator")
    return parsed


@dataclass(frozen=True)
class Scope:
    project: int
    iteration: int
    pm: int
    installation: str
    freshness: int = 300

    def __post_init__(self):
        require(all(positive(x) for x in (self.project, self.iteration, self.pm, self.freshness))
                and self.freshness <= 300 and re.fullmatch("[a-f0-9]{32}", self.installation),
                "check_coordinator_profile", "operator")

    def contains(self, task):
        return task["project_id"] == self.project and task["iteration_id"] == self.iteration


@dataclass(frozen=True)
class Connection:
    """Owned by one role. Never pass a connection or response headers to a different role."""

    client: httpx.AsyncClient = field(repr=False)
    credential: str = field(repr=False)

    async def call(self, path, body=None, *, key=None):
        require(path.startswith("/") and not path.startswith("//") and ".." not in path, "invalid_route")
        headers = {"X-Agent-API-Key": self.credential}
        if key:
            headers.update({"Idempotency-Key": key, "X-Correlation-ID": secrets.token_hex(16),
                            "X-Agent-Rationale": "Advance one scoped assignment using current server evidence."})
        try:
            response = await self.client.request("GET" if body is None else "POST", "/api" + path,
                                                 json=body, headers=headers, follow_redirects=False)
        except httpx.HTTPError:
            raise Pause("reconcile_write" if body is not None else "retry_read", "runtime") from None
        if body is not None and response.is_server_error:
            raise Pause("reconcile_write", "runtime")
        require(response.is_success, "check_access" if response.status_code in (401, 403)
                else "reconcile_server_state", "operator" if response.status_code in (401, 403) else "pm")
        try:
            return response.json()
        except ValueError:
            raise Pause("reconcile_write" if body is not None else "check_server_data", "runtime") from None


@dataclass(frozen=True)
class Writer:
    scope: Scope
    session: Connection
    generation: int
    expiry: datetime

    async def check(self, now):
        data = await self.session.call("/agent/me/pm-harnesses")
        require(data["sessions_required"] is True and data["active_installation_id"] == self.scope.installation
                and data["generation"] == self.generation and now < self.expiry
                and data["expires_at"] and instant(data["expires_at"]) == self.expiry,
                "writer_changed", "operator")
        current = [row for row in data["installations"] if row["id"] == self.scope.installation
                   and row["current"] is True]
        require(len(current) == 1, "check_installation", "operator")
        return current[0]


async def activate(scope, installation, expected, *, handover=False):
    """Consume only an explicitly observed generation. Never chase a competing writer."""
    require(type(expected) is int and expected >= 0 and installation.credential.startswith(INSTALLATION_PREFIX),
            "check_installation", "operator")
    caps = await installation.call("/agent/capabilities")
    require(caps["actor"]["id"] == scope.pm and caps["actor"]["role"] == "pm"
            and caps["actor"]["enabled"] and not caps.get("access_notice"), "wrong_planner", "operator")
    iteration = await installation.call(f"/iterations/{scope.iteration}")
    require(iteration["project_id"] == scope.project and iteration["id"] == scope.iteration
            and not iteration["closed_on"], "check_iteration")
    status = await installation.call("/agent/me/pm-harnesses")
    require(status["generation"] == expected and (handover or not status["active_installation_id"]),
            "check_existing_writer", "operator")
    require(any(i["id"] == scope.installation and i["current"] for i in status["installations"]),
            "enroll_installation", "operator")
    secret = SESSION_PREFIX + secrets.token_hex(32)
    result = await installation.call(f"/agent/me/pm-harnesses/{scope.installation}/activate",
                                     {"expected_generation": expected, "credential": secret})
    require(result["installation_id"] == scope.installation and result["generation"] == expected + 1,
            "check_writer_receipt", "operator")
    return Writer(scope, Connection(installation.client, secret), expected + 1, instant(result["expires_at"]))


def _last_contact(row):
    seen = row.get("last_seen_at")
    return instant(seen).isoformat() if seen else None


def _diagnostic_contact(row):
    try:
        return _last_contact(row)
    except (Pause, TypeError, ValueError):
        return None


async def _missing_actor_contact(call, team, actors, role, profile_id):
    if not positive(profile_id):
        return None
    try:
        profile = await call(f"/team-member-profiles/{profile_id}")
    except Pause as exc:
        reason = str(exc)
        if reason in _GLOBAL_STOPS:
            raise _ProfileReadPause(reason, role) from None
        return None
    if (not isinstance(profile, dict) or not positive(profile.get("id")) or profile["id"] != profile_id
            or profile.get("merged_into_profile_id") is not None):
        return None
    key = profile.get("seed_key")
    if not isinstance(key, str) or not key:
        return None
    rows = [row for row in team["members"] if row["role"] == role and row.get("profile_key") == key]
    if len(rows) != 1 or any(actor["id"] == rows[0].get("actor_id") for actor in actors):
        return None
    return _diagnostic_contact(rows[0])


def _check_member_blockers(rows):
    for reason, codes in _MEMBER_BLOCKERS:
        for row in rows:
            blockers = codes.intersection(row.get("blocker_codes", ()))
            if blockers:
                contact = _diagnostic_contact(row) if positive(row.get("actor_id")) else None
                raise Pause(reason, row["role"], contact, blockers)


def _check_team(team, pm_id):
    if team["runtime_ready"]:
        return
    unavailable = [row for row in team["members"] if not row["runtime_ready"] and row["role"] in _SCOPES
                   and (row["role"] != "pm" or row["actor_id"] == pm_id or row.get("primary_pm") is True)]
    require(unavailable, "check_team", "operator")
    candidates = [row for row in unavailable if _diagnostic_contact(row)] or unavailable
    _check_member_blockers(candidates)
    if len(candidates) < len(unavailable):
        _check_member_blockers(unavailable)
    row = candidates[0]
    raise Pause("reconnect_runtime", row["role"], _diagnostic_contact(row),
                _RUNTIME_BLOCKERS.intersection(row.get("blocker_codes", ())))


async def member(call, scope, team, actors, role, profile, catalog, now):
    require(positive(profile), "check_registered_actor", role)
    matches = [a for a in actors if a.get("profile_id") == profile and a["role"] == role]
    if len(matches) != 1:
        contact = await _missing_actor_contact(call, team, actors, role, profile) if not matches else None
        raise Pause("check_registered_actor", role, contact)
    actor = matches[0]
    actor_rows = [m for m in team["members"] if m["actor_id"] == actor["id"]]
    rows = [m for m in actor_rows if m["role"] == role]
    if not actor_rows and sum(a["id"] == actor["id"] for a in actors) == 1:
        raise Pause("check_team_membership", role, _diagnostic_contact(actor))
    require(len(rows) == 1, "check_team_membership", role)
    row = rows[0]
    contact = _diagnostic_contact(row)
    try:
        return _validate_member(scope, team, actor, row, role, catalog, now, contact)
    except (KeyError, ValueError, TypeError, AttributeError):
        raise Pause("check_role_access", role, contact) from None


def _validate_member(scope, team, actor, row, role, catalog, now, contact):
    _check_member_blockers((row,))
    require(actor["enabled"] and actor["project_access"] and _SCOPES[role] <= set(actor["scopes"])
            and actor["topology_revision"] == team["topology_revision"]
            and actor["topology_key"] == team["topology_key"], "check_role_access", role, contact)
    current_runtime = (row.get("pm_harness_sessions_required") is True if role == "pm"
                       else row["runtime_identity"]["state"] == "current")
    require(row["runtime_ready"] and row["acknowledgement_state"] == "current" and current_runtime
            and contact and 0 <= (now - instant(contact)).total_seconds() <= scope.freshness,
            "reconnect_runtime", role, contact, _RUNTIME_BLOCKERS.intersection(row.get("blocker_codes", ())))
    require(not any(actor[k] for k in ("running_runs", "queued_assignments", "accepted_assignments")),
            "finish_current_work", role, contact)
    require(isinstance(catalog, str) and catalog, "verify_binding", role, contact)
    bindings = [b for b in actor["eligible_model_bindings"] if b["selectable"] and b["is_default"]
                and b["model_catalog_key"] == catalog and row["binding_revisions"].get(catalog) == b["revision"]]
    require(len(bindings) == 1, "verify_binding", role, contact)
    return actor, bindings[0], contact


def _capacity_quantity(value):
    require(type(value) in (str, int, float, Decimal), "check_capacity_source")
    quantity = Decimal(str(value))
    require(quantity.is_finite(), "check_capacity_source")
    return quantity


def capacity(data, actor, binding, role, contact, now):
    require(isinstance(data, dict) and isinstance(data.get("agents"), list), "check_capacity_source", role, contact)
    rows = data["agents"]
    require(len(rows) == 1, "check_capacity_source", role, contact)
    row = rows[0]
    require(isinstance(row, dict) and positive(row.get("actor_id")) and row["actor_id"] == actor["id"]
            and positive(row.get("catalog_entry_id")) and row["catalog_entry_id"] == binding["model_catalog_id"]
            and row.get("catalog_key") == binding["model_catalog_key"],
            "check_capacity_source", role, contact)
    require(positive(row.get("account_id")) and row.get("account_kind") in ("subscription", "api"),
            "check_capacity_account", role, contact)
    require(row["status"] == "available", "check_capacity_availability", role, contact)
    require(_capacity_quantity(row["available_units"]) > 0, "check_capacity_units", role, contact)
    windows = row.get("windows", [])
    require(isinstance(windows, list), "check_capacity_source", role, contact)
    require(row["account_kind"] != "subscription" or windows, "refresh_capacity", role, contact)
    for window in windows:
        require(isinstance(window, dict) and type(window.get("stale")) is bool
                and type(window.get("reset_pending")) is bool, "check_capacity_source", role, contact)
        resets = window.get("resets_at")
        require(window["stale"] is False and window["reset_pending"] is False and window.get("observed_at") is not None
                and datetime.fromisoformat(window["observed_at"]) <= now and _capacity_quantity(window["remaining"]) > 0
                and (resets is None or datetime.fromisoformat(resets) > now),
                "refresh_capacity", role, contact)


def _unavailable(task):
    return (task.get("canceled_at") or task["blocked_reason"] or task["effective_is_deferred"]
            or task["claimed_by"] or task["agent_working"] or task["delivery_holds"] or task["accepted_awaiting_merge"])


def _leaves(tasks, scope, today):
    for task in tasks:
        if not scope.contains(task) or task.get("canceled_at") or task["effective_is_deferred"]:
            continue
        starts_after_today = max(task.get("min_start_date") or "", task["start_date"] or "") > today
        if task["children"]:
            if (task["status"] in ("planned", "active", "resolved") and not _unavailable(task)
                    and "dependencies" not in task["agent_readiness"]["blocker_codes"]
                    and not (task["status"] == "planned" and starts_after_today)):
                yield from _leaves(task["children"], scope, today)
        elif task["status"] == "resolved" or (task["status"] == "planned" and not starts_after_today):
            yield task


def _eligible(task, scope, today):
    if (not scope.contains(task) or task["status"] not in ("planned", "resolved") or _unavailable(task)
            or task["children"] or task["is_composite"]):
        return False
    return task["status"] == "resolved" or (
        task["agent_readiness"]["start_ready"] and task["start_date"]
        and max(task["start_date"], task.get("min_start_date") or "") <= today
    )


async def select(writer, clock):
    """Authorize a single operation from current WorkChord evidence, never from a heartbeat."""
    scope = writer.scope
    call = writer.session.call
    await writer.check(clock())
    caps = await call("/agent/capabilities")
    require(caps["actor"]["id"] == scope.pm and caps["actor"]["role"] == "pm"
            and caps["actor"]["enabled"] and not caps.get("access_notice")
            and "reviewer-feasibility-v1" in caps["features"], "check_routing_contract", "operator")
    routing = caps["model_aware_routing"]
    if (routing["effective_mode"] == "off" and routing["configured_mode"] == "shadow"
            and "model_aware_routing_topology_not_ready" in routing["blocker_codes"]):
        _check_team(await call("/agent/team-setup/status"), scope.pm)
    require(routing["effective_mode"] == "shadow" and "model-aware-routing-v1" in caps["features"],
            "check_routing_contract", "operator")
    iteration = await call(f"/iterations/{scope.iteration}")
    require(iteration["id"] == scope.iteration and iteration["project_id"] == scope.project
            and not iteration["closed_on"], "check_iteration")
    project = await call(f"/projects/{scope.project}")
    require(project["id"] == scope.project and project["status"] == "active", "check_project")
    today = clock().astimezone(ZoneInfo(project["timezone"])).date().isoformat()
    require(iteration["start_date"] <= today <= iteration["end_date"], "outside_iteration")
    tasks = await call(f"/iterations/{scope.iteration}/tasks")
    # A missing input on one leaf must not permanently starve other eligible work.
    first_hold = role_hold = None
    for picked in sorted(_leaves(tasks, scope, today), key=lambda t: (t["status"] != "resolved", t["priority"], t["id"])):
        try:
            require(_eligible(picked, scope, today), "resolve_task_blockers")
            return await _candidate(writer, clock, caps, today, picked)
        except (_CapacityPause, _ProfileReadPause) as exc:
            exc.task = picked["id"]
            raise
        except Pause as exc:
            if str(exc) in _GLOBAL_STOPS:
                raise
            exc.task = picked["id"]
            first_hold = first_hold or exc
            # Keep task order among equally informative holds, without borrowing another role's contact.
            if exc.corrective_action and (role_hold is None or (exc.contact and not role_hold.contact)):
                role_hold = exc
    if first_hold:
        raise role_hold or first_hold
    return None


async def _candidate(writer, clock, caps, today, picked):
    scope = writer.scope
    call = writer.session.call
    tid = picked["id"]
    task = await call(f"/tasks/{tid}")
    require(scope.contains(task) and task["id"] == tid and task["version"] == picked["version"]
            and _eligible(task, scope, today) and task.get("routing_check") and task["routing_check"]["consistent"]
            and not task["routing_check"]["issues"], "refresh_task")
    route = (task.get("brief") or {}).get("routing")
    require(route and route.get("first_rung") and route.get("reviewer"), "complete_routing")
    team = await call("/agent/team-setup/status")
    _check_team(team, scope.pm)
    actors = await call("/agent/actors?include_disabled=true")
    now = clock()
    pm = caps["actor"]
    installation = await writer.check(now)
    roles = {
        "pm": await member(call, scope, team, actors, "pm", pm["profile_id"], installation["model_binding_key"], now),
        "worker": await member(call, scope, team, actors, "worker", task["routing_check"].get("assignee_profile_id"),
                               route["first_rung"].get("catalog_key"), now),
        "verifier": await member(call, scope, team, actors, "verifier", route["reviewer"].get("profile_id"),
                                 route["reviewer"].get("catalog_key"), now),
    }
    for label, choice in (("worker", route["first_rung"]), ("verifier", route["reviewer"])):
        expected = choice.get("configured_model_alias")
        if expected:
            catalog = roles[label][1].get("model_catalog") or {}
            require(catalog.get("configured_model_alias") == expected,
                    "verify_binding", label, roles[label][2])
    require(roles["pm"][0]["id"] == scope.pm, "check_team", "operator")
    require(len({role[0]["profile_id"] for role in roles.values()}) == 3,
            "independent_review_required", "verifier", roles["verifier"][2])
    # The host intentionally serializes its team across runtime adapters.
    require(not any(a[k] for a in actors for k in ("running_runs", "queued_assignments", "accepted_assignments")),
            "finish_current_work")
    for role, (actor, binding, seen) in roles.items():
        try:
            data = await call(f"/supplier-capacity?actor_id={actor['id']}")
            capacity(data, actor, binding, role, seen, clock())
        except Pause as exc:
            raise _CapacityPause(str(exc), role, seen) from None
        except (KeyError, ValueError, ArithmeticError, AttributeError, TypeError, RecursionError):
            raise _CapacityPause("check_capacity_source", role, seen) from None
    plan = await call(f"/agent/planning/iterations/{scope.iteration}/readiness")
    require(plan["iteration_id"] == scope.iteration and not plan["closure"]["closed_on"]
            and plan["checkpoints_done"] == 6 and not plan["risk_count"] and plan["has_schedule"]
            and not plan["inverted_dependencies"] and not plan["supplier_quota_issues"], "review_plan")
    review = task["status"] == "resolved"
    if not review:
        approvals = await call(f"/tasks/{tid}/approvals")
        require(approvals["task_id"] == tid and not approvals["waiting_on"], "await_owner_approval", "owner")
    assessment = await call(f"/agent/planning/tasks/{tid}/routing-assessment")
    basis = assessment["assessment"]
    require(assessment["state"] == "current" and basis and basis["task_id"] == tid
            and basis["task_version"] == task["version"] and basis["policy_conformant"]
            and basis["review_mode"] == "independent", "refresh_assessment")
    worker, executor, _ = roles["worker"]
    verifier, reviewer, _ = roles["verifier"]
    actor, binding, _ = roles["verifier" if review else "worker"]
    purpose = "verification" if review else "execution"
    if not review:
        params = dict(expected_task_version=task["version"], assessment_id=basis["id"],
                      executor_actor_id=worker["id"], executor_binding_id=executor["id"],
                      reviewer_profile_id=verifier["profile_id"], reviewer_binding_id=reviewer["id"])
        reply = await call(f"/agent/tasks/{tid}/reviewer-feasibility?" + urlencode(params))
        feasible = check_reviewer(lambda _: reply, tid, **params)
        require(feasible["status"] == "eligible" and not feasible["blocker_codes"]
                and feasible["reviewer_actor_id"] == verifier["id"] and feasible["task_version"] == task["version"]
                and feasible["assessment_id"] == basis["id"], "check_independent_reviewer",
                "verifier", roles["verifier"][2], feasible.get("blocker_codes") or [])
    preview = await call(f"/agent/tasks/{tid}/routing-preview", dict(
        expected_task_version=task["version"], assessment_id=basis["id"], purpose=purpose,
        reviewer_profile_id=verifier["profile_id"], focus_actor_id=actor["id"],
        focus_model_binding_id=binding["id"]))
    blockers = list(preview["hard_blocker_codes"])
    for excluded in preview.get("exclusions", []):
        if excluded.get("actor_id") == actor["id"] and excluded.get("model_binding_id") == binding["id"]:
            blockers.extend(excluded["hard_blocker_codes"])
    require(preview["task_id"] == tid and preview["purpose"] == purpose
            and preview["assessment_id"] == basis["id"] and preview["current_task_version"] == task["version"]
            and preview["topology_key"] == team["topology_key"]
            and preview["topology_revision"] == team["topology_revision"]
            and instant(preview["generated_at"]) <= clock() < instant(preview["expires_at"])
            and not blockers and any(
                c["actor_id"] == actor["id"] and c["model_binding_id"] == binding["id"]
                and c["model_binding_revision"] == binding["revision"]
                and c["actor_queue_revision"] == actor["queue_revision"]
                and c["eligible"] and not c["hard_blocker_codes"] for c in preview["eligible_candidates"]),
            "review_routing_preview", "verifier" if review else "worker",
            roles["verifier" if review else "worker"][2], blockers)
    command = dict(task_id=tid, actor_id=actor["id"], purpose=purpose,
                   expected_task_version=task["version"], reviewer_profile_id=verifier["profile_id"])
    if not review:
        command["team_member_id"] = task["assignee"]["id"]
    return command, (basis["id"], plan["closure"]["revision"], team["topology_revision"],
                     tuple((a["id"], b["id"], b["revision"], a["queue_revision"]) for a, b, _ in roles.values()),
                     None if review else feasible["fingerprint"])


def utcnow():
    return datetime.now(timezone.utc)


async def tick(writer, *, clock=utcnow):
    selected = await select(writer, clock)
    if selected is None:
        return {"action": "waiting"}
    command, _ = selected
    require(await select(writer, clock) == selected, "refresh_selection")
    await writer.check(clock())
    tid = command["task_id"]
    # The service repeats the writer check under lock, in the mutation transaction.
    key = f"coordinate-{writer.scope.pm}-{tid}-{command['expected_task_version']}-{command['purpose']}"
    receipt = await writer.session.call("/agent/assignments", command, key=key)
    require(isinstance(receipt, dict) and all(receipt.get(k) == command[k] for k in ("purpose", "actor_id", "task_id"))
            and positive(receipt.get("id")), "reconcile_assignment")
    await writer.check(clock())
    return {"action": "assigned", "task": tid, "version": command["expected_task_version"],
            "assignment": receipt["id"], "actor": receipt["actor_id"], "purpose": receipt["purpose"]}


def add_arguments(commands):
    parser = commands.add_parser("coordinate", help="Run an enrolled PM writer on a scoped assignment queue")
    parser.add_argument("--instance-profile", required=True, type=Path)
    parser.add_argument("--expected-generation", required=True, type=int)
    parser.add_argument("--handover", action="store_true", help="Explicitly replace the specified current writer")
    parser.add_argument("--interval", type=int, default=60)
    parser.add_argument("--once", action="store_true")


async def host(args):
    profile = _read(args.instance_profile.resolve())
    dispatch, config = profile["dispatch"], profile["coordinator"]
    scope = Scope(dispatch["project_id"], dispatch["iteration_id"], config["actor_id"], config["installation_id"])
    origin = profile["base_url"]
    require(_service_origin(origin) and 10 <= args.interval <= 300 and
            all({"plan", "execute", "verify"} <= set(profile[k]) for k in ("authorized_stages", "requested_stages")),
            "check_authorized_stages", "operator")
    secret = os.environ.get(profile["secret_refs"][config["secret_ref"]], "")
    async with httpx.AsyncClient(base_url=origin, trust_env=False, timeout=10) as client:
        writer = await activate(scope, Connection(client, secret), args.expected_generation, handover=args.handover)
        while True:
            try:
                result = await tick(writer)
            except (KeyError, ValueError, TypeError, ArithmeticError, AttributeError):
                result = {"action": "hold", "reason": "check_server_data", "owner": "operator"}
            except Pause as exc:
                result = {"action": "hold", "task": exc.task, "reason": str(exc), "owner": exc.owner,
                          "last_contact": exc.contact, "blocker_codes": exc.codes}
                if exc.corrective_action:
                    result["corrective_action"] = exc.corrective_action
            print(json.dumps(dict(result, project=scope.project, iteration=scope.iteration, pm=scope.pm,
                                  host=scope.installation, generation=writer.generation, at=utcnow().isoformat())),
                  flush=True)
            if args.once or result.get("reason") in ("reconcile_write", "reconcile_assignment", "writer_changed", "check_access"):
                return 2 if result["action"] == "hold" else 0
            await asyncio.sleep(args.interval)


def coordinate(args):
    try:
        return asyncio.run(host(args))
    except Pause as exc:
        print(json.dumps({"action": "hold", "reason": str(exc), "owner": exc.owner}))
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, AttributeError):
        print(json.dumps({"action": "hold", "reason": "check_profile_and_server_data", "owner": "operator"}))
    return 2
