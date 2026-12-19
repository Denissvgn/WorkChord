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
from app.cli.reviewer_preflight import REVISIONS, check_reviewer
from app.project_access import NO_PROJECT_MEMBERSHIP
from app.services.agent_routing_policy import ROUTING_POLICY_VERSION, RoutingBlockerCode
from app.services.agent_routing_rollout import AgentRoutingRolloutMode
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
_MEMBER_BLOCKER_CODES = {code for _, codes in _MEMBER_BLOCKERS for code in codes}
_RUNTIME_HOLD_REASONS = {reason for reason, _ in _MEMBER_BLOCKERS} | {
    "reconnect_runtime", "check_routing_eligibility", "review_routing_preview", "check_independent_reviewer",
    "check_executor_skills", "check_pair_capabilities", "reconcile_planned_binding",
}
_RUNTIME_BLOCKERS = {
    "runtime_stale", "runtime_unobserved", "runtime_acknowledgement_stale",
    "role_package_not_acknowledged", "pm_harness_session_required",
}
_ROUTING_ISSUES = {
    ("assignee_models_unknown", "assignee"): ("worker", "check_routing_eligibility"),
    ("first_rung_not_assignee_model", "first_rung"): ("worker", "verify_binding"),
    ("first_rung_missing", "first_rung"): ("worker", "complete_role_routing"),
    ("catalog_entry_unavailable", "first_rung"): ("worker", "check_routing_catalog"),
    ("catalog_entry_unavailable", "escalation"): ("worker", "check_routing_catalog"),
    ("catalog_entry_unavailable", "reviewer"): ("verifier", "check_routing_catalog"),
    ("suggested_first_rung_lower", "first_rung"): ("worker", "check_routing_model"),
    ("suggested_first_rung_missing_qualifications", "first_rung"): ("worker", "check_routing_model"),
    ("reviewer_has_no_verifier", "reviewer"): ("verifier", "check_routing_eligibility"),
    ("reviewer_profile_lacks_model", "reviewer"): ("verifier", "check_routing_eligibility"),
    ("reviewer_missing", "reviewer"): ("verifier", "complete_role_routing"),
    ("reviewer_profile_is_assignee_profile", "reviewer"): ("verifier", "independent_review_required"),
    ("reviewer_is_first_rung", "reviewer"): ("verifier", "check_routing_independence"),
    ("contributor_publishers_unknown", "reviewer"): ("verifier", "check_routing_independence"),
    ("reviewer_publisher_unknown", "reviewer"): ("verifier", "check_routing_independence"),
    ("reviewer_shares_assignee_publisher", "reviewer"): ("verifier", "check_routing_independence"),
    ("reviewer_shares_escalation_publisher", "reviewer"): ("verifier", "check_routing_independence"),
}
_ROUTING_ISSUE_CODES = {code for code, _ in _ROUTING_ISSUES}
_SKILL_BLOCKERS = {
    RoutingBlockerCode.REQUIRED_SKILL_MISSING,
    RoutingBlockerCode.REQUIRED_SKILL_LEVEL_INSUFFICIENT,
    RoutingBlockerCode.REQUIRED_SKILL_BLOCKING_WEAKNESS,
}
_EXECUTOR_SKILL_BLOCKERS = {
    "executor_required_skill_missing",
    "executor_required_skill_level_insufficient",
    "executor_required_skill_blocking_weakness",
}
_FEASIBILITY_UNAVAILABLE = {"executor_unavailable": "worker", "reviewer_unavailable": "verifier"}
_REVIEWER_SKILL_BLOCKERS = _SKILL_BLOCKERS | {RoutingBlockerCode.VERIFICATION_SPECIALIST_SKILL_MISSING}
_INDEPENDENCE_BLOCKERS = {
    RoutingBlockerCode.REVIEWER_PROFILE_MISMATCH,
    RoutingBlockerCode.VERIFICATION_ACTOR_NOT_INDEPENDENT,
    RoutingBlockerCode.VERIFICATION_PROFILE_NOT_INDEPENDENT,
    RoutingBlockerCode.VERIFICATION_PUBLISHER_NOT_INDEPENDENT,
}
_INDEPENDENCE_CONFLICT_CODES = _INDEPENDENCE_BLOCKERS | {"reviewer_publisher_unknown", "reviewer_shares_assignee_publisher"}
_REVIEWER_BLOCKERS = _REVIEWER_SKILL_BLOCKERS | _INDEPENDENCE_BLOCKERS | {RoutingBlockerCode.REVIEWER_PROFILE_MISSING}
# Only the execution compatibility check can report these two ownership codes in feasibility.
_EXECUTOR_CAPACITY_OWNERSHIP_BLOCKERS = {
    RoutingBlockerCode.CAPACITY_OWNER_PROFILE_MISSING,
    RoutingBlockerCode.ACTOR_CAPACITY_PROFILE_MISMATCH,
}
_CAPACITY_OWNERSHIP_BLOCKERS = _EXECUTOR_CAPACITY_OWNERSHIP_BLOCKERS | {RoutingBlockerCode.CAPACITY_OWNER_MISSING}
_CAPACITY_BLOCKERS = _CAPACITY_OWNERSHIP_BLOCKERS | {
    RoutingBlockerCode.CAPACITY_UNAVAILABLE,
    RoutingBlockerCode.QUOTA_UNAVAILABLE,
}
_PLAN_QUOTA_CODES = {
    "supplier_quota_overcommitted", "supplier_quota_shared_overcommit", "supplier_quota_drift", "supplier_quota_unknown",
}
_ACTOR_BLOCKERS = {
    RoutingBlockerCode.ACTOR_DISABLED,
    RoutingBlockerCode.ACTOR_ROLE_INCOMPATIBLE,
    RoutingBlockerCode.ACTOR_SCOPE_MISSING,
    RoutingBlockerCode.ACTOR_POLICY_INCOMPATIBLE,
    RoutingBlockerCode.ACTOR_TOPOLOGY_INCOMPATIBLE,
    RoutingBlockerCode.ACTOR_PROFILE_MISSING,
    RoutingBlockerCode.PROFILE_KIND_HUMAN,
    RoutingBlockerCode.PROFILE_KIND_UNSUPPORTED,
    RoutingBlockerCode.PROFILE_AUTOMATION_DISABLED,
    RoutingBlockerCode.PROFILE_ASSIGNMENT_MODE_MISSING,
}
_MODEL_BLOCKERS = {
    RoutingBlockerCode.MODEL_BINDING_DISABLED,
    RoutingBlockerCode.MODEL_CATALOG_MISSING,
    RoutingBlockerCode.MODEL_CATALOG_DISABLED,
    RoutingBlockerCode.MODEL_REASONING_TIER_INSUFFICIENT,
    RoutingBlockerCode.MODEL_CONTEXT_TIER_INSUFFICIENT,
    RoutingBlockerCode.MODEL_EFFORT_INSUFFICIENT,
    RoutingBlockerCode.MODEL_QUALIFICATION_MISSING,
    RoutingBlockerCode.MODEL_MODALITY_MISSING,
    RoutingBlockerCode.MODEL_TOOL_MISSING,
    RoutingBlockerCode.MODEL_DATA_POLICY_MISSING,
}
_FEASIBILITY_PAIR_BLOCKERS = _ACTOR_BLOCKERS | _MODEL_BLOCKERS | _RUNTIME_BLOCKERS | _MEMBER_BLOCKER_CODES | {
    RoutingBlockerCode.MODEL_BINDING_MISSING,
}
_SCHEDULING_BLOCKERS = {
    # These depend on the task's effort or dates.
    RoutingBlockerCode.WORKLOAD_LIMIT_EXCEEDED,
    RoutingBlockerCode.VACATION_CONFLICT,
}
_PREVIEW_ROLE_BLOCKERS = _SKILL_BLOCKERS | _ACTOR_BLOCKERS | _MODEL_BLOCKERS | _SCHEDULING_BLOCKERS
_KNOWN_BLOCKERS = (
    {code.value for code in RoutingBlockerCode} | _EXECUTOR_SKILL_BLOCKERS | _PLAN_QUOTA_CODES | _RUNTIME_BLOCKERS
    | set(_FEASIBILITY_UNAVAILABLE) | {"reviewer_inputs_unavailable"}
    | _MEMBER_BLOCKER_CODES | _ROUTING_ISSUE_CODES
    | {"assignment_missing", "assignment_task_version_stale", "assignment_actor_ineligible",
       "routing_selection_pending", "model_aware_assignment_inactive", "not_before_future",
       "assignment_not_queued_execution", "execution_interrupted"}
)
_SCOPES = {"pm": {"planning:read", "assignments:write"}, "worker": {"work:execute", "runs:write"},
           "verifier": {"verification:read", "verification:write"}}
