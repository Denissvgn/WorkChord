"""One independently hosted PM writer using WorkChord's server-side generation fence."""

from __future__ import annotations

import asyncio
from collections import Counter
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from functools import partial
import json
import os
from pathlib import Path
import re
import secrets
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import httpx

from app.cli.iteration_profiles import REVIEWER_ROLE_FEATURES, WORKER_ROLE_FEATURES, _read, _service_origin
from app.cli.iteration_reads import PassAnswers, ReadTally, capacity_identity
from app.cli.reviewer_preflight import REVISIONS, check_reviewer
from app.project_access import NO_PROJECT_MEMBERSHIP
from app.schemas.agent_team_setup import (
    AGENT_TEAM_HANDOFF_SCHEMA_VERSION, FEATURE_PATTERN, ROLE_ASSIGNMENT_MODE, ensure_agent_team_secret_free,
)
from app.services.agent_routing_policy import ROUTING_POLICY_VERSION, RoutingBlockerCode
from app.services.agent_routing_rollout import AgentRoutingRolloutMode
from app.services.pm_harness_service import INSTALLATION_PREFIX, SESSION_PREFIX
from app.services.supplier_quota_service import STALE_AFTER as QUOTA_STALE_AFTER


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
_AGENT_CONTRACT = "workchord-agent/v1"
_WORK_READ = ("assignments:read", "tasks:read")
_CONTEXT_READ = (*_WORK_READ, "verification:read")
_SCOPES = {"pm": {"planning:read", "assignments:write"}, "worker": {"work:execute", "runs:write"},
           "verifier": {"verification:write"}}
_DISPATCH_ROLES = ("worker", "verifier")
_QUEUE_FEATURES = {"worker": "my-work-v1", "verifier": "verification-v1"}
_ROLE_PACKAGE_FEATURES = {
    "worker": ("workchord-worker", WORKER_ROLE_FEATURES),
    "verifier": ("workchord-reviewer", REVIEWER_ROLE_FEATURES),
}
_QUEUE_READ_SCOPES = {"worker": _WORK_READ, "verifier": _CONTEXT_READ}
_PM_MEMBERSHIP_ACTION = "Have the operator check the PM principal's project membership and restore the required role."
_PM_DISPATCH_ACCESS_ACTION = (
    "Have the operator verify the PM session, planning permission and project access. "
    "Check assignment write permission for dispatch."
)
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
    "check_execution_model": (
        "Have the PM reconcile the worker's observed runtime model with the planned execution binding."
    ),
    "check_review_model": (
        "Have the PM reconcile the verifier's observed runtime model with the planned review binding."
    ),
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


@dataclass(frozen=True)
class _RoleContact:
    """The current diagnostic timestamp for a matched actor."""

    actor_id: int
    seen: str | None
    profile_id: int | None = None
    team_keys: tuple[str | None, str | None] | None = field(default=None, repr=False)

    def __bool__(self):
        return self.seen is not None


@dataclass(frozen=True)
class _Validity:
    observed_at: datetime
    expires_at: datetime | None = None
    max_age: timedelta | None = None

    def includes(self, now):
        return (self.observed_at <= now and (self.expires_at is None or now < self.expires_at)
                and (self.max_age is None or now - self.observed_at <= self.max_age))


class Pause(Exception):
    """Only locally defined, credential-free diagnostics may cross the host boundary."""

    def __init__(self, reason, owner="pm", contact=None, codes=()):
        super().__init__(reason)
        self.owner = owner
        self._set_contact(contact)
        self.task = None
        self.codes = sorted({c for c in codes if isinstance(c, str) and c in _KNOWN_BLOCKERS})
        self.corrective_action = _ROLE_ACTIONS.get(reason) if owner in _SCOPES else None
        self.role_details = {}
        self._detail_contacts = {}
        self._deferred_role_details = {}
        # A combined hold can carry two diagnostics for actors who share a role.
        self._companion_role_details = {}
        self._priority_detail_codes = None
        self.routing_summary = None
        self._routing_summary_contact = None
        self.prior_team_details = {}
        self.queue_holds = []
        self.request_stage = None
        self.assignment_receipt = None
        # The status and code of a request that WorkChord refused.
        self.refusal = None

    def _set_contact(self, contact):
        self._contact = contact if isinstance(contact, _RoleContact) else None
        self.contact = self._contact.seen if self._contact is not None else contact

    def _role_detail(self, role):
        return self.role_details.get(role) or self._deferred_role_details.get(role)

    def _set_role_detail(self, role, contact, codes, action, *, require_contact=False):
        if isinstance(contact, _RoleContact):
            self._detail_contacts[role] = contact
            contact = contact.seen
        else:
            self._detail_contacts.pop(role, None)
        self.role_details.pop(role, None)
        self._deferred_role_details.pop(role, None)
        details = self._deferred_role_details if require_contact and contact is None else self.role_details
        details[role] = dict(last_contact=contact, blocker_codes=sorted(codes), corrective_action=action)

    def _retain_role_diagnostics(self, hold):
        self.role_details.update(hold.role_details)
        self._detail_contacts.update(hold._detail_contacts)
        self._deferred_role_details.update(hold._deferred_role_details)
        self._companion_role_details.update(hold._companion_role_details)
        if hold.routing_summary is not None:
            self.routing_summary = hold.routing_summary
            self._routing_summary_contact = hold._routing_summary_contact
        if hold.owner in self.role_details:
            detail = self.role_details[hold.owner]
            if _ROUTING_ISSUE_CODES.intersection(hold.codes) and not set(hold.codes).issubset(detail["blocker_codes"]):
                self._set_routing_summary(hold)
            return
        if hold.owner in self._companion_role_details and _ROUTING_ISSUE_CODES.intersection(hold.codes):
            self._set_routing_summary(hold)
            return
        detail = self._deferred_role_details.pop(hold.owner, None)
        if detail is not None and set(hold.codes).issubset(detail["blocker_codes"]):
            self.role_details[hold.owner] = detail
        else:
            contact = hold._contact if hold._contact is not None else hold.contact
            self._set_role_detail(hold.owner, contact, hold.codes, hold.corrective_action)

    def _set_routing_summary(self, hold):
        self.routing_summary = dict(owner=hold.owner, reason=str(hold), last_contact=hold.contact,
                                    blocker_codes=hold.codes, corrective_action=hold.corrective_action)
        self._routing_summary_contact = hold._contact


class _AccessPause(Pause):
    def __init__(
        self, corrective_action="Have the operator verify the PM credential, project access and required permissions.",
    ):
        super().__init__("check_access", "operator")
        self.corrective_action = corrective_action


class _ReadPause(Pause):
    def __init__(self, reason, owner, status_code=None):
        super().__init__(reason, owner)
        self.status_code = status_code


class _WritePause(Pause):
    def __init__(self):
        super().__init__("reconcile_write", "runtime")


class _ServerDataPause(Pause):
    def __init__(self):
        super().__init__("check_server_data", "operator")


class _CapabilityReadPause(Pause):
    _ACTIONS = {
        "retry_read": "Check service connectivity and restore the PM capability read.",
        "reconcile_server_state": "Have the operator restore the PM capability read.",
        "check_server_data": "Have the operator check that the PM capability read returns a valid JSON object.",
    }

    def __init__(self, reason, contact, *, status_code=None):
        super().__init__(reason, "operator", contact)
        self.corrective_action = self._ACTIONS[reason]
        if status_code is not None:
            self.corrective_action += f" The capability read returned HTTP {status_code}."


class _RoutingContractPause(Pause):
    def __init__(self, corrective_action, contact):
        super().__init__("check_routing_contract", "operator", contact)
        self.corrective_action = corrective_action


class _PMCapabilityContractPause(_RoutingContractPause):
    """The authenticated PM contract is incompatible with the current session."""


class _QueueCapabilityPause(Pause):
    def __init__(self, role, contact, missing, *, other_contract_available):
        super().__init__("check_queue_capabilities", role, contact)
        self.corrective_action = (
            f"Have the operator restore the server's {', '.join(missing)} capability advertisement "
            f"for the {role} queue before dispatch."
        )
        self.other_contract_available = other_contract_available
        self._causes = set()


@dataclass(frozen=True)
class _QueueCause:
    task: int
    version: int
    role: str
    actor: int
    profile: int
    team_keys: tuple[str | None, str | None]
    topology: tuple[str, int]
    required: frozenset[str]
    missing: tuple[str, ...]


class _ProfileReadPause(Pause):
    _ACTIONS = {
        "check_access": "Have the operator verify the PM session can read the planned profile for this role.",
        "retry_read": "Check service connectivity and retry the planned profile read on a new poll.",
    }

    def __init__(self, reason, role, contact):
        super().__init__(reason, role, contact)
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
        "wait_quota_hold": "Wait until the supplier quota hold ends, as the role's quota observation says in expires_at.",
        "wait_session_limit": "Wait until the role's session limit ends, then refresh its quota observations.",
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


def _identity_id(value):
    # Malformed aliases count as conflicts, but only positive integers can identify an actor.
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return None
    return value if isinstance(value, (int, float)) else None


def _token_list(value):
    return isinstance(value, list) and all(
        isinstance(token, str) and token and token == token.strip() for token in value
    )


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


def _refusal_code(response):
    """The code of a refusal, or None. No other part of the answer is kept."""
    try:
        code = response.json()["detail"]["code"]
    except (ValueError, KeyError, TypeError):
        return None
    return code if isinstance(code, str) and re.fullmatch("[a-z0-9_]{1,80}", code) else None


