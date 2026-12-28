"""Durable agent assignment, current-work, verification, and recovery services."""

from __future__ import annotations

from app.services.model_identity import matches_runtime_model
from app.services import retained_work
from app.utils.not_found import NotFoundError
from app.commands import PlanningConflict, atomic_command, commit_or_flush, current_command

import base64
import binascii
import hashlib
import json
import logging
import secrets
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any, Callable, Iterable, Optional

from sqlalchemy import and_, func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.agent import (
    AgentActor,
    AgentHarnessSession as AgentHarnessSessionRow,
    AgentIdempotencyRecord,
    AgentModelBinding,
    AgentRun,
    AgentTaskAssignment,
    TaskEvent,
)
from app.models.task import Task, TaskDependency, TaskStatus
from app.services.execution_planning_window import (
    LIVE_ASSIGNMENT_STATES, LIVE_RUN_STATE, assignment_matches, current_window, require_window_authority,
    task_context, window_authority_matches,
)
from app.services.live_attempt import live_attempt_matches, live_task_versions, only_observed_updates, require_observed_head
from app.models.iteration import Iteration
from app.models.project import Project, ProjectUpdateEntry
from app.models.team_member import TeamMember, TeamMemberProfile
from app.models.triage import TriageItem
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS, MAX_ITERATION_TREE_TASKS
from app.schemas.agent import (
    declared_harness,
    AgentMergeApprovalReceipt,
    AgentMergeClose,
    AgentMergeCloseResponse,
    AgentActorResponse,
    AgentActorRosterProfile,
    AgentActorUpdate,
    AgentActorRosterProfileSkill,
    AgentDiscoveryTriageCreate,
    AgentDiscoveryTriageResponse,
    AgentProjectUpdateCreate,
    AgentProjectUpdateResponse,
    AgentActorRosterItem,
    AgentActorWarning,
    AgentCollectionPageMetadata,
    AgentDependencyContext,
    AgentPaginationMetadata,
    AgentRecoveryListResponse,
    AgentReviewVerdict,
    AgentReviewVerdictResponse,
    AgentReworkHandoff,
    AgentReviewQueueResponse,
    AgentRecoveryItem,
    AgentActorDrain,
    AgentActorDrainResponse,
    AgentRetainedEstimate,
    AgentRetainedEstimateReceipt,
    AgentRecoveryRelease,
    AgentRecoveryReleaseResponse,
    AgentRecoveryRequeue,
    AgentRecoveryRequeueResponse,
    AgentReviewHarnessSessionResponse,
    AgentAssignmentActorSummary,
    AgentHarnessSession,
    MAX_ASSIGNMENT_HARNESS_SESSIONS,
    AgentAssignmentModelSummary,
    AgentAssignmentReadItem,
    AgentRunResponse,
    AgentTaskAssignmentCreate,
    AgentTaskAssignmentResponse,
    AgentTaskAssignmentUpdate,
    AgentTaskContextResponse,
    AgentWorkBegin,
    AgentWorkBeginResponse,
    AgentWorkDecisionResponse,
    AgentWorkItem,
    AgentWorkPaginationMetadata,
    AgentWorkRenew,
    AgentWorkSubmit,
    AgentWorkTerminal,
    AgentWorkTerminalResponse,
    ModelAwareAgentTaskAssignmentCreate,
    ModelAwareAgentTaskAssignmentUpdate,
    ModelAwareAgentWorkBegin,
)
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.admin_read import record_admin_read_grant
from app.services.team_eligibility import require_task_actor
from app.services.agent_service import (
    AGENT_PROFILE_IS_PERSON,
    AGENT_PROFILE_IS_PERSON_WARNING,
    PERSON_PROFILE_KIND,
    PM_HOLDS_WORK_EXECUTE,
    PM_HOLDS_WORK_EXECUTE_WARNING,
    AgentConflictError,
    AgentPermissionError,
    actor_has_scope,
    actor_scopes,
    holds_refused_execution_scope,
    refuse_person_profile_link,
    refuse_pm_work_execute,
    validate_idempotency_key,
)
from app.services.agent_routing_policy import (
    MODEL_FAILURE_CATEGORIES,
    ROUTING_DECISION_AUTHORITY,
    ROUTING_DECISION_LINEAGE_FIELDS,
    ROUTING_LINEAGE_AUTHORITY,
    ROUTING_POLICY_VERSION,
    canonical_routing_json_bytes,
    evaluate_actor_authorization,
    normalize_model_failure_category,
    validate_routing_packet_size,
)
from app.services.agent_routing_observability import (
    RoutingOperationalEvent,
    opaque_value_digest,
    record_routing_operational_event,
)
from app.services.agent_routing_rollout import (
    AgentRoutingRolloutError,
    AgentRoutingRolloutMode,
    AgentRoutingRolloutService,
    AgentRoutingTopologyReadinessStatus,
)
from app.services.agent_model_catalog_service import AgentModelCatalogService, assignment_binding_stale_reasons
from app.services.profile_merge_service import refuse_merged_profile
from app.services.review_provenance import (
    ReworkReadCache, actor_provenance, different_publisher_required, require_independent_profile,
    require_verifiable_candidate, rework_binding_identity, select_reviewer, supervised_rework_evidence,
)
from app.services.task_service import TaskService, TaskVersionConflictError
from app.services.project_service import ProjectService
from app.schemas.project import ProjectUpdateEntryCreate
from app.schemas.triage import TriageItemCreate
from app.services.triage_service import TriageService
from app.utils.github_links import GitHubLinkError, parse_github_url
from app.utils.time import as_utc, utc_now

if TYPE_CHECKING:
    from app.services.agent_team_setup_service import AgentTeamMembershipBoundary


AGENT_BUSY_POLL_SECONDS = 1
AGENT_IDLE_POLL_SECONDS = 5
AGENT_RETRY_MAX_SECONDS = 30


logger = logging.getLogger(__name__)


QUEUE_CLASS_RANK = {"rework": 0, "recovery": 1, "normal": 2}
REQUIRED_BRIEF_SECTIONS = (
    "goal",
    "context and sources",
    "scope",
    "out of scope",
    "acceptance criteria",
    "verification",
)
RECOVERY_LIFECYCLE_EVENT_TYPES = retained_work.LIFECYCLE
PENDING_RECOVERY_SIGNAL_TYPES = {
    "agent.work_began",
    "agent.work_recovery_required",
    "agent.recovery_requeued",
    "agent.recovery_released",
}
ROUTING_REVIEW_ORDER = {
    "none": 0,
    "standard": 1,
    "independent": 2,
    "specialist-independent": 3,
}


class AgentHeldWorkConflict(PlanningConflict):
    """A typed refusal that names the work an actor or task still holds."""

    def __init__(self, code: str, message: str, **context: Any):
        self.context = context
        super().__init__(code, message)

    def detail(self):
        return {**super().detail(), **self.context}


def _json_loads(value: Optional[str], fallback: Any) -> Any:
    try:
        return json.loads(value) if value else fallback
    except (json.JSONDecodeError, TypeError):
        return fallback


def parse_task_brief(description: Optional[str]) -> dict[str, str]:
    """Parse level-two Markdown sections from the portable task-brief template."""
    sections: dict[str, list[str]] = {}
    current: Optional[str] = None
    for raw_line in (description or "").splitlines():
        line = raw_line.rstrip()
        if line.startswith("## "):
            current = line[3:].strip().lower()
            sections.setdefault(current, [])
            continue
        if current is not None:
            sections[current].append(line)
    return {
        key: "\n".join(lines).strip()
        for key, lines in sections.items()
        if "\n".join(lines).strip()
    }