_PM_MEMBERSHIP_ACTION = "Have the operator check the PM principal's project membership and restore the required role."
_PM_MEMBER_DIAGNOSTICS = {
    "check_team_contract", "actor_scope_mismatch", "check_role_access", "verify_binding", "check_role_credentials",
}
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
    "reconcile_planned_binding": (
        "Have the PM reconcile the task's planned execution actor, model binding and binding revision "
        "with the current worker proposal and operating team revision."
    ),
    "check_routing_eligibility": (
        "Check that the planned role has an active registered actor with project access, "
        "membership in the project's operating team and an enabled binding for the planned model."
    ),
    "complete_role_routing": "Have the PM complete the planned profile and model for this role in the task routing.",
    "check_routing_catalog": "Have the PM check that the planned routing model is enabled in the catalog.",
    "check_routing_model": "Have the PM review the proposed model's reasoning tier and task qualifications.",
    "check_routing_independence": (
        "Have the PM verify that the reviewer actor, profile, model and publisher meet the independence policy "
        "for the execution models, escalation ladder and recorded contributors."
    ),
    "independent_review_required": "Have the PM verify that the reviewer profile is independent of the PM and worker.",
    "check_independent_reviewer": (
        "Have the PM verify the proposed reviewer's required skills and select a qualified reviewer who meets "
        "the independence policy."
    ),
    "check_executor_skills": (
        "Have the PM select a worker with the required skills and recheck reviewer feasibility."
    ),
    "check_pm_project_responsibility": (
        "Verify the PM's project responsibility, project access and membership in the project's operating team."
    ),
    "check_pair_capabilities": (
        "Have the PM check actor eligibility, runtime readiness and required skills for both proposed roles. "
        "Confirm project access, operating team membership and current acknowledgements. Reconcile each model binding "
        "with its proposed actor and check that the model bindings meet the task's required tools and capabilities."
    ),
    "refresh_reviewer_feasibility": "Have the PM refresh reviewer feasibility for the current task and proposed pair.",
    "refresh_routing_preview": "Have the PM refresh the routing preview for the current task and planned binding.",
    "check_routing_availability": (
        "Have the PM check workload limits and vacation availability against the task's effort and planned dates."
    ),
    "review_routing_preview": (
        "Check the planned actor's eligibility and required skills, and verify that its binding meets "
        "the task's required tools and capabilities."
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
        self.role_details = {}
        self._priority_detail_codes = None
        self._pm_writer_attributed = False


class _AccessPause(Pause):
    def __init__(
        self, corrective_action="Have the operator verify the PM credential, project access and required permissions.",
    ):
        super().__init__("check_access", "operator")
        self.corrective_action = corrective_action


class _RoutingContractPause(Pause):
    def __init__(self, corrective_action, contact):
        super().__init__("check_routing_contract", "operator", contact)
        self.corrective_action = corrective_action


class _ProfileReadPause(Pause):
    _ACTIONS = {
        "check_access": "Have the operator verify the PM session can read the planned profile for this role.",
        "retry_read": "Check service connectivity and retry the planned profile read on a new poll.",
    }

    def __init__(self, reason, role):
        super().__init__(reason, role)
        self.corrective_action = self._ACTIONS.get(reason, self.corrective_action)


class _CapacityPause(Pause):
    """Stop selection for this poll when capacity is blocked or cannot be verified."""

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
        "check_capacity_availability": (
            "Have the PM check available capacity, supplier quota measurements and active limits for this role."
        ),
        "check_capacity_ownership": "Have the PM restore the capacity row and verify that it links to the role's profile.",
        "check_pair_capacity": (
            "Have the PM check capacity ownership, availability and supplier quota for both proposed roles."
        ),
        "check_capacity_units": "Have the PM check the role's remaining quota and allocation.",
        "refresh_capacity": (
            "Refresh the role's quota observations and verify that the current windows have remaining capacity."
        ),
        "review_plan_quota": (
            "Have the PM review supplier quota on the iteration plan and reconcile planned usage with current quota "
            "observations and available allocation."
        ),
    }

    def __init__(self, reason, role, contact, codes=()):
        if reason not in self._ACTIONS:
            reason = "check_capacity_source"
        super().__init__(reason, role, contact, codes)
        self.corrective_action = self._ACTIONS[reason]