@dataclass(frozen=True)
class Connection:
    """Owned by one role. Never pass a connection or response headers to a different role."""

    client: httpx.AsyncClient = field(repr=False)
    credential: str = field(repr=False)
    tally: ReadTally | None = field(default=None, repr=False, compare=False)

    async def call(self, path, body=None, *, key=None):
        if self.tally is None:
            return await self._exchange(path, body, key, {})
        with self.tally.request(path, body) as seen:
            return await self._exchange(path, body, key, seen)

    async def _exchange(self, path, body, key, seen):
        require(path.startswith("/") and not path.startswith("//") and ".." not in path, "invalid_route")
        headers = {"X-Agent-API-Key": self.credential}
        if key:
            # WorkChord includes the correlation ID in the audited request's replay check.
            headers.update({"Idempotency-Key": key, "X-Correlation-ID": key,
                            "X-Agent-Rationale": "Advance one scoped assignment using current server evidence."})
        try:
            response = await self.client.request("GET" if body is None else "POST", "/api" + path,
                                                 json=body, headers=headers, follow_redirects=False)
        except httpx.HTTPError:
            if body is None:
                raise _ReadPause("retry_read", "runtime") from None
            raise _WritePause() from None
        seen["status"] = response.status_code
        if body is not None and response.is_server_error:
            raise _WritePause()
        if response.status_code in (401, 403):
            raise _AccessPause()
        if body is None and not response.is_success:
            raise _ReadPause("reconcile_server_state", "pm", response.status_code)
        if not response.is_success:
            hold = Pause("reconcile_server_state")
            hold.refusal = response.status_code, _refusal_code(response)
            raise hold
        try:
            return response.json()
        except ValueError:
            if body is None:
                raise _ReadPause("check_server_data", "runtime", response.status_code) from None
            raise _WritePause() from None


@dataclass(frozen=True)
class Writer:
    scope: Scope
    session: Connection
    generation: int
    expiry: datetime
    # A replacement starts without contact history, even with the same session and scope.
    _last_pm_contact: str | None = field(default=None, init=False, repr=False, compare=False)
    _pending_pm_contact: str | None = field(default=None, init=False, repr=False, compare=False)

    def _remember_pm_contact(self, *contacts):
        latest = _latest_diagnostic_contact(self._last_pm_contact, *contacts)
        object.__setattr__(self, "_last_pm_contact", latest)
        return latest

    def _set_pending_pm_contact(self, contact):
        object.__setattr__(self, "_pending_pm_contact", contact)

    async def check(self, clock):
        data = await self.session.call("/agent/me/pm-harnesses")
        now = clock()
        require(data["sessions_required"] is True and data["active_installation_id"] == self.scope.installation
                and data["generation"] == self.generation and now < self.expiry
                and data["expires_at"] and instant(data["expires_at"]) == self.expiry,
                "writer_changed", "operator")
        matching = [row for row in data["installations"] if row["id"] == self.scope.installation]
        require(len(matching) == 1 and matching[0]["current"] is True, "check_installation", "operator")
        return matching[0], now


async def _read_pm_capabilities(connection, *, contact=None):
    try:
        caps = await connection.call("/agent/capabilities")
    except _ReadPause as exc:
        raise _CapabilityReadPause(str(exc), contact, status_code=exc.status_code) from None
    if not isinstance(caps, dict):
        raise _CapabilityReadPause("check_server_data", contact)
    return caps


def _validate_pm_capabilities(caps, pm_id, *, evidence=None):
    actor = caps.get("actor")
    verified_pm = (isinstance(actor, dict) and _matches_ids(actor, id=pm_id) and actor.get("role") == "pm"
                   and actor.get("enabled") is True and actor.get("lifecycle_state", "active") == "active")
    contact = evidence.pm_contact if verified_pm and evidence is not None else None
    if caps.get("api_contract") != _AGENT_CONTRACT:
        raise _PMCapabilityContractPause(
            f"Have the operator verify the PM capability response and {_AGENT_CONTRACT} contract.", contact,
        )
    notice = caps.get("access_notice")
    if verified_pm and isinstance(notice, dict) and notice.get("code") == NO_PROJECT_MEMBERSHIP:
        action = _PM_MEMBERSHIP_ACTION
        principal = notice.get("principal_id")
        if positive(principal):
            action += f" Give the PM or workspace owner the principal ID {principal}."
        if evidence is None:
            raise _AccessPause(action)
        raise evidence.pm_access_hold(action)
    if not verified_pm or notice is not None:
        if evidence is None:
            raise Pause("wrong_planner", "operator")
        raise _PMCapabilityContractPause("Have the operator verify the active PM identity and project access.", None)
    actor_scopes, advertised_scopes = actor.get("scopes"), caps.get("scopes")
    if not all(_token_list(scopes) for scopes in (actor_scopes, advertised_scopes)) or (
        set(actor_scopes) != set(advertised_scopes)
    ):
        raise _PMCapabilityContractPause(
            "Have the operator reconcile the advertised scopes with the authenticated PM actor's scopes.", contact,
        )
    required = _SCOPES["pm"]
    if evidence is None:
        required = required | {"planning:write"}
    missing = required.difference(actor_scopes)
    if missing:
        action = f"Have the operator restore {' and '.join(sorted(missing))} permission for the authenticated PM."
        if evidence is None:
            raise _AccessPause(action)
        raise evidence.pm_access_hold(action, task=evidence.task)
    if not _token_list(caps.get("features")):
        raise _RoutingContractPause(
            "Have the operator restore the server's actor-task-assignments capability advertisement before dispatch.",
            contact,
        )
    return actor


async def activate(scope, installation, expected, *, handover=False, require_open=True):
    """Consume only an explicitly observed generation. Never chase a competing writer.

    Dispatch needs an open iteration. A deployment can still be due after its iteration closed.
    """
    require(type(expected) is int and expected >= 0 and installation.credential.startswith(INSTALLATION_PREFIX),
            "check_installation", "operator")
    caps = await _read_pm_capabilities(installation)
    _validate_pm_capabilities(caps, scope.pm)
    iteration = await installation.call(f"/iterations/{scope.iteration}")
    require(iteration["project_id"] == scope.project and iteration["id"] == scope.iteration
            and not (require_open and iteration["closed_on"]), "check_iteration")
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
    session = Connection(installation.client, secret, installation.tally)
    return Writer(scope, session, expected + 1, instant(result["expires_at"]))


def _diagnostic_contact(row, now):
    try:
        seen = instant(row.get("last_seen_at"))
        return seen.isoformat() if seen.astimezone(timezone.utc) <= now else None
    except (Pause, TypeError, ValueError, OverflowError):
        return None


def _latest_diagnostic_contact(*contacts):
    return max(filter(None, contacts), key=instant, default=None)


async def _missing_actor_contact(call, team, actors, role, profile_id, evidence, now, *, pm_id):
    prior = evidence.profile_contact(role, profile_id)
    try:
        profile = await call(f"/team-member-profiles/{profile_id}")
    except Pause as exc:
        reason = str(exc)
        if reason in _GLOBAL_STOPS:
            raise _ProfileReadPause(reason, role, prior) from None
        return prior
    evidence.discard_profile(role, profile_id)
    members = _team_members(team)
    row = _profile_team_row(profile, members, role, profile_id)
    if row is None:
        return None
    actor_id = row.get("actor_id")
    if (role not in _DISPATCH_ROLES or not _attributable_team_member(row, members)
            or actor_id == pm_id or (prior is not None and prior.actor_id != actor_id)
            or any(_identity_id(actor.get("id")) == actor_id
                   or (row.get("actor_name") and actor.get("name") == row["actor_name"])
                   for actor in actors)):
        return None
    evidence.observe_role(role, actor_id, _diagnostic_contact(row, now), profile_id=profile_id, team_row=row)
    return evidence.profile_contact(role, profile_id)


def _profile_team_row(profile, members, role, profile_id):
    if (not isinstance(profile, dict) or not positive(profile.get("id")) or profile["id"] != profile_id
            or profile.get("merged_into_profile_id") is not None):
        return None
    key = profile.get("seed_key")
    if not isinstance(key, str) or not key:
        return None
    rows = [row for row in members if row.get("role") == role and row.get("profile_key") == key]
    return rows[0] if len(rows) == 1 else None


def _hold_priority(hold, evidence=None):
    if not hold.corrective_action:
        return (-1, False)
    reason = str(hold)
    routing_issue = bool(_ROUTING_ISSUE_CODES.intersection(hold.codes))
    # Routing summaries already select among their highest-priority planning issues.
    # Independently verified team blockers can also make the hold actionable.
    priority_codes = (_MEMBER_BLOCKER_CODES | _RUNTIME_BLOCKERS) if routing_issue else hold._priority_detail_codes

    def has_priority_contact(role, detail, contact):
        return ((priority_codes is None or priority_codes.intersection(detail["blocker_codes"]))
                and bool(detail["last_contact"] or (evidence and evidence.latest_contact(role, contact))))

    contact_known = bool(hold.contact or (evidence and evidence.latest_contact(hold.owner, hold._contact)))
    if not contact_known:
        contact_known = any(
            has_priority_contact(role, detail, hold._detail_contacts.get(role))
            for role, detail in (hold.role_details | hold._deferred_role_details).items()
        ) or any(
            kind == "runtime_detail" and contact is not None and has_priority_contact(role, detail, contact)
            for role, (kind, contact, detail) in hold._companion_role_details.items()
        )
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


def _add_role_detail(hold, role, contact, issues, *, require_contact=False):
    hold._set_role_detail(role, contact, {code for issue in issues for code in issue.codes},
                          " ".join(dict.fromkeys(issue.corrective_action for issue in issues)),
                          require_contact=require_contact)