def encode_assignment_cursor(last_id: int) -> str:
    """Pack the last returned assignment id into an opaque cursor."""
    raw = json.dumps({"after_id": last_id}, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_assignment_cursor(cursor: str) -> int:
    """Read a cursor made by this listing; anything else is a validation error."""
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        value = json.loads(base64.urlsafe_b64decode(padded.encode()))
        if (
            isinstance(value, dict)
            and set(value) == {"after_id"}
            and type(value["after_id"]) is int
            and value["after_id"] >= 0
        ):
            return value["after_id"]
    except (ValueError, binascii.Error):
        pass
    raise ValueError("Invalid assignment cursor")


class AgentWorkService:
    """Coordinate PM dispatch and low-freedom worker lifecycle commands."""

    def __init__(
        self,
        db: AsyncSession,
        *,
        rollout_service: AgentRoutingRolloutService | None = None,
    ):
        self.db = db
        self.task_service = TaskService(db)
        self.rollout_service = rollout_service or AgentRoutingRolloutService()
        self._rollout_service_explicit = rollout_service is not None

    async def _resolve_rollout(
        self,
        actor: AgentActor,
        *,
        observed_boundaries: dict | None = None,
        project_id: int | None = None,
    ) -> AgentRoutingRolloutService:
        if self._rollout_service_explicit:
            return self.rollout_service
        if self.db is None:
            return self.rollout_service
        from app.services.agent_team_setup_service import AgentTeamSetupService

        setup = AgentTeamSetupService(self.db)
        readiness = await setup.routing_readiness(
            actor, project_id=project_id, observed_boundaries=observed_boundaries,
        )
        if (
            readiness.status
            == AgentRoutingTopologyReadinessStatus.UNAVAILABLE
        ):
            self.rollout_service = AgentRoutingRolloutService()
            return self.rollout_service
        self.rollout_service = AgentRoutingRolloutService(
            topology_readiness=readiness
        )
        return self.rollout_service

    async def _resolve_rework_mode(self, worker, *, project_id=None, observed_boundaries=None):
        """Evaluate handback policy from the worker's topology for each caller."""
        from app.authority import internal_authority

        with internal_authority(self.db):
            rollout = await self._resolve_rollout(worker, project_id=project_id, observed_boundaries=observed_boundaries)
        return rollout.status().effective_mode

    @staticmethod
    def _require_enforced_rollout(
        rollout_service: AgentRoutingRolloutService,
    ):
        """Require effective enforcement and return its bounded status."""

        try:
            return rollout_service.require_enforced_dispatch()
        except AgentRoutingRolloutError as exc:
            from app.services.agent_routing_service import (
                AgentRoutingConflictError,
            )

            status = exc.status
            raise AgentRoutingConflictError(
                exc.code,
                "Enforced model-aware dispatch is unavailable",
                configured_mode=status.configured_mode.value,
                effective_mode=status.effective_mode.value,
                blocker_codes=list(status.blocker_codes),
                topology_readiness=status.topology_readiness.as_dict(),
            ) from exc

    def _require_enforced_routing(self):
        """Preserve the explicit/static rollout guard for compatibility."""

        return self._require_enforced_rollout(self.rollout_service)

    async def _verification_rollout(
        self, actor: AgentActor, verifier_actor_id: int, project_id: int | None,
    ) -> tuple[AgentRoutingRolloutService, dict]:
        """Rollout for verification work, judged by the verifier's presence (not cached) with refusal detail."""

        if self._rollout_service_explicit or self.db is None:
            return self.rollout_service, {}
        from app.services.agent_team_setup_service import AgentTeamSetupService

        readiness, detail = await AgentTeamSetupService(self.db).readiness_gate(
            actor, verifier_actor_id=verifier_actor_id, project_id=project_id)
        if readiness.status == AgentRoutingTopologyReadinessStatus.UNAVAILABLE:
            return self.rollout_service, {}
        return AgentRoutingRolloutService(topology_readiness=readiness), detail

    async def _require_enforced_routing_for_actor(
        self, actor: AgentActor, *, verifier_actor_id: int | None = None, project_id: int | None = None,
    ):
        """Require enforcement using the actor's authoritative topology.

        Verification work passes its verifier, so only that verifier's presence is required.
        """

        if verifier_actor_id is None:
            return self._require_enforced_rollout(await self._resolve_rollout(actor, project_id=project_id))
        from app.services.agent_routing_service import AgentRoutingConflictError

        rollout, detail = await self._verification_rollout(actor, verifier_actor_id, project_id)
        try:
            return self._require_enforced_rollout(rollout)
        except AgentRoutingConflictError as exc:
            exc.context.update({k: v for k, v in detail.items() if k not in {"topology_key", "topology_revision"}})
            raise

    @staticmethod
    def _require_supervised_rollout(
        rollout_service: AgentRoutingRolloutService,
    ):
        """Permit legacy/supervised dispatch only while enforcement is inactive."""

        status = rollout_service.status()
        if status.effective_mode == AgentRoutingRolloutMode.ENFORCED:
            from app.services.agent_routing_service import (
                AgentRoutingConflictError,
            )

            raise AgentRoutingConflictError(
                "model_aware_assignment_required",
                "Effective enforced mode requires model-aware routing evidence",
                configured_mode=status.configured_mode.value,
                effective_mode=status.effective_mode.value,
            )
        return status

    def _require_supervised_routing(self):
        """Preserve the explicit/static rollout guard for compatibility."""

        return self._require_supervised_rollout(self.rollout_service)

    async def _require_supervised_routing_for_actor(
        self,
        actor: AgentActor,
        *,
        project_id: int | None = None,
    ):
        """Require supervised mode using the actor's authoritative topology."""

        return self._require_supervised_rollout(
            await self._resolve_rollout(actor, project_id=project_id)
        )

    async def _require_team_dispatch_member(
        self,
        principal: AgentActor,
        target_actor_id: int,
        *,
        project_id: int | None = None,
    ) -> AgentTeamMembershipBoundary | None:
        from app.services.agent_team_setup_service import AgentTeamSetupService

        return await AgentTeamSetupService(self.db).require_dispatch_member(
            principal,
            target_actor_id,
            project_id=project_id,
        )

    async def _team_boundary(
        self,
        principal: AgentActor,
        *,
        project_id: int | None = None,
    ) -> AgentTeamMembershipBoundary | None:
        """Return the caller's team boundary without requiring any member to be ready."""
        from app.services.agent_team_setup_service import AgentTeamSetupService

        return await AgentTeamSetupService(self.db).membership_boundary(principal.id, project_id=project_id)

    def _pm_decision(self, principal: AgentActor, project_id: int | None) -> dict | None:
        authority = self.db.info.get("authority")
        if authority is not None and authority.actor_id == principal.id and authority.pm_ownership is not None and not authority.operator:
            return authority.pm_ownership.evidence(principal.id, project_id)
        return None

    @staticmethod
    def _require_dispatch_owners(
        boundary: AgentTeamMembershipBoundary | None, actor_ids: Iterable[int],
    ) -> None:
        """Require every work owner to belong to the caller's team, ready or not.

        Readiness is required to receive work, never to lose it, so a stale or
        disabled member's work can still be cancelled or released.
        """
        if boundary is None:
            return
        outsiders = set(actor_ids) - (boundary.member_actor_ids | boundary.owner_actor_ids)
        if outsiders:
            from app.services.agent_team_setup_service import AgentTeamSetupConflictError

            raise AgentTeamSetupConflictError(
                "agent_team_actor_outside_topology",
                "Work owner is outside the caller's current topology",
                topology_key=boundary.topology_key,
                topology_revision=boundary.topology_revision,
                target_actor_id=min(outsiders),
            )

    def _advance_dispatch_queue(
        self,
        principal: AgentActor,
        actor: AgentActor,
        boundary: AgentTeamMembershipBoundary | None,
        *,
        scope: str = "assignments:write",
        project_id: int | None = None,
    ) -> None:
        """Advance a locked team queue on behalf of its controller."""
        self._require_dispatch_owners(boundary, [actor.id])
        if boundary is not None and boundary.responsible_pm(project_id) == principal.id:
            command = current_command(self.db)
            assert command is not None
            command.dispatch_queue_revisions[(principal.id, actor.id, actor.queue_revision + 1)] = scope
        actor.queue_revision += 1

    @staticmethod
    def _audited_command_request(
        data: Any,
        *,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
        exclude_unset: bool = False,
    ) -> tuple[AgentPlanningCommandContext, dict[str, Any]]:
        """Validate PM audit metadata and bind it into the exact request hash."""
        command = AgentPlanningCommandContext(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        )
        payload = data.model_dump(mode="json", exclude_unset=exclude_unset)
        # Preserve receipts created before these optional observations existed.
        for field in ("review_binding_id", "observed_model", "reviewed_candidate_digest"):
            if payload.get(field) is None:
                payload.pop(field, None)
        if payload.get("return_for_evidence") is False:
            payload.pop("return_for_evidence")
        return command, {
            "command": {
                "rationale": command.rationale,
                "correlation_id": command.correlation_id,
            },
            "payload": payload,
        }

    @staticmethod
    def _require_any_scope(actor: AgentActor, *scopes: str) -> None:
        if not any(actor_has_scope(actor, scope) for scope in scopes):
            raise AgentPermissionError(
                f"Missing required scope; expected one of: {', '.join(scopes)}"
            )

    @staticmethod
    def actor_response(actor: AgentActor) -> AgentActorResponse:
        return AgentActorResponse(
            id=actor.id,
            name=actor.name,
            display_name=actor.display_name,
            scopes=actor_scopes(actor),
            enabled=actor.enabled,
            lifecycle_state=actor.lifecycle_state or (
                "active" if actor.enabled else "disabled"
            ),
            role=actor.role,
            profile_id=actor.profile_id,
            work_policy=actor.work_policy or "assigned_only",
            max_parallel_work=actor.max_parallel_work or 1,
            queue_revision=actor.queue_revision or 1,
            created_at=actor.created_at,
            last_seen_at=actor.last_seen_at,
        )

    @staticmethod
    def assignment_response(
        assignment: AgentTaskAssignment,
        *,
        model_binding: AgentModelBinding | None = None,
        binding_loaded: bool = False,
        harness_sessions: list[AgentHarnessSession] | None = None,
    ) -> AgentTaskAssignmentResponse:
        binding_status = "not_selected"
        binding_stale_reasons: list[str] = []
        if assignment.model_binding_id is not None:
            binding_status = "unresolved"
            if binding_loaded:
                binding_stale_reasons = assignment_binding_stale_reasons(assignment, model_binding)
                binding_status = (
                    "stale" if binding_stale_reasons else "current"
                )
        return AgentTaskAssignmentResponse(
            harness=harness_sessions[0] if harness_sessions else None,
            harness_sessions=list(harness_sessions) if harness_sessions is not None else None,
            review_selection=assignment.review_selection,
            id=assignment.id,
            task_id=assignment.task_id,
            actor_id=assignment.actor_id,
            team_member_id=assignment.team_member_id,
            purpose=assignment.purpose,
            queue_class=assignment.queue_class,
            state=assignment.state,
            queue_rank=assignment.queue_rank,
            not_before=assignment.not_before,
            assigned_by_actor_id=assignment.assigned_by_actor_id,
            reviewer_profile_id=assignment.reviewer_profile_id,
            task_version=assignment.task_version,
            model_binding_id=assignment.model_binding_id,
            model_binding_revision=assignment.model_binding_revision,
            model_binding_status=binding_status,
            model_binding_stale_reasons=binding_stale_reasons,
            routing_snapshot=_json_loads(assignment.routing_snapshot, {}),
            reason=assignment.reason,
            created_at=assignment.created_at,
            updated_at=assignment.updated_at,
        )

    @staticmethod
    def _serialize_routing_snapshot(snapshot: dict[str, Any]) -> str:
        """Use the same bounded canonical encoding validated by the schema."""

        return canonical_routing_json_bytes(snapshot).decode("utf-8")

    @staticmethod
    def _routing_snapshot(assignment: AgentTaskAssignment) -> dict[str, Any]:
        snapshot = _json_loads(assignment.routing_snapshot, {})
        return snapshot if isinstance(snapshot, dict) else {}

    async def _record_routing_selection(
        self,
        *,
        assignment: AgentTaskAssignment,
        routing_validation: Any,
        principal: AgentActor,
        correlation_id: str,
        idempotency_key: str,
    ) -> None:
        """Stage bounded selection and governed escalation evidence."""

        snapshot = routing_validation.snapshot.model_dump(mode="json")
        await record_routing_operational_event(
            self.db,
            event=RoutingOperationalEvent.ASSIGNMENT_SELECTED,
            task_id=assignment.task_id,
            actor_id=principal.id if principal.id > 0 else None,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            values={
                "task_version": snapshot["task_version"],
                "policy_version": snapshot["policy_version"],
                "rollout_mode": (
                    self.rollout_service.status().effective_mode.value
                ),
                "assessment_id": snapshot["assessment_id"],
                "assessment_task_version": snapshot[
                    "assessment_task_version"
                ],
                "assignment_id": assignment.id,
                "actor_id": snapshot["actor_id"],
                "model_binding_id": snapshot["model_binding_id"],
                "model_binding_revision": snapshot[
                    "model_binding_revision"
                ],
                "model_catalog_id": snapshot["model_catalog_id"],
                "model_catalog_revision": snapshot[
                    "model_catalog_revision"
                ],
                "routing_preview_id": snapshot["routing_preview_id"],
                "routing_preview_digest": snapshot[
                    "routing_preview_digest"
                ],
                "reason_codes": snapshot["selection_reason_codes"],
                "purpose": snapshot["purpose"],
                "review_mode": snapshot["review_mode"],
            },
        )
        prior_lineage = snapshot.get("prior_lineage")
        tier_change = (
            prior_lineage.get("model_tier_change")
            if isinstance(prior_lineage, dict)
            else None
        )
        if not isinstance(tier_change, dict) or tier_change.get("applied") is not True:
            return
        cause = prior_lineage.get("cause")
        failure_category = (
            cause.get("category") if isinstance(cause, dict) else None
        )
        failure_category = normalize_model_failure_category(
            failure_category
        )
        await record_routing_operational_event(
            self.db,
            event=RoutingOperationalEvent.TIER_ESCALATED,
            task_id=assignment.task_id,
            actor_id=principal.id if principal.id > 0 else None,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            values={
                "task_version": snapshot["task_version"],
                "policy_version": snapshot["policy_version"],
                "assignment_id": assignment.id,
                "actor_id": snapshot["actor_id"],
                "model_binding_id": snapshot["model_binding_id"],
                "model_binding_revision": snapshot[
                    "model_binding_revision"
                ],
                "model_catalog_id": snapshot["model_catalog_id"],
                "model_catalog_revision": snapshot[
                    "model_catalog_revision"
                ],
                "failure_category": failure_category,
                "previous_reasoning_tier": tier_change.get(
                    "previous_reasoning_tier"
                ),
                "selected_reasoning_tier": tier_change.get(
                    "selected_reasoning_tier"
                ),
                "previous_context_tier": tier_change.get(
                    "previous_context_tier"
                ),
                "selected_context_tier": tier_change.get(
                    "selected_context_tier"
                ),
                "reason_codes": ["governed_model_failure_escalation"],
            },
        )

    async def _record_routing_stale_conflict(
        self,
        *,
        task: Task,
        principal: AgentActor,
        data: Any,
        conflict: Any,
        assignment_id: int | None = None,
        correlation_id: str | None = None,
    ) -> None:
        """Durably record a failed selection attempt without mutating work state."""

        await record_routing_operational_event(
            self.db,
            event=RoutingOperationalEvent.STALE_CONFLICT,
            task_id=task.id,
            actor_id=principal.id if principal.id > 0 else None,
            correlation_id=correlation_id,
            values={
                "task_version": task.version,
                "policy_version": ROUTING_POLICY_VERSION,
                "rollout_mode": (
                    self.rollout_service.status().effective_mode.value
                ),
                "assessment_id": getattr(data, "assessment_id", None),
                "assignment_id": assignment_id,
                "actor_id": getattr(data, "actor_id", None),
                "model_binding_id": getattr(
                    data,
                    "model_binding_id",
                    None,
                ),
                "model_binding_revision": getattr(
                    data,
                    "model_binding_revision",
                    None,
                ),
                "routing_preview_id": getattr(
                    data,
                    "routing_preview_id",
                    None,
                ),
                "conflict_code": conflict.code,
                "reason_codes": [conflict.code],
            },
            commit=True,
        )

    @classmethod
    def _selection_pending(cls, assignment: AgentTaskAssignment) -> bool:
        return cls._routing_snapshot(assignment).get("selection_pending") is True

    @classmethod
    def _supervised_recovery(cls, assignment: AgentTaskAssignment) -> bool:
        snapshot = cls._routing_snapshot(assignment)
        return (
            assignment.queue_class == "recovery"
            and assignment.model_binding_id is None
            and snapshot.get("schema_version") == "routing-lineage-snapshot-v1"
            and snapshot.get("authority") == ROUTING_LINEAGE_AUTHORITY
            and snapshot.get("supervised_actor_id") == assignment.actor_id
        )

    async def _supervised_rework_ids(self, task_id, task_assignments) -> set[int]:
        """Find server-issued legacy handbacks and runs with strict handback provenance."""
        reworks = {item.id: item.actor_id for item in task_assignments
                   if item.queue_class == "rework" and item.model_binding_id is None}
        if not reworks:
            return set()
        rows = await self.db.execute(select(AgentRun.assignment_id, AgentRun.actor_id, AgentRun.execution_provenance).where(
            AgentRun.task_id == task_id, AgentRun.assignment_id.in_(list(reworks))))
        issued = {item.id for item in task_assignments if item.id in reworks and self._legacy_rework_issued(item)}
        return issued | {assignment_id for assignment_id, actor_id, provenance in rows
                if actor_id == reworks[assignment_id] and isinstance(provenance, dict)
                and isinstance(provenance.get("supervised_rework"), dict)
                and provenance["supervised_rework"].get("rework_assignment_id") == assignment_id}

    @classmethod
    def _legacy_rework_issued(cls, assignment):
        lineage = cls._routing_snapshot(assignment)
        return (assignment.queue_class == "rework" and assignment.model_binding_id is None
                and lineage.get("schema_version") == "routing-lineage-snapshot-v1"
                and lineage.get("authority") == ROUTING_LINEAGE_AUTHORITY
                and lineage.get("supervised_actor_id") == assignment.actor_id)

    @classmethod
    def _shadow_recovery_refusal(cls, principal, boundary, target, task_assignments, reviewer_ids, supervised_reworks, *, project_id):
        """Name the first condition that keeps a shadow recovery from being supervised."""
        # Unlike off, shadow refuses these cases: a shadow supervised recovery can later authenticate strict handback evidence.
        if boundary is None or boundary.responsible_pm(project_id) != principal.id:
            return {"condition": "primary_pm_required",
                    "message": "Only the responsible PM can issue a supervised recovery while routing is in shadow mode"}
        routed = sorted(item.id for item in task_assignments
                        if cls._is_model_aware_assignment(item) and not cls._supervised_recovery(item)
                        and item.id not in supervised_reworks)
        if routed:
            return {"condition": "model_aware_history",
                    "message": "Earlier model-aware assignments need a fresh model-aware selection, "
                               "which requires enforced routing",
                    "model_aware_assignment_ids": routed}
        if len(reviewer_ids) > 1:
            return {"condition": "reviewer_profile_ambiguous",
                    "message": "Earlier assignments name several reviewer profiles, so no single review floor applies",
                    "reviewer_profile_ids": sorted(reviewer_ids)}
        if target.profile_id in reviewer_ids:
            return {"condition": "reviewer_profile_not_independent",
                    "message": "The recovery actor's profile is the recorded reviewer profile",
                    "reviewer_profile_ids": sorted(reviewer_ids)}
        return None

    @staticmethod
    def _show_rework(assignment_view, actor_id, evidence):
        """Project the effective handback without rewriting the issued assignment."""
        if (assignment_view is None or not isinstance(evidence, dict) or evidence.get("rework_assignment_id") != assignment_view.id
                or not isinstance(evidence.get("review_floor"), dict) or not evidence.get("reviewer_profile_id")):
            return
        assignment_view.reviewer_profile_id = evidence["reviewer_profile_id"]
        assignment_view.routing_snapshot = {
            **assignment_view.routing_snapshot,
            "supervised_actor_id": actor_id,
            "supervised_rework": evidence,
            "review_floor": evidence["review_floor"],
        }

    @classmethod
    def _execution_assignment_view(cls, assignment, run, **binding_options):
        view = cls.assignment_response(assignment, **binding_options)
        if (run is not None and assignment.queue_class == "rework" and run.assignment_id == assignment.id
                and run.task_id == assignment.task_id and run.actor_id == assignment.actor_id):
            cls._show_rework(view, assignment.actor_id, (run.execution_provenance or {}).get("supervised_rework"))
        return view

    async def _supervised_handoff(self, task, assignment, worker, mode, cache, *, lock=False):
        """Decide whether pending lineage may begin as supervised legacy work."""
        # A supervised recovery is executable whenever enforcement is inactive;
        # enforced mode always requires a fresh model-aware selection.
        if worker is None or mode == AgentRoutingRolloutMode.ENFORCED:
            return False, None
        if assignment.queue_class == "recovery":
            return self._supervised_recovery(assignment), None
        if assignment.queue_class != "rework":
            return False, None
        lineage = self._routing_snapshot(assignment)
        if (self._legacy_rework_issued(assignment)
                and assignment_matches(task, assignment)
                and assignment.team_member_id == task.assignee_id
                and not await different_publisher_required(self.db, task.project_id, lock=lock)):
            from app.services.agent_team_setup_service import AgentTeamSetupService

            if lock or worker.id not in cache.teams:
                cache.teams[worker.id] = await AgentTeamSetupService(self.db).membership_boundary(worker.id)
            team = cache.teams[worker.id]
            return team is None or worker.id in team.runtime_ready_actor_ids, None
        key = (assignment.id, task.version, worker.id)
        if lock or key not in cache.assignments:
            cache.assignments[key] = await supervised_rework_evidence(
                self.db, task, assignment, worker, lineage, lock=lock, cache=cache,
            )
        evidence = cache.assignments[key]
        return evidence is not None, evidence

    @classmethod
    def _is_model_aware_assignment(
        cls,
        assignment: AgentTaskAssignment,
    ) -> bool:
        snapshot = cls._routing_snapshot(assignment)
        return bool(
            assignment.model_binding_id is not None
            or snapshot.get("schema_version")
            in {
                "routing-decision-snapshot-v1",
                "routing-lineage-snapshot-v1",
            }
        )

    @staticmethod
    def _failure_category(evidence: Any) -> str:
        """Recognize only explicit governed model-failure evidence."""

        if not isinstance(evidence, dict):
            return "non_model_or_unclassified"
        candidates = (
            evidence.get("routing_failure_category"),
            evidence.get("failure_category"),
            evidence.get("category"),
        )
        nested = evidence.get("model_failure")
        if isinstance(nested, dict):
            candidates += (nested.get("category"),)
        for candidate in candidates:
            normalized = normalize_model_failure_category(candidate)
            if normalized in MODEL_FAILURE_CATEGORIES:
                return normalized
        return normalize_model_failure_category(None)

    @classmethod
    def _routing_lineage_snapshot(
        cls,
        *,
        task: Task,
        source_assignments: Iterable[AgentTaskAssignment],
        transition: str,
        provisional_actor_id: int,
        reason: str,
        evidence: Any = None,
    ) -> dict[str, Any]:
        """Build bounded pending-selection evidence without copying opaque payloads."""

        decisions: list[dict[str, Any]] = []
        reviewer_profile_ids: set[int] = set()
        review_mode = "none"
        policy_version = ROUTING_POLICY_VERSION
        ordered_sources = sorted(
            source_assignments,
            key=lambda item: (item.updated_at, item.id),
            reverse=True,
        )[:20]
        for source in ordered_sources:
            if source.reviewer_profile_id is not None:
                reviewer_profile_ids.add(source.reviewer_profile_id)
            snapshot = cls._routing_snapshot(source)
            if (
                snapshot.get("schema_version")
                != "routing-decision-snapshot-v1"
                or snapshot.get("authority") != ROUTING_DECISION_AUTHORITY
            ):
                continue
            candidate_review_mode = str(snapshot.get("review_mode") or "none")
            if ROUTING_REVIEW_ORDER.get(candidate_review_mode, -1) > (
                ROUTING_REVIEW_ORDER[review_mode]
            ):
                review_mode = candidate_review_mode
            snapshot_reviewer_id = snapshot.get("reviewer_profile_id")
            if isinstance(snapshot_reviewer_id, int):
                reviewer_profile_ids.add(snapshot_reviewer_id)
            decision = {
                field: snapshot[field]
                for field in ROUTING_DECISION_LINEAGE_FIELDS
                if field in snapshot
            }
            eligible_summaries = list(
                decision.get("eligible_candidate_summaries") or []
            )
            exclusion_summaries = list(
                decision.get("exclusion_summaries") or []
            )
            decision["eligible_candidate_summaries"] = eligible_summaries[:5]
            decision["exclusion_summaries"] = exclusion_summaries[:10]
            decision["eligible_candidates_omitted"] = int(
                decision.get("eligible_candidates_omitted") or 0
            ) + max(len(eligible_summaries) - 5, 0)
            decision["exclusions_omitted"] = int(
                decision.get("exclusions_omitted") or 0
            ) + max(len(exclusion_summaries) - 10, 0)
            decision["source_assignment_id"] = source.id
            decision["snapshot_sha256"] = hashlib.sha256(
                canonical_routing_json_bytes(snapshot)
            ).hexdigest()
            decisions.append(decision)
            if len(decisions) == 4:
                break
        category = cls._failure_category(evidence)
        snapshot = {
            "schema_version": "routing-lineage-snapshot-v1",
            "authority": ROUTING_LINEAGE_AUTHORITY,
            "policy_version": policy_version,
            "selection_pending": True,
            "task_id": task.id,
            "task_version": task.version,
            "purpose": "execution",
            "queue_class": transition,
            "provisional_actor_id": provisional_actor_id,
            "source_assignment_ids": [item.id for item in ordered_sources],
            "prior_decisions": decisions,
            "review_floor": {
                "review_mode": review_mode,
                "reviewer_profile_ids": sorted(reviewer_profile_ids),
                "independence_must_be_revalidated": (
                    ROUTING_REVIEW_ORDER[review_mode]
                    >= ROUTING_REVIEW_ORDER["independent"]
                ),
            },
            "cause": {
                "category": category,
                "reason": reason[:2_000],
            },
            "model_tier_change": {
                "eligible": category in MODEL_FAILURE_CATEGORIES,
                "applied": False,
                "reason": (
                    "fresh_selection_required"
                    if category in MODEL_FAILURE_CATEGORIES
                    else "non_model_failure_no_escalation"
                ),
            },
        }
        validate_routing_packet_size(snapshot, label="Routing lineage snapshot")
        return snapshot

    @staticmethod
    def run_response(run: AgentRun, harness_sessions: list[tuple[str, str]] | None = None) -> AgentRunResponse:
        """A run; ``harness_sessions`` are its declared sessions, when the caller read them."""
        declared = None if harness_sessions is None else [
            AgentHarnessSession.model_construct(kind=kind, session_id=session_id)
            for kind, session_id in harness_sessions
        ]
        return AgentRunResponse(
            harness=declared[0] if declared else None,
            harness_sessions=declared,
            execution_provenance=run.execution_provenance,
            id=run.id,
            task_id=run.task_id,
            actor_id=run.actor_id,
            assignment_id=run.assignment_id,
            claim_generation=run.claim_generation,
            status=run.status,
            trace_id=run.trace_id,
            model_binding_id=run.model_binding_id,
            model_binding_revision=run.model_binding_revision,
            configured_model_alias=run.configured_model_alias,
            resolved_model_id=run.resolved_model_id,
            model_trust_state=run.model_trust_state,
            model_match_basis=run.model_match_basis,
            model=run.model,
            tool_name=run.tool_name,
            metadata=_json_loads(run.run_metadata, {}),
            artifact_links=_json_loads(run.artifact_links, []),
            commit_url=run.commit_url,
            pr_url=run.pr_url,
            summary=run.summary,
            error=run.error,
            started_at=run.started_at,
            ended_at=run.ended_at,
            heartbeat_at=run.heartbeat_at,
        )

    @staticmethod
    def _profile_roster_response(
        profile: TeamMemberProfile,
    ) -> AgentActorRosterProfile:
        skills = [
            AgentActorRosterProfileSkill(
                id=skill.id,
                skill_key=skill.skill_key,
                skill_name=skill.skill_name,
                category=skill.category,
                level=skill.level,
                interest=skill.interest,
                is_weakness=skill.is_weakness,
                updated_at=skill.updated_at,
            )
            for skill in sorted(
                profile.skills,
                key=lambda item: (item.skill_key, item.id),
            )
        ]
        revision_payload = {
            "profile_id": profile.id,
            "updated_at": profile.updated_at.isoformat(),
            "automation_enabled": profile.automation_enabled,
            "profile_kind": profile.profile_kind,
            "assignment_modes": sorted(profile.assignment_modes or []),
            "skills": [
                {
                    "id": skill.id,
                    "key": skill.skill_key,
                    "level": skill.level,
                    "interest": skill.interest,
                    "weakness": skill.is_weakness,
                    "updated_at": skill.updated_at.isoformat(),
                }
                for skill in skills
            ],
        }
        digest = hashlib.sha256(
            json.dumps(
                revision_payload,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()[:24]
        revision = f"p{profile.id}-{digest}"
        return AgentActorRosterProfile(
            id=profile.id,
            revision=revision,
            display_name=profile.display_name,
            automation_enabled=profile.automation_enabled,
            profile_kind=profile.profile_kind,
            assignment_modes=sorted(profile.assignment_modes or []),
            skills=skills,
            updated_at=profile.updated_at,
        )

    async def list_actor_roster(
        self,
        actor: AgentActor,
        *,
        include_disabled: bool = False,
        directory_only: bool = False,
    ) -> list[AgentActorRosterItem]:
        """Return bounded exact-actor/profile/binding evidence without key material."""
        self._require_any_scope(
            actor,
            "assignments:read",
            "assignments:write",
            "planning:read",
        )
        query = (
            select(AgentActor)
            .options(
                selectinload(AgentActor.profile).selectinload(
                    TeamMemberProfile.skills
                ),
                selectinload(AgentActor.model_bindings).selectinload(
                    AgentModelBinding.model_catalog
                ),
            )
            .order_by(AgentActor.display_name, AgentActor.id)
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        if directory_only:
            query = query.where(~AgentActor.directory_archived)
        if not include_disabled:
            query = query.where(
                AgentActor.enabled.is_(True),
                AgentActor.lifecycle_state == "active",
            )
        from app.services.agent_team_setup_service import AgentTeamSetupService

        boundary = await AgentTeamSetupService(self.db).membership_boundary(
            actor.id
        )
        if boundary is not None:
            allowed_actor_ids = (
                boundary.member_actor_ids
                if include_disabled
                else boundary.runtime_ready_actor_ids
            )
            query = query.where(AgentActor.id.in_(allowed_actor_ids))
        result = await self.db.execute(query)
        actors = list(result.scalars().all())
        if len(actors) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "agent actor roster",
                MAX_BOUNDED_LIST_ITEMS,
            )
        actor_ids = [item.id for item in actors]
        assignment_counts: dict[tuple[int, str], int] = {}
        running_counts: dict[int, int] = {}
        if actor_ids:
            from app.services.review_workload import workload_counts

            assignment_rows = await workload_counts(
                self.db, actor_ids, reviewer_actor_ids=[item.id for item in actors if item.role == "verifier"],
            )
            assignment_counts = {
                (actor_id, state): int(count)
                for actor_id, state, count in assignment_rows
            }
            running_rows = (
                await self.db.execute(
                    select(AgentRun.actor_id, func.count(AgentRun.id))
                    .where(
                        AgentRun.actor_id.in_(actor_ids),
                        AgentRun.status == LIVE_RUN_STATE,
                    )
                    .group_by(AgentRun.actor_id)
                )
            ).all()
            running_counts = {
                actor_id: int(count) for actor_id, count in running_rows
            }
        from app.project_access import actor_project_access

        project_access = await actor_project_access(self.db, actor_ids)
        roster: list[AgentActorRosterItem] = []
        model_catalog_service = AgentModelCatalogService(self.db)
        for item in actors:
            profile = (
                self._profile_roster_response(item.profile)
                if item.profile is not None
                else None
            )
            # An actor waiting to be connected (created disabled, onboarding) carries
            # its bindings too, so a reader sees the model it will run without a
            # second read. A plainly disabled actor carries none. Every reader of
            # this roster gets the same secret-free binding projection: catalog
            # metadata (key, provider, alias, tiers, tags) and revisions, never a
            # credential or provider secret.
            carries_bindings = item.enabled or item.lifecycle_state == "onboarding"
            eligible_bindings = [
                model_catalog_service.binding_response(binding)
                for binding in sorted(
                    item.model_bindings,
                    key=lambda binding: (
                        not binding.is_default,
                        binding.id,
                    ),
                )
                if carries_bindings and binding.selectable
            ]
            roster.append(
                AgentActorRosterItem(
                    **self.actor_response(item).model_dump(),
                    actor_revision=item.queue_revision,
                    directory_archived=item.directory_archived,
                    profile_revision=profile.revision if profile else None,
                    profile=profile,
                    eligible_model_bindings=eligible_bindings,
                    queued_assignments=assignment_counts.get((item.id, "queued"), 0),
                    accepted_assignments=assignment_counts.get((item.id, "accepted"), 0),
                    running_runs=running_counts.get(item.id, 0),
                    roster_scope="team" if boundary is not None else "workspace",
                    topology_key=(
                        boundary.topology_key if boundary is not None else None
                    ),
                    topology_revision=(
                        boundary.topology_revision
                        if boundary is not None
                        else None
                    ),
                    project_access=project_access[item.id],
                    warnings=[
                        *(
                            [AgentActorWarning(code=AGENT_PROFILE_IS_PERSON, message=AGENT_PROFILE_IS_PERSON_WARNING)]
                            if item.profile is not None and item.profile.profile_kind == PERSON_PROFILE_KIND
                            else []
                        ),
                        *(
                            [AgentActorWarning(code=PM_HOLDS_WORK_EXECUTE, message=PM_HOLDS_WORK_EXECUTE_WARNING)]
                            if holds_refused_execution_scope(item.role, actor_scopes(item))
                            else []
                        ),
                    ],
                )
            )
        return roster

    async def _assignment_count(self, actor_id: int, state: str) -> int:
        result = await self.db.execute(
            select(func.count(AgentTaskAssignment.id)).where(
                AgentTaskAssignment.actor_id == actor_id,
                AgentTaskAssignment.state == state,
            )
        )
        return int(result.scalar_one())

    async def _assignment_lock_hint(
        self, assignment_id: int
    ) -> Optional[tuple[int, int]]:
        """Read immutable lock-routing keys before taking canonical row locks.

        Mutating commands must not lock an assignment merely to discover its task:
        doing so would invert the shared Task -> Actor -> Assignment -> Run order.
        The task lock serializes every supported assignment mutation, after which
        callers lock and revalidate the assignment row.
        """
        result = await self.db.execute(
            select(
                AgentTaskAssignment.task_id,
                AgentTaskAssignment.actor_id,
            ).where(AgentTaskAssignment.id == assignment_id)
        )
        row = result.one_or_none()
        if row is None:
            return None
        return int(row.task_id), int(row.actor_id)

    async def _lock_task(self, task_id: int) -> Optional[Task]:
        """Lock a task first and then load its complete response relationships.

        ``FOR NO KEY UPDATE`` excludes every change of the task and every other work command. It lets a new row
        name the task: a run command adds one while it holds the run that this command waits for.
        """
        await self.task_service._lock_task_scope(task_id)
        result = await self.db.execute(
            select(Task.id).where(Task.id == task_id).with_for_update(key_share=True)
        )
        if result.scalar_one_or_none() is None:
            return None
        return await self.task_service.get_by_id(task_id)

    async def _lock_actors(self, actor_ids: Iterable[int]) -> dict[int, AgentActor]:
        """Lock actor rows in primary-key order, refreshing identity-map state.

        Not ``FOR UPDATE``, so that a run event can still name its actor; see ``_lock_task``.
        """
        ordered_ids = sorted({int(actor_id) for actor_id in actor_ids})
        if not ordered_ids:
            return {}
        result = await self.db.execute(
            select(AgentActor)
            .where(AgentActor.id.in_(ordered_ids))
            .order_by(AgentActor.id)
            .with_for_update(key_share=True)
            .execution_options(populate_existing=True)
        )
        return {item.id: item for item in result.scalars().all()}

    async def _lock_task_assignments(
        self,
        task_id: int,
        *,
        states: Optional[Iterable[str]] = None,
    ) -> list[AgentTaskAssignment]:
        """Lock a task's selected assignment rows in primary-key order."""
        query = select(AgentTaskAssignment).where(
            AgentTaskAssignment.task_id == task_id
        )
        if states is not None:
            query = query.where(AgentTaskAssignment.state.in_(tuple(states)))
        result = await self.db.execute(
            query.order_by(AgentTaskAssignment.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return list(result.scalars().all())

    async def _lock_task_runs(
        self,
        task_id: int,
        *,
        run_ids: Optional[Iterable[int]] = None,
        status: Optional[str] = None,
    ) -> list[AgentRun]:
        """Lock selected run rows last and in primary-key order."""
        query = select(AgentRun).where(AgentRun.task_id == task_id)
        if run_ids is not None:
            ordered_ids = sorted({int(run_id) for run_id in run_ids})
            if not ordered_ids:
                return []
            query = query.where(AgentRun.id.in_(ordered_ids))
        if status is not None:
            query = query.where(AgentRun.status == status)
        result = await self.db.execute(
            query.order_by(AgentRun.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return list(result.scalars().all())

    async def _latest_recovery_event(self, task_id: int) -> TaskEvent | None:
        """Return the latest event that can establish recovery ownership."""
        result = await self.db.execute(
            select(TaskEvent)
            .where(
                TaskEvent.task_id == task_id,
                TaskEvent.event_type.in_(RECOVERY_LIFECYCLE_EVENT_TYPES),
            )
            .order_by(TaskEvent.created_at.desc(), TaskEvent.id.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def latest_recovery_events(self, task_ids: list[int]) -> dict[int, TaskEvent]:
        """Load the latest recovery lifecycle event for each selected task."""
        return await retained_work.latest_events(self.db, task_ids, RECOVERY_LIFECYCLE_EVENT_TYPES)

    async def recovery_signal(
        self,
        task: Task,
        event: TaskEvent | None,
        *,
        queued: list[AgentTaskAssignment],
        now: datetime,
        read: ReworkReadCache,
    ) -> tuple[bool, AgentReworkHandoff | None]:
        """Interpret the latest lifecycle event after execution has released ownership."""
        if event is None:
            return False, None
        if event.event_type in PENDING_RECOVERY_SIGNAL_TYPES:
            return True, None
        if event.event_type == "agent.verification_verdict" and task.status == TaskStatus.ACTIVE.value:
            verdict = _json_loads(event.payload, {})
            if isinstance(verdict, dict) and verdict.get("verdict") == "reject":
                return False, await self._rework_recovery(task, queued, verdict, now, read)
        return False, None

    @staticmethod
    def _validate_assignment_actor(actor: AgentActor, purpose: str) -> None:
        """Require authority before separate profile/model compatibility evidence."""

        if (actor.lifecycle_state or "active") != "active":
            raise ValueError("Assignment actor is not runtime active")
        decision = evaluate_actor_authorization(
            intent=purpose,
            enabled=actor.enabled,
            role=actor.role,
            scopes=actor_scopes(actor),
        )
        if decision.authorized:
            return
        raise ValueError(
            "Assignment actor is not authorized: "
            + ", ".join(decision.authority_blocker_codes)
        )

    async def _rework_worker_blocker(self, worker: AgentActor | None, project_id: int | None) -> str | None:
        if worker is None:
            return "assignment_actor_ineligible"
        from app.services.operating_teams import resolve_project_team
        from app.services.team_eligibility import project_actors
        scope = await resolve_project_team(self.db, project_id)
        allowed = await project_actors(self.db, project_id, scope)
        if allowed is not None and worker.id not in allowed:
            return "rework_worker_project_execution_denied"
        try:
            self._validate_assignment_actor(worker, "execution")
        except ValueError:
            return "assignment_actor_ineligible"

        from app.authority import internal_authority
        from app.config import get_settings
        from app.models.identity import Principal
        from app.services.identity_service import IdentityService

        if get_settings().workchord_auth_mode == "managed":
            # Read the worker's grants under either caller without provisioning an identity.
            with self.db.no_autoflush, internal_authority(self.db):
                principal = await self.db.scalar(select(Principal).where(
                    Principal.agent_actor_id == worker.id, Principal.enabled.is_(True),
                ))
                if principal is not None:
                    authority = await IdentityService(self.db).context(principal, actor=worker)
                    if authority.allows(project_id, "execute"):
                        return None
            return "rework_worker_project_execution_denied"
        return None

    async def _validate_assignment_context(
        self,
        task: Task,
        *,
        team_member_id: Optional[int],
        reviewer_profile_id: Optional[int],
    ) -> None:
        """Validate optional capacity and reviewer references against live records."""
        if team_member_id is not None:
            member = await self.db.get(TeamMember, team_member_id)
            if member is None or member.iteration_id != task.iteration_id:
                raise ValueError(
                    "Assignment team member must belong to the task iteration"
                )
            if task.assignee_id is not None and task.assignee_id != team_member_id:
                raise ValueError(
                    "Assignment team member must match the task capacity owner"
                )
        if reviewer_profile_id is not None:
            reviewer = await self.db.get(TeamMemberProfile, reviewer_profile_id)
            if reviewer is None:
                raise NotFoundError("Reviewer profile not found")
            refuse_merged_profile(reviewer)

    async def list_assignments(
        self,
        principal: AgentActor,
        *,
        task_id: Optional[int] = None,
        actor_id: Optional[int] = None,
        purpose: Optional[str] = None,
        state: Optional[str] = None,
        limit: int = 200,
        after_id: Optional[int] = None,
    ) -> list[AgentTaskAssignmentResponse]:
        """Return a secret-free durable assignment projection for restart-safe reads."""
        self._require_any_scope(principal, "assignments:read", "planning:read")
        can_read_team_queue = actor_has_scope(principal, "planning:read")
        if not can_read_team_queue:
            if actor_id is not None and actor_id != principal.id:
                raise AgentPermissionError("Actors may read only their own assignments")
            actor_id = principal.id
        query = select(AgentTaskAssignment)
        if task_id is not None:
            query = query.where(AgentTaskAssignment.task_id == task_id)
        if actor_id is not None:
            query = query.where(AgentTaskAssignment.actor_id == actor_id)
        if purpose is not None:
            query = query.where(AgentTaskAssignment.purpose == purpose)
        if state is not None:
            query = query.where(AgentTaskAssignment.state == state)
        if after_id is not None:
            # Paging uses the immutable id: rank and actor can change between pages.
            query = query.where(AgentTaskAssignment.id > after_id).order_by(
                AgentTaskAssignment.id
            )
        else:
            query = query.order_by(
                AgentTaskAssignment.actor_id,
                AgentTaskAssignment.queue_rank,
                AgentTaskAssignment.id,
            )
        result = await self.db.execute(query.limit(limit))
        assignments = list(result.scalars().all())
        binding_ids = sorted(
            {
                item.model_binding_id
                for item in assignments
                if item.model_binding_id is not None
            }
        )
        bindings: dict[int, AgentModelBinding] = {}
        if binding_ids:
            binding_result = await self.db.execute(
                select(AgentModelBinding)
                .options(selectinload(AgentModelBinding.model_catalog))
                .where(AgentModelBinding.id.in_(binding_ids))
            )
            bindings = {
                binding.id: binding for binding in binding_result.scalars().all()
            }
        sessions = await self.assignment_harness_sessions([item.id for item in assignments])
        return [
            self.assignment_response(
                item,
                model_binding=(
                    bindings.get(item.model_binding_id)
                    if item.model_binding_id is not None
                    else None
                ),
                binding_loaded=item.model_binding_id is not None,
                harness_sessions=sessions.get(item.id, []),
            )
            for item in assignments
        ]

    async def assignment_harness_sessions(
        self, assignment_ids: Iterable[int]
    ) -> dict[int, list[AgentHarnessSession]]:
        """The declared harness sessions of each assignment, in declaration order."""
        ids = sorted(set(assignment_ids))
        if not ids:
            return {}
        rows = (await self.db.execute(
            select(AgentHarnessSessionRow)
            .where(AgentHarnessSessionRow.assignment_id.in_(ids))
            .order_by(AgentHarnessSessionRow.assignment_id, AgentHarnessSessionRow.position)
        )).scalars().all()
        sessions: dict[int, list[AgentHarnessSession]] = {}
        for row in rows:
            sessions.setdefault(row.assignment_id, []).append(
                AgentHarnessSession.model_construct(kind=row.harness_kind, session_id=row.harness_session_id)
            )
        return sessions

    async def list_assignments_page(
        self,
        principal: AgentActor,
        *,
        task_id: Optional[int] = None,
        actor_id: Optional[int] = None,
        purpose: Optional[str] = None,
        state: Optional[str] = None,
        limit: int = 200,
        cursor: Optional[str] = None,
    ) -> dict[str, Any]:
        """One page ordered by assignment id; every row present throughout is returned once."""
        after = decode_assignment_cursor(cursor) if cursor is not None else 0
        rows = await self.list_assignments(
            principal,
            task_id=task_id,
            actor_id=actor_id,
            purpose=purpose,
            state=state,
            limit=limit + 1,
            after_id=after,
        )
        items, has_more = rows[:limit], len(rows) > limit
        return {
            "items": items,
            "has_more": has_more,
            "next_cursor": encode_assignment_cursor(items[-1].id)
            if has_more
            else None,
        }

    async def list_assignments_for_people_page(
        self,
        *,
        task_id: Optional[int] = None,
        actor_id: Optional[int] = None,
        purpose: Optional[str] = None,
        state: Optional[str] = None,
        limit: int = 200,
        cursor: Optional[str] = None,
    ) -> dict[str, Any]:
        """One page ordered by assignment id; every row present throughout is returned once."""
        after = decode_assignment_cursor(cursor) if cursor is not None else 0
        rows = await self.list_assignments_for_people(
            task_id=task_id,
            actor_id=actor_id,
            purpose=purpose,
            state=state,
            limit=limit + 1,
            after_id=after,
        )
        items, has_more = rows[:limit], len(rows) > limit
        return {
            "items": items,
            "has_more": has_more,
            "next_cursor": encode_assignment_cursor(items[-1].id)
            if has_more
            else None,
        }

    async def list_assignments_for_people(
        self,
        *,
        task_id: Optional[int] = None,
        actor_id: Optional[int] = None,
        purpose: Optional[str] = None,
        state: Optional[str] = None,
        limit: int = 200,
        after_id: Optional[int] = None,
    ) -> list[AgentAssignmentReadItem]:
        """List the assignments of the tasks this request's reader can see.

        Rows follow the request's ORM read scope, the same rule as tasks. The
        actors and bindings those rows name are then read internally, so a reader
        without workspace access does not see a binding as missing; nothing is
        exposed beyond what the visible assignments refer to.
        """
        from app.authority import internal_authority

        query = select(AgentTaskAssignment)
        if task_id is not None:
            query = query.where(AgentTaskAssignment.task_id == task_id)
        if actor_id is not None:
            query = query.where(AgentTaskAssignment.actor_id == actor_id)
        if purpose is not None:
            query = query.where(AgentTaskAssignment.purpose == purpose)
        if state is not None:
            query = query.where(AgentTaskAssignment.state == state)
        if after_id is not None:
            query = query.where(AgentTaskAssignment.id > after_id).order_by(
                AgentTaskAssignment.id
            )
        else:
            query = query.order_by(
                AgentTaskAssignment.task_id,
                AgentTaskAssignment.queue_rank,
                AgentTaskAssignment.id,
            )
        assignments = list((await self.db.execute(query.limit(limit))).scalars().all())
        actor_ids = {item.actor_id for item in assignments}
        binding_ids = {item.model_binding_id for item in assignments if item.model_binding_id is not None}
        actors: dict[int, AgentActor] = {}
        bindings: dict[int, AgentModelBinding] = {}
        with internal_authority(self.db):
            if actor_ids:
                actors = {actor.id: actor for actor in (await self.db.execute(
                    select(AgentActor).where(AgentActor.id.in_(actor_ids)))).scalars().all()}
            if binding_ids:
                bindings = {binding.id: binding for binding in (await self.db.execute(
                    select(AgentModelBinding).options(selectinload(AgentModelBinding.model_catalog))
                    .where(AgentModelBinding.id.in_(binding_ids)))).scalars().all()}
        # Declarations follow the assignment rows already in scope.
        sessions = await self.assignment_harness_sessions([item.id for item in assignments])
        items = []
        for item in assignments:
            binding = bindings.get(item.model_binding_id) if item.model_binding_id is not None else None
            full = self.assignment_response(item, model_binding=binding, binding_loaded=item.model_binding_id is not None,
                                            harness_sessions=sessions.get(item.id, []))
            actor = actors.get(item.actor_id)
            catalog = binding.model_catalog if binding is not None else None
            items.append(AgentAssignmentReadItem(
                **full.model_dump(exclude={"routing_snapshot", "reason", "reviewer_profile_id", "assigned_by_actor_id",
                                           "harness", "harness_sessions"}),
                harness=full.harness,
                harness_sessions=full.harness_sessions,
                actor=AgentAssignmentActorSummary(id=actor.id, name=actor.name, display_name=actor.display_name,
                                                  role=actor.role) if actor is not None else None,
                model=AgentAssignmentModelSummary(model_catalog_key=catalog.key, provider=catalog.provider,
                                                  configured_model_alias=catalog.configured_model_alias)
                if catalog is not None else None,
            ))
        return items

    @atomic_command
    async def create_assignment(
        self,
        principal: AgentActor,
        data: AgentTaskAssignmentCreate | ModelAwareAgentTaskAssignmentCreate,
        *,
        idempotency_key: Optional[str] = None,
        rationale: str,
        correlation_id: str,
    ) -> AgentTaskAssignmentResponse:
        """Dispatch one task to one provisioned actor."""
        self._require_any_scope(principal, "assignments:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        from app.services.agent_routing_service import (
            AgentRoutingConflictError,
            AgentRoutingService,
        )

        routing_service = AgentRoutingService(self.db)
        await routing_service.lock_selection_inputs(data.task_id)
        task = await self._lock_task(data.task_id)
        decision = self._pm_decision(principal, task.project_id) if task is not None else None
        command, request_payload = self._audited_command_request(
            data,
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        )
        replay = await self._idempotent_replay(
            principal,
            "assignment.create",
            "task",
            data.task_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                response = AgentTaskAssignmentResponse.model_validate(snapshot)
                await self.db.rollback()
                return response
            raise AgentConflictError("Idempotent assignment receipt is unavailable")
        if isinstance(data, ModelAwareAgentTaskAssignmentCreate):
            await self._require_enforced_routing_for_actor(
                principal, verifier_actor_id=data.actor_id if data.purpose == "verification" else None,
                project_id=task.project_id if task is not None else None)
        else:
            await self._require_supervised_routing_for_actor(principal, project_id=task.project_id if task else None)

        if task is None:
            raise NotFoundError("Task not found")
        if task.version != data.expected_task_version:
            raise TaskVersionConflictError(
                data.expected_task_version,
                self.task_service._metadata_from_task(task),
            )
        if task.status == TaskStatus.POSTPONED.value:
            # Postponed work is stopped: no worker or verifier is assigned until it is reactivated.
            raise AgentConflictError(
                f"Task {task.id} is postponed; reactivate it before assigning {data.purpose} work"
            )
        locked_actors = await self._lock_actors((data.actor_id,))
        target = locked_actors.get(data.actor_id)
        if target is None:
            raise ValueError("Assignment actor must exist and be enabled")
        boundary = await self._require_team_dispatch_member(principal, target.id, project_id=task.project_id)
        self._validate_assignment_actor(target, data.purpose)
        await self._validate_assignment_context(
            task,
            team_member_id=data.team_member_id or task.assignee_id,
            reviewer_profile_id=data.reviewer_profile_id,
        )
        task_assignments = await self._lock_task_assignments(task.id)
        expected_status = (
            TaskStatus.RESOLVED.value
            if data.purpose == "verification"
            else TaskStatus.PLANNED.value
            if data.queue_class == "normal"
            else TaskStatus.ACTIVE.value
        )
        if task.status != expected_status:
            raise AgentConflictError(
                f"{data.purpose}/{data.queue_class} assignment requires task status {expected_status}"
            )
        if data.purpose == "execution" and data.queue_class == "normal":
            definition_blockers = self._definition_blockers(task)
            if definition_blockers:
                raise ValueError(
                    "Task is not definition-ready: " + ", ".join(definition_blockers)
                )
        if data.purpose == "verification":
            running_runs = await self._lock_task_runs(task.id, status="running")
            execution_assignments = [
                item for item in task_assignments if item.purpose == "execution"
            ]
            if (
                task.claimed_by is not None
                or running_runs
                or any(item.state in LIVE_ASSIGNMENT_STATES for item in execution_assignments)
            ):
                raise AgentConflictError(
                    "Verification requires released execution ownership and a terminal run"
                )
            if any(
                item.actor_id == target.id and item.state == "fulfilled"
                for item in execution_assignments
            ):
                raise AgentConflictError(
                    "Verification actor must be independent from the implementation actor"
                )

        if any(
            item.purpose == data.purpose and item.state in LIVE_ASSIGNMENT_STATES
            for item in task_assignments
        ):
            raise AgentConflictError("Task already has a live assignment for this purpose")

        routing_validation = None
        routing_snapshot = (
            data.routing_snapshot
            if isinstance(data, AgentTaskAssignmentCreate)
            else None
        )
        if isinstance(data, ModelAwareAgentTaskAssignmentCreate):
            try:
                routing_validation = (
                    await routing_service.validate_assignment_selection(
                        task=task,
                        selected_actor=target,
                        data=data,
                        existing_assignment=None,
                        task_assignments=task_assignments,
                        now=utc_now(),
                        assignment_created_by_actor=principal,
                        selection_inputs_locked=True,
                    )
                )
            except AgentRoutingConflictError as exc:
                await self._record_routing_stale_conflict(
                    task=task,
                    principal=principal,
                    data=data,
                    conflict=exc,
                    correlation_id=command.correlation_id,
                )
                raise
            routing_snapshot = routing_validation.snapshot.model_dump(mode="json")
        assert routing_snapshot is not None
        review_selection = None
        if data.review_evidence_id is not None and data.purpose != "verification":
            raise ValueError("Review evidence is available only for verification.")
        if data.purpose == "verification":
            review_selection = await select_reviewer(self.db, task, task_assignments, target,
                binding_id=getattr(data, "model_binding_id", None) or getattr(data, "review_binding_id", None),
                reviewer_profile_id=data.reviewer_profile_id, review_evidence_id=data.review_evidence_id)
            require_verifiable_candidate(task, review_selection)
            if data.review_evidence_id is not None and not isinstance(data, ModelAwareAgentTaskAssignmentCreate):
                from app.services.review_evidence import check_supervised_selection
                await check_supervised_selection(self.db,task,principal,review_selection,data.reviewer_profile_id)
            if review_selection is None and getattr(data, "review_binding_id", None):
                raise ValueError("An explicit supervised review binding requires the project publisher policy.")
            if review_selection is None:
                await require_independent_profile(self.db, task_assignments, target, data.reviewer_profile_id,
                                                  task_id=task.id)
        from app.services.supplier_limit_service import SupplierLimitService
        # No work for an agent whose supplier quota, cost total or allocation is used up; nothing is reserved yet.
        binding_id = getattr(data, "model_binding_id", None) or getattr(data, "review_binding_id", None)
        await require_task_actor(self.db, task, target, data.purpose, binding_id,
                                 reviewer_profile_id=data.reviewer_profile_id, initial=data.queue_class == "normal")
        await SupplierLimitService(self.db).require_dispatchable(target, binding_id=binding_id)
        assignment = AgentTaskAssignment(
            review_selection=review_selection,
            pm_authority=decision,
            task_id=task.id,
            actor_id=target.id,
            team_member_id=data.team_member_id or task.assignee_id,
            purpose=data.purpose,
            queue_class=data.queue_class,
            state="queued",
            queue_rank=data.queue_rank,
            not_before=data.not_before,
            assigned_by_actor_id=principal.id if principal.id else None,
            reviewer_profile_id=(
                routing_validation.snapshot.reviewer_profile_id
                if routing_validation is not None
                else data.reviewer_profile_id
            ),
            task_version=task.version,
            model_binding_id=(
                routing_validation.binding.id
                if routing_validation is not None
                else None
            ),
            model_binding_revision=(
                routing_validation.binding.revision
                if routing_validation is not None
                else None
            ),
            routing_snapshot=self._serialize_routing_snapshot(routing_snapshot),
            reason=data.reason,
        )
        self.db.add(assignment)
        self._advance_dispatch_queue(principal, target, boundary, project_id=task.project_id)
        await self.db.flush()
        await self.task_service.record_task_event(
            task.id,
            "agent.assignment_created",
            {
                "assignment_id": assignment.id,
                "actor_id": target.id,
                "purpose": assignment.purpose,
                "queue_class": assignment.queue_class,
                "queue_rank": assignment.queue_rank,
                "queue_revision": target.queue_revision,
                "assessment_id": (
                    routing_validation.assessment.id
                    if routing_validation is not None
                    else None
                ),
                "model_binding_id": assignment.model_binding_id,
                "model_binding_revision": assignment.model_binding_revision,
                "routing_preview_id": (
                    routing_validation.preview.preview_id
                    if routing_validation is not None
                    else None
                ),
                "routing_reason_codes": (
                    list(routing_validation.snapshot.selection_reason_codes)
                    if routing_validation is not None
                    else []
                ),
                "rationale": command.rationale,
            },
            actor_type="agent",
            actor_id=principal.id if principal.id else None,
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
        )
        if routing_validation is not None:
            await self._record_routing_selection(
                assignment=assignment,
                routing_validation=routing_validation,
                principal=principal,
                correlation_id=command.correlation_id,
                idempotency_key=idempotency_key,
            )
        response = self.assignment_response(
            assignment,
            model_binding=(
                routing_validation.binding
                if routing_validation is not None
                else None
            ),
            binding_loaded=routing_validation is not None,
        )
        await self._record_idempotency(
            principal,
            "assignment.create",
            "task",
            task.id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    @staticmethod
    def _assignment_update_only_removes_or_orders(
        data: AgentTaskAssignmentUpdate | ModelAwareAgentTaskAssignmentUpdate,
        assignment: AgentTaskAssignment,
    ) -> bool:
        """Whether an update keeps the owner and only cancels, reorders or defers the work."""
        if data.actor_id is not None and data.actor_id != assignment.actor_id:
            return False
        if isinstance(data, ModelAwareAgentTaskAssignmentUpdate):
            return False
        fields = set(data.model_fields_set) - {"actor_id"}
        return fields <= {"expected_queue_revision", "state", "reason", "queue_rank", "not_before"}

    @atomic_command
    async def update_assignment(
        self,
        assignment_id: int,
        principal: AgentActor,
        data: AgentTaskAssignmentUpdate | ModelAwareAgentTaskAssignmentUpdate,
        *,
        idempotency_key: Optional[str] = None,
        rationale: str,
        correlation_id: str,
    ) -> AgentTaskAssignmentResponse:
        """Reassign, reorder, or cancel queued work."""
        self._require_any_scope(principal, "assignments:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        hint = await self._assignment_lock_hint(assignment_id)
        if hint is None:
            raise NotFoundError("Assignment not found")
        routing_service = None
        if isinstance(data, ModelAwareAgentTaskAssignmentUpdate):
            from app.services.agent_routing_service import AgentRoutingService

            routing_service = AgentRoutingService(self.db)
            await routing_service.lock_selection_inputs(hint[0])
        task = await self._lock_task(hint[0])
        if task is None:
            raise AgentConflictError("Assigned task is missing")
        self._pm_decision(principal, task.project_id)
        current_hint = await self._assignment_lock_hint(assignment_id)
        if current_hint is None or current_hint[0] != task.id:
            raise AgentConflictError("Assignment changed while acquiring task ownership")
        actor_ids = {current_hint[1]}
        if data.actor_id is not None:
            actor_ids.add(data.actor_id)
        locked_actors = await self._lock_actors(actor_ids)
        task_assignments = await self._lock_task_assignments(task.id)
        assignment = next(
            (item for item in task_assignments if item.id == assignment_id),
            None,
        )
        if (
            assignment is None
            or assignment.task_id != task.id
            or assignment.actor_id != current_hint[1]
        ):
            raise AgentConflictError("Assignment changed while acquiring row locks")
        command, request_payload = self._audited_command_request(
            data,
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
            exclude_unset=True,
        )
        replay = await self._idempotent_replay(
            principal,
            "assignment.update",
            "assignment",
            assignment_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                response = AgentTaskAssignmentResponse.model_validate(snapshot)
                await self.db.rollback()
                return response
            raise AgentConflictError("Idempotent assignment receipt is unavailable")
        rollout_status = (await self._resolve_rollout(principal, project_id=task.project_id)).status()
        if isinstance(data, ModelAwareAgentTaskAssignmentUpdate):
            rollout_status = await self._require_enforced_routing_for_actor(
                principal,
                verifier_actor_id=(data.actor_id or assignment.actor_id) if assignment.purpose == "verification" else None,
                project_id=task.project_id,
            )
        if assignment.state != "queued":
            raise AgentConflictError("Only queued assignments can be changed by PM control")
        current_actor = locked_actors.get(assignment.actor_id)
        if current_actor is None:
            raise AgentConflictError("Assignment actor is missing")
        if current_actor.queue_revision != data.expected_queue_revision:
            raise AgentConflictError(
                f"Queue revision conflict: expected {data.expected_queue_revision}, "
                f"current {current_actor.queue_revision}"
            )
        old_actor = current_actor
        selected_actor = current_actor
        if data.actor_id is not None and data.actor_id != assignment.actor_id:
            replacement = locked_actors.get(data.actor_id)
            if replacement is None:
                raise ValueError("Replacement actor must exist and be enabled")
            self._validate_assignment_actor(replacement, assignment.purpose)
            if assignment.purpose == "verification":
                if any(
                    item.purpose == "execution"
                    and item.actor_id == replacement.id
                    and item.state == "fulfilled"
                    for item in task_assignments
                ):
                    raise AgentConflictError(
                        "Verification actor must be independent from the implementation actor"
                    )
            selected_actor = replacement
        if self._assignment_update_only_removes_or_orders(data, assignment):
            # Cancelling, reordering or deferring takes nothing new to the owner, so the
            # owner only has to belong to the caller's team, even when stale or disabled.
            boundary = await self._team_boundary(principal, project_id=task.project_id)
            self._require_dispatch_owners(boundary, [assignment.actor_id])
        else:
            boundary = await self._require_team_dispatch_member(
                principal,
                selected_actor.id,
                project_id=task.project_id,
            )
            from app.services.supplier_limit_service import SupplierLimitService
            binding_id = getattr(data, "model_binding_id", None) or getattr(data, "review_binding_id", None)
            if selected_actor.id == assignment.actor_id and binding_id is None:
                binding_id = assignment.model_binding_id
            await require_task_actor(self.db, task, selected_actor, assignment.purpose, binding_id,
                reviewer_profile_id=(data.reviewer_profile_id if "reviewer_profile_id" in data.model_fields_set
                                     else assignment.reviewer_profile_id), initial=assignment.queue_class == "normal")
            await SupplierLimitService(self.db).require_dispatchable(selected_actor, binding_id=binding_id)
        if "reviewer_profile_id" in data.model_fields_set:
            await self._validate_assignment_context(
                task,
                team_member_id=assignment.team_member_id,
                reviewer_profile_id=data.reviewer_profile_id,
            )

        routing_validation = None
        if isinstance(data, ModelAwareAgentTaskAssignmentUpdate):
            assert routing_service is not None
            from app.services.agent_routing_service import (
                AgentRoutingConflictError,
            )

            try:
                if assignment.queue_class in {"rework", "recovery"}:
                    existing_snapshot = self._routing_snapshot(assignment)
                    if (
                        existing_snapshot.get("schema_version")
                        != "routing-lineage-snapshot-v1"
                        or existing_snapshot.get("authority")
                        != ROUTING_LINEAGE_AUTHORITY
                        or existing_snapshot.get("selection_pending")
                        is not True
                    ):
                        raise AgentRoutingConflictError(
                            "routing_lineage_authority_unverified",
                            "Model-aware rework or recovery requires "
                            "server-owned pending lineage",
                            assignment_id=assignment.id,
                        )
                routing_validation = (
                    await routing_service.validate_assignment_selection(
                        task=task,
                        selected_actor=selected_actor,
                        data=data,
                        existing_assignment=assignment,
                        task_assignments=task_assignments,
                        now=utc_now(),
                        assignment_created_by_actor=principal,
                        selection_inputs_locked=True,
                    )
                )
            except AgentRoutingConflictError as exc:
                await self._record_routing_stale_conflict(
                    task=task,
                    principal=principal,
                    data=data,
                    conflict=exc,
                    assignment_id=assignment.id,
                    correlation_id=command.correlation_id,
                )
                raise
        else:
            changed_routing_fields: set[str] = set()
            if (
                "actor_id" in data.model_fields_set
                and data.actor_id != assignment.actor_id
            ):
                changed_routing_fields.add("actor_id")
            if (
                "reviewer_profile_id" in data.model_fields_set
                and data.reviewer_profile_id != assignment.reviewer_profile_id
            ):
                changed_routing_fields.add("reviewer_profile_id")
            if (
                "not_before" in data.model_fields_set
                and data.not_before != assignment.not_before
            ):
                changed_routing_fields.add("not_before")
            if changed_routing_fields and (
                rollout_status.effective_mode
                == AgentRoutingRolloutMode.ENFORCED
                or self._is_model_aware_assignment(assignment)
            ):
                from app.services.agent_routing_service import (
                    AgentRoutingConflictError,
                )

                conflict = AgentRoutingConflictError(
                    "model_aware_assignment_update_required",
                    "A fresh model-aware routing preview is required to change "
                    + ", ".join(sorted(changed_routing_fields)),
                    assignment_id=assignment.id,
                    changed_fields=sorted(changed_routing_fields),
                )
                await self._record_routing_stale_conflict(
                    task=task,
                    principal=principal,
                    data=data,
                    conflict=conflict,
                    assignment_id=assignment.id,
                    correlation_id=command.correlation_id,
                )
                raise conflict

        if getattr(data, "review_binding_id", None) and assignment.purpose != "verification":
            raise ValueError("A review binding is available only for verification.")
        selection_unchanged = (
            (assignment.review_selection or {}).get("review_evidence") is not None
            and data.model_fields_set <= {"expected_queue_revision", "reason", "queue_rank"}
        )
        if assignment.purpose == "verification" and data.state != "cancelled" and not selection_unchanged:
            selected_binding_id = getattr(data, "model_binding_id", None) or getattr(data, "review_binding_id", None)
            if selected_binding_id is None and selected_actor.id == assignment.actor_id and assignment.review_selection:
                selected_binding_id = assignment.review_selection["reviewer"]["binding_id"]
            previous_evidence = (assignment.review_selection or {}).get("review_evidence")
            evidence_id = data.review_evidence_id
            if evidence_id is None and previous_evidence and selected_actor.id == assignment.actor_id and (
                    selected_binding_id is None or selected_binding_id == previous_evidence["reviewer"]["binding_id"]):
                evidence_id = previous_evidence["id"]
            if previous_evidence and evidence_id is None and not isinstance(data, ModelAwareAgentTaskAssignmentUpdate):
                from app.services.agent_routing_service import AgentRoutingConflictError
                raise AgentRoutingConflictError("verification_evidence_unavailable",
                    "A different supervised verifier or binding requires fresh candidate-bound evidence.")
            assignment.review_selection = await select_reviewer(self.db, task, task_assignments, selected_actor,
                binding_id=selected_binding_id or assignment.model_binding_id,
                reviewer_profile_id=(data.reviewer_profile_id if "reviewer_profile_id" in data.model_fields_set
                                     else assignment.reviewer_profile_id), review_evidence_id=evidence_id)
            if evidence_id and not isinstance(data, ModelAwareAgentTaskAssignmentUpdate) and (
                    previous_evidence is None or previous_evidence["id"] != evidence_id
                    or previous_evidence["reviewer"]!=assignment.review_selection["reviewer"]):
                from app.services.review_evidence import check_supervised_selection
                await check_supervised_selection(self.db,task,principal,assignment.review_selection,
                    data.reviewer_profile_id or assignment.reviewer_profile_id)
            if assignment.review_selection is None:
                await require_independent_profile(self.db, task_assignments, selected_actor,
                    data.reviewer_profile_id if "reviewer_profile_id" in data.model_fields_set else assignment.reviewer_profile_id,
                    task_id=task.id)
        elif data.review_evidence_id is not None:
            raise ValueError("Review evidence is available only for verification.")
        if selected_actor.id != assignment.actor_id:
            assignment.actor_id = selected_actor.id
            self._advance_dispatch_queue(principal, selected_actor, boundary, project_id=task.project_id)
            current_actor = selected_actor
        if data.queue_rank is not None:
            assignment.queue_rank = data.queue_rank
        if "not_before" in data.model_fields_set:
            assignment.not_before = data.not_before
        if "reviewer_profile_id" in data.model_fields_set:
            assignment.reviewer_profile_id = data.reviewer_profile_id
        if routing_validation is not None:
            assignment.reviewer_profile_id = (
                routing_validation.snapshot.reviewer_profile_id
            )
            assignment.model_binding_id = routing_validation.binding.id
            assignment.model_binding_revision = routing_validation.binding.revision
            assignment.routing_snapshot = self._serialize_routing_snapshot(
                routing_validation.snapshot.model_dump(mode="json")
            )
        if data.state is not None:
            assignment.state = data.state
        if "reason" in data.model_fields_set:
            assignment.reason = data.reason
        self._advance_dispatch_queue(principal, old_actor, boundary, project_id=task.project_id)
        await self.task_service.record_task_event(
            assignment.task_id,
            "agent.assignment_updated",
            {
                "assignment_id": assignment.id,
                "actor_id": assignment.actor_id,
                "state": assignment.state,
                "queue_rank": assignment.queue_rank,
                "queue_revision": current_actor.queue_revision,
                "reason": assignment.reason,
                "assessment_id": (
                    routing_validation.assessment.id
                    if routing_validation is not None
                    else None
                ),
                "model_binding_id": assignment.model_binding_id,
                "model_binding_revision": assignment.model_binding_revision,
                "routing_preview_id": (
                    routing_validation.preview.preview_id
                    if routing_validation is not None
                    else None
                ),
                "routing_reason_codes": (
                    list(routing_validation.snapshot.selection_reason_codes)
                    if routing_validation is not None
                    else []
                ),
                "rationale": command.rationale,
            },
            actor_type="agent",
            actor_id=principal.id if principal.id else None,
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
        )
        if routing_validation is not None:
            await self._record_routing_selection(
                assignment=assignment,
                routing_validation=routing_validation,
                principal=principal,
                correlation_id=command.correlation_id,
                idempotency_key=idempotency_key,
            )
        response = self.assignment_response(
            assignment,
            model_binding=(
                routing_validation.binding
                if routing_validation is not None
                else None
            ),
            binding_loaded=routing_validation is not None,
        )
        await self._record_idempotency(
            principal,
            "assignment.update",
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    async def get_work(
        self,
        actor: AgentActor,
        *,
        limit: int = 20,
        cursor: Optional[str] = None,
        _rework_read: ReworkReadCache | None = None,
    ) -> AgentWorkDecisionResponse:
        """Return the authoritative resume/begin/wait/recovery decision."""
        self._require_any_scope(actor, "assignments:read", "tasks:read")
        self._validate_page_limit(limit)
        now = utc_now()
        await self.db.refresh(actor)
        self._require_any_scope(actor, "assignments:read", "tasks:read")
        queue_revision = int(actor.queue_revision)
        rework_read = _rework_read if _rework_read is not None else ReworkReadCache()
        accepted_result = await self.db.execute(
            select(AgentTaskAssignment)
            .where(
                AgentTaskAssignment.actor_id == actor.id,
                AgentTaskAssignment.purpose == "execution",
                AgentTaskAssignment.state == "accepted",
            )
            .order_by(AgentTaskAssignment.id)
        )
        accepted = accepted_result.scalars().all()
        running_result = await self.db.execute(
            select(AgentRun).where(
                AgentRun.actor_id == actor.id,
                AgentRun.status == LIVE_RUN_STATE,
            )
        )
        running = running_result.scalars().all()
        recovery_codes = await self._current_recovery_codes(actor, accepted, running, now)
        if recovery_codes:
            current_item = None
            if accepted:
                current_item = await self._work_item(accepted[0], 0, now, running=running)
            ownership_records = [
                {
                    "bucket": "running_ownership",
                    "run": self.run_response(run).model_dump(mode="json"),
                }
                for run in running
            ]
            if current_item is not None:
                ownership_records.append(
                    self._work_snapshot_record("current", current_item)
                )
            _, _, pagination = self._paginate_work_collections(
                actor_id=actor.id,
                queue_revision=queue_revision,
                ready=[],
                blocked=[],
                limit=limit,
                cursor=cursor,
                extra_records=ownership_records,
            )
            if await self._read_actor_queue_revision(actor.id) != queue_revision:
                raise AgentConflictError("queue_changed_during_read")
            return AgentWorkDecisionResponse(
                actor=self.actor_response(actor),
                server_time=now,
                queue_revision=queue_revision,
                pagination=pagination,
                cursor=pagination.next_cursor,
                state="attention_required",
                current=current_item,
                recovery_codes=recovery_codes,
                next_poll_after=now + timedelta(seconds=AGENT_BUSY_POLL_SECONDS),
            )
        if accepted:
            current = await self._work_item(accepted[0], 0, now, running=running)
            _, _, pagination = self._paginate_work_collections(
                actor_id=actor.id,
                queue_revision=queue_revision,
                ready=[],
                blocked=[],
                limit=limit,
                cursor=cursor,
                extra_records=[self._work_snapshot_record("current", current)],
            )
            if await self._read_actor_queue_revision(actor.id) != queue_revision:
                raise AgentConflictError("queue_changed_during_read")
            return AgentWorkDecisionResponse(
                actor=self.actor_response(actor),
                server_time=now,
                queue_revision=queue_revision,
                pagination=pagination,
                cursor=pagination.next_cursor,
                state="resume",
                current=current,
                next_poll_after=now + timedelta(seconds=AGENT_BUSY_POLL_SECONDS),
            )

        queued_result = await self.db.execute(
            select(AgentTaskAssignment)
            .where(
                AgentTaskAssignment.actor_id == actor.id,
                AgentTaskAssignment.purpose == "execution",
                AgentTaskAssignment.state == "queued",
            )
            .order_by(
                AgentTaskAssignment.queue_rank.asc(),
                AgentTaskAssignment.not_before.asc().nulls_first(),
                AgentTaskAssignment.id.asc(),
            )
        )
        assignments = queued_result.scalars().all()
        items: list[AgentWorkItem] = []
        blocked: list[AgentWorkItem] = []
        from app.services.supplier_limit_service import SupplierLimitService
        # Supplier limits for every queued row in one read, not per row.
        rework_read.supplier_blockers.update(await SupplierLimitService(self.db).blockers(
            {assignment.actor_id for assignment in assignments}, now=now))
        for assignment in assignments:
            item = await self._work_item(assignment, 0, now, rework_read=rework_read)
            if item.blocker_codes:
                blocked.append(item)
            else:
                items.append(item)
        items.sort(key=lambda item: tuple(item.selection_key))
        blocked.sort(key=lambda item: tuple(item.selection_key))
        for position, item in enumerate(items, start=1):
            item.queue_position = position
        for position, item in enumerate(blocked, start=1):
            item.queue_position = position
        page, blocked_page, pagination = self._paginate_work_collections(
            actor_id=actor.id,
            queue_revision=queue_revision,
            ready=items,
            blocked=blocked,
            limit=limit,
            cursor=cursor,
        )
        if await self._read_actor_queue_revision(actor.id) != queue_revision:
            raise AgentConflictError("queue_changed_during_read")
        if items:
            return AgentWorkDecisionResponse(
                actor=self.actor_response(actor),
                server_time=now,
                queue_revision=queue_revision,
                pagination=pagination,
                cursor=pagination.next_cursor,
                state="start_assigned",
                next=items[0],
                queue=page,
                blocked_assigned=blocked_page,
                next_poll_after=now + timedelta(seconds=AGENT_IDLE_POLL_SECONDS),
            )
        if blocked:
            from app.services.retained_planning_output import REQUIRED
            handoff = next((item for item in blocked if REQUIRED in item.blocker_codes), None)
            future_times = [
                as_utc(item.assignment.not_before)
                for item in blocked
                if item.assignment.not_before is not None
                and as_utc(item.assignment.not_before) > as_utc(now)
            ]
            return AgentWorkDecisionResponse(
                actor=self.actor_response(actor),
                server_time=now,
                queue_revision=queue_revision,
                pagination=pagination,
                cursor=pagination.next_cursor,
                state="attention_required" if handoff else "wait",
                next=handoff or blocked[0],
                blocked_assigned=blocked_page,
                recovery_codes=[REQUIRED] if handoff else [],
                next_poll_after=(
                    min(
                        min(future_times),
                        now + timedelta(seconds=AGENT_RETRY_MAX_SECONDS),
                    )
                    if future_times
                    else now + timedelta(seconds=AGENT_IDLE_POLL_SECONDS)
                ),
            )
        return AgentWorkDecisionResponse(
            actor=self.actor_response(actor),
            server_time=now,
            queue_revision=queue_revision,
            pagination=pagination,
            cursor=pagination.next_cursor,
            state="no_work",
            next_poll_after=now + timedelta(seconds=AGENT_IDLE_POLL_SECONDS),
        )

    async def get_reviews(
        self,
        actor: AgentActor,
        *,
        limit: int = 50,
        cursor: Optional[str] = None,
    ) -> AgentReviewQueueResponse:
        """Return the separate verifier-assignment queue."""
        self._require_any_scope(actor, "verification:read", "verification:write")
        self._validate_page_limit(limit)
        now = utc_now()
        await self.db.refresh(actor)
        self._require_any_scope(actor, "verification:read", "verification:write")
        queue_revision = int(actor.queue_revision)
        result = await self.db.execute(
            select(AgentTaskAssignment).where(
                # A human merge closure can leave a live assignment for reconciliation.
                # Preserve its ownership and workload without requesting another verdict.
                ~select(Task.id).where(Task.id == AgentTaskAssignment.task_id, Task.status == "closed",
                                       Task.accepted_at.is_not(None)).exists(),
                AgentTaskAssignment.actor_id == actor.id,
                AgentTaskAssignment.purpose == "verification",
                AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
            )
        )
        from app.services.review_workload import closure_assignments

        closures = await closure_assignments(self.db, [actor.id], verdict_queue=True)
        items = [
            await self._work_item(assignment, 0, now)
            for assignment in result.scalars().all() if assignment.id not in closures
        ]
        items.sort(key=lambda item: tuple(item.selection_key))
        for position, item in enumerate(items, start=1):
            item.queue_position = position
        page, pagination = self._paginate_single_collection(
            kind="reviews",
            actor_id=actor.id,
            queue_revision=queue_revision,
            items=items,
            records=[self._work_snapshot_record("review", item) for item in items],
            limit=limit,
            cursor=cursor,
            key=self._work_item_key,
        )
        if await self._read_actor_queue_revision(actor.id) != queue_revision:
            raise AgentConflictError("queue_changed_during_read")
        # Attached after paging: a declaration does not invalidate a cursor.
        sessions = await self.assignment_harness_sessions([item.assignment.id for item in page])
        for item in page:
            declared = sessions.get(item.assignment.id, [])
            item.assignment.harness = declared[0] if declared else None
            item.assignment.harness_sessions = declared
        return AgentReviewQueueResponse(items=page, pagination=pagination)

    @atomic_command
    async def declare_review_harness_session(
        self,
        actor: AgentActor,
        assignment_id: int,
        session: AgentHarnessSession,
    ) -> AgentReviewHarnessSessionResponse:
        """Record a runtime session the assigned verifier works in, before its verdict.

        Only the actor the live verification assignment names may declare. A
        pair already declared is returned unchanged; a new pair, such as the
        session of a resumed review, is appended after the earlier ones.
        """
        self._require_any_scope(actor, "verification:write")
        hint = await self._assignment_lock_hint(assignment_id)
        if hint is None:
            raise LookupError("Review assignment not found")
        if hint[1] != actor.id:
            raise AgentPermissionError("Review belongs to another actor")
        task = await self._lock_task(hint[0])
        if task is None:
            raise LookupError("Review assignment not found")
        principal = (await self._lock_actors([actor.id])).get(actor.id)
        if principal is None:
            raise AgentPermissionError("Review actor is missing")
        self._require_any_scope(principal, "verification:write")
        assignment = next(
            (item for item in await self._lock_task_assignments(task.id) if item.id == assignment_id),
            None,
        )
        if assignment is None or assignment.actor_id != principal.id:
            raise AgentConflictError("Review assignment changed while acquiring row locks")
        if assignment.purpose != "verification" or assignment.state not in LIVE_ASSIGNMENT_STATES:
            raise AgentConflictError("Assignment is not active verification work")
        try:
            self._validate_assignment_actor(principal, "verification")
        except ValueError as exc:
            raise AgentConflictError("Review assignment actor is no longer eligible for verification") from exc
        await self._require_team_dispatch_member(principal, assignment.actor_id, project_id=task.project_id)
        rows = list((await self.db.execute(
            select(AgentHarnessSessionRow)
            .where(AgentHarnessSessionRow.assignment_id == assignment.id)
            .order_by(AgentHarnessSessionRow.position)
        )).scalars().all())
        recorded = not any(
            row.harness_kind == session.kind and row.harness_session_id == session.session_id for row in rows
        )
        if recorded:
            if len(rows) >= MAX_ASSIGNMENT_HARNESS_SESSIONS:
                raise AgentConflictError(
                    f"An assignment keeps at most {MAX_ASSIGNMENT_HARNESS_SESSIONS} harness sessions"
                )
            row = AgentHarnessSessionRow(
                task_id=task.id, assignment_id=assignment.id, actor_id=principal.id,
                position=(rows[-1].position + 1) if rows else 1,
                harness_kind=session.kind, harness_session_id=session.session_id,
            )
            self.db.add(row)
            await self.db.flush()
            rows.append(row)
        declared = [
            AgentHarnessSession.model_construct(kind=row.harness_kind, session_id=row.harness_session_id)
            for row in rows
        ]
        return AgentReviewHarnessSessionResponse(
            assignment_id=assignment.id, task_id=task.id, recorded=recorded,
            harness=declared[0], harness_sessions=declared,
        )

    async def get_task_context(
        self,
        actor: AgentActor,
        task_id: int,
        *,
        assignment_id: Optional[int] = None,
    ) -> AgentTaskContextResponse:
        """Return complete worker context with brief and dependency states."""
        self._require_any_scope(actor, "assignments:read", "tasks:read", "verification:read")
        task = await self.task_service.get_by_id(task_id)
        if task is None:
            raise NotFoundError("Task not found")
        assignment = None
        if assignment_id is not None:
            assignment = await self.db.get(AgentTaskAssignment, assignment_id)
            if assignment is None or assignment.task_id != task.id:
                raise NotFoundError("Assignment not found for task")
            privileged_context_reader = actor_has_scope(
                actor, "planning:read"
            ) or actor_has_scope(actor, "admin")
            if assignment.actor_id != actor.id and not privileged_context_reader:
                raise AgentPermissionError("Assignment context belongs to another actor")
            if (
                assignment.state not in LIVE_ASSIGNMENT_STATES
                and not privileged_context_reader
            ):
                raise AgentPermissionError(
                    "Task context requires a live assignment to this actor"
                )
        else:
            result = await self.db.execute(
                select(AgentTaskAssignment)
                .where(
                    AgentTaskAssignment.task_id == task.id,
                    AgentTaskAssignment.actor_id == actor.id,
                    AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
                )
                .order_by(
                    AgentTaskAssignment.created_at.desc().nulls_last(),
                    AgentTaskAssignment.id.desc(),
                )
            )
            assignment = result.scalars().first()
        if (
            assignment is None
            and not actor_has_scope(actor, "admin")
            and not actor_has_scope(actor, "planning:read")
        ):
            raise AgentPermissionError("Task context requires a live assignment to this actor")
        brief = parse_task_brief(task.description)
        assignment_view = self.assignment_response(assignment) if assignment else None
        started = False
        interrupted = False
        if assignment and assignment.purpose == "execution" and assignment.state == "accepted":
            active_runs = list(await self.db.scalars(select(AgentRun).where(
                AgentRun.task_id == task.id, AgentRun.status == LIVE_RUN_STATE).limit(2)))
            owner = await self.db.get(AgentActor, assignment.actor_id)
            interrupted = self._interrupted(active_runs)
            started = await self._healthy_execution(
                task, [assignment], active_runs,
                self._live_claim(task, {owner.id: owner} if owner else {}, utc_now()), lock=False,
            )
            if started and assignment.queue_class == "rework":
                assignment_view = self._execution_assignment_view(assignment, active_runs[0])
        definition_blockers = self._definition_blockers(task, started=started)
        if started:
            # Already-begun work is judged like the worker queue judges it: selection and
            # claim gates were settled at begin, so only drift that stops the run remains.
            start_blockers = await self._started_blockers(task, assignment)
        elif interrupted:
            start_blockers = ["execution_interrupted"]
        else:
            start_blockers = await self._start_blockers(task, assignment, utc_now(), assignment_view=assignment_view)
        parent_chain: list[dict[str, Any]] = []
        parent = task.parent
        seen: set[int] = set()
        while parent is not None and parent.id not in seen:
            seen.add(parent.id)
            parent_chain.append(
                {"id": parent.id, "title": parent.title, "status": parent.status, "version": parent.version}
            )
            parent = parent.parent
        dependencies: list[AgentDependencyContext] = []
        for edge in task.dependencies:
            dependency = edge.depends_on
            dependencies.append(
                AgentDependencyContext(
                    task_id=dependency.id,
                    title=dependency.title,
                    status=dependency.status,
                    version=dependency.version,
                )
            )
        request_sources = [
            {
                "id": link.id,
                "request_source_id": link.request_source_id,
                "triage_item_id": link.triage_item_id,
                "task_id": link.task_id,
                "project_id": link.project_id,
                "created_at": link.created_at,
                "request_source": link.request_source,
            }
            for link in task.request_source_links
        ]
        from app.services.agent_service import AgentService

        timeline = await AgentService(self.db).get_task_timeline(task.id)
        context_task = self.task_service.task_to_response(task)
        from app.services.delivery_dependency_service import DeliveryDependencyService
        context_task.delivery_holds = await DeliveryDependencyService(self.db).holds(task.id)
        from app.services import task_approval_service
        await task_approval_service.annotate(self.db, [context_task])
        if task.status == TaskStatus.RESOLVED.value:
            from app.services.delivery_merge_gate import merge_hold
            context_task.merge_hold = await merge_hold(self.db, task)
        return AgentTaskContextResponse(
            task=context_task,
            assignment=assignment_view,
            task_brief=brief,
            parent_chain=parent_chain,
            dependencies=dependencies,
            request_sources=request_sources,
            timeline=timeline,
            definition_ready=not definition_blockers,
            start_ready=not started and not start_blockers,
            started=started,
            blocker_codes=sorted(set(definition_blockers + start_blockers)),
        )

    @atomic_command
    async def begin(
        self,
        actor: AgentActor,
        data: AgentWorkBegin | ModelAwareAgentWorkBegin,
        *,
        idempotency_key: str,
    ) -> AgentWorkBeginResponse:
        """Atomically accept, fence, claim, run, and activate selected work."""
        self._require_any_scope(actor, "work:execute")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        hint = await self._assignment_lock_hint(data.assignment_id)
        if hint is None or hint[1] != actor.id:
            raise AgentPermissionError("Assignment does not belong to this actor")
        task = await self._lock_task(hint[0])
        if task is None:
            raise NotFoundError("Task not found")
        current_hint = await self._assignment_lock_hint(data.assignment_id)
        if (
            current_hint is None
            or current_hint[0] != task.id
            or current_hint[1] != actor.id
        ):
            raise AgentPermissionError("Assignment does not belong to this actor")
        actor = (await self._lock_actors((actor.id,))).get(actor.id)
        if actor is None:
            raise AgentPermissionError("Assignment actor is missing")
        await self._require_team_dispatch_member(actor, actor.id, project_id=task.project_id)
        task_assignments = await self._lock_task_assignments(task.id)
        assignment = next(
            (item for item in task_assignments if item.id == data.assignment_id),
            None,
        )
        if assignment is None or assignment.actor_id != actor.id:
            raise AgentPermissionError("Assignment does not belong to this actor")
        request_payload = data.model_dump(mode="json")
        replay = await self._idempotent_replay(
            actor,
            "work.begin",
            "assignment",
            data.assignment_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            return await self._replay_live_fence_receipt(actor, replay)
        from app.services.maintenance_window_service import require_start_admission
        await require_start_admission(self.db)
        if assignment.purpose != "execution" or assignment.state != "queued":
            raise AgentConflictError("Assignment is not queued execution work")
        if actor.queue_revision != data.queue_revision:
            raise AgentConflictError(
                f"Queue revision conflict: expected {data.queue_revision}, current {actor.queue_revision}"
            )
        from app.services.agent_routing_service import AgentRoutingConflictError

        model_aware_request = isinstance(data, ModelAwareAgentWorkBegin)
        model_aware_assignment = self._is_model_aware_assignment(assignment)
        supervised, rework_evidence = False, None
        rework_read = ReworkReadCache()
        from app.services.retained_planning_output import REQUIRED, recovery_attestation_hint
        retained = await recovery_attestation_hint(self.db,task,assignment,rework_read.retained_outputs,lock=True)
        if retained:
            raise AgentRoutingConflictError(REQUIRED,"Confirm the original checkpointed output before beginning this recovery.",
                                            retained_output_attestation=retained)
        from app.services.supplier_limit_service import SupplierLimitService
        # Refuse early, with the limit and amounts; the run start below checks again and reserves under the account lock.
        await require_task_actor(self.db, task, actor, "execution", assignment.model_binding_id,
                                 reviewer_profile_id=assignment.reviewer_profile_id,
                                 initial=assignment.queue_class == "normal")
        await SupplierLimitService(self.db).require_dispatchable(actor, binding_id=assignment.model_binding_id)
        if not model_aware_request and assignment.queue_class in {"rework", "recovery"}:
            mode = (await self._resolve_rework_mode(actor, project_id=task.project_id) if assignment.queue_class == "rework"
                    else (await self._resolve_rollout(actor, project_id=task.project_id)).status().effective_mode)
            supervised, rework_evidence = await self._supervised_handoff(task, assignment, actor, mode, rework_read, lock=True)
        if rework_evidence:
            binding = rework_evidence["worker_binding"]
            if not matches_runtime_model(data.model, binding["configured_model_alias"]):
                raise AgentRoutingConflictError("execution_publisher_unverifiable",
                    "Report the original supervised model for this authenticated rework handback.")
        if self._selection_pending(assignment) and not supervised:
            raise AgentRoutingConflictError(
                "routing_selection_pending",
                "A fresh routing preview and model-aware assignment update are required",
                assignment_id=assignment.id,
            )
        if model_aware_request:
            await self._require_enforced_routing_for_actor(actor, project_id=task.project_id)
        if model_aware_request and not model_aware_assignment:
            raise AgentRoutingConflictError(
                "model_aware_assignment_required",
                "Model-aware begin cannot claim a legacy assignment",
                assignment_id=assignment.id,
            )
        if not model_aware_request and model_aware_assignment and not supervised:
            effective_mode = (
                await self._resolve_rollout(actor, project_id=task.project_id)
            ).status().effective_mode
            raise AgentRoutingConflictError(
                (
                    "model_aware_begin_required"
                    if effective_mode == AgentRoutingRolloutMode.ENFORCED
                    else "model_aware_assignment_inactive"
                ),
                (
                    "Model-aware work requires binding revision and observed model evidence"
                    if effective_mode == AgentRoutingRolloutMode.ENFORCED
                    else "A historical model-aware assignment cannot begin while enforcement is inactive"
                ),
                assignment_id=assignment.id,
            )

        selected_binding: AgentModelBinding | None = None
        configured_model_alias: str | None = None
        resolved_model_id: str | None = None
        model_match_basis: str | None = None
        if model_aware_request:
            assert isinstance(data, ModelAwareAgentWorkBegin)
            binding_result = await self.db.execute(
                select(AgentModelBinding)
                .options(selectinload(AgentModelBinding.model_catalog))
                .where(AgentModelBinding.id == data.model_binding_id)
                .with_for_update()
                .execution_options(populate_existing=True)
            )
            selected_binding = binding_result.scalar_one_or_none()
            snapshot = self._routing_snapshot(assignment)
            stale_reasons: list[str] = []
            if data.model_binding_id != assignment.model_binding_id:
                stale_reasons.append("assignment_model_binding_id_mismatch")
            if data.model_binding_revision != assignment.model_binding_revision:
                stale_reasons.append("assignment_model_binding_revision_mismatch")
            if selected_binding is None:
                stale_reasons.append("model_binding_missing")
            else:
                catalog = selected_binding.model_catalog
                if selected_binding.actor_id != actor.id:
                    stale_reasons.append("model_binding_actor_mismatch")
                if not selected_binding.enabled:
                    stale_reasons.append("model_binding_disabled")
                if selected_binding.revision != data.model_binding_revision:
                    stale_reasons.append("model_binding_revision_mismatch")
                if catalog is None or not catalog.enabled:
                    stale_reasons.append("model_catalog_disabled")
                if snapshot.get("schema_version") != "routing-decision-snapshot-v1":
                    stale_reasons.append("routing_snapshot_invalid")
                if snapshot.get("actor_id") != actor.id:
                    stale_reasons.append("routing_snapshot_actor_mismatch")
                if snapshot.get("model_binding_id") != selected_binding.id:
                    stale_reasons.append("routing_snapshot_binding_mismatch")
                if (
                    snapshot.get("model_binding_revision")
                    != selected_binding.revision
                ):
                    stale_reasons.append("routing_snapshot_binding_revision_mismatch")
                if catalog is not None:
                    configured_model_alias = catalog.configured_model_alias
                    if snapshot.get("model_catalog_id") != catalog.id:
                        stale_reasons.append("routing_snapshot_catalog_mismatch")
                    if snapshot.get("model_catalog_key") != catalog.key:
                        stale_reasons.append("routing_snapshot_catalog_key_mismatch")
                    if (
                        snapshot.get("model_catalog_revision")
                        != catalog.revision
                    ):
                        stale_reasons.append(
                            "routing_snapshot_catalog_revision_mismatch"
                        )
                    if (
                        snapshot.get("configured_model_alias")
                        != configured_model_alias
                    ):
                        stale_reasons.append("routing_snapshot_alias_mismatch")
            if stale_reasons:
                await record_routing_operational_event(
                    self.db,
                    event=RoutingOperationalEvent.STALE_CONFLICT,
                    task_id=task.id,
                    actor_id=actor.id,
                    values={
                        "task_version": task.version,
                        "policy_version": snapshot.get(
                            "policy_version",
                            ROUTING_POLICY_VERSION,
                        ),
                        "rollout_mode": (
                            self.rollout_service.status().effective_mode.value
                        ),
                        "assignment_id": assignment.id,
                        "actor_id": actor.id,
                        "model_binding_id": data.model_binding_id,
                        "model_binding_revision": data.model_binding_revision,
                        "routing_preview_id": snapshot.get(
                            "routing_preview_id"
                        ),
                        "conflict_code": "model_binding_stale",
                        "reason_codes": sorted(set(stale_reasons)),
                    },
                    commit=True,
                )
                raise AgentRoutingConflictError(
                    "model_binding_stale",
                    "The selected model binding no longer matches the assignment evidence",
                    assignment_id=assignment.id,
                    stale_reasons=sorted(set(stale_reasons)),
                )
            assert selected_binding is not None
            assert selected_binding.model_catalog is not None
            assert configured_model_alias is not None
            resolved_model_id = data.resolved_model_id
            if matches_runtime_model(resolved_model_id, configured_model_alias):
                model_match_basis = "configured_alias"
            else:
                await record_routing_operational_event(
                    self.db,
                    event=(
                        RoutingOperationalEvent.CONFIGURED_OBSERVED_MISMATCH
                    ),
                    task_id=task.id,
                    actor_id=actor.id,
                    values={
                        "task_version": task.version,
                        "policy_version": snapshot.get(
                            "policy_version",
                            ROUTING_POLICY_VERSION,
                        ),
                        "rollout_mode": (
                            self.rollout_service.status().effective_mode.value
                        ),
                        "assignment_id": assignment.id,
                        "actor_id": actor.id,
                        "model_binding_id": selected_binding.id,
                        "model_binding_revision": selected_binding.revision,
                        "model_catalog_id": (
                            selected_binding.model_catalog.id
                        ),
                        "model_catalog_revision": (
                            selected_binding.model_catalog.revision
                        ),
                        "conflict_code": "resolved_model_mismatch",
                        "model_evidence_source": "worker_report",
                        "model_attested": False,
                        "reason_codes": ["configured_observed_mismatch"],
                    },
                    commit=True,
                )
                raise AgentRoutingConflictError(
                    "resolved_model_mismatch",
                    "The reported model must match the configured runtime alias, including any effort suffix.",
                    assignment_id=assignment.id,
                    model_binding_id=selected_binding.id,
                    observed_model_sha256=opaque_value_digest(
                        resolved_model_id
                    ),
                )
        if await self._assignment_count(actor.id, "accepted") >= actor.max_parallel_work:
            raise AgentConflictError("Actor has reached max_parallel_work")
        decision = await self.get_work(actor, limit=1, _rework_read=rework_read)
        if (
            decision.state != "start_assigned"
            or decision.next is None
            or decision.next.assignment.id != assignment.id
        ):
            from app.services.delivery_dependency_service import DeliveryDependencyService
            holds = await DeliveryDependencyService(self.db).holds(task.id)
            if holds:
                raise AgentConflictError("Work is not start-ready: " + json.dumps(holds, sort_keys=True))
            raise AgentConflictError(
                "Assignment is not the server-selected next work item"
            )
        if not assignment_matches(task, assignment):
            raise TaskVersionConflictError(
                assignment.task_version,
                self.task_service._metadata_from_task(task),
            )
        await require_window_authority(self.db, task, assignment)
        blockers = await self._start_blockers(task, assignment, utc_now(), rework_read=rework_read)
        if blockers:
            raise AgentConflictError("Work is not start-ready: " + ", ".join(blockers))
        now = utc_now()
        if assignment.queue_class == "normal":
            task, _, _ = await self.task_service.change_status(
                task.id,
                TaskStatus.ACTIVE,
                reason="Atomic agent work begin",
                actor_type="agent",
                actor_id=actor.id,
                trace_id=data.trace_id,
                expected_version=task.version,
                commit=False,
            )
            if task is None:
                raise AgentConflictError("Task could not be activated")
            await self._follow_actual_dates(task, started=True)
        else:
            await self.task_service.reserve_task_version(task, task.version)
        if data.branch_url:
            await self._record_work_links(task, [data.branch_url])
        task.claim_generation += 1
        task.claim_id = secrets.token_hex(24)
        task.execution_mode = "scheduled"
        task.claimed_by = actor.id
        task.claim_expires_at = now + timedelta(seconds=data.lease_seconds)
        assignment.state = "accepted"
        assignment.task_version = task.version
        actor.queue_revision += 1
        observed_model = resolved_model_id if model_aware_request else data.model
        strict_review = await different_publisher_required(self.db, task.project_id)
        # Select the intended binding independently of the worker's report. A
        # report must never select a different eligible model for a planned task.
        planned_id = task.planned_binding_id if task.planned_actor_id == actor.id else None
        binding_id = selected_binding.id if selected_binding else planned_id
        if rework_evidence:
            binding_id = rework_evidence["worker_binding"]["binding_id"]
        provenance = await actor_provenance(
            self.db, actor, observed_model=None,
            binding_id=binding_id, lock=True,
        )
        expected_alias = provenance.get("configured_model_alias")
        if binding_id and not expected_alias:
            raise AgentRoutingConflictError("execution_publisher_unverifiable",
                "The planned model binding is no longer available. Refresh the assignment.")
        if observed_model and expected_alias and not matches_runtime_model(observed_model, expected_alias):
            raise AgentRoutingConflictError(
                "execution_publisher_unverifiable" if strict_review else "resolved_model_mismatch",
                "The reported model must match the configured runtime alias.",
                assignment_id=assignment.id, observed_model_sha256=opaque_value_digest(observed_model))
        if not model_aware_request:
            configured_model_alias = expected_alias
            if observed_model and expected_alias:
                resolved_model_id = observed_model
                model_match_basis = "configured_alias"
        if strict_review and not (observed_model and provenance["publisher_key"] and provenance["profile_id"]):
            raise AgentRoutingConflictError("execution_publisher_unverifiable",
                "The authenticated worker must report a uniquely bound model with a known publisher.")
        if rework_evidence:
            if rework_binding_identity(provenance) != rework_evidence["worker_binding"]:
                raise AgentRoutingConflictError("execution_publisher_unverifiable", "The supervised rework binding changed.")
            provenance["supervised_rework"] = rework_evidence
        run = AgentRun(
            task_id=task.id,
            actor_id=actor.id,
            assignment_id=assignment.id,
            execution_provenance={
                **provenance,
                "source": "authenticated_work_begin",
                "reported_model": observed_model,
                "different_publisher_required": strict_review,
                "independently_attested": False,
            },
            claim_generation=task.claim_generation,
            status="running",
            trace_id=data.trace_id,
            harness_kind=declared_harness(data.metadata)[0],
            harness_session_id=declared_harness(data.metadata)[1],
            model_binding_id=(
                selected_binding.id if selected_binding is not None else None
            ),
            model_binding_revision=(
                selected_binding.revision if selected_binding is not None else None
            ),
            configured_model_alias=configured_model_alias,
            resolved_model_id=resolved_model_id,
            model_trust_state=(
                "matched"
                if model_match_basis
                else "unverifiable"
                if (data.model or "").strip()
                else "unreported"
            ),
            model_match_basis=model_match_basis,
            model=(
                resolved_model_id
                if model_aware_request
                else data.model
            ),
            tool_name=data.tool_name,
            run_metadata=json.dumps(data.metadata, ensure_ascii=False, default=str),
            artifact_links="[]",
            idempotency_key=idempotency_key,
            started_at=now,
            heartbeat_at=now,
        )
        self.db.add(run)
        await self.db.flush()
        from app.services.supplier_run_service import SupplierRunService
        await SupplierRunService(self.db).on_run_started(run)
        # Project the flushed claim into the preloaded graph without mutating actor membership.
        from sqlalchemy.orm.attributes import set_committed_value
        set_committed_value(task, "claimed_agent", actor)
        task.__dict__["_agent_working"] = True
        response = AgentWorkBeginResponse(
            assignment=self._execution_assignment_view(
                assignment, run,
                model_binding=selected_binding,
                binding_loaded=model_aware_request,
            ),
            task=self.task_service.task_to_response(task),
            run=self.run_response(run),
            claim_id=task.claim_id,
            claim_generation=task.claim_generation,
            claim_expires_at=task.claim_expires_at,
            queue_revision=actor.queue_revision,
        )
        await self.task_service.record_task_event(
            task.id,
            "agent.work_began",
            {
                "assignment_id": assignment.id,
                "run_id": run.id,
                "queue_class": assignment.queue_class,
                "claim_generation": task.claim_generation,
                "claim_expires_at": task.claim_expires_at.isoformat(),
                "task_version": task.version,
                "model_binding_id": run.model_binding_id,
                "model_binding_revision": run.model_binding_revision,
                "model_trust_state": run.model_trust_state,
                "model_match_basis": run.model_match_basis,
                "model_evidence_source": (
                    "worker_report"
                    if model_match_basis
                    else "legacy_report"
                    if run.model_trust_state == "unverifiable"
                    else "unreported"
                ),
                "model_attested": False,
            },
            actor_type="agent",
            actor_id=actor.id,
            trace_id=data.trace_id,
            idempotency_key=idempotency_key,
        )
        await self._record_idempotency(
            actor,
            "work.begin",
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
            self._live_fence_receipt(response),
        )
        await commit_or_flush(self.db)
        return response

    @atomic_command
    async def submit(
        self,
        actor: AgentActor,
        data: AgentWorkSubmit,
        *,
        idempotency_key: str,
    ) -> AgentWorkTerminalResponse:
        """Atomically finish, resolve, fulfill, and release assigned work."""
        return await self._terminal_work(
            actor,
            data,
            idempotency_key=idempotency_key,
            success=True,
        )

    @atomic_command
    async def renew_work(
        self,
        actor: AgentActor,
        data: AgentWorkRenew,
        *,
        idempotency_key: str,
    ) -> AgentWorkBeginResponse:
        """Atomically renew an accepted assignment's live claim and heartbeat."""
        self._require_any_scope(actor, "work:execute")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        hint = await self._assignment_lock_hint(data.assignment_id)
        if hint is None or hint[1] != actor.id:
            raise AgentPermissionError("Assignment does not belong to this actor")
        task = await self._lock_task(hint[0])
        if task is None:
            raise NotFoundError("Assignment, task, or run not found")
        current_hint = await self._assignment_lock_hint(data.assignment_id)
        if (
            current_hint is None
            or current_hint[0] != task.id
            or current_hint[1] != actor.id
        ):
            raise AgentPermissionError("Assignment does not belong to this actor")
        actor = (await self._lock_actors((actor.id,))).get(actor.id)
        if actor is None:
            raise AgentPermissionError("Assignment actor is missing")
        task_assignments = await self._lock_task_assignments(task.id)
        assignment = next(
            (item for item in task_assignments if item.id == data.assignment_id),
            None,
        )
        if assignment is None or assignment.actor_id != actor.id:
            raise AgentPermissionError("Assignment does not belong to this actor")
        request_payload = data.model_dump(mode="json")
        if data.interruption_checkpoint is None:
            request_payload.pop("interruption_checkpoint")
        replay = await self._idempotent_replay(
            actor,
            "work.renew",
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
        )
        if replay:
            return await self._replay_live_fence_receipt(actor, replay)
        try:
            self._validate_assignment_actor(actor, "execution")
        except ValueError as exc:
            raise AgentConflictError(
                "Assignment actor is no longer eligible for execution"
            ) from exc
        runs = await self._lock_task_runs(task.id, run_ids=(data.run_id,))
        run = runs[0] if runs else None
        if task is None or run is None:
            raise NotFoundError("Assignment, task, or run not found")
        if (
            assignment.state != "accepted"
            or run.status != LIVE_RUN_STATE
            or run.assignment_id != assignment.id
            or run.actor_id != actor.id
        ):
            raise AgentConflictError("Work is not active and renewable")
        versions = await live_task_versions(self.db, task, assignment)
        self._validate_fence(task, actor, data.claim_id, data.claim_generation)
        if data.expected_task_version not in versions:
            raise TaskVersionConflictError(
                data.expected_task_version,
                self.task_service._metadata_from_task(task),
            )
        self._require_current_execution_policy(task)
        if self._interrupted([run]):
            raise AgentConflictError("The worker already sealed this execution. Replay its original checkpoint.")
        if data.interruption_checkpoint:
            from app.services.review_provenance import record_terminal_observation
            checkpoint = data.interruption_checkpoint
            await record_terminal_observation(self.db, actor, run, checkpoint.observed_model, submitting=False,
                output_state=checkpoint.output_state, commit_urls=checkpoint.commit_urls, checkpoint=True)
            captured = dict(run.execution_provenance["interruption_checkpoint"], renew_key=idempotency_key)
            run.execution_provenance = {**run.execution_provenance, "interruption_checkpoint": captured}
        await self.task_service.reserve_task_version(task, task.version)
        now = utc_now()
        task.claim_expires_at = now + timedelta(seconds=data.lease_seconds)
        run.heartbeat_at = now
        assignment.task_version = task.version
        response_ids = {
            "assignment_id": assignment.id,
            "run_id": run.id,
            "task_id": task.id,
        }
        response = AgentWorkBeginResponse(
            assignment=self._execution_assignment_view(assignment, run),
            task=self.task_service.task_to_response(task),
            run=self.run_response(run),
            claim_id=task.claim_id,
            claim_generation=task.claim_generation,
            claim_expires_at=task.claim_expires_at,
            queue_revision=actor.queue_revision,
        )
        await self.task_service.record_task_event(
            task.id,
            "agent.work_renewed",
            {
                **response_ids,
                "claim_generation": task.claim_generation,
                "claim_expires_at": task.claim_expires_at.isoformat(),
                "task_version": task.version,
            },
            actor_type="agent",
            actor_id=actor.id,
            idempotency_key=idempotency_key,
        )
        await self._record_idempotency(
            actor,
            "work.renew",
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
            self._live_fence_receipt(response),
        )
        await commit_or_flush(self.db)
        return response

    @atomic_command
    async def fail(
        self,
        actor: AgentActor,
        data: AgentWorkTerminal,
        *,
        idempotency_key: str,
    ) -> AgentWorkTerminalResponse:
        """Atomically finish failure, release the fence, and signal recovery."""
        return await self._terminal_work(
            actor,
            data,
            idempotency_key=idempotency_key,
            success=False,
        )

    async def _terminal_work(
        self,
        actor: AgentActor,
        data: AgentWorkSubmit | AgentWorkTerminal,
        *,
        idempotency_key: str,
        success: bool,
    ) -> AgentWorkTerminalResponse:
        self._require_any_scope(actor, "work:execute")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        operation = "work.submit" if success else "work.fail"
        hint = await self._assignment_lock_hint(data.assignment_id)
        if hint is None or hint[1] != actor.id:
            raise AgentPermissionError("Assignment does not belong to this actor")
        task = await self._lock_task(hint[0])
        if task is None:
            raise NotFoundError("Assignment, task, or run not found")
        current_hint = await self._assignment_lock_hint(data.assignment_id)
        if (
            current_hint is None
            or current_hint[0] != task.id
            or current_hint[1] != actor.id
        ):
            raise AgentPermissionError("Assignment does not belong to this actor")
        actor = (await self._lock_actors((actor.id,))).get(actor.id)
        if actor is None:
            raise AgentPermissionError("Assignment actor is missing")
        task_assignments = await self._lock_task_assignments(task.id)
        assignment = next(
            (item for item in task_assignments if item.id == data.assignment_id),
            None,
        )
        if assignment is None or assignment.actor_id != actor.id:
            raise AgentPermissionError("Assignment does not belong to this actor")
        request_payload = data.model_dump(mode="json")
        if data.observed_model is None:
            request_payload.pop("observed_model")
        if request_payload.get("base_commit_url") is None:
            request_payload.pop("base_commit_url", None)
        if not success:
            if data.output_state is None:
                request_payload.pop("output_state")
            if not data.commit_urls:
                request_payload.pop("commit_urls")
        replay = await self._idempotent_replay(
            actor,
            operation,
            "assignment",
            data.assignment_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                return AgentWorkTerminalResponse.model_validate(snapshot)
            raise AgentConflictError("Idempotent terminal receipt is unavailable")
        try:
            self._validate_assignment_actor(actor, "execution")
        except ValueError as exc:
            raise AgentConflictError(
                "Assignment actor is no longer eligible for execution"
            ) from exc
        runs = await self._lock_task_runs(task.id, run_ids=(data.run_id,))
        run = runs[0] if runs else None
        if task is None or run is None:
            raise NotFoundError("Assignment, task, or run not found")
        if assignment.actor_id != actor.id or run.actor_id != actor.id:
            raise AgentPermissionError("Work belongs to another actor")
        if (
            assignment.state != "accepted"
            or run.status != LIVE_RUN_STATE
            or run.assignment_id != assignment.id
            or run.task_id != task.id
            or run.claim_generation != data.claim_generation
        ):
            raise AgentConflictError("Work is not active")
        versions = await live_task_versions(self.db, task, assignment)
        self._validate_fence(task, actor, data.claim_id, data.claim_generation)
        if data.expected_task_version not in versions:
            raise TaskVersionConflictError(
                data.expected_task_version,
                self.task_service._metadata_from_task(task),
            )
        if success:
            self._require_current_execution_policy(task)
            await require_observed_head(self.db, task, assignment, data)
        # Recorded criterion progress reserves this command's version before the status changes.
        received_version = task.version
        initial = run.execution_provenance or {}
        strict = (initial.get("different_publisher_required")
                  or await different_publisher_required(self.db, task.project_id))
        if (strict or initial.get("interruption_checkpoint")
                or (initial.get("configured_model_alias") and data.observed_model)):
            from app.services.review_provenance import record_terminal_observation
            await record_terminal_observation(
                self.db, actor, run, data.observed_model, submitting=success, require_publisher=bool(strict),
                output_state=getattr(data, "output_state", None), commit_urls=data.commit_urls, evidence=data.evidence)
        if run.execution_provenance:
            # Review independence counts a profile changed during the run as a second contributor.
            run.execution_provenance = {**run.execution_provenance, "terminal_profile_id": actor.profile_id}
        now = utc_now()
        run.status = "succeeded" if success else data.status
        run.ended_at = now
        run.heartbeat_at = now
        run.summary = data.summary
        run.error = None if success else data.error
        if success:
            if data.criterion_progress or task.brief:
                from app.schemas.task_brief import ProgressWrite
                from app.services.task_brief_service import TaskBriefService
                await TaskBriefService(self.db).write_progress(task.id, ProgressWrite(expected_version=task.version,
                    criteria=data.criterion_progress, artifacts=data.artifact_links), fenced_submission=True,
                    candidate={"assignment_id": assignment.id, "run_id": run.id, "commit_url": data.commit_url,
                        "commit_urls": data.commit_urls, "pr_url": data.pr_url, "base_commit_url": data.base_commit_url})
            run.artifact_links = json.dumps(data.artifact_links, ensure_ascii=False)
            if data.commit_urls and run.execution_provenance:
                run.execution_provenance = {**run.execution_provenance, "submitted_commit_urls": data.commit_urls}
            if data.base_commit_url and run.execution_provenance:
                run.execution_provenance = {**run.execution_provenance, "submitted_base_commit_url": data.base_commit_url}
            run.commit_url = data.commit_url
            run.pr_url = data.pr_url
            task, _, _ = await self.task_service.change_status(
                task.id,
                TaskStatus.RESOLVED,
                reason="Agent submitted evidence for verification",
                actor_type="agent",
                actor_id=actor.id,
                expected_version=received_version,
                commit=False,
            )
            if task is None:
                raise AgentConflictError("Task could not be resolved")
            await self._follow_actual_dates(task, started=False)
            await self._record_work_links(task, self._submitted_github_links(data))
            assignment.state = "fulfilled"
            event_type = "agent.work_submitted"
        else:
            await self.task_service.reserve_task_version(task, task.version)
            assignment.state = "cancelled"
            assignment.reason = data.error or data.summary or "Worker requested recovery"
            event_type = "agent.work_recovery_required"
        task.claimed_by = None
        task.claim_expires_at = None
        task.claim_id = None
        task.__dict__["_agent_working"] = False
        assignment.task_version = task.version
        actor.queue_revision += 1
        evidence = data.evidence
        response = AgentWorkTerminalResponse(
            assignment=self._execution_assignment_view(assignment, run),
            task=self.task_service.task_to_response(task),
            run=self.run_response(run),
            recovery_required=not success,
        )
        await self.task_service.record_task_event(
            task.id,
            event_type,
            {
                "assignment_id": assignment.id,
                "run_id": run.id,
                "run_status": run.status,
                "task_version": task.version,
                "summary": data.summary,
                "evidence": evidence,
            },
            actor_type="agent",
            actor_id=actor.id,
            idempotency_key=idempotency_key,
        )
        await self._record_idempotency(
            actor,
            operation,
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    @staticmethod
    def _reviewed_submission(task, run, submission, candidate, submission_sha256):
        if submission is None and candidate is None:
            return None
        submitted_task = submission["task"] if submission is not None else {}
        submitted_run = submission["run"] if submission is not None else {}
        brief = submitted_task.get("brief") if submission is not None else task.brief
        identity = candidate or {}
        return {
            "run_id": run.id if submission is not None else None,
            "actor_id": run.actor_id if submission is not None else None,
            "task_version": identity.get("task_version", submitted_task.get("version")),
            "submitted_task_version": submitted_task.get("version"),
            "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision,
            "candidate_digest": identity.get("digest"),
            "submission_sha256": identity.get("submission_sha256", submission_sha256),
            "commit_url": identity.get("commit_url") or submitted_run.get("commit_url"),
            "pr_url": identity.get("pr_url") or submitted_run.get("pr_url"),
            "criteria": AgentWorkService._criterion_revisions(brief),
        }

    @staticmethod
    def _criterion_revisions(brief):
        return [{"id": item["id"], "revision": item["revision"]} for item in (brief or {}).get("acceptance_criteria", [])]

    async def _findings_basis(self, task, submitted_run, reviewed_submission):
        """The criteria that review findings must name.

        They are those of the reviewed submission. Work that no agent submission stands
        for, such as manual work, is reviewed against the task's current brief. A
        submission the server can no longer match to the task keeps its findings refused.
        """
        from app.services.review_provenance import returned_to_work

        if reviewed_submission is not None:
            return reviewed_submission["criteria"]
        if submitted_run is not None and not await returned_to_work(self.db, task, submitted_run):
            return []
        return self._criterion_revisions(task.brief)

    @staticmethod
    def _review_findings(evidence):
        from app.services.agent_routing_service import AgentRoutingConflictError

        findings = evidence.get("criteria")
        if findings is None or isinstance(findings, str):
            findings = []
        if not isinstance(findings, list):
            raise AgentRoutingConflictError("verification_criterion_stale", "Review criteria must be a list of revisioned entries.")
        if "criterion_id" in evidence or "criterion_revision" in evidence:
            findings = [*findings, {"id": evidence.get("criterion_id"), "revision": evidence.get("criterion_revision")}]
        return findings

    @staticmethod
    def _validate_review_findings(findings, criteria):
        from app.services.agent_routing_service import AgentRoutingConflictError

        revisions = {item["id"]: item["revision"] for item in criteria}
        for finding in findings:
            criterion_id = finding.get("id") if isinstance(finding, dict) else None
            revision = finding.get("revision") if isinstance(finding, dict) else None
            if not isinstance(criterion_id, str) or type(revision) is not int:
                raise AgentRoutingConflictError("verification_criterion_stale", "Each review finding needs a criterion ID and integer revision.")
            if revisions.get(criterion_id) != revision:
                raise AgentRoutingConflictError(
                    "verification_criterion_stale", "Review findings must refer to a criterion at its submitted revision.",
                    criterion_id=criterion_id, criterion_revision=revision,
                )

    @staticmethod
    def _rework_disposition(worker_id, pm_id, mode, reasons, budget):
        return AgentReworkHandoff(
            state="held" if reasons else "ready", worker_actor_id=worker_id,
            owner_role="pm" if reasons else "worker", owner_actor_id=pm_id if reasons else worker_id,
            effective_mode=mode.value, reason_codes=reasons, **budget,
        )

    @atomic_command
    async def review(
        self,
        actor: AgentActor,
        data: AgentReviewVerdict,
        *,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> AgentReviewVerdictResponse:
        """Apply an independent verification verdict and optional rework handback."""
        self._require_any_scope(actor, "verification:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        hint = await self._assignment_lock_hint(data.assignment_id)
        if hint is None:
            raise NotFoundError("Review assignment or task not found")
        if hint[1] != actor.id:
            raise AgentPermissionError("Review belongs to another actor")
        from app.services.review_provenance import (
            compatibility_submission_candidate, latest_submitted_run, observe_review_candidate,
            require_recorded_candidate_head, verify_verdict, worker_submission_receipt,
        )
        observed_candidate = await observe_review_candidate(self.db, data.assignment_id, actor.id) if data.verdict == "pass" else None
        task = await self._lock_task(hint[0])
        if task is None:
            raise NotFoundError("Review assignment or task not found")
        current_hint = await self._assignment_lock_hint(data.assignment_id)
        if current_hint is None or current_hint[0] != task.id:
            raise AgentConflictError("Review assignment changed while acquiring task ownership")
        actor_ids = {actor.id, current_hint[1]}
        submitted_run = await latest_submitted_run(self.db, task) if data.verdict == "reject" else None
        if submitted_run is not None:
            actor_ids.add(submitted_run.actor_id)
        locked_actors = await self._lock_actors(actor_ids)
        principal = locked_actors.get(actor.id)
        if principal is None:
            raise AgentPermissionError("Review actor is missing")
        self._require_any_scope(principal, "verification:write")
        actor = principal
        task_assignments = await self._lock_task_assignments(task.id)
        assignment = next(
            (item for item in task_assignments if item.id == data.assignment_id),
            None,
        )
        if (
            assignment is None
            or assignment.task_id != task.id
            or assignment.actor_id != current_hint[1]
        ):
            raise AgentConflictError("Review assignment changed while acquiring row locks")
        command, request_payload = self._audited_command_request(
            data,
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        )
        replay = await self._idempotent_replay(
            actor,
            "verification.verdict",
            "assignment",
            data.assignment_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                return AgentReviewVerdictResponse.model_validate(snapshot)
            raise AgentConflictError("Idempotent verification receipt is unavailable")
        await require_task_actor(self.db, task, actor, "verification")
        review_boundary = await self._require_team_dispatch_member(actor, assignment.actor_id, project_id=task.project_id)
        if (
            self._is_model_aware_assignment(assignment)
            and (await self._verification_rollout(actor, assignment.actor_id, task.project_id))[0].status().effective_mode
            != AgentRoutingRolloutMode.ENFORCED
        ):
            from app.services.agent_routing_service import (
                AgentRoutingConflictError,
            )

            raise AgentRoutingConflictError(
                "model_aware_assignment_inactive",
                "A queued model-aware verification assignment cannot be reviewed "
                "while enforcement is inactive",
                assignment_id=assignment.id,
            )
        if assignment.actor_id != actor.id:
            raise AgentPermissionError("Review belongs to another actor")
        assignment_actor = locked_actors.get(assignment.actor_id)
        if assignment_actor is None:
            raise AgentConflictError("Review assignment actor is missing")
        try:
            self._validate_assignment_actor(assignment_actor, "verification")
        except ValueError as exc:
            raise AgentConflictError(
                "Review assignment actor is no longer eligible for verification"
            ) from exc
        if assignment.purpose != "verification" or assignment.state not in LIVE_ASSIGNMENT_STATES:
            raise AgentConflictError("Assignment is not active verification work")
        if task.status != TaskStatus.RESOLVED.value:
            raise AgentConflictError("Verification requires a resolved task")
        if (
            assignment.not_before is not None
            and as_utc(assignment.not_before) > as_utc(utc_now())
        ):
            raise AgentConflictError(
                "Verification assignment is not actionable before not_before"
            )
        if not assignment_matches(task, assignment):
            raise AgentConflictError(
                "Verification assignment is stale; PM must refresh verification ownership"
            )
        await require_window_authority(self.db, task, assignment)
        if task.version != data.expected_task_version:
            raise TaskVersionConflictError(
                data.expected_task_version,
                self.task_service._metadata_from_task(task),
            )
        strict_review = await different_publisher_required(self.db, task.project_id)
        verified_review = (strict_review or bool((assignment.review_selection or {}).get("review_evidence"))
                           or data.reviewed_packet_sha256 is not None)
        candidate = None
        if verified_review:
            candidate = await verify_verdict(self.db, task, task_assignments, assignment, actor, data, observed_candidate)
        else:
            await require_independent_profile(self.db, task_assignments, actor, assignment.reviewer_profile_id,
                                              task_id=task.id)
            if data.observed_model:
                from app.services.review_provenance import actor_provenance
                reviewer = await actor_provenance(self.db, actor, binding_id=assignment.model_binding_id, lock=True)
                if (reviewer["configured_model_alias"] or assignment.model_binding_id) and not matches_runtime_model(
                        data.observed_model, reviewer["configured_model_alias"]):
                    raise AgentRoutingConflictError("verification_publisher_unverifiable",
                        "The reported review model must match the configured alias.")
        findings = self._review_findings(data.evidence)
        if data.verdict == "pass" and (not verified_review or findings or data.reviewed_candidate_digest is not None):
            submitted_run = await latest_submitted_run(self.db, task)
        submission = None
        submission_sha256 = None
        if submitted_run is not None and (candidate is None or candidate.get("run_id") == submitted_run.id):
            receipt = await worker_submission_receipt(self.db, task, submitted_run)
            if receipt is not None:
                record, submission = receipt
                submission_sha256 = record.request_hash
                if not verified_review:
                    candidate = await compatibility_submission_candidate(self.db, task, record, submission)
                    if data.verdict == "pass" and candidate and candidate["pr_url"]:
                        await require_recorded_candidate_head(self.db, task, candidate)
        candidate_digest = (candidate or {}).get("digest")
        if not verified_review and data.reviewed_candidate_digest is not None and data.reviewed_candidate_digest != candidate_digest:
            from app.services.agent_routing_service import AgentRoutingConflictError

            raise AgentRoutingConflictError(
                "verification_candidate_stale", "Refresh the review assignment and review its exact submitted candidate.",
            )
        from app.services.task_brief_service import TaskBriefService
        brief_service = TaskBriefService(self.db)
        merge_pending = None
        if data.verdict == "pass":
            from app.services.delivery_merge_gate import merge_hold
            merge_pending = await merge_hold(self.db, task)
        await brief_service.require_review(task, accepting=data.verdict == "pass", merge_gate=merge_pending is None,
                                           defer_prerequisites=True)
        reviewed_submission = None
        if findings or data.verdict == "reject" or (not verified_review and candidate and candidate["pr_url"]):
            reviewed_submission = self._reviewed_submission(task, submitted_run, submission, candidate, submission_sha256)
            if findings:
                self._validate_review_findings(
                    findings, await self._findings_basis(task, submitted_run, reviewed_submission))
        if merge_pending is not None:
            # Every check passed except the merge: keep the pass as a non-closing approval.
            return await self._record_merge_approval(
                task=task, assignment=assignment, actor=actor, data=data, candidate=candidate,
                submitted_run=submitted_run, hold=merge_pending, command=command,
                idempotency_key=idempotency_key, request_payload=request_payload,
            )
        source, budget = None, {}
        rework_worker: Optional[AgentActor] = None
        worker_id, rework_pm_id, mode = None, None, None
        rework_reasons: list[str] = []
        if data.verdict == "reject":
            from app.models.task_brief import TaskReviewRecord
            from app.schemas.task_routing import DEFAULT_FAILED_RUN_LIMIT

            rework_pm_id = review_boundary.responsible_pm(task.project_id) if review_boundary is not None else assignment.assigned_by_actor_id
            if submission is not None:
                source = next(item for item in task_assignments if item.id == submitted_run.assignment_id)
                worker_id = source.actor_id
                rework_worker = locked_actors.get(worker_id)
                if data.rework_actor_id not in (None, worker_id):
                    rework_reasons.append("rework_worker_mismatch")
                if review_boundary is not None:
                    if worker_id not in review_boundary.member_actor_ids:
                        rework_reasons.append("rework_worker_outside_topology")
                    elif worker_id not in review_boundary.runtime_ready_actor_ids:
                        rework_reasons.append("rework_worker_runtime_not_ready")
                worker_blocker = await self._rework_worker_blocker(rework_worker, task.project_id)
                if worker_blocker is not None:
                    rework_reasons.append(worker_blocker)
            else:
                rework_reasons.append("rework_submission_owner_unavailable")
            mode = await self._resolve_rework_mode(rework_worker or assignment_actor, project_id=task.project_id)
            prior_rejections = await self.db.scalar(select(func.count(TaskReviewRecord.id)).where(
                TaskReviewRecord.task_id == task.id, TaskReviewRecord.verdict == "reject",
            ))
            routing = (task.brief or {}).get("routing") or {}
            limit = routing.get("escalate_after_failed_runs", DEFAULT_FAILED_RUN_LIMIT)
            count = prior_rejections + 1
            budget = {"rejected_candidates": count, "failed_run_limit": limit}
            if count >= limit:
                rework_reasons.append("rework_retry_budget_exhausted")
        new_status = TaskStatus.CLOSED if data.verdict == "pass" else TaskStatus.ACTIVE
        task, _, _ = await self.task_service.change_status(
            task.id,
            new_status,
            reason=data.reason or f"Verification {data.verdict}",
            review_evidence=json.dumps(data.evidence, ensure_ascii=False),
            review_rework=data.verdict == "reject",
            actor_type="agent",
            actor_id=actor.id,
            correlation_id=command.correlation_id,
            expected_version=task.version,
            idempotency_key=idempotency_key,
            commit=False,
        )
        if task is None:
            raise AgentConflictError("Verification transition failed")
        assignment.state = "fulfilled"
        assignment.task_version = task.version
        assignment_actor.queue_revision += 1
        rework: Optional[AgentTaskAssignment] = None
        rework_snapshot: dict[str, Any] | None = None
        if rework_worker is not None and not rework_reasons:
            rework_snapshot = self._routing_lineage_snapshot(
                task=task,
                source_assignments=task_assignments,
                transition="rework",
                provisional_actor_id=rework_worker.id,
                reason=data.reason or "Verification rejected",
                evidence=data.evidence,
            )
            # A legacy submission can keep its configured worker and review floor.
            # Governed routing and strict publisher evidence take their own paths.
            reviewer_profile_id = None
            if (not strict_review and source is not None and source.actor_id == rework_worker.id
                    and source.team_member_id == task.assignee_id
                    and source.model_binding_id is None
                    and (not self._is_model_aware_assignment(source)
                         or self._legacy_rework_issued(source) or self._supervised_recovery(source))
                    and not rework_snapshot["prior_decisions"] and not rework_snapshot["model_tier_change"]["eligible"]
                    and rework_worker.id != assignment_actor.id
                    and (rework_worker.profile_id is None or rework_worker.profile_id != assignment_actor.profile_id)):
                rework_snapshot["supervised_actor_id"] = rework_worker.id
                reviewer_profile_id = source.reviewer_profile_id or assignment.reviewer_profile_id or assignment_actor.profile_id
            rework = AgentTaskAssignment(
                task_id=task.id,
                actor_id=rework_worker.id,
                team_member_id=task.assignee_id,
                purpose="execution",
                queue_class="rework",
                state="queued",
                queue_rank=data.rework_queue_rank,
                assigned_by_actor_id=actor.id,
                reviewer_profile_id=reviewer_profile_id,
                task_version=task.version,
                routing_snapshot=self._serialize_routing_snapshot(
                    rework_snapshot
                ),
                reason=data.reason or "Verification rejected",
            )
            self.db.add(rework)
            rework_worker.queue_revision += 1
            await self.db.flush()
        response = AgentReviewVerdictResponse(
            review_assignment=self.assignment_response(assignment),
            task=self.task_service.task_to_response(task),
            rework_assignment=self.assignment_response(rework) if rework else None,
        )
        verdict_event = await self.task_service.record_task_event(
            task.id,
            "agent.verification_verdict",
            {
                "assignment_id": assignment.id,
                "verdict": data.verdict,
                "reason": data.reason,
                "evidence": data.evidence,
                "review_selection": assignment.review_selection,
                "observed_model": data.observed_model,
                "reviewed_candidate_digest": candidate_digest,
                "reviewed_packet_sha256": data.reviewed_packet_sha256,
                "reviewed_task_version": data.expected_task_version,
                "brief_revision": task.brief_revision,
                "artifact_revision": task.artifact_revision,
                "reviewed_submission": reviewed_submission,
                "rework_assignment_id": rework.id if rework else None,
                "routing_selection_pending": bool(rework_snapshot and rework_snapshot["selection_pending"]),
                "rework_actor_id": worker_id,
                "rework_pm_actor_id": rework_pm_id,
                "rework_budget": budget,
                "rework_stop_codes": rework_reasons,
                "routing_lineage_digest": (
                    hashlib.sha256(
                        canonical_routing_json_bytes(rework_snapshot)
                    ).hexdigest()
                    if rework_snapshot is not None
                    else None
                ),
                "routing_failure_category": (
                    rework_snapshot["cause"]["category"]
                    if rework_snapshot is not None
                    else None
                ),
                "task_version": task.version,
                "rationale": command.rationale,
            },
            actor_type="agent",
            actor_id=actor.id,
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
        )
        if rework is not None:
            assert mode is not None and rework_snapshot is not None
            read = ReworkReadCache(modes={(rework.actor_id, task.project_id): mode})
            if strict_review and mode != AgentRoutingRolloutMode.ENFORCED:
                await self.db.flush()
                read.assignments[(rework.id, task.version, rework_worker.id)] = await supervised_rework_evidence(
                    self.db, task, rework, rework_worker, rework_snapshot, cache=read,
                    issuing_verdict=(assignment, verdict_event.id),
                )
            blockers = await self._start_blockers(task, rework, utc_now(), rework_read=read)
            response.rework_handoff = self._rework_disposition(rework.actor_id, rework_pm_id, mode, blockers, budget)
            if "routing_selection_pending" in blockers:
                routing_reason = "fresh_selection_required"
            elif blockers:
                routing_reason = "rework_start_blocked"
            else:
                routing_reason = "supervised_rework_ready"
            lineage_digest = hashlib.sha256(
                canonical_routing_json_bytes(rework_snapshot)
            ).hexdigest()
            failure_category = rework_snapshot["cause"]["category"]
            await record_routing_operational_event(
                self.db,
                event=RoutingOperationalEvent.VERIFIER_REJECTED,
                task_id=task.id,
                actor_id=actor.id,
                correlation_id=command.correlation_id,
                idempotency_key=idempotency_key,
                values={
                    "task_version": task.version,
                    "policy_version": ROUTING_POLICY_VERSION,
                    "assignment_id": assignment.id,
                    "actor_id": actor.id,
                    "review_mode": rework_snapshot["review_floor"][
                        "review_mode"
                    ],
                    "failure_category": failure_category,
                    "lineage_digest": lineage_digest,
                    "reason_codes": ["verifier_rejected"],
                },
            )
            await record_routing_operational_event(
                self.db,
                event=RoutingOperationalEvent.REWORK_CREATED,
                task_id=task.id,
                actor_id=actor.id,
                correlation_id=command.correlation_id,
                idempotency_key=idempotency_key,
                values={
                    "task_version": task.version,
                    "policy_version": ROUTING_POLICY_VERSION,
                    "source_assignment_id": assignment.id,
                    "rework_assignment_id": rework.id,
                    "actor_id": rework.actor_id,
                    "failure_category": failure_category,
                    "lineage_digest": lineage_digest,
                    "reason_codes": [routing_reason],
                },
            )
        elif mode is not None:
            response.rework_handoff = self._rework_disposition(worker_id, rework_pm_id, mode, rework_reasons, budget)
        await self._record_idempotency(
            actor,
            "verification.verdict",
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    async def _record_merge_approval(self, *, task, assignment, actor, data, candidate, submitted_run, hold, command,
                                     idempotency_key, request_payload) -> AgentReviewVerdictResponse:
        """Keep a verified pass as a non-closing approval while the delivery merge is not verified."""
        from app.services import merge_approval_service as approvals
        from app.services.review_provenance import latest_submitted_run

        if submitted_run is None:
            submitted_run = await latest_submitted_run(self.db, task)
        previous = await approvals.latest_for_task(self.db, task.id)
        approval = await approvals.record_approval(
            self.db, task=task, assignment=assignment, actor=actor, data=data, candidate=candidate,
            submitted_run=submitted_run, hold=hold,
        )
        event = approvals.approval_event(approval, hold, task_version=task.version, rationale=command.rationale)
        # Only the creation event establishes authorization. Reused approvals
        # must never acquire a new original authorization from a later verdict.
        event["authorization_digest"] = (
            approvals.approval_authorization_digest(approval, assignment)
            if previous is None or approval.id > previous.id else None
        )
        await self.task_service.record_task_event(
            task.id, "agent.verification_approval", event,
            actor_type="agent", actor_id=actor.id, correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
        )
        response = AgentReviewVerdictResponse(
            review_assignment=self.assignment_response(assignment),
            task=self.task_service.task_to_response(task),
            merge_approval=await approvals.receipt(self.db, task, approval),
        )
        response.task.merge_hold = hold
        await self._record_idempotency(
            actor, "verification.verdict", "assignment", assignment.id, idempotency_key, request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    async def get_merge_approval(self, actor: AgentActor, assignment_id: int) -> AgentMergeApprovalReceipt:
        """Read this reviewer's latest merge approval for one review assignment."""
        from app.services import merge_approval_service as approvals

        self._require_any_scope(actor, "verification:read", "verification:write")
        approval = await approvals.latest_for_assignment(self.db, assignment_id, actor.id)
        task = await self.task_service.get_by_id(approval.task_id) if approval is not None else None
        if approval is None or task is None:
            raise LookupError("Merge approval not found")
        return await approvals.receipt(self.db, task, approval)

    @atomic_command
    async def close_after_merge(
        self, actor: AgentActor, data: AgentMergeClose, *, idempotency_key: str, rationale: str, correlation_id: str,
    ) -> AgentMergeCloseResponse:
        """Close a task from the reviewer's pending approval once the merge of that candidate is verified."""
        from app.services import merge_approval_service as approvals
        from app.services.delivery_merge_gate import require_merged_delivery
        from app.models.task_merge_approval import TaskMergeApproval
        from app.services.review_provenance import different_publisher_required

        self._require_any_scope(actor, "verification:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        hint = await self._assignment_lock_hint(data.assignment_id)
        if hint is None:
            raise NotFoundError("Review assignment or task not found")
        if hint[1] != actor.id:
            raise AgentPermissionError("Review belongs to another actor")
        task = await self._lock_task(hint[0])
        if task is None:
            raise NotFoundError("Review assignment or task not found")
        locked_actors = await self._lock_actors({actor.id})
        principal = locked_actors.get(actor.id)
        if principal is None:
            raise AgentPermissionError("Review actor is missing")
        self._require_any_scope(principal, "verification:write")
        actor = principal
        assignment = next((item for item in await self._lock_task_assignments(task.id) if item.id == data.assignment_id), None)
        if assignment is None or assignment.actor_id != actor.id or assignment.purpose != "verification":
            raise AgentConflictError("Review assignment changed while acquiring row locks")
        command, request_payload = self._audited_command_request(
            data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id,
        )
        replay = await self._idempotent_replay(
            actor, "verification.merge_close", "assignment", data.assignment_id, idempotency_key, request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                return AgentMergeCloseResponse.model_validate(snapshot)
            raise AgentConflictError("Idempotent merge close receipt is unavailable")
        approval = await self.db.scalar(select(TaskMergeApproval).where(
            TaskMergeApproval.id == data.approval_id, TaskMergeApproval.assignment_id == assignment.id,
            TaskMergeApproval.actor_id == actor.id).with_for_update())
        approval = approvals.require_redeemable(
            approval, await approvals.stale_reasons(self.db, task, approval) if approval is not None else [])
        if assignment.state not in LIVE_ASSIGNMENT_STATES:
            raise AgentConflictError("Assignment is not active verification work")
        await require_merged_delivery(self.db, task)
        if await different_publisher_required(self.db, task.project_id):
            # The approval verified this reviewer and candidate; only provider observations happened since.
            current_command(self.db).verified_publishers.add(
                (task.id, task.version, task.brief_revision, task.artifact_revision))
        task, _, _ = await self.task_service.change_status(
            task.id, TaskStatus.CLOSED, reason=approval.reason or "Verification pass after the verified merge",
            review_evidence=json.dumps(approval.evidence, ensure_ascii=False), actor_type="agent", actor_id=actor.id,
            correlation_id=command.correlation_id, expected_version=task.version, idempotency_key=idempotency_key,
            commit=False,
        )
        if task is None:
            raise AgentConflictError("Verification transition failed")
        assignment.state = "fulfilled"
        assignment.task_version = task.version
        actor.queue_revision += 1
        approval.state, approval.closed_task_version, approval.closed_at = "closed", task.version, utc_now()
        await self.task_service.record_task_event(
            task.id, "agent.verification_verdict",
            {
                "assignment_id": assignment.id, "verdict": "pass", "reason": approval.reason,
                "evidence": approval.evidence, "review_selection": assignment.review_selection,
                "observed_model": approval.observed_model, "reviewed_candidate_digest": approval.candidate_digest,
                "reviewed_packet_sha256": approval.reviewed_packet_sha256,
                "reviewed_task_version": approval.reviewed_task_version, "brief_revision": task.brief_revision,
                "artifact_revision": task.artifact_revision, "merge_approval_id": approval.id,
                "merged_commit_sha": approval.commit_sha, "task_version": task.version,
                "rationale": command.rationale,
            },
            actor_type="agent", actor_id=actor.id, correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
        )
        await self.db.flush()
        response = AgentMergeCloseResponse(
            review_assignment=self.assignment_response(assignment),
            task=self.task_service.task_to_response(task),
            merge_approval=await approvals.receipt(self.db, task, approval),
        )
        await self._record_idempotency(
            actor, "verification.merge_close", "assignment", assignment.id, idempotency_key, request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    async def list_my_claims(self, actor: AgentActor) -> list[dict[str, Any]]:
        """Return current claims owned by an actor."""
        self._require_any_scope(actor, "assignments:read", "tasks:read")
        result = await self.db.execute(
            select(Task).where(Task.claimed_by == actor.id).order_by(Task.id)
        )
        return [
            {
                "task_id": task.id,
                "claim_id": task.claim_id,
                "claim_generation": task.claim_generation,
                "claim_expires_at": task.claim_expires_at,
                "version": task.version,
            }
            for task in result.scalars().all()
        ]

    async def list_my_runs(self, actor: AgentActor, *, limit: int = 50) -> list[AgentRunResponse]:
        """Return recent runs owned by an actor."""
        self._require_any_scope(actor, "assignments:read", "runs:write")
        result = await self.db.execute(
            select(AgentRun)
            .where(AgentRun.actor_id == actor.id)
            .order_by(AgentRun.started_at.desc(), AgentRun.id.desc())
            .limit(limit)
        )
        runs = list(result.scalars().all())
        from app.services.agent_run_read_service import run_harness_sessions

        sessions = await run_harness_sessions(self.db, runs)
        return [self.run_response(run, sessions[run.id]) for run in runs]

    async def policy_ancestry(self, tasks: list[Task], *, collection: str) -> dict[int, Any]:
        """Load the complete ancestry of listed tasks in one bounded read.

        Inherited deferral and optional policy must see every ancestor, including summary parents
        that are not listed themselves. Only identity and policy columns are read, and the
        listing never returns these ancestors. ``collection`` names the listing in the limit error.
        """
        if not tasks:
            return {}
        table = Task.__table__
        chain = (
            select(table.c.id, table.c.parent_id)
            .where(table.c.id.in_([task.id for task in tasks]))
            .cte("policy_ancestry", recursive=True)
        )
        chain = chain.union(
            select(table.c.id, table.c.parent_id).join(chain, table.c.id == chain.c.parent_id)
        )
        rows = (
            await self.db.execute(
                select(table.c.id, table.c.parent_id, table.c.is_deferred, table.c.is_optional)
                .where(table.c.id.in_(select(chain.c.id)))
                .limit(MAX_ITERATION_TREE_TASKS + 1)
            )
        ).all()
        if len(rows) > MAX_ITERATION_TREE_TASKS:
            raise CollectionLimitExceededError(collection, MAX_ITERATION_TREE_TASKS)
        return {row.id: row for row in rows}

    async def list_recovery_tasks(
        self,
        actor: AgentActor,
        *,
        limit: int = 50,
        cursor: Optional[str] = None,
    ) -> AgentRecoveryListResponse:
        """Return typed active/resolved recovery diagnoses and ownership tuples."""
        from app.services.work_metrics import effective_work_flags

        self._require_any_scope(actor, "recovery:read")
        self._validate_page_limit(limit)
        now = utc_now()
        latest_lifecycle_type = (
            select(TaskEvent.event_type)
            .where(
                TaskEvent.task_id == Task.id,
                TaskEvent.event_type.in_(RECOVERY_LIFECYCLE_EVENT_TYPES),
            )
            .order_by(TaskEvent.created_at.desc(), TaskEvent.id.desc())
            .limit(1)
            .correlate(Task)
            .scalar_subquery()
        )
        has_live_execution_assignment = (
            select(AgentTaskAssignment.id)
            .where(
                AgentTaskAssignment.task_id == Task.id,
                AgentTaskAssignment.purpose == "execution",
                AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
            )
            .correlate(Task)
            .exists()
        )
        has_running_run = (
            select(AgentRun.id)
            .where(
                AgentRun.task_id == Task.id,
                AgentRun.status == LIVE_RUN_STATE,
            )
            .correlate(Task)
            .exists()
        )
        result = await self.db.execute(
            select(Task)
            .options(selectinload(Task.assignee), selectinload(Task.claimed_agent))
            .where(
                Task.status.in_((TaskStatus.ACTIVE.value, TaskStatus.RESOLVED.value)),
                or_(
                    Task.claimed_by.is_not(None),
                    has_live_execution_assignment,
                    has_running_run,
                    latest_lifecycle_type.in_(tuple(PENDING_RECOVERY_SIGNAL_TYPES)),
                    and_(Task.status == TaskStatus.ACTIVE.value, latest_lifecycle_type == "agent.verification_verdict"),
                ),
            )
            .order_by(Task.priority, Task.id)
        )
        tasks = list(result.scalars().all())
        task_ids = [task.id for task in tasks]
        assignments_by_task: dict[int, list[AgentTaskAssignment]] = {}
        running_by_task: dict[int, list[AgentRun]] = {}
        recent_runs_by_task: dict[int, list[AgentRun]] = {}
        actors_by_id: dict[int, AgentActor] = {}
        if task_ids:
            assignment_result = await self.db.execute(
                select(AgentTaskAssignment)
                .where(
                    AgentTaskAssignment.task_id.in_(task_ids),
                    AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
                )
                .order_by(AgentTaskAssignment.task_id, AgentTaskAssignment.id)
            )
            for assignment in assignment_result.scalars().all():
                assignments_by_task.setdefault(assignment.task_id, []).append(
                    assignment
                )

            claim_actor_ids = sorted(
                {
                    int(task.claimed_by)
                    for task in tasks
                    if task.claimed_by is not None
                }
            )
            if claim_actor_ids:
                actor_result = await self.db.execute(
                    select(AgentActor).where(AgentActor.id.in_(claim_actor_ids))
                )
                actors_by_id = {
                    claim_actor.id: claim_actor
                    for claim_actor in actor_result.scalars().all()
                }

            running_result = await self.db.execute(
                select(AgentRun)
                .where(
                    AgentRun.task_id.in_(task_ids),
                    AgentRun.status == LIVE_RUN_STATE,
                )
                .order_by(AgentRun.task_id, AgentRun.id)
            )
            for run in running_result.scalars().all():
                running_by_task.setdefault(run.task_id, []).append(run)

            ranked_runs = (
                select(
                    AgentRun.id.label("run_id"),
                    func.row_number()
                    .over(
                        partition_by=AgentRun.task_id,
                        order_by=[
                            AgentRun.started_at.desc(),
                            AgentRun.id.desc(),
                        ],
                    )
                    .label("run_rank"),
                )
                .where(AgentRun.task_id.in_(task_ids))
                .subquery()
            )
            recent_result = await self.db.execute(
                select(AgentRun)
                .join(ranked_runs, AgentRun.id == ranked_runs.c.run_id)
                .where(ranked_runs.c.run_rank <= 10)
                .order_by(
                    AgentRun.task_id,
                    AgentRun.started_at.desc(),
                    AgentRun.id.desc(),
                )
            )
            for run in recent_result.scalars().all():
                recent_runs_by_task.setdefault(run.task_id, []).append(run)

        latest_events = await self.latest_recovery_events(task_ids)
        # Candidates carry their fields until the page is chosen; only page tasks need ancestry.
        recovery: list[tuple[Any, dict[str, Any]]] = []
        rework_read = ReworkReadCache()
        for task in tasks:
            live_assignments = assignments_by_task.get(task.id, [])
            execution_assignments = [
                item for item in live_assignments if item.purpose == "execution"
            ]
            accepted = [
                item for item in execution_assignments if item.state == "accepted"
            ]
            queued = [
                item for item in execution_assignments if item.state == "queued"
            ]
            claim_actor = actors_by_id.get(task.claimed_by)
            claim_actor_compatible = False
            if claim_actor is not None:
                try:
                    self._validate_assignment_actor(claim_actor, "execution")
                except ValueError:
                    logger.warning(
                        "Recovery scan found a claim owned by an incompatible actor",
                        extra={"task_id": task.id, "actor_id": claim_actor.id},
                        exc_info=True,
                    )
                else:
                    claim_actor_compatible = True
            live_claim = (
                task.claimed_by is not None
                and task.claim_id is not None
                and task.claim_expires_at is not None
                and as_utc(task.claim_expires_at) > as_utc(now)
                and claim_actor_compatible
            )
            running = running_by_task.get(task.id, [])
            recent_runs = recent_runs_by_task.get(task.id, [])
            pending_recovery_signal, handoff = False, None
            if not accepted and not running and task.claimed_by is None:
                pending_recovery_signal, handoff = await self.recovery_signal(
                    task, latest_events.get(task.id), queued=queued, now=now, read=rework_read,
                )
            if (
                not execution_assignments
                and not running
                and task.claimed_by is None
                and not pending_recovery_signal
                and handoff is None
            ):
                continue
            if task.status == TaskStatus.RESOLVED.value:
                inconsistent = bool(running or execution_assignments or live_claim)
            elif queued and not accepted and not running and not live_claim:
                inconsistent = False
            else:
                inconsistent = not await self._healthy_execution(task, accepted, running, live_claim, lock=False)
            if inconsistent or handoff is not None:
                codes: list[str] = []
                if self._interrupted(running):
                    codes.append("execution_interrupted")
                if handoff is not None:
                    codes.extend(handoff.reason_codes)
                if task.status == TaskStatus.RESOLVED.value:
                    codes.append("resolved_execution_inconsistent")
                elif inconsistent and handoff is None:
                    codes.append("active_execution_inconsistent")
                if len(execution_assignments) > 1:
                    codes.append("multiple_live_execution_assignments")
                if any(
                    item.purpose == "verification" for item in live_assignments
                ):
                    codes.append("live_verification_assignment_present")
                if len(running) > 1:
                    codes.append("multiple_running_runs")
                if running and not accepted:
                    codes.append("running_run_without_accepted_assignment")
                if accepted and not running:
                    codes.append("accepted_assignment_without_running_run")
                if any(
                    run.assignment_id == assignment.id
                    and run.task_id != assignment.task_id
                    for run in running
                    for assignment in accepted
                ):
                    codes.append("run_task_assignment_mismatch")
                if (accepted or running or task.claimed_by is not None) and not live_claim:
                    codes.append("claim_missing_expired_or_unauthorized")
                if claim_actor is not None and not claim_actor_compatible:
                    codes.append("claim_actor_execution_authority_revoked")
                if any(
                    run.claim_generation != task.claim_generation for run in running
                ):
                    codes.append("run_claim_generation_mismatch")
                if any([not await live_attempt_matches(self.db, task, assignment) for assignment in accepted]):
                    codes.append("assignment_task_version_stale")
                if (
                    not execution_assignments
                    and not running
                    and task.claimed_by is None
                    and pending_recovery_signal
                ):
                    codes.append("pending_recovery_signal")
                    latest = latest_events.get(task.id)
                    if latest is not None and latest.event_type == "agent.recovery_released":
                        # A PM released the work; it waits, unowned, until a runtime is ready to take it.
                        codes.append("released_without_owner")
                recovery.append((
                    task,
                    dict(
                        recovery_codes=sorted(set(codes)),
                        live_assignments=[
                            self.assignment_response(item) for item in live_assignments
                        ],
                        recent_runs=[self.run_response(run) for run in recent_runs],
                        running_run_ids=sorted(run.id for run in running),
                        claim_actor_id=task.claimed_by,
                        claim_present=task.claim_id is not None,
                        claim_generation=task.claim_generation,
                        claim_expires_at=task.claim_expires_at,
                        server_time=now,
                        rework_handoff=handoff,
                    ),
                ))
        page, pagination = self._paginate_single_collection(
            kind="recovery",
            actor_id=actor.id,
            queue_revision=None,
            items=recovery,
            records=[self._recovery_snapshot_record(task, fields) for task, fields in recovery],
            limit=limit,
            cursor=cursor,
            key=lambda entry: [entry[0].priority, entry[0].id],
        )
        page_tasks = [task for task, _ in page]
        retained = await retained_work.retained_work(self.db, page_tasks, events=latest_events)
        for task, fields in page:
            task.__dict__["_retained_work"] = retained.get(task.id)
            if task.id in retained:
                generic = {"active_execution_inconsistent", "pending_recovery_signal", "released_without_owner"}
                fields["recovery_codes"] = sorted((set(fields["recovery_codes"]) - generic)
                                                   | {"retained_output_pending_delivery"})
        ancestry = await self.policy_ancestry(page_tasks, collection="recovery task ancestry")
        items = [
            AgentRecoveryItem(
                task=self.task_service.task_to_response(
                    task,
                    effective_flags=effective_work_flags(task, by_id=ancestry),
                ),
                **fields,
            )
            for task, fields in page
        ]
        return AgentRecoveryListResponse(items=items, pagination=pagination)

    async def _rework_recovery(self, task, queued, verdict, now, read):
        """Diagnose both blocked handbacks and rejected work whose queue entry was released."""
        issued_id = verdict.get("rework_assignment_id")
        issued = next((item for item in queued if item.id == issued_id), None)
        stopped = verdict.get("rework_stop_codes") or []
        if issued_id is None and not stopped:
            return None
        # A replacement is an explicit PM intervention. Regular execution recovery owns it.
        if issued is None and queued:
            return None
        if issued is not None:
            scoped_task = await self.task_service.get_by_id(task.id)
            if scoped_task is None:
                return None
            reasons = await self._start_blockers(scoped_task, issued, now, rework_read=read)
            if not reasons:
                return None
        else:
            reasons = stopped or ["rework_assignment_missing"]
            if issued_id is not None:
                issued = await self.db.get(AgentTaskAssignment, issued_id)
        worker_id = verdict.get("rework_actor_id") or (issued.actor_id if issued is not None else None)
        if worker_id is None and not stopped:
            return None
        pm_id = verdict.get("rework_pm_actor_id")
        if pm_id is None and verdict.get("assignment_id") is not None:
            review = await self.db.get(AgentTaskAssignment, verdict["assignment_id"])
            pm_id = review.assigned_by_actor_id if review is not None else None
        mode_actor_id = worker_id if worker_id is not None else pm_id
        mode = read.modes.get(mode_actor_id) if mode_actor_id is not None else None
        if mode is None:
            mode_actor = await self.db.get(AgentActor, mode_actor_id) if mode_actor_id is not None else None
            mode = (await self._resolve_rework_mode(mode_actor, project_id=task.project_id) if mode_actor is not None
                    else self.rollout_service.status().effective_mode)
        return self._rework_disposition(worker_id, pm_id, mode, reasons, verdict.get("rework_budget") or {})

    def _live_claim(
        self,
        task: Task,
        locked_actors: dict[int, AgentActor],
        now: datetime,
    ) -> bool:
        """Whether the task's claim is unexpired and held by an actor that may still execute."""
        claim_actor = locked_actors.get(task.claimed_by) if task.claimed_by else None
        claim_actor_compatible = False
        if claim_actor is not None:
            try:
                self._validate_assignment_actor(claim_actor, "execution")
            except ValueError:
                logger.warning(
                    "Recovery command found a claim owned by an incompatible actor",
                    extra={"task_id": task.id, "actor_id": claim_actor.id},
                    exc_info=True,
                )
            else:
                claim_actor_compatible = True
        return (
            task.claimed_by is not None
            and task.claim_id is not None
            and task.claim_expires_at is not None
            and as_utc(task.claim_expires_at) > as_utc(now)
            and claim_actor_compatible
        )

    @staticmethod
    def _interrupted(runs: list[AgentRun]) -> bool:
        return any((run.execution_provenance or {}).get("interruption_checkpoint") for run in runs)

    async def _healthy_execution(
        self,
        task: Task,
        accepted_assignments: list[AgentTaskAssignment],
        running_runs: list[AgentRun],
        live_claim: bool,
        *,
        lock: bool = True,
    ) -> bool:
        """Whether one accepted assignment, one run and a live claim form current, uninterrupted ownership."""
        healthy = (
            task.status == TaskStatus.ACTIVE.value
            and len(accepted_assignments) == 1
            and len(running_runs) == 1
            and live_claim
            and accepted_assignments[0].actor_id == task.claimed_by
            and running_runs[0].actor_id == task.claimed_by
            and running_runs[0].assignment_id == accepted_assignments[0].id
            and running_runs[0].task_id == accepted_assignments[0].task_id == task.id
            and running_runs[0].claim_generation == task.claim_generation
            and await live_attempt_matches(self.db, task, accepted_assignments[0], lock=lock)
        )
        return bool(healthy) and not self._interrupted(running_runs)

    async def _end_recovered_run(self, task: Task, run: AgentRun, now: datetime, error: str) -> None:
        """End a stale run with its server-recorded profile, as recovery does."""
        from app.services.review_provenance import mark_server_interruption, record_server_end_profile

        if ((run.execution_provenance or {}).get("different_publisher_required") or
                await different_publisher_required(self.db, task.project_id)):
            await mark_server_interruption(self.db, run)
        await record_server_end_profile(self.db, run)
        run.status = "canceled"
        run.ended_at = now
        run.heartbeat_at = now
        run.error = error

    @atomic_command
    async def requeue_recovery(
        self,
        principal: AgentActor,
        task_id: int,
        data: AgentRecoveryRequeue,
        *,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> AgentRecoveryRequeueResponse:
        """Cancel stale ownership and create one ordered recovery assignment."""
        self._require_any_scope(principal, "recovery:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        task = await self._lock_task(task_id)
        if task is None:
            raise NotFoundError("Task not found")
        decision = self._pm_decision(principal, task.project_id)
        command, request_payload = self._audited_command_request(
            data,
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        )
        replay = await self._idempotent_replay(
            principal,
            "recovery.requeue",
            "task",
            task_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                response = AgentRecoveryRequeueResponse.model_validate(snapshot)
                # The locked read reserves planning and iteration revisions.
                await self.db.rollback()
                return response
            raise AgentConflictError("Idempotent recovery receipt is unavailable")
        if task.status not in {
            TaskStatus.ACTIVE.value,
            TaskStatus.RESOLVED.value,
        }:
            raise AgentConflictError(
                "Recovery requeue requires an active or inconsistent resolved task"
            )
        if task.version != data.expected_task_version:
            raise TaskVersionConflictError(
                data.expected_task_version,
                self.task_service._metadata_from_task(task),
            )
        owner_result = await self.db.execute(
            select(AgentTaskAssignment.actor_id).where(
                AgentTaskAssignment.task_id == task.id,
                AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
            )
        )
        actor_ids = {data.actor_id, *owner_result.scalars().all()}
        if task.claimed_by is not None:
            actor_ids.add(task.claimed_by)
        locked_actors = await self._lock_actors(actor_ids)
        target = locked_actors.get(data.actor_id)
        if target is None:
            raise ValueError("Recovery actor must be an enabled worker or PM")
        boundary = await self._require_team_dispatch_member(principal, target.id, project_id=task.project_id)
        self._validate_assignment_actor(target, "execution")
        await require_task_actor(self.db, task, target, "execution", initial=False)
        from app.services.supplier_limit_service import SupplierLimitService
        await SupplierLimitService(self.db).require_dispatchable(target, binding_id=getattr(data, "model_binding_id", None))

        task_assignments = await self._lock_task_assignments(task.id)
        live_assignments = [
            item
            for item in task_assignments
            if item.state in LIVE_ASSIGNMENT_STATES
        ]
        if any(item.actor_id not in locked_actors for item in live_assignments):
            raise AgentConflictError(
                "Recovery ownership changed while acquiring canonical row locks"
            )
        stale_assignments = [
            item for item in live_assignments if item.purpose == "execution"
        ]
        live_verification_assignments = [
            item for item in live_assignments if item.purpose == "verification"
        ]
        accepted_assignments = [
            item for item in stale_assignments if item.state == "accepted"
        ]
        queued_assignments = [item for item in stale_assignments if item.state == "queued"]

        stale_runs = await self._lock_task_runs(task.id, status="running")
        now = utc_now()
        if sorted(item.id for item in live_assignments) != sorted(
            data.expected_live_assignment_ids
        ):
            raise AgentConflictError(
                "Recovery assignment ownership changed; refetch typed recovery state"
            )
        if sorted(run.id for run in stale_runs) != sorted(
            data.expected_running_run_ids
        ):
            raise AgentConflictError(
                "Recovery run ownership changed; refetch typed recovery state"
            )
        if task.claim_generation != data.expected_claim_generation:
            raise AgentConflictError(
                "Recovery claim generation changed; refetch typed recovery state"
            )
        if live_verification_assignments:
            raise AgentConflictError(
                "Recovery cannot cancel live verification ownership; "
                "PM must cancel or complete verification separately"
            )
        affected_owners = {item.actor_id for item in live_assignments}
        if data.return_for_evidence:
            if (task.status != TaskStatus.RESOLVED.value or live_assignments or stale_runs or task.claimed_by is not None
                    or boundary is None or boundary.responsible_pm(task.project_id) != principal.id or principal.role != "pm"
                    or not await different_publisher_required(self.db, task.project_id)):
                raise AgentConflictError("A same-team PM can return released, resolved strict-project work for evidence.")
            submitted_owners = {item.actor_id for item in task_assignments if item.purpose == "execution" and item.state == "fulfilled"}
            submitted_run = await self.db.scalar(select(AgentRun.id).join(AgentTaskAssignment,
                AgentTaskAssignment.id == AgentRun.assignment_id).where(
                    AgentRun.task_id == task.id, AgentRun.status == "succeeded", AgentRun.claim_generation.is_not(None),
                    AgentTaskAssignment.task_id == task.id, AgentTaskAssignment.actor_id == AgentRun.actor_id,
                    AgentTaskAssignment.purpose == "execution", AgentTaskAssignment.state == "fulfilled").limit(1))
            if not submitted_owners or submitted_run is None:
                raise AgentConflictError("No attributable execution submission is available to return.")
            affected_owners.update(submitted_owners)
            affected_owners.update((await self.db.scalars(select(AgentRun.actor_id).where(AgentRun.task_id == task.id))).all())
        affected_owners.update(run.actor_id for run in stale_runs)
        if task.claimed_by is not None:
            affected_owners.add(task.claimed_by)
        if not affected_owners:
            event = await self._latest_recovery_event(task.id)
            pending_recovery = event is not None and event.event_type in PENDING_RECOVERY_SIGNAL_TYPES
            owner_id = event.actor_id if pending_recovery else None
            if event is not None and event.event_type == "agent.verification_verdict":
                verdict = _json_loads(event.payload, {})
                if isinstance(verdict, dict) and verdict.get("verdict") == "reject":
                    reviewed = verdict.get("reviewed_submission") or {}
                    owner_id = reviewed.get("actor_id") if isinstance(reviewed, dict) else None
            if type(owner_id) is int:
                affected_owners.add(owner_id)
            elif boundary is not None or not pending_recovery:
                raise AgentConflictError("Task has no attributable execution ownership or history to recover")
        self._require_dispatch_owners(boundary, affected_owners)
        live_claim = self._live_claim(task, locked_actors, now)
        if await self._healthy_execution(task, accepted_assignments, stale_runs, live_claim):
            raise AgentConflictError(
                "Recovery cannot cancel a healthy accepted assignment, claim, and run"
            )
        if (
            task.status == TaskStatus.ACTIVE.value
            and queued_assignments
            and not accepted_assignments
            and not stale_runs
            and not live_claim
        ):
            raise AgentConflictError(
                "Task already has queued rework or recovery ownership"
            )
        if (
            task.status == TaskStatus.RESOLVED.value
            and not stale_assignments
            and not stale_runs
            and not live_claim
            and not data.return_for_evidence
        ):
            raise AgentConflictError(
                "Resolved task has no inconsistent execution ownership to recover"
            )
        # Outside enforced mode no command can complete a pending selection, so the
        # recovery is issued as supervised work or refused before anything changes.
        reviewer_ids = {item.reviewer_profile_id for item in task_assignments if item.reviewer_profile_id is not None}
        routing_mode = (await self._resolve_rollout(target, project_id=task.project_id)).status().effective_mode
        supervised = routing_mode != AgentRoutingRolloutMode.ENFORCED
        if routing_mode == AgentRoutingRolloutMode.SHADOW:
            refusal = self._shadow_recovery_refusal(principal, boundary, target, task_assignments, reviewer_ids,
                                                    await self._supervised_rework_ids(task.id, task_assignments),
                                                    project_id=task.project_id)
            if refusal is not None:
                from app.services.agent_routing_service import AgentRoutingConflictError

                message = refusal.pop("message")
                raise AgentRoutingConflictError(
                    "recovery_supervision_unavailable",
                    f"Recovery cannot be supervised in shadow mode: {message}",
                    task_id=task.id,
                    actor_id=target.id,
                    effective_mode=routing_mode.value,
                    **refusal,
                )
        reviewer_profile_id = (
            next(iter(reviewer_ids))
            if supervised and len(reviewer_ids) == 1 and target.profile_id not in reviewer_ids
            else None
        )

        cancelled_assignment_ids: list[int] = []
        for assignment in stale_assignments:
            assignment.state = "cancelled"
            assignment.reason = f"Superseded by recovery: {data.reason}"
            cancelled_assignment_ids.append(assignment.id)
            owner = locked_actors.get(assignment.actor_id)
            if owner is not None:
                self._advance_dispatch_queue(principal, owner, boundary, scope="recovery:write", project_id=task.project_id)

        for run in stale_runs:
            await self._end_recovered_run(task, run, now, f"Reconciled by PM recovery: {data.reason}")

        if task.status == TaskStatus.RESOLVED.value:
            if data.return_for_evidence:
                command_state = current_command(self.db)
                assert command_state is not None
                command_state.evidence_returns.add((principal.id, task.id))
            task, _, _ = await self.task_service.change_status(
                task.id,
                TaskStatus.ACTIVE,
                reason=f"PM returned the work for evidence: {data.reason}" if data.return_for_evidence else
                       f"PM recovery reopened inconsistent resolved work: {data.reason}",
                actor_type="agent",
                actor_id=principal.id,
                correlation_id=command.correlation_id,
                expected_version=task.version,
                idempotency_key=idempotency_key,
                commit=False,
            )
            if task is None:
                raise AgentConflictError("Resolved recovery transition failed")
        else:
            await self.task_service.reserve_task_version(task, task.version)
        task.claimed_by = None
        task.claim_expires_at = None
        task.claim_id = None
        recovery_evidence_result = await self.db.execute(
            select(TaskEvent.payload)
            .where(
                TaskEvent.task_id == task.id,
                TaskEvent.event_type == "agent.work_recovery_required",
            )
            .order_by(TaskEvent.created_at.desc(), TaskEvent.id.desc())
            .limit(1)
        )
        recovery_event_payload = _json_loads(
            recovery_evidence_result.scalar_one_or_none(),
            {},
        )
        recovery_evidence = (
            recovery_event_payload.get("evidence", {})
            if isinstance(recovery_event_payload, dict)
            else {}
        )
        recovery_snapshot = self._routing_lineage_snapshot(
            task=task,
            source_assignments=task_assignments,
            transition="recovery",
            provisional_actor_id=target.id,
            reason=data.reason,
            evidence=recovery_evidence,
        )
        # A supervised dispatch resumes legacy work while enforcement is inactive.
        # Retain the pending model lineage in case enforcement changes before begin.
        if supervised:
            recovery_snapshot["supervised_actor_id"] = target.id
        retained = task.__dict__.pop("_retained_work", None)
        recovery_assignment = AgentTaskAssignment(
            pm_authority=decision,
            task_id=task.id,
            actor_id=target.id,
            team_member_id=task.assignee_id,
            purpose="execution",
            queue_class="recovery",
            state="queued",
            queue_rank=data.queue_rank,
            assigned_by_actor_id=principal.id,
            reviewer_profile_id=reviewer_profile_id,
            task_version=task.version,
            routing_snapshot=self._serialize_routing_snapshot(
                recovery_snapshot
            ),
            reason=data.reason,
        )
        self.db.add(recovery_assignment)
        self._advance_dispatch_queue(principal, target, boundary, scope="recovery:write", project_id=task.project_id)
        await self.db.flush()
        response_ids = {
            "task_id": task.id,
            "assignment_id": recovery_assignment.id,
            "cancelled_assignment_ids": cancelled_assignment_ids,
            "cancelled_run_ids": [run.id for run in stale_runs],
        }
        task.__dict__["_agent_working"] = True
        response = AgentRecoveryRequeueResponse(
            task=self.task_service.task_to_response(task),
            assignment=self.assignment_response(recovery_assignment),
            cancelled_assignment_ids=cancelled_assignment_ids,
            cancelled_run_ids=[run.id for run in stale_runs],
        )
        await self.task_service.record_task_event(
            task.id,
            "agent.recovery_requeued",
            {
                **response_ids,
                "actor_id": target.id,
                "task_version": task.version,
                "reason": data.reason,
                "retained_work": retained.model_dump(mode="json") if retained else None,
                "retained_release_id": retained._release_id if retained else None,
                "routing_selection_pending": not supervised,
                "returned_for_evidence": data.return_for_evidence,
                "routing_lineage_digest": hashlib.sha256(
                    canonical_routing_json_bytes(recovery_snapshot)
                ).hexdigest(),
                "routing_failure_category": recovery_snapshot["cause"][
                    "category"
                ],
                "rationale": command.rationale,
            },
            actor_type="agent",
            actor_id=principal.id,
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
        )
        await self._record_idempotency(
            principal,
            "recovery.requeue",
            "task",
            task.id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    @atomic_command
    async def estimate_retained_work(
        self, principal: AgentActor, task_id: int, data: AgentRetainedEstimate, *,
        idempotency_key: str, rationale: str, correlation_id: str,
    ) -> AgentRetainedEstimateReceipt:
        """Review one retained candidate without starting work or changing its baseline."""
        from app.authority import require_project

        self._require_any_scope(principal, "recovery:write")
        self._require_any_scope(principal, "planning:write")
        if principal.role != "pm":
            raise AgentPermissionError("A project PM must review retained effort")
        command, payload = self._audited_command_request(
            data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)
        task = await self._lock_task(task_id)
        if task is None:
            raise NotFoundError("Task not found")
        require_project(self.db, task.project_id, "manage")
        self._pm_decision(principal, task.project_id)
        replay = await self._idempotent_replay(
            principal, "recovery.estimate", "task", task_id, command.idempotency_key, payload)
        if replay:
            receipt = AgentRetainedEstimateReceipt.model_validate(replay["response"])
            await self.db.rollback()
            return receipt
        if task.version != data.expected_task_version:
            raise TaskVersionConflictError(data.expected_task_version, self.task_service._metadata_from_task(task))
        retained = task.__dict__.get("_retained_work")
        if not retained or retained.run_id != data.run_id:
            raise AgentConflictError("Refresh recovery. This output is no longer waiting for delivery.")
        owner = await self.db.scalar(select(AgentRun.actor_id).where(
            AgentRun.id == data.run_id, AgentRun.task_id == task_id))
        boundary = await self._team_boundary(principal, project_id=task.project_id)
        self._require_dispatch_owners(boundary, [owner])
        await self.task_service.reserve_task_version(task, task.version)
        receipt = AgentRetainedEstimateReceipt(
            **data.model_dump(), task_id=task_id, task_version=task.version, reviewed_by=principal.id)
        response = receipt.model_dump(mode="json")
        await self.task_service.record_task_event(
            task_id, retained_work.ESTIMATE, {**response, "rationale": command.rationale,
                **await retained_work.estimate_basis(self.db, task_id, retained, data)},
            actor_type="agent", actor_id=principal.id, correlation_id=command.correlation_id,
            idempotency_key=command.idempotency_key)
        await self._record_idempotency(principal, "recovery.estimate", "task", task_id,
                                       command.idempotency_key, payload, {"response": response})
        await commit_or_flush(self.db)
        return receipt

    @atomic_command
    async def release_recovery(
        self,
        principal: AgentActor,
        task_id: int,
        data: AgentRecoveryRelease,
        *,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> AgentRecoveryReleaseResponse:
        """End stale execution ownership and leave the task active and unowned.

        The release takes the same ownership fence as a requeue and refuses healthy
        ownership, but gives the work to no one. Readiness is required to receive
        work, never to lose it, so every owner only has to belong to the caller's
        team, whether it is ready, stale or disabled.
        """
        self._require_any_scope(principal, "recovery:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        task = await self._lock_task(task_id)
        if task is None:
            raise NotFoundError("Task not found")
        self._pm_decision(principal, task.project_id)
        command, request_payload = self._audited_command_request(
            data,
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        )
        replay = await self._idempotent_replay(
            principal,
            "recovery.release",
            "task",
            task_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                response = AgentRecoveryReleaseResponse.model_validate(snapshot)
                # The locked read reserves planning and iteration revisions.
                await self.db.rollback()
                return response
            raise AgentConflictError("Idempotent recovery receipt is unavailable")
        if task.status != TaskStatus.ACTIVE.value:
            raise AgentConflictError(
                "Recovery release requires an active task; reconcile resolved work with a requeue"
            )
        if task.version != data.expected_task_version:
            raise TaskVersionConflictError(
                data.expected_task_version,
                self.task_service._metadata_from_task(task),
            )
        owner_ids = set((await self.db.scalars(select(AgentTaskAssignment.actor_id).where(
            AgentTaskAssignment.task_id == task.id,
            AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
        ))).all())
        owner_ids.update((await self.db.scalars(select(AgentRun.actor_id).where(
            AgentRun.task_id == task.id,
            AgentRun.status == LIVE_RUN_STATE,
        ))).all())
        if task.claimed_by is not None:
            owner_ids.add(task.claimed_by)
        locked_actors = await self._lock_actors(owner_ids)
        live_assignments = await self._lock_task_assignments(task.id, states=LIVE_ASSIGNMENT_STATES)
        running = await self._lock_task_runs(task.id, status=LIVE_RUN_STATE)
        if any(item.actor_id not in locked_actors for item in [*live_assignments, *running]):
            raise AgentConflictError(
                "Recovery ownership changed while acquiring canonical row locks"
            )
        if sorted(item.id for item in live_assignments) != sorted(data.expected_live_assignment_ids):
            raise AgentConflictError(
                "Recovery assignment ownership changed; refetch typed recovery state"
            )
        if sorted(run.id for run in running) != sorted(data.expected_running_run_ids):
            raise AgentConflictError(
                "Recovery run ownership changed; refetch typed recovery state"
            )
        if task.claim_generation != data.expected_claim_generation:
            raise AgentConflictError(
                "Recovery claim generation changed; refetch typed recovery state"
            )
        if any(item.purpose == "verification" for item in live_assignments):
            raise AgentConflictError(
                "Recovery cannot cancel live verification ownership; "
                "PM must cancel or complete verification separately"
            )
        released_actor_ids = sorted(
            {item.actor_id for item in live_assignments}
            | {run.actor_id for run in running}
            | ({task.claimed_by} if task.claimed_by is not None else set())
        )
        if not released_actor_ids:
            raise AgentConflictError("Task has no live execution ownership to release")
        carried = await retained_work.unstarted_output(self.db, task, live_assignments, running)
        boundary = await self._team_boundary(principal, project_id=task.project_id)
        self._require_dispatch_owners(boundary, released_actor_ids)
        now = utc_now()
        accepted = [item for item in live_assignments if item.state == "accepted"]
        if await self._healthy_execution(task, accepted, running, self._live_claim(task, locked_actors, now)):
            raise AgentConflictError(
                "Recovery cannot release a healthy accepted assignment, claim, and run"
            )

        cancelled_assignment_ids: list[int] = []
        for assignment in live_assignments:
            assignment.state = "cancelled"
            assignment.reason = f"Released by PM recovery: {data.reason}"
            cancelled_assignment_ids.append(assignment.id)
        for owner_id in sorted({item.actor_id for item in live_assignments}):
            self._advance_dispatch_queue(principal, locked_actors[owner_id], boundary, scope="recovery:write", project_id=task.project_id)
        for run in running:
            await self._end_recovered_run(task, run, now, f"Released by PM recovery: {data.reason}")
        released_claim_actor_id = task.claimed_by
        await self.task_service.reserve_task_version(task, task.version)
        task.claimed_by = None
        task.claim_expires_at = None
        task.claim_id = None
        await self.db.flush()
        task.__dict__["_agent_working"] = False
        task.__dict__["_retained_work"] = carried
        response = AgentRecoveryReleaseResponse(
            task=self.task_service.task_to_response(task),
            cancelled_assignment_ids=sorted(cancelled_assignment_ids),
            cancelled_run_ids=sorted(run.id for run in running),
            released_claim_actor_id=released_claim_actor_id,
            released_actor_ids=released_actor_ids,
        )
        await self.task_service.record_task_event(
            task.id,
            "agent.recovery_released",
            {
                "task_id": task.id,
                "cancelled_assignment_ids": response.cancelled_assignment_ids,
                "cancelled_run_ids": response.cancelled_run_ids,
                "retained_work": carried.model_dump(mode="json") if carried else None,
                "retained_release_id": carried._release_id if carried else None,
                "released_claim_actor_id": released_claim_actor_id,
                "released_actor_ids": released_actor_ids,
                "task_version": task.version,
                "reason": data.reason,
                "rationale": command.rationale,
            },
            actor_type="agent",
            actor_id=principal.id,
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
        )
        await self._record_idempotency(
            principal,
            "recovery.release",
            "task",
            task.id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    async def _held_task_ids(self, actor_id: int) -> set[int]:
        """Tasks on which an actor holds a live assignment, a running run or a claim."""
        assignment_tasks = select(AgentTaskAssignment.task_id).where(
            AgentTaskAssignment.actor_id == actor_id,
            AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
        )
        run_tasks = select(AgentRun.task_id).where(
            AgentRun.actor_id == actor_id,
            AgentRun.status == LIVE_RUN_STATE,
        )
        claim_tasks = select(Task.id).where(Task.claimed_by == actor_id)
        rows = await self.db.scalars(assignment_tasks.union(run_tasks, claim_tasks))
        return {int(task_id) for task_id in rows.all() if task_id is not None}

    async def held_work(self, actor_id: int) -> dict[str, list[int]]:
        """List the live assignments, running runs and claims an actor still holds."""
        assignment_ids = await self.db.scalars(select(AgentTaskAssignment.id).where(
            AgentTaskAssignment.actor_id == actor_id,
            AgentTaskAssignment.state.in_(LIVE_ASSIGNMENT_STATES),
        ).order_by(AgentTaskAssignment.id))
        run_ids = await self.db.scalars(select(AgentRun.id).where(
            AgentRun.actor_id == actor_id,
            AgentRun.status == LIVE_RUN_STATE,
        ).order_by(AgentRun.id))
        claimed_task_ids = await self.db.scalars(
            select(Task.id).where(Task.claimed_by == actor_id).order_by(Task.id)
        )
        return {
            "assignment_ids": list(assignment_ids.all()),
            "running_run_ids": list(run_ids.all()),
            "claimed_task_ids": list(claimed_task_ids.all()),
        }

    async def _lock_actor_holdings(self, actor_id: int) -> tuple[AgentActor, dict[int, Task]]:
        """Lock every task an actor holds work on, then the actor, in the canonical order."""
        tasks: dict[int, Task] = {}
        for task_id in sorted(await self._held_task_ids(actor_id)):
            task = await self._lock_task(task_id)
            if task is not None:
                tasks[task_id] = task
        actor = (await self._lock_actors([actor_id])).get(actor_id)
        if actor is None:
            raise LookupError("Agent actor not found")
        return actor, tasks

    async def _release_actor_holdings(
        self,
        principal: AgentActor,
        actor: AgentActor,
        tasks: dict[int, Task],
        boundary: AgentTeamMembershipBoundary | None,
        *,
        reason: str,
        release_healthy: bool,
        preserve_other_work: bool = False,
    ) -> AgentActorDrainResponse:
        """Cancel an actor's live assignments, end its runs and clear its claims on locked tasks.

        Without ``release_healthy`` a current, uninterrupted assignment, claim and run of
        the actor is refused rather than released.
        """
        if await self._held_task_ids(actor.id) - set(tasks):
            raise AgentConflictError(
                "The actor received work while it was being drained; read its queue and repeat the drain"
            )
        now = utc_now()
        cancelled_assignment_ids: list[int] = []
        cancelled_run_ids: list[int] = []
        released_claim_task_ids: list[int] = []
        released: list[tuple[Task, list[AgentTaskAssignment], list[AgentRun], bool, bool]] = []
        healthy_tasks: list[int] = []
        healthy_assignment_ids: list[int] = []
        healthy_run_ids: list[int] = []
        for task_id in sorted(tasks):
            task = tasks[task_id]
            # Read the task's whole live tuple, so health is judged exactly as a release judges it.
            task_assignments = await self._lock_task_assignments(task_id, states=LIVE_ASSIGNMENT_STATES)
            task_runs = await self._lock_task_runs(task_id, status=LIVE_RUN_STATE)
            assignments = [item for item in task_assignments if item.actor_id == actor.id]
            runs = [run for run in task_runs if run.actor_id == actor.id]
            holds_claim = task.claimed_by == actor.id
            if not release_healthy:
                claim_holder = (
                    await self.db.get(AgentActor, task.claimed_by)
                    if task.claimed_by not in (None, actor.id) else None
                )
                holders = {actor.id: actor, **({claim_holder.id: claim_holder} if claim_holder else {})}
                accepted_all = [item for item in task_assignments if item.state == "accepted"]
                healthy_execution = await self._healthy_execution(
                    task, accepted_all, task_runs, self._live_claim(task, holders, now),
                )
                involved = healthy_execution and (
                    any(item.actor_id == actor.id for item in accepted_all)
                    or bool(runs)
                    or holds_claim
                )
                # Accepted verification is live review ownership, which a release also refuses.
                verification = [
                    item for item in assignments if item.purpose == "verification" and item.state == "accepted"
                ]
                if involved or verification:
                    healthy_tasks.append(task.id)
                    healthy_assignment_ids.extend(
                        item.id for item in assignments
                        if item.state == "accepted" and (involved or item.purpose == "verification")
                    )
                    if involved:
                        healthy_run_ids.extend(run.id for run in runs)
            shared = preserve_other_work and (
                any(item.actor_id != actor.id for item in task_assignments)
                or any(item.actor_id != actor.id for item in task_runs)
                or task.claimed_by not in (None, actor.id)
            )
            released.append((task, assignments, runs, holds_claim, shared))
        if healthy_tasks:
            raise AgentHeldWorkConflict(
                "agent_actor_holds_healthy_work",
                f"Actor {actor.id} holds a healthy accepted assignment, claim, and run, or live verification, "
                "that a drain cannot end; wait for its lease to expire or finish the work first",
                actor_id=actor.id,
                task_ids=healthy_tasks,
                assignment_ids=sorted(healthy_assignment_ids),
                running_run_ids=sorted(healthy_run_ids),
            )
        for task, assignments, runs, holds_claim, shared in released:
            for assignment in assignments:
                assignment.state = "cancelled"
                assignment.reason = f"Drained from its actor: {reason}"
                cancelled_assignment_ids.append(assignment.id)
            for run in runs:
                await self._end_recovered_run(task, run, now, f"Drained from its actor: {reason}")
                cancelled_run_ids.append(run.id)
            if holds_claim:
                window = current_window(task) if shared else None
                task.claimed_by = None
                task.claim_expires_at = None
                task.claim_id = None
                released_claim_task_ids.append(task.id)
                if window is not None:
                    # Preserve the existing assignment and authority evidence across this claim release.
                    task.execution_planning_window = {**window, "task_context": task_context(task)}
            # Clearing this actor's hold on a shared task must leave the other
            # actor's assignment and execution fence valid.
            if not shared and (runs or holds_claim or any(item.state == "accepted" for item in assignments)):
                await self.task_service.reserve_task_version(task, task.version)
        if cancelled_assignment_ids or cancelled_run_ids or released_claim_task_ids:
            self._advance_dispatch_queue(principal, actor, boundary, scope="recovery:write")
        return AgentActorDrainResponse(
            actor_id=actor.id,
            queue_revision=actor.queue_revision,
            cancelled_assignment_ids=sorted(cancelled_assignment_ids),
            cancelled_run_ids=sorted(cancelled_run_ids),
            released_claim_task_ids=sorted(released_claim_task_ids),
            task_ids=sorted(tasks),
        )

    async def _record_drain(
        self,
        principal: AgentActor,
        result: AgentActorDrainResponse,
        *,
        reason: str,
        rationale: str | None,
        correlation_id: str | None,
        idempotency_key: str | None,
        disabled: bool,
    ) -> None:
        """Record one audit event for the whole drain."""
        await self.task_service.record_task_event(
            None,
            "agent.actor_drained",
            {
                **result.model_dump(mode="json"),
                "reason": reason,
                "rationale": rationale,
                "disabled": disabled,
            },
            actor_type="agent",
            actor_id=principal.id if principal.id > 0 else None,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
        )

    @atomic_command
    async def drain_actor(
        self,
        principal: AgentActor,
        actor_id: int,
        data: AgentActorDrain,
        *,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> AgentActorDrainResponse:
        """Take every queued assignment, stale run and stale claim away from one team actor.

        The drain is fenced by the actor's queue revision, so a worker that reconnects and
        begins or accepts work after the PM read its queue gets a refusal. A healthy
        assignment, claim and run of the actor is refused, not released.
        """
        self._require_any_scope(principal, "recovery:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        self._pm_decision(principal, None)
        actor, tasks = await self._lock_actor_holdings(actor_id)
        for project_id in {task.project_id for task in tasks.values()}:
            self._pm_decision(principal, project_id)
        command, request_payload = self._audited_command_request(
            data,
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        )
        replay = await self._idempotent_replay(
            principal,
            "actor.drain",
            "actor",
            actor_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                response = AgentActorDrainResponse.model_validate(snapshot)
                await self.db.rollback()
                return response
            raise AgentConflictError("Idempotent drain receipt is unavailable")
        boundary = await self._team_boundary(principal)
        self._require_dispatch_owners(boundary, [actor.id])
        if actor.queue_revision != data.expected_queue_revision:
            raise AgentConflictError(
                f"Queue revision conflict: expected {data.expected_queue_revision}, "
                f"current {actor.queue_revision}"
            )
        response = await self._release_actor_holdings(
            principal, actor, tasks, boundary, reason=data.reason, release_healthy=False,
        )
        await self._record_drain(
            principal,
            response,
            reason=data.reason,
            rationale=command.rationale,
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
            disabled=False,
        )
        await self._record_idempotency(
            principal,
            "actor.drain",
            "actor",
            actor_id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    @atomic_command
    async def update_actor(
        self,
        principal: AgentActor,
        actor_id: int,
        data: AgentActorUpdate,
        *,
        drain_held_work: bool = False,
        preserve_other_work: bool = False,
        reason: str = "The actor was disabled",
        expected_queue_revision: int | None = None,
    ) -> AgentActorResponse:
        """Apply an administrative actor update in one transaction, never leaving a disabled actor holding work.

        Disabling an actor, or disabling it again, while it holds live assignments, running
        runs or claims is refused with that work listed, unless ``drain_held_work`` drains it
        in the same transaction. A disabled actor can no longer authenticate, so even a live
        lease is released. ``drain_held_work`` also drains an actor that is already disabled.
        ``preserve_other_work`` keeps other actors' live task versions valid during a drain.
        """
        self._require_any_scope(principal, "admin")
        actor, tasks = await self._lock_actor_holdings(actor_id)
        if expected_queue_revision is not None and actor.queue_revision != expected_queue_revision:
            raise PlanningConflict("team_cleanup_stale", "An agent changed. Review the team cleanup again.")
        if "profile_id" in data.model_fields_set and data.profile_id != actor.profile_id:
            from app.models.operating_teams import OperatingTeamMember
            if await self.db.scalar(select(OperatingTeamMember.id).where(OperatingTeamMember.agent_id == actor.id).limit(1)):
                raise PlanningConflict("agent_in_team", "Remove this agent from operating teams before changing its profile.")
        if "profile_id" in data.model_fields_set and data.profile_id is not None:
            profile = await self.db.get(TeamMemberProfile, data.profile_id)
            if profile is None:
                raise NotFoundError("Team member profile not found")
            # Only a new link is refused: one the actor already has is kept and reported on read.
            if actor.profile_id != profile.id:
                refuse_merged_profile(profile)
                refuse_person_profile_link(profile)
        if data.model_fields_set & {"role", "scopes"}:
            # A change to the role or the scopes must not leave a PM actor holding work:execute. A
            # PM actor that already holds it may still change anything else, and is reported on read.
            refuse_pm_work_execute(
                data.role if "role" in data.model_fields_set else actor.role,
                data.scopes if "scopes" in data.model_fields_set else actor_scopes(actor),
            )
        disabling = "enabled" in data.model_fields_set and data.enabled is False
        if data.enabled or (data.role and actor.enabled and not disabling):
            from app.services.quota_coverage import require_coverage
            await require_coverage(self.db, actor.id)
        stays_disabled = disabling or ("enabled" not in data.model_fields_set and not actor.enabled)
        if disabling or (drain_held_work and stays_disabled):
            held = await self.held_work(actor_id)
            if any(held.values()):
                if not drain_held_work:
                    raise AgentHeldWorkConflict(
                        "agent_actor_holds_work",
                        "The actor still holds work. Drain it first, or disable it with drain_held_work=true to "
                        "release the listed work in the same change.",
                        actor_id=actor_id,
                        **held,
                    )
                drained = await self._release_actor_holdings(
                    principal, actor, tasks, None, reason=reason, release_healthy=True,
                    preserve_other_work=preserve_other_work,
                )
                await self._record_drain(
                    principal, drained, reason=reason, rationale=None, correlation_id=None,
                    idempotency_key=None, disabled=True,
                )
        queue_policy_fields = {"enabled", "role", "profile_id", "scopes", "work_policy", "max_parallel_work"}
        queue_policy_changed = False
        previous_scopes = actor_scopes(actor)
        for field_name in data.model_fields_set:
            value = getattr(data, field_name)
            stored_value = json.dumps(value) if field_name == "scopes" else value
            if getattr(actor, field_name) != stored_value:
                setattr(actor, field_name, stored_value)
                if field_name == "enabled":
                    actor.lifecycle_state = "active" if value else "disabled"
                queue_policy_changed = queue_policy_changed or field_name in queue_policy_fields
        # Onboarding identities are already disabled for ordinary work but can still acknowledge a handoff.
        if disabling and actor.lifecycle_state != "disabled":
            actor.lifecycle_state = "disabled"
            queue_policy_changed = True
        if queue_policy_changed:
            actor.queue_revision += 1
        record_admin_read_grant(self.db, actor.id, previous_scopes, actor_scopes(actor))
        await commit_or_flush(self.db)
        return self.actor_response(actor)

    @atomic_command
    async def create_project_update(
        self,
        actor: AgentActor,
        project_id: int,
        data: AgentProjectUpdateCreate,
        *,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> AgentProjectUpdateResponse:
        """Append one evidence-backed project update with agent attribution."""
        self._require_any_scope(actor, "reports:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        assert idempotency_key is not None
        if self.db.get_bind().dialect.name == "sqlite":
            await self.db.execute(
                text("UPDATE projects SET id = id WHERE id = :project_id"),
                {"project_id": project_id},
            )
        await self.db.execute(
            select(Project.id).where(Project.id == project_id).with_for_update()
        )
        command, request_payload = self._audited_command_request(
            data,
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        )
        if (
            data.correlation_id is not None
            and data.correlation_id != command.correlation_id
        ):
            raise ValueError(
                "Project update body correlation_id must match X-Correlation-ID"
            )
        replay = await self._idempotent_replay(
            actor,
            "project_update.create",
            "project",
            project_id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                return AgentProjectUpdateResponse.model_validate(snapshot)
            raise AgentConflictError("Idempotent project update receipt is unavailable")
        project = await self.db.get(Project, project_id)
        if project is None:
            raise NotFoundError("Project not found")
        entry = await ProjectService(self.db).create_project_update(
            project_id,
            ProjectUpdateEntryCreate(
                health=data.health,
                summary=data.summary,
                progress_text=data.progress_text,
                risks_text=data.risks_text,
                decisions_text=data.decisions_text,
                next_steps_text=data.next_steps_text,
            ),
            None,
            created_by_actor_id=actor.id,
            evidence_json={
                **data.evidence,
                "_agent_audit": {"rationale": command.rationale},
            },
            correlation_id=command.correlation_id,
            idempotency_key=idempotency_key,
            commit=False,
        )
        if entry is None:
            raise NotFoundError("Project not found")
        response = AgentProjectUpdateResponse.model_validate(entry)
        await self._record_idempotency(
            actor,
            "project_update.create",
            "project",
            project_id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    @atomic_command
    async def report_discovery(
        self,
        actor: AgentActor,
        data: AgentDiscoveryTriageCreate,
        *,
        idempotency_key: str,
    ) -> AgentDiscoveryTriageResponse:
        """Create one claim-bound discovery Triage item without expanding scope."""
        self._require_any_scope(actor, "triage:write")
        idempotency_key = validate_idempotency_key(idempotency_key, required=True)
        hint = await self._assignment_lock_hint(data.assignment_id)
        if hint is None or hint[1] != actor.id or hint[0] != data.task_id:
            raise AgentPermissionError("Discovery requires this actor's accepted assignment")
        task = await self._lock_task(data.task_id)
        current_hint = await self._assignment_lock_hint(data.assignment_id)
        if (
            task is None
            or current_hint is None
            or current_hint[0] != task.id
            or current_hint[1] != actor.id
        ):
            raise AgentPermissionError("Discovery requires this actor's accepted assignment")
        actor = (await self._lock_actors((actor.id,))).get(actor.id)
        if actor is None:
            raise AgentPermissionError("Discovery assignment actor is missing")
        self._require_any_scope(actor, "triage:write")
        task_assignments = await self._lock_task_assignments(task.id)
        assignment = next(
            (item for item in task_assignments if item.id == data.assignment_id),
            None,
        )
        if (
            assignment is None
            or assignment.actor_id != actor.id
            or assignment.task_id != data.task_id
            or assignment.purpose != "execution"
            or assignment.state != "accepted"
        ):
            raise AgentPermissionError("Discovery requires this actor's accepted assignment")
        request_payload = data.model_dump(mode="json")
        replay = await self._idempotent_replay(
            actor,
            "discovery.report",
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
        )
        if replay:
            snapshot = replay.get("response")
            if snapshot is not None:
                return AgentDiscoveryTriageResponse.model_validate(snapshot)
            raise AgentConflictError("Idempotent discovery receipt is unavailable")
        try:
            self._validate_assignment_actor(actor, "execution")
        except ValueError as exc:
            raise AgentConflictError(
                "Assignment actor is no longer eligible for execution"
            ) from exc
        runs = await self._lock_task_runs(task.id, run_ids=(data.run_id,))
        run = runs[0] if runs else None
        if (
            run is None
            or run.assignment_id != assignment.id
            or run.actor_id != actor.id
            or run.status != LIVE_RUN_STATE
        ):
            raise AgentConflictError("Discovery requires the assignment's running run")
        versions = await live_task_versions(self.db, task, assignment)
        self._validate_fence(task, actor, data.claim_id, data.claim_generation)
        if data.expected_task_version not in versions:
            raise TaskVersionConflictError(
                data.expected_task_version,
                self.task_service._metadata_from_task(task),
            )
        labels = list(dict.fromkeys(["agent-discovery", *data.suggested_labels]))
        # The checks above tie this one item to the actor's accepted assignment and live fence;
        # the write guard admits exactly that item and nothing else.
        self.db.info["claim_bound_discovery"] = {
            "actor_id": actor.id,
            "project_hint_id": task.project_id,
            "iteration_hint_id": task.iteration_id,
            "remaining": 1,
        }
        item = await TriageService(self.db).create(
            TriageItemCreate(
                title=data.title,
                description=data.description,
                source="agent-discovery",
                priority_hint=data.priority_hint,
                project_hint_id=task.project_id,
                iteration_hint_id=task.iteration_id,
                labels=labels,
                metadata_json={
                    "source_task_id": task.id,
                    "source_assignment_id": assignment.id,
                    "source_run_id": run.id,
                    "source_actor_id": actor.id,
                    "blocking": data.blocking,
                    "evidence": data.evidence,
                },
            ),
            commit=False,
        )
        response = AgentDiscoveryTriageResponse.model_validate(item)
        await self.task_service.record_task_event(
            task.id,
            "agent.discovery_reported",
            {
                "triage_item_id": item.id,
                "assignment_id": assignment.id,
                "run_id": run.id,
                "blocking": data.blocking,
            },
            actor_type="agent",
            actor_id=actor.id,
            idempotency_key=idempotency_key,
        )
        await self._record_idempotency(
            actor,
            "discovery.report",
            "assignment",
            assignment.id,
            idempotency_key,
            request_payload,
            {"response": response.model_dump(mode="json")},
        )
        await commit_or_flush(self.db)
        return response

    def _definition_blockers(self, task: Task, *, started: bool = False) -> list[str]:
        brief = parse_task_brief(task.description)
        blockers: list[str] = []
        from app.services.work_metrics import effective_work_flags
        expected = TaskStatus.ACTIVE.value if started else TaskStatus.PLANNED.value
        if task.status != expected or effective_work_flags(task)["effective_is_deferred"] or task.canceled_at or task.blocked_reason:
            blockers.append("definition_status")
        if task.children or task.is_summary:
            blockers.append("composite_task")
        tags = set(_json_loads(task.tags, []))
        if "agent" not in tags or not any(tag.startswith("cap:") for tag in tags):
            blockers.append("agent_capability_labels")
        if task.brief is not None:
            from app.services.task_brief_service import brief_definition_blockers
            blockers.extend(brief_definition_blockers(task.brief))
        else:
            for section in REQUIRED_BRIEF_SECTIONS:
                if not brief.get(section):
                    blockers.append(f"brief_{section.replace(' ', '_')}")
            open_questions = brief.get("open questions", "").strip().lower()
            if open_questions and open_questions not in {"none", "- none", "n/a", "- n/a"}:
                blockers.append("brief_open_questions_unresolved")
        if task.effort_days is None or task.effort_days <= 0 or not 1 <= task.priority <= 10:
            blockers.append("effort_priority")
        return blockers

    async def _working_today(self, task: Task, now: datetime) -> date:
        """Today in the task's project time zone, as the schedule counts days."""
        from app.services.work_metrics import working_today

        project = await self.db.get(Project, task.project_id) if task.project_id is not None else None
        return working_today(project.timezone if project else "UTC", now)

    async def _follow_actual_dates(self, task: Task, *, started: bool) -> None:
        """Recalculate planned work around a task that just started or was submitted."""
        if task.execution_mode == "manual":
            return
        from app.services.scheduler_service import SchedulerService

        await SchedulerService(self.db).follow_actual_dates(
            task, await self._working_today(task, utc_now()), started=started
        )

    async def _started_blockers(self, task: Task, assignment: AgentTaskAssignment) -> list[str]:
        """Blockers that remain for an accepted assignment whose run already began."""
        from app.services.work_metrics import effective_work_flags
        blockers: list[str] = []
        if effective_work_flags(task)["effective_is_deferred"]:
            blockers.append("task_deferred")
        if not await live_attempt_matches(self.db, task, assignment):
            blockers.append("assignment_task_version_stale")
        return blockers

    async def _start_blockers(
        self,
        task: Task,
        assignment: Optional[AgentTaskAssignment],
        now: datetime,
        *,
        assignment_view: AgentTaskAssignmentResponse | None = None,
        rework_read: ReworkReadCache | None = None,
        effective_deferred: bool | None = None,
    ) -> list[str]:
        blockers: list[str] = []
        if assignment is None:
            return ["assignment_missing"]
        if not await window_authority_matches(self.db, task, assignment):
            blockers.append("assignment_task_version_stale")
        assignment_actor = await self.db.get(AgentActor, assignment.actor_id)
        read = rework_read if rework_read is not None else ReworkReadCache()
        from app.services.retained_planning_output import REQUIRED, recovery_attestation_hint
        retained = await recovery_attestation_hint(self.db,task,assignment,read.retained_outputs)
        if retained:
            blockers.append(REQUIRED)
            if assignment_view is not None:
                assignment_view.routing_snapshot = {**assignment_view.routing_snapshot, "retained_output_attestation": retained}
        if assignment_actor is None:
            mode = self.rollout_service.status().effective_mode
        elif assignment.queue_class == "rework" and (assignment_actor.id, task.project_id) in read.modes:
            mode = read.modes[(assignment_actor.id, task.project_id)]
        else:
            if assignment.queue_class == "rework":
                mode = await self._resolve_rework_mode(assignment_actor, project_id=task.project_id, observed_boundaries=read.teams)
                read.modes[(assignment_actor.id, task.project_id)] = mode
            else:
                mode = (await self._resolve_rollout(assignment_actor, project_id=task.project_id)).status().effective_mode
        supervised, evidence = await self._supervised_handoff(task, assignment, assignment_actor, mode, read)
        if evidence:
            self._show_rework(assignment_view, assignment.actor_id, evidence)
        if self._selection_pending(assignment) and not supervised:
            blockers.append("routing_selection_pending")
        if (
            self._is_model_aware_assignment(assignment)
            and not supervised
            and mode != AgentRoutingRolloutMode.ENFORCED
        ):
            blockers.append("model_aware_assignment_inactive")
        if assignment.queue_class == "rework" and assignment.purpose == "execution":
            worker_blocker = await self._rework_worker_blocker(assignment_actor, task.project_id)
            if worker_blocker is not None:
                blockers.append(worker_blocker)
        else:
            try:
                if assignment_actor is None:
                    raise ValueError("Assignment actor is missing")
                self._validate_assignment_actor(assignment_actor, assignment.purpose)
            except ValueError:
                blockers.append("assignment_actor_ineligible")
        if assignment.purpose != "execution" or assignment.state != "queued":
            blockers.append("assignment_not_queued_execution")
        if assignment.not_before is not None and as_utc(assignment.not_before) > as_utc(now):
            blockers.append("not_before_future")
        if assignment_actor is not None:
            try:
                await require_task_actor(self.db, task, assignment_actor, assignment.purpose,
                                         assignment.model_binding_id, reviewer_profile_id=assignment.reviewer_profile_id,
                                         initial=assignment.queue_class == "normal")
            except PlanningConflict as exc:
                blockers.append(exc.code)
            from app.services.supplier_limit_service import SupplierLimitService
            supplier_blocker = await SupplierLimitService(self.db).blocker(
                assignment_actor, now=now, binding_id=assignment.model_binding_id, cache=read.supplier_blockers)
            if supplier_blocker is not None:
                blockers.append(supplier_blocker)
        if assignment.model_binding_id is not None:
            binding_result = await self.db.execute(
                select(AgentModelBinding)
                .options(selectinload(AgentModelBinding.model_catalog))
                .where(AgentModelBinding.id == assignment.model_binding_id)
            )
            binding = binding_result.scalar_one_or_none()
            if binding is None:
                blockers.append("model_binding_missing")
            else:
                if binding.actor_id != assignment.actor_id:
                    blockers.append("model_binding_actor_mismatch")
                if not binding.enabled:
                    blockers.append("model_binding_disabled")
                if (
                    binding.model_catalog is None
                    or not binding.model_catalog.enabled
                ):
                    blockers.append("model_catalog_disabled")
                if assignment.model_binding_revision != binding.revision:
                    blockers.append("model_binding_revision_mismatch")
        expected_status = (
            TaskStatus.PLANNED.value
            if assignment.queue_class == "normal"
            else TaskStatus.ACTIVE.value
        )
        if task.status != expected_status:
            blockers.append(f"task_status_{expected_status}_required")
        if task.status == TaskStatus.POSTPONED.value:
            blockers.append("task_postponed")
        from app.services.work_metrics import effective_work_flags
        if effective_deferred is None:
            effective_deferred = effective_work_flags(task)["effective_is_deferred"]
        if effective_deferred or task.canceled_at or task.blocked_reason:
            blockers.append("task_deferred")
        if task.effort_hours is None or task.effort_hours <= 0:
            blockers.append("effort_priority")
        if task.children or task.is_summary:
            blockers.append("composite_task")
        if task.iteration_id is None or task.start_date is None or task.end_date is None:
            blockers.append("schedule_missing")
        elif assignment.queue_class == "normal":
            # A calculated start date in the future does not hold work back once its
            # dependencies are done: the dates then follow the actual start. Only a
            # planning period that has not begun and a real earliest-start constraint do.
            today = await self._working_today(task, now)
            from app.authority import internal_authority
            with internal_authority(self.db):
                iteration_start = await self.db.scalar(
                    select(Iteration.start_date).where(Iteration.id == task.iteration_id)
                )
            if iteration_start is not None and iteration_start > today:
                blockers.append("iteration_not_started")
            if task.min_start_date is not None and task.min_start_date > today:
                blockers.append("min_start_future")
        from app.services.delivery_dependency_service import DeliveryDependencyService
        delivery_holds = await DeliveryDependencyService(self.db).holds(task.id)
        if delivery_holds:
            blockers.append("delivery_prerequisite_unavailable")
            if any(hold["reason"] == "prerequisite_merge_not_observed" for hold in delivery_holds):
                blockers.append("delivery_merge_not_observed")
        if task.status == TaskStatus.PLANNED.value:
            from app.services.task_approval_service import unmet_approval_gates
            if await unmet_approval_gates(self.db, task.id):
                # A prerequisite's brief names the owner's approval as a start gate.
                blockers.append("owner_approval_required")
        for edge in task.dependencies:
            dependency = edge.depends_on
            if dependency.canceled_at or dependency.status not in {TaskStatus.RESOLVED.value, TaskStatus.CLOSED.value}:
                blockers.append(f"dependency_{dependency.id}_unresolved")
        if task.claimed_by is not None:
            if task.claim_expires_at is None or as_utc(task.claim_expires_at) > as_utc(now):
                blockers.append("foreign_or_unknown_claim")
        brief = parse_task_brief(task.description)
        if task.brief is not None:
            from app.services.task_brief_service import brief_definition_blockers
            blockers.extend(brief_definition_blockers(task.brief))
        else:
            for section in REQUIRED_BRIEF_SECTIONS:
                if not brief.get(section):
                    blockers.append(f"brief_{section.replace(' ', '_')}")
            open_questions = brief.get("open questions", "").strip().lower()
            if open_questions and open_questions not in {"none", "- none", "n/a", "- n/a"}:
                blockers.append("brief_open_questions_unresolved")
        tags = set(_json_loads(task.tags, []))
        if "agent" not in tags or not any(tag.startswith("cap:") for tag in tags):
            blockers.append("agent_capability_labels")
        return sorted(set(blockers))

    async def _work_item(
        self,
        assignment: AgentTaskAssignment,
        position: int,
        now: datetime,
        *,
        running: Optional[Iterable[AgentRun]] = None,
        rework_read: ReworkReadCache | None = None,
    ) -> AgentWorkItem:
        task = await self.task_service.get_by_id(assignment.task_id)
        if task is None:
            raise AgentConflictError("Assigned task is missing")
        assignment_view = self.assignment_response(assignment)
        if assignment.purpose == "verification":
            blockers = []
            if not await window_authority_matches(self.db, task, assignment):
                blockers.append("assignment_task_version_stale")
            verifier = await self.db.get(AgentActor, assignment.actor_id)
            try:
                if verifier is None:
                    raise ValueError("Verification actor is missing")
                self._validate_assignment_actor(verifier, "verification")
            except ValueError:
                blockers.append("assignment_actor_ineligible")
            if (
                verifier is not None
                and self._is_model_aware_assignment(assignment)
                and (await self._verification_rollout(verifier, verifier.id, task.project_id))[0].status().effective_mode
                != AgentRoutingRolloutMode.ENFORCED
            ):
                # Judged as the verdict is: by the verifier's presence, not the whole team's.
                blockers.append("model_aware_assignment_inactive")
            if task.status != TaskStatus.RESOLVED.value:
                blockers.append("task_status_resolved_required")
            if assignment.not_before is not None and as_utc(assignment.not_before) > as_utc(now):
                blockers.append("not_before_future")
        else:
            if assignment.state == "accepted":
                blockers = await self._started_blockers(task, assignment)
            else:
                blockers = await self._start_blockers(task, assignment, now, assignment_view=assignment_view, rework_read=rework_read)
        queue_class_rank = QUEUE_CLASS_RANK.get(assignment.queue_class, 99)
        not_before = assignment.not_before.isoformat() if assignment.not_before else ""
        start_date = task.start_date.isoformat() if task.start_date else ""
        selection_key: list[Any] = [
            queue_class_rank,
            assignment.queue_rank,
            task.priority,
            not_before or start_date,
            task.sort_order,
            task.id,
        ]
        run = next(
            (
                item
                for item in (running or [])
                if item.assignment_id == assignment.id and item.status == "running"
            ),
            None,
        )
        if run and assignment.queue_class == "rework":
            self._show_rework(assignment_view, assignment.actor_id, (run.execution_provenance or {}).get("supervised_rework"))
        claim = None
        if task.claimed_by is not None:
            claim = {
                "actor_id": task.claimed_by,
                "claim_generation": task.claim_generation,
                "claim_expires_at": task.claim_expires_at,
            }
            if (
                assignment.purpose == "execution"
                and assignment.state == "accepted"
                and task.claimed_by == assignment.actor_id
            ):
                claim["claim_id"] = task.claim_id
        task_view = self.task_service.task_to_response(task)
        from app.services.delivery_dependency_service import DeliveryDependencyService
        task_view.delivery_holds = await DeliveryDependencyService(self.db).holds(task.id)
        from app.services import task_approval_service
        await task_approval_service.annotate(self.db, [task_view])
        return AgentWorkItem(
            assignment=assignment_view,
            task=task_view,
            queue_position=position,
            selection_key=selection_key,
            selection_reason=(
                f"{assignment.queue_class} assignment rank {assignment.queue_rank}, "
                f"priority {task.priority}"
            ),
            blocker_codes=blockers,
            claim=claim,
            run=self.run_response(run) if run else None,
        )

    async def _current_recovery_codes(
        self,
        actor: AgentActor,
        accepted: list[AgentTaskAssignment],
        running: list[AgentRun],
        now: datetime,
    ) -> list[str]:
        codes: list[str] = []
        if accepted or running:
            try:
                self._validate_assignment_actor(actor, "execution")
            except ValueError:
                codes.append("actor_execution_authority_revoked")
        if self._interrupted(running):
            codes.append("execution_interrupted")
        if len(accepted) > actor.max_parallel_work:
            codes.append("too_many_accepted_assignments")
        if len(running) > actor.max_parallel_work:
            codes.append("too_many_running_runs")
        if not accepted and running:
            codes.append("running_run_without_accepted_assignment")
        if accepted and not running:
            codes.append("accepted_assignment_without_running_run")
        for assignment in accepted:
            task = await self.task_service.get_by_id(assignment.task_id)
            run = next((item for item in running if item.assignment_id == assignment.id), None)
            if run is None:
                codes.append(f"assignment_{assignment.id}_run_missing")
            elif run.task_id != assignment.task_id:
                codes.append(f"assignment_{assignment.id}_run_task_mismatch")
            if task is None:
                codes.append(f"assignment_{assignment.id}_task_missing")
                continue
            if not await live_attempt_matches(self.db, task, assignment):
                codes.append(f"assignment_{assignment.id}_task_version_stale")
            live_claim = (
                task.claimed_by == actor.id
                and task.claim_id is not None
                and task.claim_expires_at is not None
                and as_utc(task.claim_expires_at) > as_utc(now)
            )
            if not live_claim:
                codes.append(f"assignment_{assignment.id}_claim_invalid")
            if run is not None and run.claim_generation != task.claim_generation:
                codes.append(f"assignment_{assignment.id}_fence_mismatch")
            if task.status != TaskStatus.ACTIVE.value:
                codes.append(f"assignment_{assignment.id}_task_not_active")
        return sorted(set(codes))

    @staticmethod
    def _validate_fence(
        task: Task,
        actor: AgentActor,
        claim_id: str,
        claim_generation: int,
    ) -> None:
        now = utc_now()
        if (
            task.claimed_by != actor.id
            or task.claim_id != claim_id
            or task.claim_generation != claim_generation
            or task.claim_expires_at is None
            or as_utc(task.claim_expires_at) <= as_utc(now)
        ):
            raise AgentConflictError("Claim fence is missing, stale, expired, or owned by another actor")

    async def _idempotent_replay(
        self,
        actor: AgentActor,
        operation: str,
        target_type: str,
        target_id: int,
        idempotency_key: Optional[str],
        request_payload: dict[str, Any],
    ) -> Optional[dict[str, Any]]:
        if not idempotency_key or actor.id <= 0:
            return None
        result = await self.db.execute(
            select(AgentIdempotencyRecord).where(
                AgentIdempotencyRecord.actor_id == actor.id,
                AgentIdempotencyRecord.operation == operation,
                AgentIdempotencyRecord.target_type == target_type,
                AgentIdempotencyRecord.target_id == target_id,
                AgentIdempotencyRecord.idempotency_key == idempotency_key,
            )
        )
        record = result.scalar_one_or_none()
        if record is None:
            return None
        request_hash = self._request_hash(request_payload)
        if record.request_hash != request_hash:
            raise AgentConflictError("idempotency_mismatch")
        return _json_loads(record.response_payload, {})

    async def _record_work_links(self, task: Task, urls: list[str]) -> None:
        """Link the worker's GitHub branch, commits, and pull request to its task."""
        if not urls:
            return
        from app.services.external_link_service import ExternalLinkService

        if await ExternalLinkService(self.db).record_work_github_links(task.id, urls):
            await self.db.refresh(task, attribute_names=["external_links"])

    @staticmethod
    def _submitted_github_links(data: AgentWorkSubmit) -> list[str]:
        """Return the submitted GitHub URLs to link, branch first, then commits, then the PR.

        The older single ``commit_url`` and ``pr_url`` fields accept any
        reviewable URL; only a GitHub commit or pull request URL is linked.
        """
        urls: list[str] = []
        if data.branch_url:
            urls.append(data.branch_url)
        urls.extend(data.commit_urls)
        for value, github_type in ((data.commit_url, "commit"), (data.pr_url, "pull_request")):
            if not value:
                continue
            try:
                parsed = parse_github_url(value)
            except GitHubLinkError:
                continue
            if parsed.github_type == github_type and parsed.url not in urls:
                urls.append(parsed.url)
        return urls

    @staticmethod
    def _live_fence_receipt(response: AgentWorkBeginResponse) -> dict[str, Any]:
        """Store an exact live response without retaining the plaintext claim secret."""
        snapshot = response.model_dump(mode="json")
        claim_id = str(snapshot.pop("claim_id"))
        return {
            "response_without_claim_id": snapshot,
            "claim_sha256": hashlib.sha256(claim_id.encode("utf-8")).hexdigest(),
        }

    async def _replay_live_fence_receipt(
        self,
        actor: AgentActor,
        payload: dict[str, Any],
    ) -> AgentWorkBeginResponse:
        """Replay a fence receipt only while its original authority is still exact."""
        snapshot = payload.get("response_without_claim_id")
        claim_digest = payload.get("claim_sha256")
        if not isinstance(snapshot, dict) or not isinstance(claim_digest, str):
            raise AgentConflictError("Idempotent live-work receipt is unavailable")
        assignment_data = snapshot.get("assignment", {})
        task_data = snapshot.get("task", {})
        run_data = snapshot.get("run", {})
        try:
            assignment_id = int(assignment_data["id"])
            assignment_task_version = int(assignment_data["task_version"])
            task_id = int(task_data["id"])
            task_version = int(task_data["version"])
            run_id = int(run_data["id"])
            claim_generation = int(snapshot["claim_generation"])
            queue_revision = int(snapshot["queue_revision"])
            assignment = await self.db.get(
                AgentTaskAssignment, assignment_id
            )
            task = await self.task_service.get_by_id(task_id)
            run = await self.db.get(AgentRun, run_id)
            expected_expiry = as_utc(
                datetime.fromisoformat(str(snapshot["claim_expires_at"]))
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise AgentConflictError(
                "Idempotent live-work receipt is invalid"
            ) from exc
        current_claim = task.claim_id if task is not None else None
        live_exact = (
            assignment is not None
            and task is not None
            and run is not None
            and assignment.actor_id == actor.id
            and assignment.id == assignment_id
            and assignment.task_id == task.id
            and assignment.state == assignment_data.get("state") == "accepted"
            and assignment.task_version == assignment_task_version
            and (task.version == task_version or assignment_task_version == task_version
                 and (assignment_matches(task, assignment) or await only_observed_updates(self.db, task, assignment)))
            and task.claimed_by == actor.id
            and current_claim is not None
            and task.claim_generation == claim_generation
            and task.claim_expires_at is not None
            and as_utc(task.claim_expires_at) == expected_expiry
            and expected_expiry > as_utc(utc_now())
            and run.actor_id == actor.id
            and run.assignment_id == assignment.id
            and run.task_id == task.id
            and run.status == run_data.get("status") == "running"
            and run.claim_generation == task.claim_generation
            and (
                "model_binding_id" not in run_data
                or run.model_binding_id == run_data.get("model_binding_id")
            )
            and (
                "model_binding_revision" not in run_data
                or run.model_binding_revision
                == run_data.get("model_binding_revision")
            )
            and (
                "configured_model_alias" not in run_data
                or run.configured_model_alias
                == run_data.get("configured_model_alias")
            )
            and (
                "resolved_model_id" not in run_data
                or run.resolved_model_id == run_data.get("resolved_model_id")
            )
            and (
                "model_trust_state" not in run_data
                or run.model_trust_state == run_data.get("model_trust_state")
            )
            and (
                "model_match_basis" not in run_data
                or run.model_match_basis == run_data.get("model_match_basis")
            )
            and actor.queue_revision == queue_revision
            and secrets.compare_digest(
                hashlib.sha256(current_claim.encode("utf-8")).hexdigest(),
                claim_digest,
            )
        )
        if not live_exact:
            raise AgentConflictError(
                "Idempotent live-work receipt is no longer authoritative; refetch work state"
            )
        await live_task_versions(self.db, task, assignment)
        self._require_current_execution_policy(task)
        replay = dict(snapshot)
        replay["claim_id"] = current_claim
        return AgentWorkBeginResponse.model_validate(replay)

    @staticmethod
    def _require_current_execution_policy(task):
        from app.services.work_metrics import effective_work_flags
        if effective_work_flags(task)["effective_is_deferred"]:
            raise AgentConflictError("Current task ancestry is deferred; recovery is required before executing work")

    async def _record_idempotency(
        self,
        actor: AgentActor,
        operation: str,
        target_type: str,
        target_id: int,
        idempotency_key: Optional[str],
        request_payload: dict[str, Any],
        response_payload: dict[str, Any],
    ) -> None:
        if not idempotency_key or actor.id <= 0:
            return
        self.db.add(
            AgentIdempotencyRecord(
                actor_id=actor.id,
                operation=operation,
                target_type=target_type,
                target_id=target_id,
                idempotency_key=idempotency_key,
                request_hash=self._request_hash(request_payload),
                response_payload=json.dumps(response_payload, sort_keys=True),
            )
        )

    @staticmethod
    def _request_hash(payload: dict[str, Any]) -> str:
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    @staticmethod
    def _snapshot_revision(
        kind: str,
        records: list[dict[str, Any]],
        *,
        queue_revision: Optional[int],
    ) -> str:
        payload = json.dumps(
            {"kind": kind, "records": records},
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            default=str,
        )
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]
        prefix = f"q{queue_revision}" if queue_revision is not None else "snapshot"
        return f"{prefix}-{digest}"

    @staticmethod
    def _validate_page_limit(limit: int) -> None:
        if not 1 <= limit <= 200:
            raise ValueError("Pagination limit must be between 1 and 200")

    @staticmethod
    def _encode_page_cursor(
        *,
        kind: str,
        actor_id: int,
        queue_revision: Optional[int],
        snapshot_revision: str,
        positions: dict[str, Optional[list[Any]]],
    ) -> str:
        payload = {
            "v": 1,
            "kind": kind,
            "actor_id": actor_id,
            "queue_revision": queue_revision,
            "snapshot_revision": snapshot_revision,
            "positions": positions,
        }
        raw = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        encoded = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
        checksum = hashlib.sha256(b"agent-page-cursor/v1\0" + raw).hexdigest()[:16]
        return f"{encoded}.{checksum}"

    @staticmethod
    def _decode_page_cursor(
        cursor: Optional[str],
        *,
        kind: str,
        actor_id: int,
        queue_revision: Optional[int],
        snapshot_revision: str,
    ) -> dict[str, Optional[list[Any]]]:
        if cursor is None:
            return {}
        if len(cursor) > 4096 or "." not in cursor:
            raise ValueError("Invalid pagination cursor")
        encoded, checksum = cursor.rsplit(".", 1)
        try:
            raw = base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4))
            expected_checksum = hashlib.sha256(
                b"agent-page-cursor/v1\0" + raw
            ).hexdigest()[:16]
            if not secrets.compare_digest(checksum, expected_checksum):
                raise ValueError("cursor checksum")
            payload = json.loads(raw)
        except (
            ValueError,
            UnicodeDecodeError,
            json.JSONDecodeError,
            binascii.Error,
        ) as exc:
            raise ValueError("Invalid pagination cursor") from exc
        if (
            not isinstance(payload, dict)
            or payload.get("v") != 1
            or payload.get("kind") != kind
            or payload.get("actor_id") != actor_id
        ):
            raise ValueError("Invalid pagination cursor")
        if (
            payload.get("queue_revision") != queue_revision
            or payload.get("snapshot_revision") != snapshot_revision
        ):
            raise AgentConflictError("stale_cursor")
        positions = payload.get("positions")
        if not isinstance(positions, dict):
            raise ValueError("Invalid pagination cursor")
        for value in positions.values():
            if value is not None and not isinstance(value, list):
                raise ValueError("Invalid pagination cursor")
        return positions

    @staticmethod
    def _keyset_page(
        items: list[Any],
        *,
        last_key: Optional[list[Any]],
        limit: int,
        key: Callable[[Any], list[Any]],
    ) -> tuple[list[Any], bool, Optional[list[Any]]]:
        keys = [key(item) for item in items]
        start = 0
        if last_key is not None:
            try:
                start = keys.index(last_key) + 1
            except ValueError as exc:
                raise ValueError("Invalid pagination cursor position") from exc
        page = items[start : start + limit]
        has_more = start + len(page) < len(items)
        position = key(page[-1]) if page else last_key
        return page, has_more, position

    @staticmethod
    def _work_item_key(item: AgentWorkItem) -> list[Any]:
        return [*item.selection_key, item.assignment.id]

    @staticmethod
    def _work_snapshot_record(bucket: str, item: AgentWorkItem) -> dict[str, Any]:
        payload = item.model_dump(mode="json")
        claim = payload.get("claim")
        if isinstance(claim, dict):
            claim.pop("claim_id", None)
        return {"bucket": bucket, "item": payload}

    @staticmethod
    def _recovery_snapshot_record(task: Any, fields: dict[str, Any]) -> dict[str, Any]:
        """Snapshot a candidate from its identity and recovery fields, without hierarchy-derived flags."""
        payload = AgentRecoveryItem.model_construct(task=None, **fields).model_dump(
            mode="json", exclude={"task", "server_time"}
        )
        return {"task": {"id": task.id, "version": task.version, "priority": task.priority}, **payload}

    def _paginate_work_collections(
        self,
        *,
        actor_id: int,
        queue_revision: int,
        ready: list[AgentWorkItem],
        blocked: list[AgentWorkItem],
        limit: int,
        cursor: Optional[str],
        extra_records: Optional[list[dict[str, Any]]] = None,
    ) -> tuple[
        list[AgentWorkItem],
        list[AgentWorkItem],
        AgentWorkPaginationMetadata,
    ]:
        records = [
            self._work_snapshot_record("queue", item) for item in ready
        ] + [self._work_snapshot_record("blocked_assigned", item) for item in blocked]
        records.extend(extra_records or [])
        snapshot_revision = self._snapshot_revision(
            "work",
            records,
            queue_revision=queue_revision,
        )
        positions = self._decode_page_cursor(
            cursor,
            kind="work",
            actor_id=actor_id,
            queue_revision=queue_revision,
            snapshot_revision=snapshot_revision,
        )
        ready_page, ready_more, ready_position = self._keyset_page(
            ready,
            last_key=positions.get("queue"),
            limit=limit,
            key=self._work_item_key,
        )
        blocked_page, blocked_more, blocked_position = self._keyset_page(
            blocked,
            last_key=positions.get("blocked_assigned"),
            limit=limit,
            key=self._work_item_key,
        )
        has_more = ready_more or blocked_more
        next_cursor = None
        if has_more:
            next_cursor = self._encode_page_cursor(
                kind="work",
                actor_id=actor_id,
                queue_revision=queue_revision,
                snapshot_revision=snapshot_revision,
                positions={
                    "queue": ready_position,
                    "blocked_assigned": blocked_position,
                },
            )
        pagination = AgentWorkPaginationMetadata(
            snapshot_revision=snapshot_revision,
            page_size=limit,
            returned=len(ready_page) + len(blocked_page),
            has_more=has_more,
            next_cursor=next_cursor,
            queue=AgentCollectionPageMetadata(
                returned=len(ready_page),
                has_more=ready_more,
            ),
            blocked_assigned=AgentCollectionPageMetadata(
                returned=len(blocked_page),
                has_more=blocked_more,
            ),
        )
        return ready_page, blocked_page, pagination

    def _paginate_single_collection(
        self,
        *,
        kind: str,
        actor_id: int,
        queue_revision: Optional[int],
        items: list[Any],
        records: list[dict[str, Any]],
        limit: int,
        cursor: Optional[str],
        key: Callable[[Any], list[Any]],
    ) -> tuple[list[Any], AgentPaginationMetadata]:
        snapshot_revision = self._snapshot_revision(
            kind,
            records,
            queue_revision=queue_revision,
        )
        positions = self._decode_page_cursor(
            cursor,
            kind=kind,
            actor_id=actor_id,
            queue_revision=queue_revision,
            snapshot_revision=snapshot_revision,
        )
        page, has_more, position = self._keyset_page(
            items,
            last_key=positions.get("items"),
            limit=limit,
            key=key,
        )
        next_cursor = None
        if has_more:
            next_cursor = self._encode_page_cursor(
                kind=kind,
                actor_id=actor_id,
                queue_revision=queue_revision,
                snapshot_revision=snapshot_revision,
                positions={"items": position},
            )
        return page, AgentPaginationMetadata(
            snapshot_revision=snapshot_revision,
            page_size=limit,
            returned=len(page),
            has_more=has_more,
            next_cursor=next_cursor,
        )

    async def _read_actor_queue_revision(self, actor_id: int) -> int:
        result = await self.db.execute(
            select(AgentActor.queue_revision).where(AgentActor.id == actor_id)
        )
        revision = result.scalar_one_or_none()
        if revision is None:
            raise AgentPermissionError("Agent actor is missing")
        return int(revision)

    @staticmethod
    def work_etag(
        decision: AgentWorkDecisionResponse,
        *,
        cursor: Optional[str],
        limit: int,
    ) -> str:
        """Build a weak validator for ownership-equivalent work representations."""
        actor_payload = decision.actor.model_dump(mode="json")
        actor_payload.pop("last_seen_at", None)
        payload = json.dumps(
            {
                "actor": actor_payload,
                "queue_revision": decision.queue_revision,
                "snapshot_revision": decision.pagination.snapshot_revision,
                "state": decision.state,
                "recovery_codes": decision.recovery_codes,
                "cursor": cursor,
                "limit": limit,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        return f'W/"{digest}"'