class _PlanQuotaReadPause(_CapacityPause):
    _ACTIONS = {
        **_CapacityPause._ACTIONS,
        "check_access": "Have the operator verify the PM session can read iteration planning readiness.",
        "retry_read": "Check service connectivity and retry iteration planning readiness on a new poll.",
        "reconcile_server_state": "Have the operator restore the iteration planning readiness read before checking quota.",
        "check_server_data": "Have the operator check that iteration planning readiness returns valid JSON.",
        "check_plan_quota_source": (
            "Have the PM verify that iteration planning readiness returns the current plan and supplier quota findings."
        ),
    }

    def __init__(self, reason="check_plan_quota_source", contact=None):
        super().__init__(reason, "pm", contact)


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
        if response.status_code in (401, 403):
            raise _AccessPause()
        require(response.is_success, "reconcile_server_state")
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
    # A replacement starts without contact history, even with the same session and scope.
    _last_pm_contact: str | None = field(default=None, init=False, repr=False, compare=False)
    _pending_pm_contact: str | None = field(default=None, init=False, repr=False, compare=False)

    def _remember_pm_contact(self, contact):
        if contact and (self._last_pm_contact is None or instant(contact) > instant(self._last_pm_contact)):
            object.__setattr__(self, "_last_pm_contact", contact)

    def _set_pending_pm_contact(self, contact):
        object.__setattr__(self, "_pending_pm_contact", contact)

    async def check(self, now):
        data = await self.session.call("/agent/me/pm-harnesses")
        require(data["sessions_required"] is True and data["active_installation_id"] == self.scope.installation
                and data["generation"] == self.generation and now < self.expiry
                and data["expires_at"] and instant(data["expires_at"]) == self.expiry,
                "writer_changed", "operator")
        matching = [row for row in data["installations"] if row["id"] == self.scope.installation]
        require(len(matching) == 1 and matching[0]["current"] is True, "check_installation", "operator")
        return matching[0]


def _pm_membership_denied(caps, pm_id):
    actor, notice = caps["actor"], caps.get("access_notice")
    return (isinstance(notice, dict) and notice.get("code") == NO_PROJECT_MEMBERSHIP
            and _matches_ids(actor, id=pm_id) and actor.get("role") == "pm" and actor.get("enabled") is True)


async def activate(scope, installation, expected, *, handover=False):
    """Consume only an explicitly observed generation. Never chase a competing writer."""
    require(type(expected) is int and expected >= 0 and installation.credential.startswith(INSTALLATION_PREFIX),
            "check_installation", "operator")
    caps = await installation.call("/agent/capabilities")
    if _pm_membership_denied(caps, scope.pm):
        raise _AccessPause(_PM_MEMBERSHIP_ACTION)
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
    if len(rows) != 1:
        return None
    actor_id = rows[0].get("actor_id")
    if (not positive(actor_id) or any(actor["id"] == actor_id for actor in actors)
            or sum(row.get("actor_id") == actor_id for row in team["members"]) != 1):
        return None
    return _diagnostic_contact(rows[0])


async def _routing_contact(call, team, actors, role, profile_id, *, read_missing_profile=True):
    matches = [actor for actor in actors if actor.get("role") == role and actor.get("profile_id") == profile_id]
    if not matches:
        return await _missing_actor_contact(call, team, actors, role, profile_id) if read_missing_profile else None
    actor_id = matches[0].get("id")
    if (len(matches) != 1 or not positive(matches[0].get("profile_id")) or not positive(actor_id)
            or sum(actor.get("id") == actor_id for actor in actors) != 1):
        return None
    rows = [row for row in team["members"] if row.get("actor_id") == actor_id]
    if not rows:
        return _diagnostic_contact(matches[0])
    if len(rows) == 1 and rows[0].get("role") == role and positive(rows[0].get("actor_id")):
        return _diagnostic_contact(rows[0])
    return None


def _hold_priority(hold):
    if not hold.corrective_action:
        return (-1, False)
    reason = str(hold)
    routing_issue = bool(_ROUTING_ISSUE_CODES.intersection(hold.codes))
    # Routing issue summaries already select a contact from their highest-priority issues.
    priority_codes = hold._priority_detail_codes
    contact_known = bool(hold.contact or (
        not routing_issue and any(
            detail["last_contact"] and (priority_codes is None or priority_codes.intersection(detail["blocker_codes"]))
            for detail in hold.role_details.values()
        )
    ))
    # Prefer failures that prevent a role from running before plan and policy diagnostics.
    if reason in _RUNTIME_HOLD_REASONS:
        return (4 if routing_issue else 5, contact_known)
    if reason == "independent_review_required" or (
        reason == "check_routing_independence" and _INDEPENDENCE_CONFLICT_CODES.intersection(hold.codes)
    ):
        return (3, contact_known)
    if reason in {"check_routing_catalog", "check_routing_independence"}:
        return (2, contact_known)
    if reason == "complete_role_routing":
        return (0, contact_known)
    return (1, contact_known)


def _role_detail(contact, issues):
    return dict(last_contact=contact, blocker_codes=sorted({code for issue in issues for code in issue.codes}),
                corrective_action=" ".join(dict.fromkeys(issue.corrective_action for issue in issues)))


async def _routing_hold(call, check, route, evidence, pm_id):
    profiles = {"worker": check.get("assignee_profile_id"), "verifier": None}
    reviewer = route.get("reviewer")
    if isinstance(reviewer, dict):
        profiles["verifier"] = reviewer.get("profile_id")

    problems = []
    for issue in check["issues"]:
        if not isinstance(issue, dict) or issue.get("severity") not in ("warning", "conflict"):
            continue
        code, field = issue.get("code"), issue.get("field")
        if isinstance(code, str) and isinstance(field, str) and (code, field) in _ROUTING_ISSUES:
            role, reason = _ROUTING_ISSUES[code, field]
            profile_id = profiles[role] if field != "escalation" else None
            if code == "assignee_models_unknown" and not positive(profile_id):
                # The routing check also emits this when the assignee row has no linked profile.
                reason = "complete_role_routing"
            problems.append((Pause(reason, role, codes=(code,)), profile_id))
    if check["consistent"] and not check["issues"]:
        # A structured route can omit one of these choices without a server issue.
        for field, role in (("first_rung", "worker"), ("reviewer", "verifier")):
            if route.get(field) is None:
                problems.append((Pause("complete_role_routing", role), profiles[role]))

    if not problems:
        return Pause("refresh_task")
    best, _ = max(problems, key=lambda problem: _hold_priority(problem[0]))
    contact_candidates = [(hold, profile_id) for hold, profile_id in problems
                          if _hold_priority(hold) == _hold_priority(best) and positive(profile_id)]
    if not contact_candidates:
        return best
    team = await evidence.read_team(call, pm_id)
    actors = await call("/agent/actors?include_disabled=true")
    require(isinstance(team, dict) and isinstance(team.get("members"), list)
            and all(isinstance(row, dict) and "role" in row for row in team["members"])
            and isinstance(actors, list) and all(isinstance(actor, dict) and "id" in actor for actor in actors),
            "check_server_data", "operator")
    contacts = {}
    for hold, profile_id in contact_candidates:
        role = hold.owner
        if role not in contacts:
            contacts[role] = await _routing_contact(call, team, actors, role, profile_id)
        if contacts[role]:
            best = hold
            best.contact = contacts[role]
            break

    if len({hold.owner for hold, _ in problems if hold.codes}) < 2:
        return best
    # Reuse the evidence read to choose the summary hold.
    for role, profile_id in profiles.items():
        if not positive(profile_id):
            continue
        issues = [hold for hold, profile in problems if hold.owner == role and profile == profile_id and hold.codes]
        if not issues:
            continue
        contact = contacts[role] if role in contacts else await _routing_contact(
            call, team, actors, role, profile_id, read_missing_profile=False)
        if contact:
            best.role_details[role] = _role_detail(contact, issues)
    return best