async def _routing_hold(call, check, route, evidence, pm, clock, *, verified_pm_contact, verified_blockers):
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
    best, best_profile = max(problems, key=lambda problem: _hold_priority(problem[0]))
    contact_candidates = [(hold, profile_id) for hold, profile_id in problems
                          if _hold_priority(hold) == _hold_priority(best) and positive(profile_id)]
    if not contact_candidates:
        return best
    team = team_now = actors = observed = read_failure = None
    try:
        status = await call("/agent/team-setup/status")
        if (not isinstance(status, dict) or not isinstance(status.get("members"), list)
                or type(status.get("runtime_ready")) is not bool
                or not all(isinstance(row, dict) and isinstance(row.get("role"), str) for row in status["members"])):
            evidence._queue_identity_readable = False
            raise _ReadPause("check_server_data", "operator")
        team, team_now = status, clock()
        actors, observed = await evidence.read_roster(call, team, pm, team_now, clock)
        if not isinstance(actors, list) or not all(isinstance(actor, dict) and "id" in actor for actor in actors):
            observed = evidence.observe_team(team, pm["id"], team_now)
            evidence._queue_identity_readable = False
            actors = None
            raise _ReadPause("check_server_data", "operator")
    except (_AccessPause, _ReadPause) as exc:
        if str(exc) in _GLOBAL_STOPS:
            read_failure = exc

    contacts = {}
    for role, profile_id in profiles.items():
        contact = evidence.profile_contact(role, profile_id)
        if contact is not None or (actors is not None and positive(profile_id) and any(
            actor.get("role") == role and _identity_id(actor.get("profile_id")) == profile_id for actor in actors
        )):
            contacts[role] = contact
    if actors is not None:
        try:
            for hold, profile_id in contact_candidates:
                role = hold.owner
                if role not in contacts:
                    contact = await _missing_actor_contact(call, team, actors, role, profile_id, evidence, team_now,
                                                           pm_id=pm["id"])
                    contacts[role] = contact
                    if contact is not None:
                        observed[role, contact.actor_id] = replace(contact, profile_id=None)
                if contacts.get(role):
                    break
        except _ProfileReadPause as exc:
            read_failure = exc
    for hold, profile_id in contact_candidates:
        if contacts.get(hold.owner):
            best, best_profile = hold, profile_id
            break
    if positive(best_profile):
        best._set_contact(contacts.get(best.owner))
    if len({issue.owner for issue, _ in problems if issue.codes}) > 1:
        for role, contact in contacts.items():
            issues = [issue for issue, profile in problems
                      if issue.owner == role and profile == profiles[role] and issue.codes]
            if contact is not None and issues:
                _add_role_detail(best, role, contact, issues, require_contact=True)
    hold = _routing_team_hold(team, best, pm["id"], evidence, verified_pm_contact, team_now,
                              observed=observed, verified_blockers=verified_blockers) or best
    if read_failure is not None:
        detail_contact = hold._detail_contacts.get(hold.owner)
        distinct_actors = (
            any(contact is not None for _, contact, _ in hold._companion_role_details.values())
            or hold.routing_summary is not None
            or (hold._contact is not None and detail_contact is not None and hold._contact.actor_id != detail_contact.actor_id)
        )
        if isinstance(read_failure, _AccessPause):
            if not distinct_actors:
                raise read_failure from None
            read_failure = evidence.pm_access_hold(_PM_DISPATCH_ACCESS_ACTION)
        if (isinstance(read_failure, _ProfileReadPause) and str(read_failure) == "check_access"
                and not (hold.contact or hold.role_details or distinct_actors)):
            raise read_failure from None
        if read_failure.corrective_action is None:
            read_failure.corrective_action = (
                "Check service connectivity and retry the routing diagnostic read on a new poll."
            )
        read_failure._retain_role_diagnostics(hold)
        raise read_failure from None
    return hold


def _routing_team_hold(team, routing_hold, pm_id, evidence, verified_pm_contact, now, *, observed, verified_blockers):
    specific = str(routing_hold) in _RUNTIME_HOLD_REASONS
    if not _has_team_runtime_status(team) or team["runtime_ready"]:
        return None
    try:
        _check_team(team, pm_id, evidence, verified_pm_contact=verified_pm_contact, now=now, observed=observed,
                    include_role_details=specific, verified_blockers=verified_blockers)
    except Pause as hold:
        if not specific and hold.codes and _hold_priority(hold) > _hold_priority(routing_hold):
            _retain_routing_with_team_hold(hold, routing_hold)
            return hold
        if specific:
            for role, detail in (hold.role_details | hold._deferred_role_details).items():
                contact = hold._detail_contacts.get(role)
                current = routing_hold._role_detail(role)
                if contact is None:
                    if current is None:
                        routing_hold._set_role_detail(role, None, detail["blocker_codes"], detail["corrective_action"])
                    else:
                        routing_hold._companion_role_details[role] = "runtime_detail", None, detail
                    continue
                is_owner = role == routing_hold.owner
                planned = routing_hold._contact if is_owner else routing_hold._detail_contacts.get(role)
                distinct_actors = planned is not None and planned.actor_id != contact.actor_id
                if distinct_actors:
                    if (is_owner and routing_hold.contact) or (current and current["last_contact"]):
                        routing_hold._companion_role_details[role] = "runtime_detail", contact, detail
                        continue
                    if current is not None:
                        routing_hold._companion_role_details[role] = "routing_detail", planned, current
                elif not detail["blocker_codes"]:
                    continue
                if is_owner and routing_hold.contact:
                    continue
                seen, codes, action = detail["last_contact"], set(detail["blocker_codes"]), detail["corrective_action"]
                if current is not None:
                    planned = routing_hold._detail_contacts[role]
                    if not is_owner and planned.actor_id == contact.actor_id:
                        contact = planned
                        seen = current["last_contact"]
                        codes.update(current["blocker_codes"])
                        action = " ".join(dict.fromkeys((current["corrective_action"], action)))
                    elif current["last_contact"]:
                        continue
                routing_hold._set_role_detail(role, replace(contact, seen=seen), codes, action,
                                              require_contact=role != "pm" and not distinct_actors)
    return None


def _retain_routing_with_team_hold(team_hold, routing_hold):
    runtime_contacts = team_hold._detail_contacts | {team_hold.owner: team_hold._contact}
    planned_contacts = routing_hold._detail_contacts.copy()
    if routing_hold._contact is not None:
        planned_contacts[routing_hold.owner] = routing_hold._contact
    for role, planned in planned_contacts.items():
        runtime = runtime_contacts.get(role)
        if planned is None or runtime is None or planned.actor_id == runtime.actor_id:
            continue
        if role == routing_hold.owner and routing_hold._contact is not None:
            team_hold._set_routing_summary(routing_hold)
        else:
            team_hold._companion_role_details[role] = "routing_detail", planned, routing_hold._role_detail(role)


def _member_blocker(members):
    for reason, codes in _MEMBER_BLOCKERS:
        for row, contact in members:
            blockers = codes.intersection(row.get("blocker_codes", ()))
            if blockers:
                return Pause(reason, row["role"], contact if positive(row.get("actor_id")) else None, blockers)
    return None


def _team_actor_rows(members, actor):
    actor_id, name = actor["id"], actor.get("name")
    return [row for row in members if _identity_id(row.get("actor_id")) == actor_id
            or (name and row.get("actor_name") == name)]


def _matches_team_actor(row, actor):
    name = actor.get("name")
    return (_matches_ids(row, actor_id=actor["id"]) and row.get("role") == actor["role"]
            and (not name or not row.get("actor_name") or row["actor_name"] == name))


def _registered_role_actors(actors, role, profile_id):
    return [actor for actor in actors if actor.get("role") == role
            and _identity_id(actor.get("profile_id")) == profile_id]


async def _check_conflicting_reviewer_registration(call, actors, members, actor_rows, actor, profile_id):
    if (not positive(profile_id) or not any(row.get("role") == "verifier" for row in actor_rows)
            or not any(_matches_team_actor(row, actor) for row in actor_rows)
            or _registered_role_actors(actors, "verifier", profile_id)):
        return
    try:
        profile = await call(f"/team-member-profiles/{profile_id}")
    except Pause as exc:
        if str(exc) in _GLOBAL_STOPS:
            raise _ProfileReadPause(str(exc), "verifier", None) from None
        return
    row = _profile_team_row(profile, members, "verifier", profile_id)
    # The profile identifies which registration is missing. The collision still withholds contact.
    if any(row is other for other in actor_rows):
        raise Pause("check_registered_actor", "verifier")


def _attributable_team_member(row, members):
    actor_id, actor_key, actor_name = row.get("actor_id"), row.get("actor_key"), row.get("actor_name")
    role, profile_key = row.get("role"), row.get("profile_key")
    blockers = row.get("blocker_codes", ())
    return (positive(actor_id) and row.get("configured", True) is True and row.get("enabled", True) is True
            and row.get("lifecycle_state") != "disabled"
            and isinstance(blockers, (list, tuple))
            and all(isinstance(code, str) for code in blockers)
            and not {"member_not_configured", "actor_role_mismatch", "actor_profile_mismatch",
                     "actor_not_active"}.intersection(blockers)
            and (role == "pm" or row.get("pm_harness_sessions_required") is not True)
            and sum(_identity_id(other.get("actor_id")) == actor_id for other in members) == 1
            and (not actor_key or sum(other.get("actor_key") == actor_key for other in members) == 1)
            and (not actor_name or sum(other.get("actor_name") == actor_name for other in members) == 1)
            and (role not in _DISPATCH_ROLES or not profile_key or sum(
                other.get("role") == role and other.get("profile_key") == profile_key for other in members
            ) == 1))


def _unambiguous_team_member(row, members, unavailable):
    return (_attributable_team_member(row, members)
            and sum(other["role"] == row["role"] for other in unavailable) == 1)


def _team_member_identity(row):
    profile_key, actor_key = row.get("profile_key"), row.get("actor_key")
    if "actor_id" in row and all(key is None or (isinstance(key, str) and key) for key in (profile_key, actor_key)):
        return row["role"], row["actor_id"], profile_key, actor_key
    return None


def _team_blocker_evidence(row, contact, members, unavailable, evidence, verified_pm_contact):
    identity = _team_member_identity(row)
    if identity is None:
        return None
    role, actor_id, profile_key, actor_key = identity
    codes = (_MEMBER_BLOCKER_CODES | _RUNTIME_BLOCKERS).intersection(row.get("blocker_codes", ()))
    if contact is not None:
        # Team contact for the PM stays pending until the writer check confirms it.
        seen = verified_pm_contact if role == "pm" else evidence.team_contact(identity)
        if codes and (role != "pm" or seen is not None):
            return identity, dict(last_contact=seen, blocker_codes=codes)
    elif (role in _DISPATCH_ROLES and actor_id is None and row.get("configured") is False
          and row.get("desired", True) is True and row.get("enabled") is not True
          and "member_not_configured" in codes and profile_key is not None
          and sum(other["role"] == role for other in unavailable) == 1
          and sum(other.get("role") == role and other.get("profile_key") == profile_key for other in members) == 1
          and (actor_key is None or sum(other.get("actor_key") == actor_key for other in members) == 1)):
        return identity, dict(last_contact=None, blocker_codes={"member_not_configured"})
    return None


def _team_members(team):
    members = team.get("members") if isinstance(team, dict) else None
    if isinstance(members, list) and all(isinstance(row, dict) for row in members):
        return members
    return ()


def _has_team_runtime_status(team):
    members = _team_members(team)
    return bool(members) and type(team.get("runtime_ready")) is bool and all(
        type(row.get("runtime_ready")) is bool and isinstance(row.get("role"), str)
        and "actor_id" in row and isinstance(row.get("blocker_codes", ()), (list, tuple))
        and all(isinstance(code, str) for code in row.get("blocker_codes", ())) for row in members
    )


def _team_pm_contact(members, pm_id, now):
    for row in members:
        if (row.get("role") == "pm" and _matches_ids(row, actor_id=pm_id)
                and _attributable_team_member(row, members)):
            # Only shared-PM status reports the installation's timestamp.
            seen = _diagnostic_contact(row, now) if row.get("pm_harness_sessions_required") is True else None
            return _RoleContact(pm_id, seen)
    return None


def _runtime_hold(row, contact):
    return Pause("reconnect_runtime", row["role"], contact,
                 _RUNTIME_BLOCKERS.intersection(row.get("blocker_codes", ())))


def _check_team(team, pm_id, evidence, *, verified_pm_contact, now, observed=None, include_role_details=False,
                verified_blockers=None):
    if team["runtime_ready"]:
        return
    members = team["members"]
    unavailable = [row for row in members if not row["runtime_ready"] and row["role"] in _SCOPES
                   and (row["role"] != "pm" or row["actor_id"] == pm_id or row.get("primary_pm") is True)]
    require(unavailable, "check_team", "operator")
    show_role_details = include_role_details or len({row["role"] for row in unavailable}) > 1
    if observed is None:
        observed = evidence.observe_team(team, pm_id, now)
    contacts = []
    for row in unavailable:
        contact = None
        if _unambiguous_team_member(row, members, unavailable):
            contact = observed.get((row["role"], row["actor_id"]))
            if contact is not None:
                contact = replace(contact, seen=evidence.latest_contact(row["role"], contact))
        contacts.append((row, contact))
    candidates = [entry for entry in contacts if entry[1]] or contacts
    hold = _member_blocker(candidates) or _member_blocker(contacts)
    if hold is None:
        runtimes = [_runtime_hold(*entry) for entry in contacts]
        hold = max(runtimes, key=lambda issue: (bool(issue.codes), bool(issue.contact)))

    pm_contact = next((contact for row, contact in contacts if row["role"] == "pm" and contact is not None), None)
    if pm_contact is not None:
        seen = _latest_diagnostic_contact(pm_contact.seen, verified_pm_contact)
        pm_contact = _RoleContact(pm_id, seen)
        if hold.owner == "pm":
            hold._set_contact(pm_contact)
    if show_role_details or verified_blockers is not None:
        for row, contact in contacts:
            role = row["role"]
            if verified_blockers is not None:
                verified = _team_blocker_evidence(row, contact, members, unavailable, evidence, verified_pm_contact)
                if verified is not None:
                    identity, detail = verified
                    verified_blockers[identity] = detail
            if not show_role_details:
                continue
            missing_registration = (
                include_role_details and role in _DISPATCH_ROLES and row.get("configured") is False
                and row.get("actor_id") is None and "member_not_configured" in row.get("blocker_codes", ())
                and sum(other["role"] == role for other in unavailable) == 1
            )
            if contact is None and not missing_registration:
                continue
            issue = _member_blocker(((row, contact),)) or _runtime_hold(row, contact)
            if issue.owner == "pm":
                contact = pm_contact
            _add_role_detail(hold, role, contact, (issue,), require_contact=role != "pm" and not missing_registration)
    raise hold


async def member(call, scope, team, actors, role, profile, catalog, clock, evidence, *, team_now, role_contact=None,
                 verified_pm_contact=None, reviewer_profile=None):
    require(positive(profile), "check_registered_actor" if role == "pm" else "complete_role_routing", role)
    require(isinstance(actors, list) and all(isinstance(actor, dict) for actor in actors),
            "check_registered_actor", role)
    matches = _registered_role_actors(actors, role, profile)
    if len(matches) != 1:
        hold = Pause("check_registered_actor", role)
        if not matches:
            try:
                hold._set_contact(await _missing_actor_contact(
                    call, team, actors, role, profile, evidence, team_now, pm_id=scope.pm,
                ))
            except _ProfileReadPause as exc:
                if str(exc) == "retry_read" and exc.contact:
                    hold._set_contact(exc._contact)
                    exc._retain_role_diagnostics(hold)
                raise
        raise hold
    actor = matches[0]
    actor_id, name = actor.get("id"), actor.get("name")
    require(positive(actor_id) and positive(actor.get("profile_id")), "check_registered_actor", role)
    # A row for another role can still claim the selected actor's identity.
    roster_unique = (sum(_identity_id(a.get("id")) == actor_id for a in actors) == 1
                     and (not name or sum(a.get("name") == name for a in actors) == 1))
    require(actor_id == scope.pm if role == "pm" else roster_unique, "check_team_membership", role)
    members = _team_members(team)
    require(isinstance(members, list), "check_team_membership", role)
    actor_rows = _team_actor_rows(members, actor)
    require(roster_unique or actor_rows, "check_team_membership", role)
    if not actor_rows:
        if (role == "pm" and actor.get("enabled") is True and actor.get("lifecycle_state", "active") == "active"
                and not any(m.get("role") == "pm" for m in members)):
            role_contact = _RoleContact(scope.pm, verified_pm_contact)
        raise Pause("check_team_membership", role, role_contact)
    if len(actor_rows) > 1:
        if role == "worker":
            await _check_conflicting_reviewer_registration(call, actors, members, actor_rows, actor, reviewer_profile)
        raise Pause("check_team_membership", role)
    row = actor_rows[0]
    require(_matches_team_actor(row, actor), "check_team_membership", role)
    try:
        attributable = _attributable_team_member(row, members)
        if not roster_unique:
            # A matching PM team row can explain an access failure even when roster contact is ambiguous.
            role_contact = None
            if attributable:
                _check_role_access(team, actor, role, role_contact)
            raise Pause("check_team_membership", role)
        if not attributable:
            role_contact = None
            raise _member_blocker(((row, None),)) or Pause("check_team_membership", role)
        team_contact = _diagnostic_contact(row, team_now)
        return _validate_member(scope, team, actor, row, role, catalog, clock(), role_contact, team_contact=team_contact)
    except (KeyError, ValueError, TypeError, AttributeError):
        raise Pause("check_role_access", role, role_contact) from None


def _require_fresh_runtime(scope, role, seen, now, contact, codes=()):
    validity = _Validity(seen, max_age=timedelta(seconds=scope.freshness))
    require(validity.includes(now), "reconnect_runtime", role, contact, codes)


def _check_role_access(team, actor, role, contact):
    scopes = actor.get("scopes")
    require(actor.get("enabled") is True and actor.get("lifecycle_state", "active") == "active"
            and actor["project_access"] and _token_list(scopes) and _SCOPES[role] <= set(scopes)
            and actor["topology_revision"] == team["topology_revision"]
            and actor["topology_key"] == team["topology_key"], "check_role_access", role, contact)
    return scopes


def _queue_features(team, row, role, contact):
    required = {_QUEUE_FEATURES[role]}
    if row is None:
        return required
    package = row.get("skill_package")
    package_name, package_features = _ROLE_PACKAGE_FEATURES[role]
    if isinstance(package, dict) and package.get("name") == package_name:
        return required | package_features
    handoff = row.get("handoff")
    if handoff is None:
        return required
    # The handoff can declare requirements for a compatible queue adapter.
    # Use only the declaration for this matched team member.
    require(isinstance(handoff, dict) and handoff.get("schema_version") == AGENT_TEAM_HANDOFF_SCHEMA_VERSION
            and _matches_ids(handoff, actor_id=row["actor_id"], topology_revision=team["topology_revision"])
            and handoff.get("topology_key") == team["topology_key"] and handoff.get("role") == role
            and all(isinstance(row.get(key), str) and row[key] and handoff.get(key) == row[key]
                    for key in ("actor_key", "profile_key"))
            and isinstance(package, dict) and handoff.get("skill_package") == package,
            "check_team_contract", role, contact)
    modes = handoff.get("supported_assignment_modes")
    features = handoff.get("required_server_features")
    require(_token_list(modes) and ROLE_ASSIGNMENT_MODE[role] in modes and _token_list(features)
            and len(features) <= 64 and all(re.fullmatch(FEATURE_PATTERN, feature) for feature in features),
            "check_team_contract", role, contact)
    try:
        ensure_agent_team_secret_free(features)
    except ValueError:
        raise Pause("check_team_contract", role, contact) from None
    return required.union(features)


def _compatible_queue_available(team, actors, evidence, role, features):
    # Inspect only the contracts of already matched recipients. A compatible
    # contract permits another leaf to be evaluated through the usual gates.
    members = _team_members(team)
    for actor in actors:
        if actor.get("role") != role:
            continue
        contact = evidence.profile_contact(role, actor.get("profile_id"))
        if contact is None or not _matches_ids(actor, id=contact.actor_id):
            continue
        row = next((row for row in members if row.get("role") == role
                    and _matches_ids(row, actor_id=contact.actor_id)), None)
        if row is None:
            continue
        try:
            if _queue_features(team, row, role, contact).issubset(features):
                return True
        except Pause:
            # An invalid peer declaration cannot justify continuing the scan.
            continue
    return False