def _member_blocker(members):
    for reason, codes in _MEMBER_BLOCKERS:
        for row, contact in members:
            blockers = codes.intersection(row.get("blocker_codes", ()))
            if blockers:
                return Pause(reason, row["role"], contact if positive(row.get("actor_id")) else None, blockers)
    return None


def _unambiguous_team_member(row, members, unavailable):
    actor_id, actor_key = row.get("actor_id"), row.get("actor_key")
    return (positive(actor_id) and row.get("configured") is not False
            and not {"member_not_configured", "actor_role_mismatch", "actor_profile_mismatch"}.intersection(
                row.get("blocker_codes", ()))
            and sum(other["role"] == row["role"] for other in unavailable) == 1
            and sum(other.get("actor_id") == actor_id for other in members) == 1
            and (not actor_key or sum(other.get("actor_key") == actor_key for other in members) == 1))


def _refresh_pm_member_hold(hold, pm_contact):
    if hold.owner == "pm" and str(hold) in _PM_MEMBER_DIAGNOSTICS:
        hold._pm_writer_attributed = True
        if pm_contact:
            hold.contact = pm_contact
            if "pm" in hold.role_details:
                hold.role_details["pm"]["last_contact"] = pm_contact


def _runtime_hold(row, contact):
    return Pause("reconnect_runtime", row["role"], contact,
                 _RUNTIME_BLOCKERS.intersection(row.get("blocker_codes", ())))


def _check_team(team, pm_id, pm_contact):
    if team["runtime_ready"]:
        return
    members = team["members"]
    unavailable = [row for row in members if not row["runtime_ready"] and row["role"] in _SCOPES
                   and (row["role"] != "pm" or row["actor_id"] == pm_id or row.get("primary_pm") is True)]
    require(unavailable, "check_team", "operator")
    mixed_roles = len({row["role"] for row in unavailable}) > 1
    contacts = [
        (row, _diagnostic_contact(row)
         if not mixed_roles or _unambiguous_team_member(row, members, unavailable) else None)
        for row in unavailable
    ]
    candidates = [entry for entry in contacts if entry[1]] or contacts
    hold = _member_blocker(candidates) or _member_blocker(contacts) or _runtime_hold(*candidates[0])
    pm_row = next((row for row in unavailable if row["role"] == "pm" and _matches_ids(row, actor_id=pm_id)
                   and _unambiguous_team_member(row, members, unavailable)), None)
    if pm_row is not None:
        _refresh_pm_member_hold(hold, pm_contact)
    if mixed_roles:
        for row, contact in contacts:
            if contact or (row is pm_row and pm_contact):
                issue = _member_blocker(((row, contact),)) or _runtime_hold(row, contact)
                if row is pm_row:
                    _refresh_pm_member_hold(issue, pm_contact)
                if issue.contact:
                    hold.role_details[issue.owner] = _role_detail(issue.contact, (issue,))
    raise hold


async def member(call, scope, team, actors, role, profile, catalog, now, *, pm_contact=None):
    require(positive(profile), "check_registered_actor" if role == "pm" else "complete_role_routing", role)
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
    pm_writer_attributed = (role == "pm" and _matches_ids(actor, id=scope.pm) and _matches_ids(row, actor_id=scope.pm)
                            and len(actor_rows) == 1 and sum(a.get("id") == scope.pm for a in actors) == 1
                            and row.get("configured") is not False)
    try:
        return _validate_member(scope, team, actor, row, role, catalog, now, contact)
    except Pause as exc:
        if pm_writer_attributed:
            _refresh_pm_member_hold(exc, pm_contact)
        raise
    except (KeyError, ValueError, TypeError, AttributeError):
        hold = Pause("check_role_access", role, contact)
        if pm_writer_attributed:
            _refresh_pm_member_hold(hold, pm_contact)
        raise hold from None


def _validate_member(scope, team, actor, row, role, catalog, now, contact):
    blocker = _member_blocker(((row, contact),))
    if blocker:
        raise blocker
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
    require(isinstance(catalog, str) and catalog,
            "verify_binding" if role == "pm" else "complete_role_routing", role, contact)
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
    return row["account_id"]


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


def _matches_ids(data, **expected):
    return all(positive(value) and positive(data.get(key)) and data[key] == value for key, value in expected.items())


def _readable_quota_issue(issue):
    code = issue.get("code") if isinstance(issue, dict) else None
    return isinstance(code, str) and bool(code.strip()) and positive(issue.get("account_id"))


def _quota_issue_role(issue, assignee_id, roles, capacity_accounts):
    code = issue.get("code") if isinstance(issue, dict) else None
    if not isinstance(code, str) or code not in _PLAN_QUOTA_CODES:
        return None
    profile_id = issue.get("profile_id")
    catalog_key = issue.get("catalog_key")
    member_ids = issue.get("team_member_ids", [])
    if not isinstance(member_ids, list):
        return None
    if member_ids:
        # A model finding can name capacity rows. The current assignee row links to the worker profile.
        worker_profile = roles["worker"][0]["profile_id"]
        if (not positive(assignee_id) or member_ids != [assignee_id] or not positive(member_ids[0])
                or catalog_key is None or code not in {"supplier_quota_overcommitted", "supplier_quota_unknown"}
                or (profile_id is not None and (not positive(profile_id) or profile_id != worker_profile))):
            return None
        profile_id = worker_profile
    if not positive(profile_id):
        return None
    matches = [role for role, (actor, binding, _) in roles.items()
               if _matches_ids(actor, profile_id=profile_id) and _matches_ids(issue, account_id=capacity_accounts[role])
               and (catalog_key is None or catalog_key == binding["model_catalog_key"])]
    return matches[0] if len(matches) == 1 else None