def _validate_member(scope, team, actor, row, role, catalog, now, contact, *, team_contact):
    blocker = _member_blocker(((row, contact),))
    if blocker:
        raise blocker
    scopes = _check_role_access(team, actor, role, contact)
    read_scopes = _QUEUE_READ_SCOPES.get(role)
    if read_scopes and set(scopes).isdisjoint(read_scopes):
        hold = Pause("actor_scope_mismatch", role, contact, ("actor_scope_mismatch",))
        hold.corrective_action = f"Have the operator restore {' or '.join(read_scopes)} permission for the {role}."
        raise hold
    current_runtime = (row.get("pm_harness_sessions_required") is True if role == "pm"
                       else row["runtime_identity"]["state"] == "current")
    # Runtime freshness is tied to the team status that supplied readiness and acknowledgement.
    codes = _RUNTIME_BLOCKERS.intersection(row.get("blocker_codes", ()))
    require((role == "pm" or "runtime_acknowledgement_stale" not in codes)
            and row["runtime_ready"] and row["acknowledgement_state"] == "current" and current_runtime and team_contact,
            "reconnect_runtime", role, contact, codes)
    seen = instant(team_contact)
    _require_fresh_runtime(scope, role, seen, now, contact, codes)
    require(not any(actor[k] for k in ("running_runs", "queued_assignments", "accepted_assignments")),
            "finish_current_work", role, contact)
    require(isinstance(catalog, str) and catalog,
            "verify_binding" if role == "pm" else "complete_role_routing", role, contact)
    bindings = [b for b in actor["eligible_model_bindings"] if b["selectable"] and b["is_default"]
                and b["model_catalog_key"] == catalog and row["binding_revisions"].get(catalog) == b["revision"]]
    require(len(bindings) == 1, "verify_binding", role, contact)
    return (actor, bindings[0], contact), seen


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
    observation = row.get("observation")
    require(isinstance(observation, dict), "check_capacity_source", role, contact)
    if observation.get("state") == "not_applicable":
        # Approved free local work draws on no supplier account.
        return None, ()
    require(observation.get("state") != "paused", "wait_session_limit", role, contact)
    require(positive(row.get("account_id")) and row.get("account_kind") in ("subscription", "api"),
            "check_capacity_account", role, contact)
    require(row["status"] == "available", "check_capacity_availability", role, contact)
    require(_capacity_quantity(row["available_units"]) > 0, "check_capacity_units", role, contact)
    windows = row.get("windows", [])
    require(isinstance(windows, list), "check_capacity_source", role, contact)
    if row["account_kind"] == "api":
        # WorkChord books API spending itself: no provider reading that could expire.
        require(observation.get("state") == "current", "check_capacity_units", role, contact)
        return row["account_id"], ()
    # Units are left, but the server still refuses the work: a hold from before an early reset.
    require(observation.get("state") != "exhausted", "wait_quota_hold", role, contact)
    require(row["account_kind"] != "subscription" or windows, "refresh_capacity", role, contact)
    validity = []
    for window in windows:
        require(isinstance(window, dict) and type(window.get("stale")) is bool
                and type(window.get("reset_pending")) is bool, "check_capacity_source", role, contact)
        observed_at = window.get("observed_at")
        require(not window["stale"] and not window["reset_pending"] and observed_at is not None,
                "refresh_capacity", role, contact)
        resets_at = window.get("resets_at")
        window_validity = _Validity(
            datetime.fromisoformat(observed_at),
            expires_at=datetime.fromisoformat(resets_at) if resets_at is not None else None,
            max_age=QUOTA_STALE_AFTER,
        )
        require(window_validity.includes(now) and _capacity_quantity(window["remaining"]) > 0,
                "refresh_capacity", role, contact)
        validity.append(window_validity)
    require(observation.get("state") == "current", "refresh_capacity", role, contact)
    return row["account_id"], tuple(validity)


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


def _resumable(task, scope, today):
    """Whether saved work of an ended attempt may go to a new one, by its state and dates alone."""
    return bool(scope.contains(task) and task["status"] == "active" and task.get("retained_work") and not _unavailable(task)
                and not task["children"] and not task["is_composite"] and task["start_date"]
                and max(task["start_date"], task.get("min_start_date") or "") <= today)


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
        for role, codes in by_role.items():
            if role is not None:
                hold._set_role_detail(
                    role, roles[role][2], codes, _CapacityPause._ACTIONS["check_capacity_availability"],
                )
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
            hold._set_role_detail(
                role, roles[role][2], role_codes, " ".join(action for blockers, action in checks if blockers),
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
        validity = _Validity(instant(preview["generated_at"]), instant(preview["expires_at"]))
    except (Pause, KeyError, TypeError, ValueError):
        raise Pause(refresh) from None
    require(validity.includes(now), refresh)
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
    return validity


@dataclass
class _PollEvidence:
    """Diagnostic evidence shared across selection, confirmation and dispatch in one poll."""

    task: int | None = None
    pm_contact: str | None = None
    pending_pm_contact: str | None = None
    _role_contacts: dict[tuple[str, int, int | None, tuple[str | None, str | None] | None], str | None] = field(
        default_factory=dict, init=False, repr=False,
    )
    _team_contacts: dict[tuple[str, int, str | None, str | None], str | None] = field(
        default_factory=dict, init=False, repr=False,
    )
    _role_profiles: dict[tuple[str, int], int] = field(default_factory=dict, init=False, repr=False)
    _profile_actors: dict[tuple[str, int], tuple[int, tuple[str | None, str | None] | None]] = field(
        default_factory=dict, init=False, repr=False,
    )
    _queue_causes: dict[_QueueCause, object] = field(default_factory=dict, init=False, repr=False)
    _queue_identity_readable: bool = field(default=True, init=False, repr=False)

    def begin_selection(self):
        # Contact history may corroborate this poll's identities. Queue causes require a fresh pass.
        self._queue_causes.clear()

    def record_queue_cause(self, group, task, team, row, role, contact, required, missing):
        identity = _team_member_identity(row) if row is not None else None
        topology_key, revision = team.get("topology_key"), team.get("topology_revision")
        if (not self._queue_identity_readable or identity is None or contact is None or not positive(contact.profile_id)
                or identity[:2] != (role, contact.actor_id) or identity[2:] != contact.team_keys
                or not positive(task["id"]) or not positive(task["version"])
                or not isinstance(topology_key, str) or not topology_key or not positive(revision)):
            return None
        cause = _QueueCause(task["id"], task["version"], role, contact.actor_id, contact.profile_id,
                            identity[2:], (topology_key, revision), frozenset(required), tuple(missing))
        # Roles examined together can share a JSON entry. Only identical causes are deduplicated.
        self._queue_causes.setdefault(cause, group)
        return cause

    def finalize_queue_holds(self, writer, *, primary=None):
        if str(primary) in {"writer_changed", "check_installation"}:
            return []
        represented = primary._causes if isinstance(primary, _QueueCapabilityPause) else set()
        groups = {}
        for cause, group in self._queue_causes.items():
            if cause in represented:
                continue
            contact = _RoleContact(cause.actor, None, cause.profile, cause.team_keys)
            hold = _QueueCapabilityPause(cause.role, contact, cause.missing, other_contract_available=False)
            hold.task = cause.task
            if group in groups:
                groups[group]._retain_role_diagnostics(hold)
            else:
                groups[group] = hold
        details = []
        for hold in groups.values():
            self.finalize_hold(hold, writer)
            detail = dict(task=hold.task, reason=str(hold), owner=hold.owner, last_contact=hold.contact,
                          blocker_codes=hold.codes, corrective_action=hold.corrective_action)
            if hold.role_details:
                detail["role_details"] = hold.role_details
            details.append(detail)
        return details

    def observe_role(self, role, actor_id, contact, *, profile_id=None, team_row=None):
        # Preserve the history of the exact association carried by each diagnostic.
        identity = _team_member_identity(team_row) if team_row is not None else None
        team_keys = identity[2:] if identity is not None else None
        key = (role, actor_id, None, team_keys)
        self._role_contacts[key] = _latest_diagnostic_contact(self._role_contacts.get(key), contact)
        # Interrupted reads use the team identity corroborated by the status snapshots.
        team_seen = contact
        if identity is not None:
            prior_profile = self._role_profiles.get((role, actor_id))
            same_profile = profile_id is None or prior_profile in (None, profile_id)
            prior = self._team_contacts.get(identity) if same_profile else None
            self._team_contacts[identity] = team_seen = _latest_diagnostic_contact(prior, contact)
        if profile_id is not None:
            profile = (role, actor_id, profile_id, team_keys)
            # The matching profile can now use contact history from team-only observations.
            self._role_contacts[profile] = _latest_diagnostic_contact(self._role_contacts.get(profile), team_seen)
            self._role_profiles[role, actor_id] = profile_id
            self._profile_actors[role, profile_id] = actor_id, team_keys
        return _RoleContact(actor_id, contact, team_keys=team_keys)

    def team_contact(self, identity):
        return self._team_contacts.get(identity)

    def profile_contact(self, role, profile_id):
        if positive(profile_id) and (identity := self._profile_actors.get((role, profile_id))) is not None:
            actor_id, team_keys = identity
            return _RoleContact(actor_id, self._role_contacts[role, actor_id, profile_id, team_keys], profile_id, team_keys)
        return None

    def discard_profile(self, role, profile_id):
        self._profile_actors.pop((role, profile_id), None)

    def latest_contact(self, role, contact, *, pm_contact=None):
        if contact is None:
            return None
        latest = (pm_contact if role == "pm"
                  else self._role_contacts.get((role, contact.actor_id, contact.profile_id, contact.team_keys)))
        return _latest_diagnostic_contact(contact.seen, latest)

    @staticmethod
    def _corroborates_profile(members, role, identity):
        actor_id, team_keys = identity
        return any(row.get("role") == role and _matches_ids(row, actor_id=actor_id)
                   and (team_keys is None or (row.get("profile_key"), row.get("actor_key")) == team_keys)
                   and _attributable_team_member(row, members) for row in members)

    def finalize_hold(self, hold, writer):
        def latest(role, contact):
            if isinstance(hold, _QueueCapabilityPause) and (
                not self._queue_identity_readable or self._profile_actors.get((role, contact.profile_id))
                != (contact.actor_id, contact.team_keys)
            ):
                return None
            pm_contact = writer._last_pm_contact if contact.actor_id == writer.scope.pm else None
            return self.latest_contact(role, contact, pm_contact=pm_contact)

        if hold._contact is not None:
            hold.contact = latest(hold.owner, hold._contact)
        for role, contact in hold._detail_contacts.items():
            detail = hold._role_detail(role)
            detail["last_contact"] = latest(role, contact)
            if detail["last_contact"] is not None:
                hold.role_details[role] = detail
        for role, (kind, contact, detail) in hold._companion_role_details.items():
            companion = dict(detail, last_contact=latest(role, contact) if contact is not None else None)
            primary = hold._role_detail(role)
            if primary is not None:
                primary[kind] = companion
            hold.role_details[role] = primary if primary is not None else companion
        if hold._routing_summary_contact is not None:
            hold.routing_summary["last_contact"] = latest(hold.routing_summary["owner"], hold._routing_summary_contact)
        hold._deferred_role_details.clear()
        hold._detail_contacts.clear()
        hold._companion_role_details.clear()
        hold._routing_summary_contact = None
        hold._contact = None

    def pm_access_hold(self, corrective_action, *, task=None):
        hold = Pause("check_access", "pm", self.pm_contact)
        hold.task = task
        hold.corrective_action = corrective_action
        return hold

    async def check_writer(self, writer, clock):
        try:
            installation, now = await writer.check(clock)
        except Pause as exc:
            if str(exc) in ("writer_changed", "check_installation"):
                self.pending_pm_contact = None
                writer._set_pending_pm_contact(None)
            raise
        # A successful fence check binds team contact from either poll to this writer.
        self.pm_contact = writer._remember_pm_contact(
            _diagnostic_contact(installation, now), writer._pending_pm_contact, self.pending_pm_contact,
        )
        self.pending_pm_contact = None
        writer._set_pending_pm_contact(None)
        return installation

    def _observe_pm(self, contact):
        if contact is not None:
            latest = _latest_diagnostic_contact(self.pm_contact, contact.seen)
            if latest != self.pm_contact:
                self.pm_contact = self.pending_pm_contact = latest

    def observe_team(self, team, pm_id, now):
        members = _team_members(team)
        self._profile_actors = {
            key: identity for key, identity in self._profile_actors.items()
            if self._corroborates_profile(members, key[0], identity)
        }
        pm = _team_pm_contact(members, pm_id, now)
        self._observe_pm(pm)
        observed = {("pm", pm_id): pm}
        for row in members:
            role = row.get("role")
            actor_id = row.get("actor_id")
            if role in _DISPATCH_ROLES and actor_id != pm_id and _attributable_team_member(row, members):
                profile_id = self._role_profiles.get((role, actor_id))
                if self._profile_actors.get((role, profile_id), (None,))[0] != actor_id:
                    profile_id = None
                observed[role, actor_id] = self.observe_role(
                    role, actor_id, _diagnostic_contact(row, now), profile_id=profile_id, team_row=row,
                )
        return observed

    async def read_roster(self, call, team, pm, team_now, clock):
        members = _team_members(team)
        pm_id = pm["id"]
        try:
            actors = await call("/agent/actors?include_disabled=true")
        except Pause as exc:
            self.observe_team(team, pm_id, team_now)
            if str(exc) == "check_server_data" or not isinstance(members, list):
                self._queue_identity_readable = False
            raise
        now = clock()
        observed = {}
        self._queue_identity_readable = False
        if not isinstance(actors, list) or not all(isinstance(actor, dict) for actor in actors):
            return actors, observed
        prior_profiles, self._profile_actors = self._profile_actors, {}

        # Match across the full response, including actors outside this leaf's planned pair.
        ids = Counter(_identity_id(actor.get("id")) for actor in actors)
        profiles = Counter(
            (actor["role"], _identity_id(actor.get("profile_id"))) for actor in actors
            if isinstance(actor.get("role"), str) and _identity_id(actor.get("profile_id")) is not None
        )
        team_rows = {_identity_id(row.get("actor_id")): row for row in members}
        roster_names = Counter(actor["name"] for actor in actors if isinstance(actor.get("name"), str))
        unmatched_roles = {
            actor["role"] for actor in actors if actor.get("role") in _DISPATCH_ROLES and (
                not positive(actor.get("id")) or team_rows.get(actor["id"], {}).get("role") != actor["role"]
            )
        }
        for actor in actors:
            role, actor_id, profile_id = actor.get("role"), actor.get("id"), actor.get("profile_id")
            if (role not in ("pm", *_DISPATCH_ROLES) or not positive(actor_id) or not positive(profile_id)
                    or ids[actor_id] != 1 or profiles[role, profile_id] != 1
                    or actor.get("enabled") is not True or actor.get("lifecycle_state", "active") != "active"):
                continue
            name = actor.get("name")
            if isinstance(name, str) and roster_names[name] > 1:
                continue
            rows = _team_actor_rows(members, actor)
            if len(rows) > 1:
                continue
            row = rows[0] if rows else None
            if row is not None and (not _matches_team_actor(row, actor) or not _attributable_team_member(row, members)):
                continue
            if role == "pm":
                if row is not None and actor_id == pm_id and _matches_ids(pm, profile_id=profile_id):
                    contact = _team_pm_contact(members, pm_id, team_now)
                    self._observe_pm(contact)
                    observed[role, actor_id] = contact
            elif actor_id != pm_id:
                team_contact = _diagnostic_contact(row, team_now) if row is not None else None
                contact = _latest_diagnostic_contact(_diagnostic_contact(actor, now), team_contact)
                prior = prior_profiles.get((role, profile_id))
                if row is None and prior is not None and prior[0] == actor_id and prior[1] is not None:
                    profile_key, actor_key = prior[1]
                    if not any(
                        (profile_key is not None and member.get("role") == role and member.get("profile_key") == profile_key)
                        or (actor_key is not None and member.get("actor_key") == actor_key)
                        for member in members
                    ):
                        # The roster still identifies the same actor and profile. Keep the prior team
                        # association for diagnostics while member() holds on the missing team row.
                        key = (role, actor_id, profile_id, prior[1])
                        self._role_contacts[key] = _latest_diagnostic_contact(self._role_contacts[key], contact)
                        self._profile_actors[role, profile_id] = prior
                        continue
                observed[role, actor_id] = self.observe_role(
                    role, actor_id, contact, profile_id=profile_id, team_row=row,
                )
        for row in members:
            role, actor_id = row.get("role"), row.get("actor_id")
            actor_name = row.get("actor_name")
            if (role not in _DISPATCH_ROLES or not positive(actor_id) or actor_id == pm_id or ids[actor_id]
                    or not _attributable_team_member(row, members)
                    or (isinstance(actor_name, str) and actor_name in roster_names)):
                continue
            profile_id = self._role_profiles.get((role, actor_id))
            team_identity = _team_member_identity(row)
            team_keys = team_identity[2:] if team_identity is not None else None
            # An unmatched roster peer may be a replacement if the omitted actor's profile is unknown.
            if (profiles[role, profile_id] or (profile_id is None and role in unmatched_roles)
                    or ((role, actor_id, None, team_keys) not in self._role_contacts
                        and row.get("runtime_ready") is not False)):
                continue
            identity = prior_profiles.get((role, profile_id))
            if identity is not None and (
                identity[0] != actor_id or not self._corroborates_profile(members, role, identity)
            ):
                continue
            # Team status can identify an unavailable member omitted from the roster.
            observed[role, actor_id] = self.observe_role(
                role, actor_id, _diagnostic_contact(row, team_now),
                profile_id=profile_id if identity is not None else None, team_row=row,
            )
        self._queue_identity_readable = isinstance(members, list)
        return actors, observed


@dataclass(frozen=True)
class _Selection:
    command: dict
    basis: tuple
    # Each pass validates its own time-sensitive evidence independently of the operation identity.
    runtimes: dict[str, tuple[datetime, _RoleContact | None]] = field(compare=False, repr=False)
    capacity_windows: dict[str, tuple[tuple[_Validity, ...], _RoleContact | None]] = field(compare=False, repr=False)
    # Saved work has no preview before its new assignment exists.
    preview: _Validity | None = field(compare=False, repr=False)

    def check_validity(self, scope, now):
        _check_capacity_windows(self.capacity_windows, now, self.command["task_id"])
        try:
            for role, (seen, contact) in self.runtimes.items():
                _require_fresh_runtime(scope, role, seen, now, contact)
            require(self.preview is None or self.preview.includes(now), "refresh_routing_preview")
        except Pause as hold:
            hold.task = self.command["task_id"]
            raise


def _expired_capacity_holds(capacity_windows, now, task_id):
    for role, (windows, contact) in capacity_windows.items():
        if not all(window.includes(now) for window in windows):
            hold = _CapacityPause("refresh_capacity", role, contact)
            hold.task = task_id
            yield hold


def _check_capacity_windows(capacity_windows, now, task_id, *, interruption=None, pm_contact=None):
    if interruption is not None:
        interruption.task = task_id
    if isinstance(interruption, _ReadPause):
        if interruption.owner == "pm" and interruption.contact is None:
            interruption._set_contact(pm_contact)
        if interruption.corrective_action is None:
            interruption.corrective_action = {
                "retry_read": "Check service connectivity and retry the interrupted read on a new poll.",
                "reconcile_server_state": (
                    f"Have the operator restore the interrupted read after HTTP {interruption.status_code}."
                ),
                "check_server_data": "Have the operator check that the interrupted read returns valid JSON.",
            }[str(interruption)]
    for hold in _expired_capacity_holds(capacity_windows, now, task_id):
        if interruption is None:
            raise hold from None
        interruption._retain_role_diagnostics(hold)


async def _corroborate_team_blockers(call, pm_id, clock, evidence, prior_blockers, *, verified_pm_contact):
    try:
        team = await call("/agent/team-setup/status")
    except _ReadPause:
        return {}
    if not _has_team_runtime_status(team):
        evidence._queue_identity_readable = False
        return {}
    now = clock()
    observed = evidence.observe_team(team, pm_id, now)
    current_blockers = {}
    try:
        _check_team(team, pm_id, evidence, verified_pm_contact=verified_pm_contact, now=now, observed=observed,
                    verified_blockers=current_blockers)
    except Pause:
        # Selection is already interrupted. Only persistent, attributable blockers are reported.
        pass
    details = {}
    for identity, current in current_blockers.items():
        if identity not in prior_blockers:
            continue
        task, prior_codes = prior_blockers[identity]
        codes = prior_codes & current["blocker_codes"]
        if codes:
            reasons = [reason for reason, group in (*_MEMBER_BLOCKERS, ("reconnect_runtime", _RUNTIME_BLOCKERS))
                       if codes & group]
            details[identity[0]] = dict(
                task=task, reason=reasons[0], last_contact=current["last_contact"], blocker_codes=sorted(codes),
                corrective_action=" ".join(_ROLE_ACTIONS[reason] for reason in reasons),
            )
    return details


def _label_reads(writer, name):
    if tally := getattr(writer.session, "tally", None):
        tally.phase = name


async def select(writer, clock, evidence, *, selected=None, saved=None):
    """Authorize a single operation from current WorkChord evidence, never from a heartbeat.

    `saved` is a task whose ended attempt left saved work. Then only this task is judged, for a new attempt.

    The first pass of a poll may hand plan and capacity answers from one task to the next. The pass that
    confirms a selection, which gets it as `selected`, sends every read itself. It uses the quota windows of
    `selected` only to report a hold, never to pass a task.
    """
    _label_reads(writer, "selection" if selected is None else "confirmation")
    answers = PassAnswers(selected is None, getattr(writer.session, "tally", None))
    evidence.begin_selection()
    scope = writer.scope
    call = writer.session.call
    await evidence.check_writer(writer, clock)
    caps = await _read_pm_capabilities(writer.session, contact=writer._last_pm_contact)
    pm = _validate_pm_capabilities(caps, scope.pm, evidence=evidence)
    contact, features = evidence.pm_contact, caps["features"]
    if "actor-task-assignments" not in features:
        raise _RoutingContractPause(
            "Have the operator restore the server's actor-task-assignments capability advertisement before dispatch.",
            contact,
        )
    if "reviewer-feasibility-v1" not in features:
        raise _RoutingContractPause(
            "Have the operator restore the server's reviewer-feasibility-v1 capability before dispatch.",
            contact,
        )
    routing = caps.get("model_aware_routing")
    modes = ("off", "shadow", "enforced")
    if (not isinstance(routing, dict) or routing.get("configured_mode") not in modes
            or routing.get("effective_mode") not in modes or not _token_list(routing.get("blocker_codes"))):
        raise _RoutingContractPause("Have the operator restore a valid model-aware routing advertisement.", contact)
    routing_hold = None
    if "model-aware-routing-v1" not in features:
        routing_hold = _RoutingContractPause(
            "Have the operator restore the server's model-aware-routing-v1 capability in shadow mode before dispatch.",
            contact,
        )
    elif routing["configured_mode"] != "shadow" or routing["effective_mode"] != "shadow":
        routing_hold = _RoutingContractPause(
            "Have the operator restore effective shadow mode for model-aware routing before dispatch.", contact,
        )
    if (routing["effective_mode"] == "off" and routing["configured_mode"] == "shadow"
            and "model_aware_routing_topology_not_ready" in routing["blocker_codes"]):
        try:
            team = await call("/agent/team-setup/status")
            if (not isinstance(team, dict) or type(team.get("runtime_ready")) is not bool
                    or not isinstance(members := _team_members(team), list)
                    or not all(isinstance(row.get("role"), str) and type(row.get("runtime_ready")) is bool
                               and "actor_id" in row and isinstance(row.get("blocker_codes", ()), (list, tuple))
                               for row in members)):
                raise _ReadPause("check_server_data", "runtime")
        except _AccessPause:
            hold = evidence.pm_access_hold(_PM_DISPATCH_ACCESS_ACTION)
            hold._set_routing_summary(routing_hold)
            raise hold from None
        except _ReadPause as exc:
            exc._set_contact(writer._last_pm_contact)
            exc.corrective_action = {
                "retry_read": "Check service connectivity and retry the team status read on a new poll.",
                "check_server_data": "Have the operator check that the team status read returns a valid JSON object.",
                "reconcile_server_state": f"Have the operator restore the team status read after HTTP {exc.status_code}.",
            }[str(exc)]
            exc._set_routing_summary(routing_hold)
            raise
        team_now = clock()
        _check_team(team, scope.pm, evidence, verified_pm_contact=writer._last_pm_contact, now=team_now)
        evidence.observe_team(team, scope.pm, team_now)
    if routing_hold is not None:
        routing_hold._set_contact(evidence.pm_contact)
        raise routing_hold
    iteration = await call(f"/iterations/{scope.iteration}")
    require(iteration["id"] == scope.iteration and iteration["project_id"] == scope.project
            and not iteration["closed_on"], "check_iteration")
    project = await call(f"/projects/{scope.project}")
    require(project["id"] == scope.project and project["status"] == "active", "check_project")
    today = clock().astimezone(ZoneInfo(project["timezone"])).date().isoformat()
    require(iteration["start_date"] <= today <= iteration["end_date"], "outside_iteration")
    startable = _eligible if saved is None else _resumable
    leaves = [saved] if saved is not None else sorted(
        _leaves(await call(f"/iterations/{scope.iteration}/tasks"), scope, today),
        key=lambda t: (t["status"] != "resolved", t["priority"], t["id"]))
    # A missing input on one leaf must not permanently starve other eligible work.
    holds = []
    prior_team_blockers = {}
    for picked in leaves:
        evidence.task = picked["id"] if positive(picked["id"]) else None
        capacity_windows, team_blockers = {}, {}
        task_read = False
        try:
            require(startable(picked, scope, today), "resolve_task_blockers")
            task = await call(f"/tasks/{picked['id']}")
            task_read = True
            return await _candidate(writer, clock, evidence, pm, today, picked, task, project,
                                    capacity_windows, team_blockers, features=features, answers=answers,
                                    startable=startable)
        except Pause as exc:
            exc.task = picked["id"]
            reason = str(exc)
            interrupted_read = isinstance(exc, _ReadPause)
            if (reason in ("check_access", "writer_changed", "check_installation", "check_pm_project_responsibility")
                    or (isinstance(exc, _QueueCapabilityPause) and not exc.other_contract_available)
                    or isinstance(exc, _ProfileReadPause)
                    or (isinstance(exc, _CapacityPause) and not isinstance(exc, _PlanQuotaReadPause))):
                raise
            if selected is not None and _matches_ids(
                picked, id=selected.command["task_id"], version=selected.command["expected_task_version"],
            ):
                # Confirmation may hold before replacing all of this task's capacity observations.
                capacity_windows = selected.capacity_windows | capacity_windows
            corroborate_team = interrupted_read and not task_read and prior_team_blockers and (
                reason in ("retry_read", "check_server_data") or exc.status_code in (408, 429)
                or 500 <= (exc.status_code or 0) < 600
            )
            if (reason in _GLOBAL_STOPS or isinstance(exc, _PlanQuotaReadPause)
                    or (interrupted_read and (capacity_windows or corroborate_team))):
                if corroborate_team:
                    exc.prior_team_details = await _corroborate_team_blockers(
                        call, scope.pm, clock, evidence, prior_team_blockers,
                        verified_pm_contact=writer._last_pm_contact,
                    )
                _check_capacity_windows(capacity_windows, clock(), picked["id"], interruption=exc,
                                        pm_contact=writer._last_pm_contact)
                raise
            if capacity_windows:
                _check_capacity_windows(capacity_windows, clock(), picked["id"])
            holds.append(exc)
            prior_team_blockers.update((identity, (exc.task, detail["blocker_codes"]))
                                       for identity, detail in team_blockers.items())
    if holds:
        raise max(holds, key=lambda hold: _hold_priority(hold, evidence))
    return None


async def _candidate(writer, clock, evidence, pm, today, picked, task, project, capacity_windows, team_blockers,
                     *, features, answers, startable=_eligible):
    scope = writer.scope
    call = answers.watching(writer.session.call)
    tid = picked["id"]
    require(scope.contains(task) and task["id"] == tid and task["version"] == picked["version"]
            and startable(task, scope, today), "refresh_task")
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
        raise await _routing_hold(call, check, route if isinstance(route, dict) else {}, evidence, pm, clock,
                                  verified_pm_contact=writer._last_pm_contact, verified_blockers=team_blockers)
    require(isinstance(route, dict), "complete_routing")
    team = await call("/agent/team-setup/status")
    team_now = clock()
    if not _has_team_runtime_status(team):
        evidence._queue_identity_readable = False
    _check_team(team, scope.pm, evidence, verified_pm_contact=writer._last_pm_contact, now=team_now,
                verified_blockers=team_blockers)
    actors, observed = await evidence.read_roster(call, team, pm, team_now, clock)
    installation = await evidence.check_writer(writer, clock)
    pm_contact = _RoleContact(scope.pm, evidence.pm_contact) if observed.get(("pm", scope.pm)) is not None else None
    planner, pm_seen = await member(
        call, scope, team, actors, "pm", pm["profile_id"], installation["model_binding_key"], clock,
        evidence, team_now=team_now, role_contact=pm_contact, verified_pm_contact=writer._last_pm_contact,
    )
    reviewer_profile = route["reviewer"].get("profile_id")
    planned_roles = (
        ("worker", route["first_rung"], check.get("assignee_profile_id")),
        ("verifier", route["reviewer"], reviewer_profile),
    )
    # The PM advertisement gates both queues. Roster matching identifies the team contract and contact.
    queue_holds = []
    group = object()
    members = _team_members(team)
    for role, _, profile_id in planned_roles:
        contact = evidence.profile_contact(role, profile_id)
        row = None
        if contact is not None:
            row = next((row for row in members if row.get("role") == role
                        and _matches_ids(row, actor_id=contact.actor_id)), None)
        required = _queue_features(team, row, role, contact)
        missing = sorted(required.difference(features))
        if missing:
            cause = evidence.record_queue_cause(group, task, team, row, role, contact, required, missing)
            hold = _QueueCapabilityPause(
                role, contact, missing,
                other_contract_available=_compatible_queue_available(team, actors, evidence, role, features),
            )
            if cause is not None:
                hold._causes.add(cause)
            queue_holds.append(hold)
    if queue_holds:
        hold, *other_holds = queue_holds
        for other in other_holds:
            hold._retain_role_diagnostics(other)
            hold._causes.update(other._causes)
        hold.other_contract_available = all(issue.other_contract_available for issue in queue_holds)
        raise hold
    roles = {"pm": planner}
    ready_at = {"pm": pm_seen}
    incomplete = []
    # Check the other planned role when an incomplete choice already prevents dispatch.
    for role, choice, profile_id in planned_roles:
        try:
            roles[role], ready_at[role] = await member(
                call, scope, team, actors, role, profile_id, choice.get("catalog_key"), clock,
                evidence, team_now=team_now, role_contact=evidence.profile_contact(role, profile_id),
                reviewer_profile=reviewer_profile if role == "worker" else None,
            )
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
    # The host intentionally serializes its team across runtime adapters. Saved work needs only its own roles to be free.
    require(startable is _resumable or not any(
        a[k] for a in actors for k in ("running_runs", "queued_assignments", "accepted_assignments")), "finish_current_work")
    capacity_accounts = {}
    for role, (actor, binding, contact) in roles.items():
        path = f"/supplier-capacity?actor_id={actor['id']}"
        try:
            capacity_accounts[role], windows = await answers.answer(
                path, capacity_identity(binding), partial(call, path),
                lambda data: capacity(data, actor, binding, role, contact, clock()))
            capacity_windows[role] = windows, contact
        except Pause as exc:
            raise _CapacityPause(str(exc), role, contact) from None
        except (KeyError, ValueError, ArithmeticError, AttributeError, TypeError, RecursionError):
            raise _CapacityPause("check_capacity_source", role, contact) from None
    # A plan answer of an earlier task serves this one only if this task reports the iteration revision it names.
    plan = await answers.answer(
        f"/agent/planning/iterations/{scope.iteration}/readiness", None,
        partial(_read_planning_readiness, call, scope.iteration, pm_contact), lambda reply: reply,
        current=lambda reply: _matches_ids(reply["closure"], revision=task.get("iteration_revision")))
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
    preview_validity = None
    # WorkChord gives no execution preview for saved work until its new assignment is queued.
    if startable is not _resumable:
        try:
            preview = await call(f"/agent/tasks/{tid}/routing-preview", dict(
                expected_task_version=task["version"], assessment_id=basis["id"], purpose=purpose,
                reviewer_profile_id=verifier["profile_id"], focus_actor_id=actor["id"],
                focus_model_binding_id=binding["id"]))
        except _WritePause as exc:
            exc.request_stage = "routing_preview"
            exc.corrective_action = "Have the operator reconcile the outcome of the routing preview request before restarting."
            raise
        preview_validity = _check_routing_preview(preview, tid, purpose, basis, team, verifier, role, roles[role], clock())
    command = dict(task_id=tid, actor_id=actor["id"], purpose=purpose,
                   expected_task_version=task["version"], reviewer_profile_id=verifier["profile_id"])
    if not review:
        command["team_member_id"] = task["assignee"]["id"]
    selection = _Selection(
        command, (basis["id"], plan["closure"]["revision"], team["topology_revision"],
                  tuple((a["id"], b["id"], b["revision"], a["queue_revision"]) for a, b, _ in roles.values()),
                  fingerprint),
        {role: (seen, roles[role][2]) for role, seen in ready_at.items()},
        capacity_windows, preview_validity,
    )
    selection.check_validity(scope, clock())
    return selection


def utcnow():
    return datetime.now(timezone.utc)


async def tick(writer, *, clock=utcnow):
    evidence = _PollEvidence(pm_contact=writer._last_pm_contact)
    receipt_reference = None
    try:
        selected = await select(writer, clock, evidence)
        if selected is None:
            return {"action": "waiting"}
        confirmed = selected
        try:
            confirmed = await select(writer, clock, evidence, selected=selected)
            require(confirmed == selected, "refresh_selection")
            _label_reads(writer, "dispatch")
            await evidence.check_writer(writer, clock)
        except _ReadPause as exc:
            # Candidate reads already used evidence for their own task in select().
            if exc.task is None:
                _check_capacity_windows(confirmed.capacity_windows, clock(), confirmed.command["task_id"],
                                        interruption=exc, pm_contact=writer._last_pm_contact)
            raise
        command = confirmed.command
        tid = command["task_id"]
        # The service repeats the writer check under lock, in the mutation transaction.
        key = f"coordinate-{writer.scope.pm}-{tid}-{command['expected_task_version']}-{command['purpose']}"
        dispatch_now = clock()
        require(dispatch_now < writer.expiry, "writer_changed", "operator")
        confirmed.check_validity(writer.scope, dispatch_now)
        try:
            receipt = await writer.session.call("/agent/assignments", command, key=key)
            require(isinstance(receipt, dict) and all(receipt.get(k) == command[k]
                    for k in ("purpose", "actor_id", "task_id")) and positive(receipt.get("id")), "reconcile_assignment")
        except Pause as exc:
            if isinstance(exc, _WritePause) or str(exc) == "reconcile_assignment":
                exc.request_stage = "assignment_request"
                exc.corrective_action = "Have the operator reconcile the outcome of the assignment request."
            raise
        receipt_reference = dict(task=tid, assignment=receipt["id"])
        await evidence.check_writer(writer, clock)
    except (Pause, KeyError, ValueError, TypeError, ArithmeticError, AttributeError) as exc:
        if not isinstance(exc, Pause):
            if not evidence._queue_causes and receipt_reference is None:
                raise
            exc = _ServerDataPause()
        elif isinstance(exc, _AccessPause):
            exc = evidence.pm_access_hold(_PM_DISPATCH_ACCESS_ACTION, task=evidence.task)
        if str(exc) == "refresh_selection":
            exc.corrective_action = "Refresh the queue and select again on a new poll before dispatch."
        if receipt_reference is not None:
            exc.assignment_receipt = receipt_reference
            exc.request_stage = "assignment_receipt"
            reconcile = "Reconcile the observed assignment receipt before any further dispatch."
            exc.corrective_action = " ".join(filter(None, (exc.corrective_action, reconcile)))
        # Current responses govern selection. Refresh diagnostics only when the poll stops.
        exc.queue_holds = evidence.finalize_queue_holds(writer, primary=exc)
        evidence.finalize_hold(exc, writer)
        raise exc from None
    finally:
        if evidence.pending_pm_contact:
            # This poll ended before confirming the pending contact.
            writer._set_pending_pm_contact(evidence.pending_pm_contact)
    result = {"action": "assigned", "task": tid, "version": command["expected_task_version"],
              "assignment": receipt["id"], "actor": receipt["actor_id"], "purpose": receipt["purpose"]}
    if queue_holds := evidence.finalize_queue_holds(writer):
        result["queue_holds"] = queue_holds
    return result


def add_arguments(commands):
    parser = commands.add_parser("coordinate", help="Run an enrolled PM writer on a scoped assignment queue")
    parser.add_argument("--instance-profile", required=True, type=Path)
    parser.add_argument("--expected-generation", required=True, type=int)
    parser.add_argument("--handover", action="store_true", help="Explicitly replace the specified current writer")
    parser.add_argument("--interval", type=int, default=60)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--report-reads", action="store_true",
                        help="Add the counts and times of each poll's reads to its printed line")