def _plan_quota_hold(issues, assignee_id, roles, capacity_accounts):
    by_role = {}
    for issue in issues:
        role = _quota_issue_role(issue, assignee_id, roles, capacity_accounts)
        codes = by_role.setdefault(role, set())
        code = issue.get("code") if isinstance(issue, dict) else None
        if isinstance(code, str) and code in _PLAN_QUOTA_CODES:
            codes.add(code)
    role = next(iter(by_role)) if len(by_role) == 1 else None
    hold = _CapacityPause("review_plan_quota", role or "pm", roles[role][2] if role else None,
                          set().union(*by_role.values()))
    if len(by_role) > 1:
        hold.role_details = {
            role: dict(last_contact=roles[role][2], blocker_codes=sorted(codes),
                       corrective_action=_CapacityPause._ACTIONS["check_capacity_availability"])
            for role, codes in by_role.items() if role is not None
        }
    return hold


async def _read_planning_readiness(call, iteration_id, pm_contact):
    try:
        plan = await call(f"/agent/planning/iterations/{iteration_id}/readiness")
    except Pause as exc:
        reason = str(exc)
        if reason in {"check_access", "retry_read", "reconcile_server_state", "check_server_data"}:
            raise _PlanQuotaReadPause(reason, pm_contact) from None
        raise
    except RecursionError:
        raise _PlanQuotaReadPause(contact=pm_contact) from None
    closure = plan.get("closure") if isinstance(plan, dict) else None
    if (not isinstance(closure, dict) or not _matches_ids(plan, iteration_id=iteration_id)
            or not positive(closure.get("revision")) or "closed_on" not in closure
            or (closure["closed_on"] is not None and not isinstance(closure["closed_on"], str))
            or not isinstance(plan.get("supplier_quota_issues"), list)
            or any(not _readable_quota_issue(issue) for issue in plan["supplier_quota_issues"])
            or type(plan.get("checkpoints_done")) is not int or plan["checkpoints_done"] < 0
            or type(plan.get("risk_count")) is not int or plan["risk_count"] < 0
            or type(plan.get("has_schedule")) is not bool or not isinstance(plan.get("inverted_dependencies"), list)):
        raise _PlanQuotaReadPause(contact=pm_contact)
    return plan


def _reviewer_blocker_reason(blockers):
    if blockers & _REVIEWER_SKILL_BLOCKERS:
        return "check_independent_reviewer"
    if blockers & _INDEPENDENCE_BLOCKERS:
        return "check_routing_independence"
    return "complete_role_routing"


def _feasibility_hold(codes, roles):
    capacity_blockers = _CAPACITY_BLOCKERS.intersection(codes)
    worker_capacity = capacity_blockers & _EXECUTOR_CAPACITY_OWNERSHIP_BLOCKERS
    executor_blockers = _EXECUTOR_SKILL_BLOCKERS.intersection(codes)
    reviewer_blockers = _REVIEWER_BLOCKERS.intersection(codes)
    pair_blockers = _FEASIBILITY_PAIR_BLOCKERS.intersection(codes)
    planned_binding = {RoutingBlockerCode.PLANNED_MODEL_CHANGED}.intersection(codes)
    scheduling_blockers = _SCHEDULING_BLOCKERS.intersection(codes)
    worker_contact, verifier_contact = roles["worker"][2], roles["verifier"][2]
    reviewer_reason = _reviewer_blocker_reason(reviewer_blockers)

    if capacity_blockers:
        if capacity_blockers == worker_capacity:
            hold = _CapacityPause("check_capacity_ownership", "worker", worker_contact, capacity_blockers)
        else:
            hold = _CapacityPause("check_pair_capacity", "pm", None, capacity_blockers)
    elif pair_blockers or (executor_blockers and reviewer_blockers):
        hold = Pause("check_pair_capabilities", codes=pair_blockers | executor_blockers | reviewer_blockers)
    elif executor_blockers:
        hold = Pause("check_executor_skills", "worker", worker_contact, executor_blockers)
    elif planned_binding and reviewer_blockers <= _INDEPENDENCE_BLOCKERS:
        hold = Pause("reconcile_planned_binding", "worker", worker_contact, planned_binding)
    elif reviewer_blockers:
        hold = Pause(reviewer_reason, "verifier", verifier_contact, reviewer_blockers)
    elif scheduling_blockers:
        hold = Pause("check_routing_availability", codes=scheduling_blockers)
    else:
        return None

    # A detail can break a tie only if it explains a blocker in the summary's priority class.
    priority_codes = set(hold.codes)
    if str(hold) in _RUNTIME_HOLD_REASONS:
        priority_codes = executor_blockers | planned_binding | (reviewer_blockers & _REVIEWER_SKILL_BLOCKERS)
    elif str(hold) == "check_routing_independence":
        priority_codes &= _INDEPENDENCE_BLOCKERS
    hold._priority_detail_codes = priority_codes

    # Feasibility flattens the pair's codes. Only role-specific codes carry a contact.
    known_codes = _KNOWN_BLOCKERS.intersection(codes)
    for role, checks in (
        ("worker", (
            (worker_capacity, _CapacityPause._ACTIONS["check_capacity_ownership"]),
            (planned_binding, _ROLE_ACTIONS["reconcile_planned_binding"]),
            (executor_blockers, _ROLE_ACTIONS["check_executor_skills"]),
        )),
        ("verifier", ((reviewer_blockers, _ROLE_ACTIONS[reviewer_reason]),)),
    ):
        role_codes = {code for blockers, _ in checks for code in blockers}
        if role_codes and known_codes - role_codes:
            hold.role_details[role] = dict(
                last_contact=roles[role][2], blocker_codes=sorted(role_codes),
                corrective_action=" ".join(action for blockers, action in checks if blockers),
            )
    return hold


def _reviewer_fingerprint(reply, tid, params, roles, topology_revision, project):
    refresh = "refresh_reviewer_feasibility"
    verifier = roles["verifier"][0]
    expected = dict(params)
    expected["task_version"] = expected.pop("expected_task_version")
    expected["task_id"] = tid
    # Task status and assessment failures occur before the service confirms an assessment identity.
    require(isinstance(reply, dict) and positive(verifier["id"]) and verifier["id"] != params["executor_actor_id"]
            and _matches_ids(reply, **expected), refresh)
    revisions = reply.get("revisions")
    team_revision = project.get("team_revision")
    publisher_policy = project.get("require_different_review_publisher")
    require(isinstance(team_revision, str) and team_revision and type(publisher_policy) is bool
            and reply.get("different_publisher_required") is publisher_policy, refresh)
    current = dict(task=str(expected["task_version"]), assessment=str(expected["assessment_id"]),
                   policy=ROUTING_POLICY_VERSION, team=team_revision)
    codes = reply.get("blocker_codes")
    status = reply.get("status")
    if revisions == current:
        # These returns have an assessment but precede collection of readiness and binding revisions.
        require(isinstance(codes, list) and len(codes) == 1 and isinstance(codes[0], str), refresh)
        code = codes[0]
        if "reviewer_actor_id" in reply and reply["reviewer_actor_id"] is None:
            require(status == "blocked", refresh)
            if code == RoutingBlockerCode.ACTOR_TOPOLOGY_INCOMPATIBLE:
                # Before reviewer resolution this denies the requesting PM's project responsibility.
                raise Pause("check_pm_project_responsibility", "pm", roles["pm"][2], codes)
            require(code in _FEASIBILITY_UNAVAILABLE, refresh)
            role = _FEASIBILITY_UNAVAILABLE[code]
            raise Pause("check_routing_eligibility", role, roles[role][2], codes)
        require(_matches_ids(reply, reviewer_actor_id=verifier["id"]) and (status, code) in (
            ("blocked", RoutingBlockerCode.MODEL_BINDING_MISSING), ("insufficient", "reviewer_inputs_unavailable"),
        ), refresh)
        raise Pause("check_pair_capabilities", codes=codes)

    require(_matches_ids(reply, reviewer_actor_id=verifier["id"]), refresh)
    current.update(topology=str(topology_revision), publisher_policy=str(publisher_policy))
    for label, role in (("executor", "worker"), ("reviewer", "verifier")):
        actor, binding, _ = roles[role]
        current[f"{label}_binding"] = str(binding["revision"])
        current[f"{label}_queue"] = str(actor["queue_revision"])
        catalog = binding.get("model_catalog")
        if catalog is not None:
            require(isinstance(catalog, dict) and positive(catalog.get("revision")), refresh)
            current[f"{label}_catalog"] = str(catalog["revision"])
    require(isinstance(revisions, dict) and all(isinstance(revisions.get(k), str) and revisions[k] for k in REVISIONS)
            and revisions["rollout"] in tuple(AgentRoutingRolloutMode)
            and all(revisions.get(k) == v for k, v in current.items()), refresh)
    # Current denials can coexist with rollout disablement. Dispatch requires shadow below.
    if status == "blocked" and isinstance(codes, list) and all(isinstance(code, str) for code in codes):
        hold = _feasibility_hold(codes, roles)
        if hold:
            raise hold
    require(revisions["rollout"] == AgentRoutingRolloutMode.SHADOW, refresh)
    feasible = check_reviewer(lambda _: reply, tid, **params)
    require(feasible["status"] == "eligible", refresh)
    return feasible["fingerprint"]


def _check_routing_preview(preview, tid, purpose, basis, team, verifier, role, member, now):
    refresh = "refresh_routing_preview"
    actor, binding, seen = member
    require(isinstance(preview, dict) and _matches_ids(
        preview, task_id=tid, assessment_id=basis["id"], current_task_version=basis["task_version"],
        assessment_task_version=basis["task_version"], topology_revision=team["topology_revision"],
        reviewer_profile_id=verifier["profile_id"])
        and preview.get("purpose") == purpose and preview.get("topology_key") == team["topology_key"]
        and preview.get("policy_version") == ROUTING_POLICY_VERSION and preview.get("review_mode") == basis["review_mode"],
        refresh)
    try:
        fresh = instant(preview["generated_at"]) <= now < instant(preview["expires_at"])
    except (Pause, KeyError, TypeError, ValueError):
        fresh = False
    require(fresh, refresh)
    candidates, exclusions = preview.get("eligible_candidates"), preview.get("exclusions")
    require(all(isinstance(rows, list) and all(isinstance(row, dict) for row in rows)
                for rows in (candidates, exclusions)), refresh)
    # Global blockers describe the task. An exact exclusion can explain why the focus was ruled out.
    require(preview.get("hard_blocker_codes") == ([] if candidates else [RoutingBlockerCode.NO_ELIGIBLE_CANDIDATE]),
            refresh)
    focused = []
    for eligible, rows in ((True, candidates), (False, exclusions)):
        focused.extend((eligible, row) for row in rows if row.get("actor_id") == actor["id"]
                       and row.get("model_binding_id") == binding["id"])
    require(len(focused) == 1, refresh)
    eligible, row = focused[0]
    require(_matches_ids(row, actor_id=actor["id"], profile_id=actor["profile_id"], model_binding_id=binding["id"],
                         model_binding_revision=binding["revision"], actor_queue_revision=actor["queue_revision"]),
            refresh)
    catalog = binding.get("model_catalog")
    if catalog is not None:
        require(isinstance(catalog, dict) and _matches_ids(
            row, model_catalog_id=binding["model_catalog_id"], model_catalog_revision=catalog.get("revision")), refresh)
    codes = row.get("hard_blocker_codes")
    require(row.get("eligible") is eligible and isinstance(codes, list) and all(isinstance(code, str) for code in codes),
            refresh)
    if not eligible:
        capacity_blockers = _CAPACITY_BLOCKERS.intersection(codes)
        if capacity_blockers:
            reason = ("check_capacity_ownership" if capacity_blockers & _CAPACITY_OWNERSHIP_BLOCKERS
                      else "check_capacity_availability")
            raise _CapacityPause(reason, role, seen, capacity_blockers)
        allowed = _PREVIEW_ROLE_BLOCKERS | _REVIEWER_BLOCKERS if role == "verifier" else _PREVIEW_ROLE_BLOCKERS
        blockers = allowed.intersection(codes)
        role_blockers = blockers - _SCHEDULING_BLOCKERS
        planned_binding = RoutingBlockerCode.PLANNED_MODEL_CHANGED
        if purpose == "execution" and role == "worker" and planned_binding in codes and not role_blockers:
            raise Pause("reconcile_planned_binding", role, seen, (planned_binding,))
        if blockers:
            if not role_blockers:
                reason = "check_routing_availability"
            elif role == "verifier" and role_blockers <= _REVIEWER_BLOCKERS:
                reason = _reviewer_blocker_reason(role_blockers)
            else:
                reason = "review_routing_preview"
            raise Pause(reason, role, seen, blockers)
    require(eligible and not codes, refresh)