async def host(args):
    profile = _read(args.instance_profile.resolve())
    dispatch, config = profile["dispatch"], profile["coordinator"]
    scope = Scope(dispatch["project_id"], dispatch["iteration_id"], config["actor_id"], config["installation_id"])
    origin = profile["base_url"]
    require(_service_origin(origin) and 10 <= args.interval <= 300 and
            all({"plan", "execute", "verify"} <= set(profile[k]) for k in ("authorized_stages", "requested_stages")),
            "check_authorized_stages", "operator")
    secret = os.environ.get(profile["secret_refs"][config["secret_ref"]], "")
    tally = ReadTally() if args.report_reads else None
    async with httpx.AsyncClient(base_url=origin, trust_env=False, timeout=10) as client:
        writer = await activate(scope, Connection(client, secret, tally), args.expected_generation,
                                handover=args.handover)
        while True:
            stop = False
            if tally:
                tally.new_poll()
            try:
                result = await tick(writer)
            except (KeyError, ValueError, TypeError, ArithmeticError, AttributeError):
                result = {"action": "hold", "reason": "check_server_data", "owner": "operator"}
            except Pause as exc:
                stop = isinstance(exc, (_CapabilityReadPause, _PMCapabilityContractPause))
                result = {"action": "hold", "reason": str(exc), "owner": exc.owner}
                if not isinstance(exc, _ServerDataPause):
                    result.update(task=exc.task, last_contact=exc.contact, blocker_codes=exc.codes)
                if exc.corrective_action:
                    result["corrective_action"] = exc.corrective_action
                if exc.role_details:
                    result["role_details"] = exc.role_details
                if exc.routing_summary:
                    result["routing_summary"] = exc.routing_summary
                if exc.prior_team_details:
                    result["prior_team_details"] = exc.prior_team_details
                if exc.queue_holds:
                    result["queue_holds"] = exc.queue_holds
                if exc.request_stage:
                    result["request_stage"] = exc.request_stage
                if exc.assignment_receipt:
                    result["assignment_receipt"] = exc.assignment_receipt
            line = dict(result, project=scope.project, iteration=scope.iteration, pm=scope.pm,
                        host=scope.installation, generation=writer.generation, at=utcnow().isoformat())
            if tally:
                line["reads"] = tally.rows()
            print(json.dumps(line), flush=True)
            if args.once or stop or result.get("reason") in (
                "reconcile_write", "reconcile_assignment", "writer_changed", "check_access",
            ):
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