@dataclass
class _PollEvidence:
    """Diagnostic evidence shared across selection, confirmation and dispatch in one poll."""

    task: int | None = None
    pm_contact: str | None = None
    pending_pm_contact: str | None = None

    def pm_access_hold(self, corrective_action, *, task=None):
        hold = Pause("check_access", "pm", self.pm_contact)
        hold.task = task
        hold.corrective_action = corrective_action
        return hold

    def _remember_pm_contact(self, contact):
        if contact and (self.pm_contact is None or instant(contact) > instant(self.pm_contact)):
            self.pm_contact = contact
            return True
        return False

    async def check_writer(self, writer, now):
        try:
            installation = await writer.check(now)
        except Pause as exc:
            if str(exc) in ("writer_changed", "check_installation"):
                self.pending_pm_contact = None
                writer._set_pending_pm_contact(None)
            raise
        # A successful fence check binds team contact from either poll to this writer.
        self._remember_pm_contact(writer._pending_pm_contact)
        self._remember_pm_contact(_diagnostic_contact(installation))
        writer._remember_pm_contact(self.pm_contact)
        self.pending_pm_contact = None
        writer._set_pending_pm_contact(None)
        return installation

    async def read_team(self, call, pm_id):
        team = await call("/agent/team-setup/status")
        members = team.get("members") if isinstance(team, dict) else None
        if isinstance(members, list) and all(isinstance(row, dict) for row in members):
            rows = [row for row in members if row.get("actor_id") == pm_id]
            if (len(rows) == 1 and _matches_ids(rows[0], actor_id=pm_id) and rows[0].get("role") == "pm"
                    and rows[0].get("pm_harness_sessions_required") is True):
                # Team status reports installation presence for a shared PM.
                contact = _diagnostic_contact(rows[0])
                if self._remember_pm_contact(contact):
                    self.pending_pm_contact = contact
        return team


async def select(writer, clock, evidence):
    """Authorize a single operation from current WorkChord evidence, never from a heartbeat."""
    scope = writer.scope
    call = writer.session.call
    await evidence.check_writer(writer, clock())
    caps = await call("/agent/capabilities")
    actor = caps["actor"]
    if _pm_membership_denied(caps, scope.pm):
        raise evidence.pm_access_hold(_PM_MEMBERSHIP_ACTION)
    require(actor["id"] == scope.pm and actor["role"] == "pm" and actor["enabled"] and not caps.get("access_notice"),
            "check_routing_contract", "operator")
    verified_pm = _matches_ids(actor, id=scope.pm) and actor["enabled"] is True
    features = caps["features"]
    if "reviewer-feasibility-v1" not in features:
        raise _RoutingContractPause(
            "Have the operator restore the server's reviewer-feasibility-v1 capability before dispatch.",
            evidence.pm_contact if verified_pm else None,
        )
    routing = caps["model_aware_routing"]
    if (routing["effective_mode"] == "off" and routing["configured_mode"] == "shadow"
            and "model_aware_routing_topology_not_ready" in routing["blocker_codes"]):
        team = await evidence.read_team(call, scope.pm)
        _check_team(team, scope.pm, evidence.pm_contact)
    contact = evidence.pm_contact if verified_pm else None
    if "model-aware-routing-v1" not in features:
        raise _RoutingContractPause(
            "Have the operator restore the server's model-aware-routing-v1 capability in shadow mode before dispatch.",
            contact,
        )
    if routing["effective_mode"] != "shadow":
        raise _RoutingContractPause(
            "Have the operator restore effective shadow mode for model-aware routing before dispatch.",
            contact,
        )
    iteration = await call(f"/iterations/{scope.iteration}")
    require(iteration["id"] == scope.iteration and iteration["project_id"] == scope.project
            and not iteration["closed_on"], "check_iteration")
    project = await call(f"/projects/{scope.project}")
    require(project["id"] == scope.project and project["status"] == "active", "check_project")
    today = clock().astimezone(ZoneInfo(project["timezone"])).date().isoformat()
    require(iteration["start_date"] <= today <= iteration["end_date"], "outside_iteration")
    tasks = await call(f"/iterations/{scope.iteration}/tasks")
    # A missing input on one leaf must not permanently starve other eligible work.
    best_hold = None
    for picked in sorted(_leaves(tasks, scope, today), key=lambda t: (t["status"] != "resolved", t["priority"], t["id"])):
        evidence.task = picked["id"] if positive(picked["id"]) else None
        try:
            require(_eligible(picked, scope, today), "resolve_task_blockers")
            return await _candidate(writer, clock, evidence, caps, today, picked, project)
        except (_CapacityPause, _ProfileReadPause) as exc:
            exc.task = picked["id"]
            raise
        except Pause as exc:
            if str(exc) in _GLOBAL_STOPS:
                raise
            exc.task = picked["id"]
            if str(exc) == "check_pm_project_responsibility":
                raise
            if best_hold is None or _hold_priority(exc) > _hold_priority(best_hold):
                best_hold = exc
    if best_hold is not None:
        # The writer caches contact only after a successful fence check.
        verified_contact = writer._last_pm_contact
        if best_hold._pm_writer_attributed and verified_contact and (
            best_hold.contact is None or instant(verified_contact) > instant(best_hold.contact)
        ):
            _refresh_pm_member_hold(best_hold, verified_contact)
        raise best_hold
    return None


async def _candidate(writer, clock, evidence, caps, today, picked, project):
    scope = writer.scope
    call = writer.session.call
    tid = picked["id"]
    task = await call(f"/tasks/{tid}")
    require(scope.contains(task) and task["id"] == tid and task["version"] == picked["version"]
            and _eligible(task, scope, today), "refresh_task")
    check = task.get("routing_check")
    brief = task.get("brief")
    route = brief.get("routing") if isinstance(brief, dict) else None
    assignee = task.get("assignee")
    assignee_id = assignee.get("id") if isinstance(assignee, dict) else None
    require(isinstance(check, dict) and type(check.get("consistent")) is bool and isinstance(check.get("issues"), list)
            and ("task_id" not in check or (positive(check["task_id"]) and check["task_id"] == tid))
            and ("assignee_id" not in check or (check["assignee_id"] == assignee_id
                                                and (assignee_id is None or positive(check["assignee_id"]))))
            and (check.get("routing") is None or check["routing"] == route),
            "refresh_task")
    if (not check["consistent"] or check["issues"]
            or isinstance(route, dict) and (route.get("first_rung") is None or route.get("reviewer") is None)):
        raise await _routing_hold(call, check, route if isinstance(route, dict) else {}, evidence, scope.pm)
    require(isinstance(route, dict), "complete_routing")
    team = await evidence.read_team(call, scope.pm)
    _check_team(team, scope.pm, evidence.pm_contact)
    actors = await call("/agent/actors?include_disabled=true")
    now = clock()
    pm = caps["actor"]
    installation = await evidence.check_writer(writer, now)
    planner, planner_binding, _ = await member(
        call, scope, team, actors, "pm", pm["profile_id"], installation["model_binding_key"], now,
        pm_contact=evidence.pm_contact,
    )
    require(_matches_ids(planner, id=scope.pm), "check_team", "operator")
    planned_roles = (
        ("worker", route["first_rung"], check.get("assignee_profile_id")),
        ("verifier", route["reviewer"], route["reviewer"].get("profile_id")),
    )
    # Member validation has already checked runtime freshness using the team row.
    roles = {"pm": (planner, planner_binding, evidence.pm_contact)}
    incomplete = []
    # Check the other planned role when an incomplete choice already prevents dispatch.
    for role, choice, profile_id in planned_roles:
        try:
            roles[role] = await member(call, scope, team, actors, role, profile_id, choice.get("catalog_key"), now)
        except Pause as exc:
            if str(exc) != "complete_role_routing":
                raise
            incomplete.append(exc)
    for label, choice, _ in planned_roles:
        expected = choice.get("configured_model_alias")
        if expected and label in roles:
            catalog = roles[label][1].get("model_catalog") or {}
            require(catalog.get("configured_model_alias") == expected,
                    "verify_binding", label, roles[label][2])
    if incomplete:
        raise max(incomplete, key=_hold_priority)
    require(len({role[0]["profile_id"] for role in roles.values()}) == 3,
            "independent_review_required", "verifier", roles["verifier"][2])
    # The host intentionally serializes its team across runtime adapters.
    require(not any(a[k] for a in actors for k in ("running_runs", "queued_assignments", "accepted_assignments")),
            "finish_current_work")
    capacity_accounts = {}
    for role, (actor, binding, contact) in roles.items():
        try:
            data = await call(f"/supplier-capacity?actor_id={actor['id']}")
            capacity_accounts[role] = capacity(data, actor, binding, role, contact, clock())
        except Pause as exc:
            raise _CapacityPause(str(exc), role, contact) from None
        except (KeyError, ValueError, ArithmeticError, AttributeError, TypeError, RecursionError):
            raise _CapacityPause("check_capacity_source", role, contact) from None
    plan = await _read_planning_readiness(call, scope.iteration, evidence.pm_contact)
    require(plan["closure"]["closed_on"] is None, "review_plan")
    issues = plan["supplier_quota_issues"]
    if issues:
        raise _plan_quota_hold(issues, assignee_id, roles, capacity_accounts)
    require(plan["checkpoints_done"] == 6 and not plan["risk_count"] and plan["has_schedule"]
            and not plan["inverted_dependencies"], "review_plan")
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
    role = "verifier" if review else "worker"
    actor, binding, _ = roles[role]
    purpose = "verification" if review else "execution"
    fingerprint = None
    if not review:
        params = dict(expected_task_version=task["version"], assessment_id=basis["id"],
                      executor_actor_id=worker["id"], executor_binding_id=executor["id"],
                      reviewer_profile_id=verifier["profile_id"], reviewer_binding_id=reviewer["id"])
        reply = await call(f"/agent/tasks/{tid}/reviewer-feasibility?" + urlencode(params))
        fingerprint = _reviewer_fingerprint(reply, tid, params, roles, team["topology_revision"], project)
    preview = await call(f"/agent/tasks/{tid}/routing-preview", dict(
        expected_task_version=task["version"], assessment_id=basis["id"], purpose=purpose,
        reviewer_profile_id=verifier["profile_id"], focus_actor_id=actor["id"],
        focus_model_binding_id=binding["id"]))
    _check_routing_preview(preview, tid, purpose, basis, team, verifier, role, roles[role], clock())
    command = dict(task_id=tid, actor_id=actor["id"], purpose=purpose,
                   expected_task_version=task["version"], reviewer_profile_id=verifier["profile_id"])
    if not review:
        command["team_member_id"] = task["assignee"]["id"]
    return command, (basis["id"], plan["closure"]["revision"], team["topology_revision"],
                     tuple((a["id"], b["id"], b["revision"], a["queue_revision"]) for a, b, _ in roles.values()),
                     fingerprint)


def utcnow():
    return datetime.now(timezone.utc)


async def tick(writer, *, clock=utcnow):
    evidence = _PollEvidence(pm_contact=writer._last_pm_contact)
    try:
        selected = await select(writer, clock, evidence)
        if selected is None:
            return {"action": "waiting"}
        command, _ = selected
        require(await select(writer, clock, evidence) == selected, "refresh_selection")
        await evidence.check_writer(writer, clock())
        tid = command["task_id"]
        # The service repeats the writer check under lock, in the mutation transaction.
        key = f"coordinate-{writer.scope.pm}-{tid}-{command['expected_task_version']}-{command['purpose']}"
        receipt = await writer.session.call("/agent/assignments", command, key=key)
        require(isinstance(receipt, dict) and all(receipt.get(k) == command[k] for k in ("purpose", "actor_id", "task_id"))
                and positive(receipt.get("id")), "reconcile_assignment")
        await evidence.check_writer(writer, clock())
    except _AccessPause:
        raise evidence.pm_access_hold(
            "Have the operator verify the PM session, planning permission and project access. "
            "Check assignment write permission for dispatch.",
            task=evidence.task,
        ) from None
    finally:
        if evidence.pending_pm_contact:
            # This poll ended before confirming the pending contact.
            writer._set_pending_pm_contact(evidence.pending_pm_contact)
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
                if exc.role_details:
                    result["role_details"] = exc.role_details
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
        result = {"action": "hold", "reason": str(exc), "owner": exc.owner}
        if exc.corrective_action:
            result["corrective_action"] = exc.corrective_action
        print(json.dumps(result))
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, AttributeError):
        print(json.dumps({"action": "hold", "reason": "check_profile_and_server_data", "owner": "operator"}))
    return 2
