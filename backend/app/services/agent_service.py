"""Agent integration services."""

from app.utils.not_found import NotFoundError
from app.commands import PlanningConflict, atomic_command, commit_or_flush, current_command
import hashlib
import json
import secrets
from datetime import datetime, timedelta
from typing import Any, Optional, Sequence

from sqlalchemy import select, text, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import get_settings
from app.models.agent import (
    AgentActor,
    AgentHarnessSession as AgentHarnessSessionRow,
    AgentIdempotencyRecord,
    AgentModelBinding,
    AgentModelCatalogEntry,
    AgentRun,
    AgentRunEvent,
    AgentTaskAssignment,
    AgentTeamTopologyMember,
    TaskEvent,
)
from app.models.label import Label, LabelGroup
from app.models.task import Task, TaskDependency, TaskStatus
from app.models.team_member import TeamMemberProfile
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.agent import (
    declared_harness,
    AgentActorCreate,
    AgentPipelineRecoveryTask,
    AgentHarnessSession,
    AgentRunCreate,
    AgentRunEventCreate,
    AgentRunFinish,
    AgentRunHarnessSessionResponse,
    MAX_RUN_HARNESS_SESSIONS,
    AgentTaskCreate,
    AgentTaskPatch,
    SUPPORTED_AGENT_SCOPES,
    TaskClaimRequest,
    TaskEventCreate,
)
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.services.agent_readiness import evaluate_agent_readiness
from app.services.agent_routing_policy import EXECUTION_REFUSED_ROLE, EXECUTION_SCOPE
from app.services.outbound_webhook_service import emit_outbound_webhook_event
from app.services.profile_merge_service import refuse_merged_profile
from app.services.task_service import TaskService
from app.utils.time import as_utc, utc_now


ALL_AGENT_SCOPES = sorted(SUPPORTED_AGENT_SCOPES)
ALLOWED_ASSIGNED_RUN_EVENT_TYPES = {
    "agent.progress",
    "agent.checkpoint",
    "agent.blocker",
}


MAX_BLOCKER_REASON_CHARS = 1000
BLOCKER_REASON_FIELDS = ("blocker", "summary", "reason", "message")


def blocker_reason_from_payload(payload: Any) -> str:
    """Derive the bounded, human-readable blocker reason from an agent.blocker payload."""
    if isinstance(payload, dict):
        for field in BLOCKER_REASON_FIELDS:
            value = payload.get(field)
            if isinstance(value, str) and value.strip():
                return value.strip()[:MAX_BLOCKER_REASON_CHARS]
    return "Blocker reported by the assigned agent."


class AgentConflictError(Exception):
    """Raised when an agent operation conflicts with current task state."""


# The legacy run start is kept for admin callers; every other agent begins its work atomically.
LEGACY_RUN_START_DISABLED = "legacy_run_start_disabled"


class AgentPermissionError(Exception):
    """Raised when an agent lacks a required scope."""


# A person's profile has this kind. Routing never gives an agent work through it, so a
# new link between an agent actor and such a profile is refused; a link made before the
# refusal existed is kept and reported as a warning where the actor is read.
PERSON_PROFILE_KIND = "human"
AGENT_PROFILE_IS_PERSON = "agent_profile_is_person"
AGENT_PROFILE_IS_PERSON_MESSAGE = (
    "An agent cannot be linked to a person's profile. Use an agent or hybrid profile for it."
)
AGENT_PROFILE_IS_PERSON_WARNING = (
    "This agent is linked to a person's profile, so routing gives it no work through that profile."
    " Link it to an agent or hybrid profile."
)


def refuse_person_profile_link(profile: TeamMemberProfile) -> None:
    """Refuse a new link between an agent actor and a person's profile."""
    if profile.profile_kind == PERSON_PROFILE_KIND:
        raise PlanningConflict(AGENT_PROFILE_IS_PERSON, AGENT_PROFILE_IS_PERSON_MESSAGE)


# Routing never gives a PM agent execution, rework or recovery work, so the scope
# that executes work is refused for the role where an actor is created or changed. A
# PM actor that held it before the refusal keeps it and is reported with a warning
# where the actor is read, until an operator removes the scope.
PM_WORK_EXECUTE_REFUSED = "pm_work_execute_refused"
PM_WORK_EXECUTE_REFUSED_MESSAGE = (
    "A PM agent cannot hold the work:execute scope: routing gives it no execution, rework or recovery work."
    " Leave work:execute out of its scopes, and give execution work to a worker agent."
)
PM_HOLDS_WORK_EXECUTE = "pm_holds_work_execute"
PM_HOLDS_WORK_EXECUTE_WARNING = (
    "This PM agent holds the work:execute scope, which a PM agent may no longer hold; routing gives it no"
    " execution, rework or recovery work. Remove work:execute from its scopes."
)


def holds_refused_execution_scope(role: str | None, scopes: Sequence[str]) -> bool:
    """Whether an actor of this role with these scopes holds the scope its role may not hold."""
    return role == EXECUTION_REFUSED_ROLE and EXECUTION_SCOPE in scopes


def refuse_pm_work_execute(role: str | None, scopes: Sequence[str]) -> None:
    """Refuse a PM actor that would hold work:execute."""
    if holds_refused_execution_scope(role, scopes):
        raise PlanningConflict(PM_WORK_EXECUTE_REFUSED, PM_WORK_EXECUTE_REFUSED_MESSAGE)


def hash_api_key(api_key: str) -> str:
    """Hash an agent API key for storage and lookup."""
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def actor_scopes(actor: AgentActor) -> list[str]:
    """Parse an actor scope list."""
    try:
        scopes = json.loads(actor.scopes) if actor.scopes else []
    except (json.JSONDecodeError, TypeError):
        scopes = []
    return scopes if isinstance(scopes, list) else []


def actor_has_scope(actor: AgentActor, scope: str) -> bool:
    """Return whether an actor has the requested scope."""
    scopes = actor_scopes(actor)
    return "admin" in scopes or scope in scopes


ADMIN_KEY_PRINCIPAL_NAME = "admin-api-key"


def is_admin_key_principal(actor: AgentActor) -> bool:
    """Return whether the actor is the transient operator behind the admin key.

    That principal has no stored actor row, so mutations it makes are audited
    as the operator and carry no actor-owned idempotency record.
    """
    return actor.id == 0 and actor.name == ADMIN_KEY_PRINCIPAL_NAME


PERSON_OPERATOR_NAME_PREFIX = "principal:"


def person_operator_name(principal_id: int) -> str:
    """The transient actor name of a signed-in workspace admin acting in person."""
    return f"{PERSON_OPERATOR_NAME_PREFIX}{principal_id}"


def is_operator_principal(actor: AgentActor) -> bool:
    """Return whether the actor is a transient workspace operator.

    That is the admin key, or a signed-in workspace admin acting in person. Neither
    has a stored actor row; the person's actor names their principal, so records
    keyed by the actor name it.
    """
    return actor.id == 0 and (
        actor.name == ADMIN_KEY_PRINCIPAL_NAME
        or actor.name.startswith(PERSON_OPERATOR_NAME_PREFIX)
    )


def is_admin_reader(actor: AgentActor) -> bool:
    """Whether the actor is the transient reader of an agent's admin:read request.

    It is built for one listed admin read and never stored; its stored actor's
    scopes are unchanged.
    """
    return bool(getattr(actor, "admin_reader", False))


def acts_as_authenticated_operator(actor: AgentActor, authority) -> bool:
    """Whether a transient operator actor belongs to this request's own credential."""
    if authority is None or authority.read_only or not is_operator_principal(actor):
        return False
    if actor.name == ADMIN_KEY_PRINCIPAL_NAME:
        return authority.kind == "system"
    return (
        authority.kind == "human"
        and authority.principal_id is not None
        and actor.name == person_operator_name(authority.principal_id)
    )


def require_scope(actor: AgentActor, scope: str) -> None:
    """Raise if actor does not have scope."""
    if not actor_has_scope(actor, scope):
        raise AgentPermissionError(f"Missing required scope: {scope}")


def validate_idempotency_key(
    value: Optional[str], *, required: bool = False
) -> Optional[str]:
    """Validate one persistence-safe, log-safe idempotency key."""
    if value is None:
        if required:
            raise ValueError("Idempotency-Key is required")
        return None
    if (
        not value
        or value != value.strip()
        or len(value) > 255
        or any(ord(character) < 32 or ord(character) == 127 for character in value)
    ):
        raise ValueError(
            "Idempotency-Key must be 1-255 printable characters without outer whitespace"
        )
    return value


class AgentService:
    """Service for agent authentication, task control, and run tracing."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.task_service = TaskService(db)

    async def authenticate(self, api_key: str, *, touch: bool = True) -> Optional[AgentActor]:
        """Authenticate an API key against stored enabled agent actors."""
        from app.services.pm_harness_service import authenticate_pm_harness, is_pm_harness_credential
        if is_pm_harness_credential(api_key):
            return await authenticate_pm_harness(self.db, api_key)
        if hasattr(self.db, "info"):
            self.db.info.pop("pm_harness_credential", None)
        key_hash = hash_api_key(api_key)
        result = await self.db.execute(
            select(AgentActor).where(
                AgentActor.api_key_hash == key_hash,
                AgentActor.enabled.is_(True),
                AgentActor.lifecycle_state == "active",
            )
        )
        actor = result.scalar_one_or_none()

        if actor:
            settings = get_settings()
            now = utc_now()
            touch_due = (
                actor.last_seen_at is None
                or now - as_utc(actor.last_seen_at)
                >= timedelta(seconds=settings.agent_last_seen_interval_seconds)
            )
            # Authentication remains a pure read while the deployment write
            # fence is active. In normal operation, throttle this audit field
            # so 200 concurrent MCP clients do not turn every read into a write.
            if (
                settings.maintenance_mode == "off"
                and touch_due
                and touch
                and actor.pm_write_generation is None
                and not getattr(self.db, "info", {}).get("pm_write_command")
                and not await self._runtime_instance_refused(actor.id)
            ):
                actor.last_seen_at = now
                await commit_or_flush(self.db)
                await self.db.refresh(actor)

        return actor

    async def _runtime_instance_refused(self, actor_id: int) -> bool:
        """Whether the actor's team seat has a refused runtime instance on record.

        A refused instance holds the actor's key, so while its refusal stands an
        authenticated request may be its own: such contact is not observation
        evidence and leaves ``last_seen_at`` where it was. The refusal ends, and
        contact counts again, when the accepted instance acknowledges again.
        """

        from app.authority import internal_authority

        # No autoflush: a pending write must never be flushed under the internal authority.
        with self.db.no_autoflush, internal_authority(self.db):
            refused = await self.db.scalar(
                select(AgentTeamTopologyMember.rejected_runtime_instance_id).where(
                    AgentTeamTopologyMember.actor_id == actor_id
                )
            )
        return refused is not None

    async def authenticate_onboarding(self, api_key: str) -> Optional[AgentActor]:
        """Authenticate only a disabled onboarding identity for setup acknowledgement."""

        key_hash = hash_api_key(api_key)
        result = await self.db.execute(
            select(AgentActor).where(
                AgentActor.api_key_hash == key_hash,
                AgentActor.enabled.is_(False),
                AgentActor.lifecycle_state == "onboarding",
            )
        )
        return result.scalar_one_or_none()

    def authenticate_bootstrap_key(self, api_key: str) -> Optional[AgentActor]:
        """Return a transient provisioning actor for the bootstrap API key."""
        configured = get_settings().agent_bootstrap_api_key
        if not configured or not secrets.compare_digest(api_key, configured):
            return None
        return AgentActor(
            id=0,
            name="bootstrap-agent",
            display_name="Bootstrap Agent",
            api_key_hash="bootstrap",
            scopes=json.dumps(ALL_AGENT_SCOPES),
            enabled=True,
            created_at=utc_now(),
        )

    async def create_actor(
        self,
        data: AgentActorCreate,
        *,
        principal: AgentActor | None = None,
    ) -> tuple[AgentActor, str, AgentModelBinding | None]:
        """Create an actor and optional secret-free model binding atomically."""
        refuse_pm_work_execute(data.role, data.scopes)
        if data.profile_id is not None:
            profile = await self.db.get(TeamMemberProfile, data.profile_id)
            if profile is None:
                raise NotFoundError("Team member profile not found")
            refuse_merged_profile(profile)
            refuse_person_profile_link(profile)
        catalog: AgentModelCatalogEntry | None = None
        if data.model_binding is not None:
            result = await self.db.execute(
                select(AgentModelCatalogEntry).where(
                    AgentModelCatalogEntry.key
                    == data.model_binding.model_catalog_key,
                    AgentModelCatalogEntry.enabled.is_(True),
                )
            )
            catalog = result.scalar_one_or_none()
            if catalog is None:
                raise ValueError(
                    "Enabled model catalog entry not found for "
                    f"{data.model_binding.model_catalog_key!r}"
                )
        api_key = f"pmag_{secrets.token_urlsafe(32)}"
        actor = AgentActor(
            name=data.name,
            display_name=data.display_name,
            api_key_hash=hash_api_key(api_key),
            scopes=json.dumps(data.scopes),
            enabled=data.enabled,
            lifecycle_state="active" if data.enabled else "disabled",
            role=data.role,
            profile_id=data.profile_id,
            work_policy=data.work_policy,
            max_parallel_work=data.max_parallel_work,
        )
        self.db.add(actor)
        await self.db.flush()
        from app.admin_read import record_admin_read_grant
        from app.models.identity import Principal
        self.db.add(Principal(kind="agent", display_name=actor.display_name, agent_actor_id=actor.id))
        record_admin_read_grant(self.db, actor.id, [], data.scopes)

        binding: AgentModelBinding | None = None
        if data.model_binding is not None:
            assert catalog is not None
            await self.db.flush()
            binding = AgentModelBinding(
                actor_id=actor.id,
                model_catalog_id=catalog.id,
                is_default=data.model_binding.is_default,
                enabled=True,
                tool_tags=data.model_binding.tool_tags,
                data_policy_tags=data.model_binding.data_policy_tags,
                revision=1,
            )
            self.db.add(binding)
            await self.db.flush()
            self.db.add(
                TaskEvent(
                    task_id=None,
                    actor_type=(
                        "agent"
                        if principal is not None and principal.id > 0
                        else "bootstrap"
                    ),
                    actor_id=(
                        principal.id
                        if principal is not None and principal.id > 0
                        else None
                    ),
                    event_type="agent.model_configuration_changed",
                    payload=json.dumps(
                        {
                            "operation": "actor.model_binding.create",
                            "target_type": "model_binding",
                            "target_id": binding.id,
                            "actor_id": actor.id,
                            "model_catalog_key": (
                                data.model_binding.model_catalog_key
                            ),
                            "authoritative_revision": binding.revision,
                            "invalidated_assignment_ids": [],
                        },
                        sort_keys=True,
                        separators=(",", ":"),
                    ),
                )
            )
        await commit_or_flush(self.db)
        await self.db.refresh(actor)
        if binding is not None:
            await self.db.refresh(binding)
        return actor, api_key, binding

    async def list_ready_tasks(
        self,
        actor: AgentActor,
        iteration_id: Optional[int] = None,
        tags: Optional[list[str]] = None,
        priority_min: Optional[int] = None,
        priority_max: Optional[int] = None,
        assignee_id: Optional[int] = None,
        capabilities: Optional[list[str]] = None,
        limit: int = 50,
    ) -> list[Task]:
        """Return claimable tasks with dependencies satisfied."""
        require_scope(actor, "tasks:read")
        now = utc_now()

        query = (
            select(Task)
            .options(
                selectinload(Task.dependencies).selectinload(TaskDependency.depends_on),
                selectinload(Task.assignee),
                selectinload(Task.claimed_agent),
                selectinload(Task.children),
            )
            .where(
                Task.status == TaskStatus.PLANNED.value,
                Task.canceled_at.is_(None),
                Task.is_deferred.is_(False),
            )
            .order_by(Task.priority, Task.sort_order, Task.id)
            .limit(limit * 3)
        )
        if iteration_id is not None:
            query = query.where(Task.iteration_id == iteration_id)
        if priority_min is not None:
            query = query.where(Task.priority >= priority_min)
        if priority_max is not None:
            query = query.where(Task.priority <= priority_max)
        if assignee_id is not None:
            query = query.where(Task.assignee_id == assignee_id)

        result = await self.db.execute(query)
        candidates = result.scalars().all()
        active_capability_slugs = await self._active_capability_slugs()

        ready: list[Task] = []
        scope_trees = {}
        required_tags = set(tags or [])
        required_capabilities = set(capabilities or [])
        for task in candidates:
            scope = (task.iteration_id, task.project_id if task.iteration_id is None else None)
            if scope not in scope_trees:
                _, scope_trees[scope] = await self.task_service._load_iteration_tree(scope[0], project_id=scope[1])
            task = scope_trees[scope].get(task.id)
            if task is None:
                continue
            task_tags = self._parse_tags(task.tags)
            if required_tags and not required_tags.issubset(task_tags):
                continue
            if required_capabilities and not required_capabilities.intersection(task_tags):
                continue
            readiness = evaluate_agent_readiness(
                task,
                tags=task_tags,
                children=task.children,
                dependencies=task.dependencies,
                now=now,
                current_actor_id=actor.id,
                capability_slugs=active_capability_slugs,
            )
            if not readiness.is_ready:
                continue
            ready.append(task)
            if len(ready) >= limit:
                break

        return ready

    async def _active_capability_slugs(self) -> Optional[set[str]]:
        """Return active capability label slugs, falling back when taxonomy is absent."""
        group_result = await self.db.execute(
            select(LabelGroup).where(LabelGroup.key == "capability")
        )
        group = group_result.scalar_one_or_none()
        if group is None:
            return None
        if not group.is_active:
            return set()

        label_result = await self.db.execute(
            select(Label.slug).where(
                Label.group_id == group.id,
                Label.is_active.is_(True),
            )
        )
        return set(label_result.scalars().all())

    def _parse_tags(self, tags_value: Optional[str]) -> set[str]:
        try:
            tags = json.loads(tags_value) if tags_value else []
        except (json.JSONDecodeError, TypeError):
            tags = []
        return set(tags if isinstance(tags, list) else [])

    async def claim_task(
        self,
        task_id: int,
        actor: AgentActor,
        data: TaskClaimRequest,
        idempotency_key: Optional[str] = None,
    ) -> Optional[Task]:
        """Claim a task lease for an agent."""
        idempotency_key = validate_idempotency_key(idempotency_key)
        if "work:execute" in actor_scopes(actor):
            raise AgentPermissionError(
                "Assigned-work actors must use the atomic work begin command"
            )
        require_scope(actor, "tasks:write")
        existing = await self._task_from_idempotency(actor, "task_claimed", idempotency_key)
        if existing:
            return existing
        from app.services.maintenance_window_service import require_start_admission
        await require_start_admission(self.db)
        from app.services.supplier_limit_service import SupplierLimitService
        # No lease for an agent whose supplier quota, cost total or allocation is used up; nothing is reserved yet.
        await SupplierLimitService(self.db).require_dispatchable(actor)

        await self.db.execute(select(Task.id).where(Task.id == task_id).with_for_update())
        task = await self.task_service.get_by_id(task_id)
        if not task:
            return None

        now = utc_now()
        readiness = evaluate_agent_readiness(
            task,
            tags=self._parse_tags(task.tags),
            children=task.children,
            dependencies=task.dependencies,
            now=now,
            current_actor_id=actor.id,
            capability_slugs=await self._active_capability_slugs(),
        )
        if not readiness.start_ready:
            raise AgentConflictError(
                "Task is not ready to claim: " + (", ".join(readiness.blocker_codes) or readiness.stage_reason or "not planned")
            )
        assignment_result = await self.db.execute(
            select(AgentTaskAssignment).where(
                AgentTaskAssignment.task_id == task_id,
                AgentTaskAssignment.purpose == "execution",
                AgentTaskAssignment.state.in_(("queued", "accepted")),
            )
        )
        assignment = assignment_result.scalars().first()
        if assignment is not None and assignment.actor_id != actor.id:
            raise AgentConflictError("Task is assigned to another actor.")
        if task.claimed_by and task.claimed_by != actor.id:
            if task.claim_expires_at and as_utc(task.claim_expires_at) > now:
                raise AgentConflictError("Task is already claimed by another agent.")

        task.claimed_by = actor.id
        task.claimed_agent = actor
        task.claim_generation += 1
        task.claim_id = secrets.token_hex(24)
        claim_expires_at = now + timedelta(seconds=data.lease_seconds)
        task.claim_expires_at = claim_expires_at
        task.version += 1
        await self.task_service.record_task_event(
            task_id,
            "task_claimed",
            {
                "claim_expires_at": claim_expires_at.isoformat(),
                "claim_generation": task.claim_generation,
                "version": task.version,
            },
            actor_type="agent",
            actor_id=actor.id,
            trace_id=data.trace_id,
            span_id=data.span_id,
            correlation_id=data.correlation_id,
            idempotency_key=idempotency_key,
        )
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="task.claimed",
            entity_type="task",
            entity_id=task_id,
            data={
                "task_id": task_id,
                "actor_id": actor.id,
                "claim_expires_at": claim_expires_at.isoformat(),
                "version": task.version,
            },
        )
        await commit_or_flush(self.db)
        return await self.task_service.get_by_id(task_id)

    async def renew_claim(
        self,
        task_id: int,
        actor: AgentActor,
        data: TaskClaimRequest,
        idempotency_key: Optional[str] = None,
    ) -> Optional[Task]:
        """Renew a task lease."""
        idempotency_key = validate_idempotency_key(idempotency_key)
        if "work:execute" in actor_scopes(actor):
            raise AgentPermissionError(
                "Assigned-work actors must use the atomic work renew command"
            )
        require_scope(actor, "tasks:write")
        existing = await self._task_from_idempotency(actor, "task_claim_renewed", idempotency_key)
        if existing:
            return existing

        task = await self.task_service.get_by_id(task_id)
        if not task:
            return None
        if task.claimed_by != actor.id and not actor_has_scope(actor, "admin"):
            raise AgentConflictError("Only the claiming agent can renew this task.")
        if data.claim_id is not None and task.claim_id != data.claim_id:
            raise AgentConflictError("Claim fence does not match the current claim.")
        if (
            data.claim_generation is not None
            and task.claim_generation != data.claim_generation
        ):
            raise AgentConflictError("Claim generation is stale.")

        task.claimed_by = actor.id
        task.claimed_agent = actor
        claim_expires_at = utc_now() + timedelta(seconds=data.lease_seconds)
        task.claim_expires_at = claim_expires_at
        task.version += 1
        await self.task_service.record_task_event(
            task_id,
            "task_claim_renewed",
            {"claim_expires_at": claim_expires_at.isoformat(), "version": task.version},
            actor_type="agent",
            actor_id=actor.id,
            trace_id=data.trace_id,
            span_id=data.span_id,
            correlation_id=data.correlation_id,
            idempotency_key=idempotency_key,
        )
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="agent.claim_renewed",
            entity_type="task",
            entity_id=task_id,
            data={
                "task_id": task_id,
                "actor_id": actor.id,
                "claim_expires_at": claim_expires_at.isoformat(),
                "version": task.version,
            },
        )
        await commit_or_flush(self.db)
        return await self.task_service.get_by_id(task_id)

    async def release_claim(
        self,
        task_id: int,
        actor: AgentActor,
        idempotency_key: Optional[str] = None,
    ) -> Optional[Task]:
        """Release a task lease."""
        idempotency_key = validate_idempotency_key(idempotency_key)
        if "work:execute" in actor_scopes(actor):
            raise AgentPermissionError(
                "Assigned-work actors cannot use the legacy unfenced release command"
            )
        require_scope(actor, "tasks:write")
        existing = await self._task_from_idempotency(actor, "task_claim_released", idempotency_key)
        if existing:
            return existing

        task = await self.task_service.get_by_id(task_id)
        if not task:
            return None
        if task.claimed_by != actor.id and not actor_has_scope(actor, "admin"):
            raise AgentConflictError("Only the claiming agent can release this task.")

        task.claimed_by = None
        task.claim_expires_at = None
        task.claim_id = None
        task.version += 1
        await self.task_service.record_task_event(
            task_id,
            "task_claim_released",
            {"version": task.version},
            actor_type="agent",
            actor_id=actor.id,
            idempotency_key=idempotency_key,
        )
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="agent.claim_released",
            entity_type="task",
            entity_id=task_id,
            data={
                "task_id": task_id,
                "actor_id": actor.id,
                "version": task.version,
            },
        )
        await commit_or_flush(self.db)
        return await self.task_service.get_by_id(task_id)

    async def create_task(
        self,
        iteration_id: int,
        actor: AgentActor,
        data: AgentTaskCreate,
        idempotency_key: Optional[str] = None,
    ) -> TaskResponse:
        """Create a task on behalf of an agent, honoring idempotency."""
        if not any(
            actor_has_scope(actor, scope) for scope in ("planning:write", "tasks:write")
        ):
            raise AgentPermissionError(
                "Missing required scope; expected one of: planning:write, tasks:write"
            )
        idempotency_key = validate_idempotency_key(idempotency_key)
        request_payload = {
            "iteration_id": iteration_id,
            "task": data.model_dump(mode="json"),
        }
        replay = await self._command_receipt_replay(
            actor,
            "task.create",
            "iteration",
            iteration_id,
            idempotency_key,
            request_payload,
        )
        if replay is not None:
            return TaskResponse.model_validate(replay["response"])
        task_create = TaskCreate(**data.model_dump())
        try:
            task = await self.task_service.create(
                iteration_id,
                task_create,
                actor_type="agent",
                actor_id=actor.id,
                idempotency_key=idempotency_key,
                commit=False,
            )
            loaded = await self.task_service.get_by_id(task.id)
            response = self.task_service.task_to_response(loaded or task)
            self._record_command_receipt(
                actor,
                "task.create",
                "iteration",
                iteration_id,
                idempotency_key,
                request_payload,
                {"response": response.model_dump(mode="json")},
            )
            await commit_or_flush(self.db)
            return response
        except IntegrityError:
            await self.db.rollback()
            replay = await self._command_receipt_replay(
                actor,
                "task.create",
                "iteration",
                iteration_id,
                idempotency_key,
                request_payload,
            )
            if replay is not None:
                return TaskResponse.model_validate(replay["response"])
            raise
        except Exception:
            await self.db.rollback()
            raise

    async def patch_task(
        self,
        task_id: int,
        actor: AgentActor,
        data: AgentTaskPatch,
        idempotency_key: Optional[str] = None,
    ) -> Optional[TaskResponse]:
        """Patch a task with optimistic concurrency and audited status handling."""
        if "work:execute" in actor_scopes(actor):
            raise AgentPermissionError(
                "Assigned-work actors must use atomic begin, renew, submit, or fail; "
                "the legacy broad task patch is disabled."
            )
        if not any(
            actor_has_scope(actor, scope) for scope in ("planning:write", "tasks:write")
        ):
            raise AgentPermissionError(
                "Missing required scope; expected one of: planning:write, tasks:write"
            )
        idempotency_key = validate_idempotency_key(idempotency_key)
        request_payload = data.model_dump(mode="json", exclude_unset=True)
        replay = await self._command_receipt_replay(
            actor,
            "task.patch",
            "task",
            task_id,
            idempotency_key,
            request_payload,
        )
        if replay is not None:
            return TaskResponse.model_validate(replay["response"])

        task = await self.task_service.get_by_id(task_id)
        if not task:
            return None
        update_data = data.model_dump(exclude_unset=True)
        update_data.pop("expected_version", None)
        claim_id = update_data.pop("claim_id", None)
        claim_generation = update_data.pop("claim_generation", None)
        requested_status = update_data.pop("status", None)

        updated_task = task
        ordinary_change_reserved = False
        try:
            if update_data:
                task_update = TaskUpdate(
                    expected_version=data.expected_version,
                    **update_data,
                )
                updated_task = await self.task_service.update(
                    task_id,
                    task_update,
                    actor_type="agent",
                    actor_id=actor.id,
                    idempotency_key=idempotency_key,
                    commit=False,
                )
                ordinary_change_reserved = bool(
                    updated_task and updated_task.version != data.expected_version
                )

            if requested_status is not None:
                status_value = (
                    requested_status.value
                    if hasattr(requested_status, "value")
                    else requested_status
                )
                refreshed = await self.task_service.get_by_id(task_id)
                if refreshed and refreshed.status != status_value:
                    updated_task, _, _ = await self.task_service.change_status(
                        task_id,
                        requested_status,
                        actor_type="agent",
                        actor_id=actor.id,
                        idempotency_key=idempotency_key,
                        expected_version=(
                            updated_task.version if updated_task else data.expected_version
                        ),
                        commit=False,
                        reserve_version=not ordinary_change_reserved,
                    )
                    if updated_task is None:
                        raise ValueError(
                            f"Invalid task status transition: "
                            f"{refreshed.status} -> {status_value}"
                        )

            refreshed = await self.task_service.get_by_id(task_id)
            if refreshed is None:
                raise ValueError("Task disappeared during update")
            response = self.task_service.task_to_response(refreshed)
            self._record_command_receipt(
                actor,
                "task.patch",
                "task",
                task_id,
                idempotency_key,
                request_payload,
                {"response": response.model_dump(mode="json")},
            )
            await commit_or_flush(self.db)
        except Exception:
            await self.db.rollback()
            raise

        return response

    async def _command_receipt_replay(
        self,
        actor: AgentActor,
        operation: str,
        target_type: str,
        target_id: int,
        idempotency_key: Optional[str],
        request_payload: dict[str, Any],
    ) -> Optional[dict[str, Any]]:
        """Return an exact durable command receipt or reject key reuse."""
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
        request_hash = self._command_request_hash(request_payload)
        if not secrets.compare_digest(record.request_hash, request_hash):
            raise AgentConflictError("idempotency_mismatch")
        try:
            payload = json.loads(record.response_payload)
        except (json.JSONDecodeError, TypeError) as exc:
            raise AgentConflictError("Idempotent command receipt is invalid") from exc
        if not isinstance(payload, dict):
            raise AgentConflictError("Idempotent command receipt is invalid")
        return payload

    def _record_command_receipt(
        self,
        actor: AgentActor,
        operation: str,
        target_type: str,
        target_id: int,
        idempotency_key: Optional[str],
        request_payload: dict[str, Any],
        response_payload: dict[str, Any],
    ) -> None:
        """Stage one durable response snapshot in the surrounding transaction."""
        if not idempotency_key or actor.id <= 0:
            return
        self.db.add(
            AgentIdempotencyRecord(
                actor_id=actor.id,
                operation=operation,
                target_type=target_type,
                target_id=target_id,
                idempotency_key=idempotency_key,
                request_hash=self._command_request_hash(request_payload),
                response_payload=json.dumps(response_payload, sort_keys=True),
            )
        )

    @staticmethod
    def _command_request_hash(payload: dict[str, Any]) -> str:
        canonical = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), default=str
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    async def _task_from_idempotency(
        self,
        actor: AgentActor,
        event_type: str,
        idempotency_key: Optional[str],
    ) -> Optional[Task]:
        """Return an existing task for a prior idempotent task event."""
        event = await self._task_event_from_idempotency(actor, event_type, idempotency_key)
        return await self.task_service.get_by_id(event.task_id) if event and event.task_id else None

    async def _task_event_from_idempotency(
        self,
        actor: AgentActor,
        event_type: str,
        idempotency_key: Optional[str],
        *,
        task_id: Optional[int] = None,
    ) -> Optional[TaskEvent]:
        """Return a prior agent task event for an idempotent operation."""
        if not idempotency_key:
            return None
        query = select(TaskEvent).where(
            TaskEvent.actor_id == actor.id,
            TaskEvent.event_type == event_type,
            TaskEvent.idempotency_key == idempotency_key,
            TaskEvent.task_id.isnot(None),
        )
        if task_id is not None:
            query = query.where(TaskEvent.task_id == task_id)
        result = await self.db.execute(query.order_by(TaskEvent.created_at.desc(), TaskEvent.id.desc()))
        return result.scalars().first()

    @atomic_command
    async def append_task_event(
        self,
        task_id: int,
        actor: AgentActor,
        data: TaskEventCreate,
        idempotency_key: Optional[str] = None,
    ) -> Optional[TaskEvent]:
        """Append an agent-authored task event."""
        require_scope(actor, "events:write")
        assigned_worker = "work:execute" in actor_scopes(actor)
        idempotency_key = validate_idempotency_key(
            idempotency_key,
            required=assigned_worker,
        )
        request_payload = data.model_dump(mode="json")

        async def stable_replay() -> Optional[TaskEvent]:
            if not assigned_worker or idempotency_key is None:
                return None
            receipt = await self._command_receipt_replay(
                actor,
                "task.event.append",
                "task",
                task_id,
                idempotency_key,
                request_payload,
            )
            if receipt is None:
                return None
            event_id = receipt.get("event_id")
            event = (
                await self.db.get(TaskEvent, event_id)
                if isinstance(event_id, int)
                else None
            )
            if event is None:
                raise AgentConflictError(
                    "Idempotent task event receipt is invalid."
                )
            return event

        replay = await stable_replay()
        if replay is not None:
            return replay
        if not assigned_worker:
            existing = await self._task_event_from_idempotency(
                actor,
                data.event_type,
                idempotency_key,
                task_id=task_id,
            )
            if existing:
                if not self._task_event_matches(existing, data):
                    raise AgentConflictError(
                        "Task event idempotency key was reused with a different request."
                    )
                return existing

        if self.db.get_bind().dialect.name == "sqlite":
            await self.db.execute(
                update(Task).where(Task.id == task_id).values(version=Task.version, updated_at=Task.updated_at)
                .execution_options(synchronize_session=False)
            )

        task_result = await self.db.execute(
            select(Task)
            .where(Task.id == task_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        task = task_result.scalar_one_or_none()
        if task is None:
            return None
        replay = await stable_replay()
        if replay is not None:
            return replay

        # A retry may arrive after the original command's claim expired or the
        # task was submitted.  Exact replays are therefore resolved before
        # validating mutable lease state; only a genuinely new append needs a
        # live fence.
        if assigned_worker:
            self._validate_task_fence(
                task,
                actor,
                data.claim_id,
                data.claim_generation,
            )

        event = await self.task_service.record_task_event(
            task_id,
            data.event_type,
            data.payload,
            actor_type="agent",
            actor_id=actor.id,
            trace_id=data.trace_id,
            span_id=data.span_id,
            correlation_id=data.correlation_id,
            idempotency_key=idempotency_key,
        )
        try:
            await self.db.flush()
        except IntegrityError:
            await self.db.rollback()
            existing = await self._task_event_from_idempotency(
                actor,
                data.event_type,
                idempotency_key,
                task_id=task_id,
            )
            if existing is None:
                raise
            if not self._task_event_matches(existing, data):
                raise AgentConflictError(
                    "Task event idempotency key was reused with a different request."
                )
            return existing
        if assigned_worker and data.event_type == "agent.blocker":
            # A claim-fenced blocker is the same Blocked state people set with
            # "Block work"; only the PM or a person removes it. The task
            # version stays unchanged so the worker's lease fields stay valid.
            task.blocked_reason = blocker_reason_from_payload(data.payload)
            command = current_command(self.db)
            assert command is not None
            command.worker_blockers.add((actor.id, task.id, task.claim_generation, task.blocked_reason))
        if assigned_worker:
            self._record_command_receipt(
                actor,
                "task.event.append",
                "task",
                task_id,
                idempotency_key,
                request_payload,
                {"event_id": event.id},
            )
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="agent.task_event_created",
            entity_type="task",
            entity_id=task_id,
            data={
                "task_id": task_id,
                "task_event_id": event.id,
                "event_type": event.event_type,
                "actor_id": actor.id,
                "payload": self.event_to_payload(event.payload),
            },
        )
        await commit_or_flush(self.db)
        await self.db.refresh(event)
        return event

    def _task_event_matches(
        self,
        event: TaskEvent,
        data: TaskEventCreate,
    ) -> bool:
        """Compare the persisted, non-secret task-event request fields."""
        return (
            event.event_type == data.event_type
            and self.event_to_payload(event.payload) == data.payload
            and event.trace_id == data.trace_id
            and event.span_id == data.span_id
            and event.correlation_id == data.correlation_id
        )

    def _refuse_legacy_run_start(self, actor: AgentActor, *, writing: bool = False) -> None:
        """Answer every caller that may not start a legacy run with one coded refusal.

        An actor holding work:execute starts its assigned work with the atomic begin; that is
        decided first. On a request, a run row is an execute write that only the admin scope can
        make without work:execute, so every other agent would reach the write guard's
        permission_denied; ``writing`` checks that just before the row is added, after the
        maintenance admission, and refuses with the same code. Calls without a request
        authority (internal callers) keep only the first rule.
        """
        if not writing:
            refused = "work:execute" in actor_scopes(actor)
        else:
            authority = self.db.info.get("authority")
            refused = (authority is not None and authority.kind == "agent"
                       and not self.db.info.get("authority_internal") and not actor_has_scope(actor, "admin"))
        if refused:
            from app.authority import AuthorityError
            raise AuthorityError(
                LEGACY_RUN_START_DISABLED,
                "Legacy run start is disabled for this agent. Start assigned work with the atomic begin.",
            )

    async def start_run(
        self,
        actor: AgentActor,
        data: AgentRunCreate,
        idempotency_key: Optional[str] = None,
    ) -> AgentRun:
        """Start an agent run."""
        idempotency_key = validate_idempotency_key(idempotency_key)
        require_scope(actor, "runs:write")
        self._refuse_legacy_run_start(actor)
        if idempotency_key:
            result = await self.db.execute(
                select(AgentRun).where(
                    AgentRun.actor_id == actor.id,
                    AgentRun.idempotency_key == idempotency_key,
                )
            )
            existing = result.scalar_one_or_none()
            if existing:
                return existing
        from app.services.maintenance_window_service import require_start_admission
        await require_start_admission(self.db)
        self._refuse_legacy_run_start(actor, writing=True)

        if data.assignment_id is not None:
            assignment = await self.db.get(AgentTaskAssignment, data.assignment_id)
            if (
                assignment is None
                or assignment.actor_id != actor.id
                or assignment.state != "accepted"
                or assignment.task_id != data.task_id
            ):
                raise AgentConflictError("Run assignment is not accepted by this actor.")
            task = await self.task_service.get_by_id(assignment.task_id)
            if (
                task is None
                or task.claimed_by != actor.id
                or data.claim_generation != task.claim_generation
            ):
                raise AgentConflictError("Run claim generation is missing or stale.")

        now = utc_now()
        run = AgentRun(
            task_id=data.task_id,
            actor_id=actor.id,
            assignment_id=data.assignment_id,
            claim_generation=data.claim_generation,
            status="running",
            trace_id=data.trace_id,
            harness_kind=declared_harness(data.metadata)[0],
            harness_session_id=declared_harness(data.metadata)[1],
            model_trust_state=(
                "unverifiable" if (data.model or "").strip() else "unreported"
            ),
            model=data.model,
            tool_name=data.tool_name,
            run_metadata=json.dumps(data.metadata, ensure_ascii=False, default=str),
            artifact_links=json.dumps(data.artifact_links, ensure_ascii=False),
            commit_url=data.commit_url,
            pr_url=data.pr_url,
            idempotency_key=idempotency_key,
            started_at=now,
            heartbeat_at=now,
        )
        self.db.add(run)
        await self.db.flush()
        from app.services.supplier_run_service import SupplierRunService
        await SupplierRunService(self.db).on_run_started(run)
        if data.task_id:
            await self.task_service.record_task_event(
                data.task_id,
                "agent_run_started",
                {"run_id": run.id, "model": data.model, "tool_name": data.tool_name},
                actor_type="agent",
                actor_id=actor.id,
                trace_id=data.trace_id,
                idempotency_key=idempotency_key,
            )
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="agent.run_created",
            entity_type="agent_run",
            entity_id=run.id,
            data={
                "run_id": run.id,
                "task_id": run.task_id,
                "actor_id": actor.id,
                "status": run.status,
                "model": run.model,
                "tool_name": run.tool_name,
                "trace_id": run.trace_id,
            },
        )
        await commit_or_flush(self.db)
        await self.db.refresh(run)
        return run

    async def append_run_event(
        self,
        run_id: int,
        actor: AgentActor,
        data: AgentRunEventCreate,
    ) -> Optional[AgentRunEvent]:
        """Append an event to an agent run."""
        validate_idempotency_key(data.idempotency_key)
        require_scope(actor, "runs:write")
        request_payload = data.model_dump(mode="json")

        async def stable_replay() -> Optional[AgentRunEvent]:
            if data.idempotency_key is None:
                return None
            receipt = await self._command_receipt_replay(
                actor,
                "run.event.append",
                "run",
                run_id,
                data.idempotency_key,
                request_payload,
            )
            if receipt is None:
                return None
            event_id = receipt.get("event_id")
            event = (
                await self.db.get(AgentRunEvent, event_id)
                if isinstance(event_id, int)
                else None
            )
            if event is None:
                raise AgentConflictError("Idempotent run event receipt is invalid.")
            return event

        replay = await stable_replay()
        if replay is not None:
            return replay
        if self.db.get_bind().dialect.name == "sqlite":
            await self.db.execute(
                text("UPDATE agent_runs SET id = id WHERE id = :run_id"),
                {"run_id": run_id},
            )
        run_result = await self.db.execute(
            select(AgentRun)
            .where(AgentRun.id == run_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        run = run_result.scalar_one_or_none()
        if not run:
            return None
        if run.actor_id != actor.id and not actor_has_scope(actor, "admin"):
            raise AgentConflictError("Only the owning agent can append to this run.")
        assignment_bound = run.assignment_id is not None
        if assignment_bound:
            validate_idempotency_key(data.idempotency_key, required=True)
            if data.event_type not in ALLOWED_ASSIGNED_RUN_EVENT_TYPES:
                raise ValueError(
                    "Assignment-bound run events must use agent.progress, "
                    "agent.checkpoint, or agent.blocker"
                )
            if data.claim_generation != run.claim_generation:
                raise AgentConflictError("Run claim generation is missing or stale.")
            replay = await stable_replay()
            if replay is not None:
                return replay
        if data.idempotency_key:
            existing_result = await self.db.execute(
                select(AgentRunEvent).where(
                    AgentRunEvent.run_id == run_id,
                    AgentRunEvent.idempotency_key == data.idempotency_key,
                )
            )
            existing = existing_result.scalar_one_or_none()
            if existing is not None:
                if not self._run_event_matches(existing, run, data):
                    raise AgentConflictError(
                        "Run event idempotency key was reused with a different request."
                    )
                return existing

        # Resolve an exact retry before checking mutable run/claim state.  The
        # first append may have committed immediately before a terminal update
        # or lease expiry made the live fence invalid.
        if run.status != "running":
            raise AgentConflictError("Cannot append events to a terminal run.")
        await self._validate_run_fence(
            run,
            actor,
            claim_id=data.claim_id,
            claim_generation=data.claim_generation,
        )

        event = AgentRunEvent(
            run_id=run_id,
            event_type=data.event_type,
            message=data.message,
            payload=json.dumps(data.payload, ensure_ascii=False, default=str),
            trace_id=data.trace_id or run.trace_id,
            span_id=data.span_id,
            correlation_id=data.correlation_id,
            idempotency_key=data.idempotency_key,
        )
        run.heartbeat_at = utc_now()
        try:
            async with self.db.begin_nested():
                self.db.add(event)
                await self.db.flush()
        except IntegrityError:
            existing_result = await self.db.execute(
                select(AgentRunEvent).where(
                    AgentRunEvent.run_id == run_id,
                    AgentRunEvent.idempotency_key == data.idempotency_key,
                )
            )
            existing = existing_result.scalar_one_or_none()
            if existing is None or not self._run_event_matches(existing, run, data):
                raise AgentConflictError(
                    "Run event idempotency conflict."
                )
            return existing
        if assignment_bound:
            self._record_command_receipt(
                actor,
                "run.event.append",
                "run",
                run_id,
                data.idempotency_key,
                request_payload,
                {"event_id": event.id},
            )
        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="agent.run_event_created",
            entity_type="agent_run",
            entity_id=run_id,
            data={
                "run_id": run_id,
                "run_event_id": event.id,
                "event_type": event.event_type,
                "message": event.message,
                "actor_id": actor.id,
                "payload": self.event_to_payload(event.payload),
                "trace_id": event.trace_id,
            },
        )
        await commit_or_flush(self.db)
        await self.db.refresh(event)
        return event

    async def declare_run_harness_session(
        self,
        run_id: int,
        actor: AgentActor,
        session: AgentHarnessSession,
    ) -> AgentRunHarnessSessionResponse:
        """Record a runtime session the owning actor works in while its run is running.

        A run that began without a session takes this one as its first. A pair
        already declared is returned unchanged; a new pair, such as the session
        of a resumed worker, is appended after the earlier ones. The run row
        lock serializes the read, deduplication and append.
        """
        require_scope(actor, "runs:write")
        if self.db.get_bind().dialect.name == "sqlite":
            from app.authority import internal_authority

            # SQLite ignores FOR UPDATE; this no-op write takes its write
            # reservation. It changes nothing, and the scoped read below still
            # decides whether the caller may see the run.
            with internal_authority(self.db):
                await self.db.execute(
                    text("UPDATE agent_runs SET id = id WHERE id = :run_id"),
                    {"run_id": run_id},
                )
        run = (await self.db.execute(
            select(AgentRun)
            .where(AgentRun.id == run_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )).scalar_one_or_none()
        if run is None:
            raise LookupError("Run not found")
        if run.actor_id != actor.id:
            raise AgentPermissionError("Only the owning agent can declare this run's harness sessions.")
        if run.status != "running":
            raise AgentConflictError(f"Run is already terminal with status {run.status}.")
        if run.assignment_id is None:
            await self._validate_run_fence(run, actor)
        else:
            # The run's own claim must still be live; the session pair carries no fence.
            task = await self.task_service.get_by_id(run.task_id) if run.task_id else None
            if (task is None or task.claimed_by != actor.id or task.claim_generation != run.claim_generation
                    or task.claim_expires_at is None or as_utc(task.claim_expires_at) <= as_utc(utc_now())):
                raise AgentConflictError("The run's claim is no longer live.")
        from app.services.agent_run_read_service import run_harness_sessions

        declared = (await run_harness_sessions(self.db, [run]))[run.id]
        pair = (session.kind, session.session_id)
        recorded = pair not in declared
        if recorded:
            if len(declared) >= MAX_RUN_HARNESS_SESSIONS:
                raise AgentConflictError(
                    f"A run keeps at most {MAX_RUN_HARNESS_SESSIONS} harness sessions"
                )
            if not declared:
                run.harness_kind, run.harness_session_id = pair
            else:
                self.db.add(AgentHarnessSessionRow(
                    task_id=run.task_id, run_id=run.id, actor_id=actor.id, position=len(declared) + 1,
                    harness_kind=session.kind, harness_session_id=session.session_id,
                ))
            await self.db.flush()
            declared.append(pair)
            await commit_or_flush(self.db)
        sessions = [AgentHarnessSession.model_construct(kind=kind, session_id=session_id)
                    for kind, session_id in declared]
        return AgentRunHarnessSessionResponse(
            run_id=run.id, task_id=run.task_id, recorded=recorded,
            harness=sessions[0], harness_sessions=sessions,
        )

    def _run_event_matches(
        self,
        event: AgentRunEvent,
        run: AgentRun,
        data: AgentRunEventCreate,
    ) -> bool:
        """Compare a replay request with the already persisted event payload."""
        return (
            event.event_type == data.event_type
            and event.message == data.message
            and self.event_to_payload(event.payload) == data.payload
            and event.trace_id == (data.trace_id or run.trace_id)
            and event.span_id == data.span_id
            and event.correlation_id == data.correlation_id
        )

    async def finish_run(
        self,
        run_id: int,
        actor: AgentActor,
        data: AgentRunFinish,
    ) -> Optional[AgentRun]:
        """Finish an agent run and attach final trace metadata."""
        if "work:execute" in actor_scopes(actor):
            raise AgentPermissionError(
                "Assigned-work actors must use atomic submit or fail; legacy run finish is disabled."
            )
        require_scope(actor, "runs:write")
        # Serialize the running -> terminal transition before inspecting mutable
        # state.  Row-locking databases honor ``FOR UPDATE``; SQLite ignores it,
        # so the no-op write acquires its database write reservation first.
        if self.db.get_bind().dialect.name == "sqlite":
            await self.db.execute(
                text("UPDATE agent_runs SET id = id WHERE id = :run_id"),
                {"run_id": run_id},
            )
        run_result = await self.db.execute(
            select(AgentRun)
            .where(AgentRun.id == run_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        run = run_result.scalar_one_or_none()
        if not run:
            return None
        if run.actor_id != actor.id and not actor_has_scope(actor, "admin"):
            raise AgentConflictError("Only the owning agent can finish this run.")
        if run.status != "running":
            if run.status == data.status:
                return run
            raise AgentConflictError(
                f"Run is already terminal with status {run.status}."
            )
        await self._validate_run_fence(run, actor)

        run.status = data.status
        run.ended_at = utc_now()
        run.summary = data.summary
        run.error = data.error
        if data.artifact_links:
            run.artifact_links = json.dumps(data.artifact_links, ensure_ascii=False)
        if data.commit_url is not None:
            run.commit_url = data.commit_url
        if data.pr_url is not None:
            run.pr_url = data.pr_url

        if run.task_id:
            await self.task_service.record_task_event(
                run.task_id,
                "agent_run_finished",
                {
                    "run_id": run.id,
                    "status": run.status,
                    "summary": run.summary,
                    "error": run.error,
                    "artifact_links": self._loads(run.artifact_links, []),
                    "commit_url": run.commit_url,
                    "pr_url": run.pr_url,
                },
                actor_type="agent",
                actor_id=actor.id,
                trace_id=run.trace_id,
            )

        await emit_outbound_webhook_event(
            self.db,
            commit=False,
            event_type="agent.run_finished",
            entity_type="agent_run",
            entity_id=run.id,
            data={
                "run_id": run.id,
                "task_id": run.task_id,
                "actor_id": actor.id,
                "status": run.status,
                "summary": run.summary,
                "error": run.error,
                "artifact_links": self._loads(run.artifact_links, []),
                "commit_url": run.commit_url,
                "pr_url": run.pr_url,
                "trace_id": run.trace_id,
            },
        )
        await commit_or_flush(self.db)
        await self.db.refresh(run)
        return run

    @staticmethod
    def _validate_task_fence(
        task: Task,
        actor: AgentActor,
        claim_id: Optional[str],
        claim_generation: Optional[int],
    ) -> None:
        """Reject execution writes that do not own the current live fence."""
        if (
            not claim_id
            or claim_generation is None
            or task.claimed_by != actor.id
            or task.claim_id != claim_id
            or task.claim_generation != claim_generation
            or task.claim_expires_at is None
            or as_utc(task.claim_expires_at) <= as_utc(utc_now())
        ):
            raise AgentConflictError(
                "Claim fence is missing, stale, expired, or owned by another actor."
            )

    async def _validate_run_fence(
        self,
        run: AgentRun,
        actor: AgentActor,
        *,
        claim_id: Optional[str] = None,
        claim_generation: Optional[int] = None,
    ) -> None:
        """Validate the task fence for assignment-bound run writes."""
        if run.assignment_id is None:
            if "work:execute" in actor_scopes(actor):
                raise AgentPermissionError(
                    "Assigned-work actors cannot mutate legacy unbound runs."
                )
            return
        task = await self.task_service.get_by_id(run.task_id) if run.task_id else None
        if task is None:
            raise AgentConflictError("Assignment-bound run task is unavailable.")
        self._validate_task_fence(
            task,
            actor,
            claim_id,
            claim_generation,
        )

    async def get_run(self, run_id: int) -> Optional[AgentRun]:
        """Get an agent run by ID."""
        result = await self.db.execute(
            select(AgentRun).options(selectinload(AgentRun.events)).where(AgentRun.id == run_id)
        )
        return result.scalar_one_or_none()

    def event_to_payload(self, value: Optional[str]) -> dict[str, Any]:
        """Parse event payloads."""
        parsed = self._loads(value, {})
        return parsed if isinstance(parsed, dict) else {}

    def list_to_payload(self, value: Optional[str]) -> list[str]:
        """Parse JSON string lists."""
        parsed = self._loads(value, [])
        return parsed if isinstance(parsed, list) else []

    def _loads(self, value: Optional[str], fallback: Any) -> Any:
        try:
            return json.loads(value) if value else fallback
        except (json.JSONDecodeError, TypeError):
            return fallback

    async def get_task_timeline(self, task_id: int) -> list[dict[str, Any]]:
        """Return merged task event, status log, run, and run-event timeline items."""
        from app.services.task_timeline_service import TaskTimelineService
        if await self.db.scalar(select(Task.id).where(Task.id == task_id)) is None:
            return []
        page = await TaskTimelineService(self.db, self).page(task_id, limit=MAX_BOUNDED_LIST_ITEMS)
        if page["has_more"]:
            raise CollectionLimitExceededError("task timeline", MAX_BOUNDED_LIST_ITEMS)
        return [{key: value for key, value in item.items() if key != "event_key"}
                for item in reversed(page["items"])]

    def _run_payload(self, run: AgentRun) -> dict[str, Any]:
        return {
            "run_id": run.id,
            "status": run.status,
            "model": run.model,
            "tool_name": run.tool_name,
            "metadata": self.event_to_payload(run.run_metadata),
            "artifact_links": self.list_to_payload(run.artifact_links),
            "commit_url": run.commit_url,
            "pr_url": run.pr_url,
            "summary": run.summary,
            "error": run.error,
            "ended_at": run.ended_at.isoformat() if run.ended_at else None,
        }

    async def get_pipeline(self) -> dict[str, list[TaskResponse]]:
        """Fetch and segment all tasks in the agent pipeline columns."""
        from app.models.task import Task, TaskDependency
        from sqlalchemy import and_, select
        from sqlalchemy.orm import selectinload

        from app.services.work_metrics import effectively_deferred_ids

        now = utc_now()
        result = await self.db.execute(
            select(Task)
            .options(
                selectinload(Task.project),
                selectinload(Task.milestone),
                selectinload(Task.assignee),
                selectinload(Task.claimed_agent),
                selectinload(Task.external_links),
                selectinload(Task.request_source_links),
                selectinload(Task.children).selectinload(Task.project),
                selectinload(Task.children).selectinload(Task.milestone),
                selectinload(Task.children).selectinload(Task.assignee),
                selectinload(Task.children).selectinload(Task.claimed_agent),
                selectinload(Task.children).selectinload(Task.external_links),
                selectinload(Task.children).selectinload(Task.request_source_links),
                selectinload(Task.children).selectinload(Task.dependencies),
                selectinload(Task.children).selectinload(Task.dependencies).selectinload(TaskDependency.depends_on),
                selectinload(Task.dependencies).selectinload(TaskDependency.depends_on),
                selectinload(Task.parent),
            )
            # Postponed work is stopped until it is reactivated, and canceled or superseded work is
            # withdrawn whatever status it kept: no pipeline stage (review queue included) offers it.
            # Deferred work, by its own flag or a parent's, is backlog: it leaves before the row cap applies.
            .where(and_(Task.status.notin_(("closed", "postponed")), Task.canceled_at.is_(None), Task.is_deferred == False,
                        Task.id.notin_(effectively_deferred_ids())))
            .order_by(Task.priority.asc(), Task.id.asc())
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        tasks = list(result.scalars().unique().all())
        if len(tasks) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "agent pipeline",
                MAX_BOUNDED_LIST_ITEMS,
            )

        # The query already left out inherited deferral; this check keeps any subtask of a deferred
        # parent out of the pipeline before run and assignment lookups use the task ids.
        from app.services.agent_work_service import AgentWorkService
        from app.services.work_metrics import effective_work_flags

        work_service = AgentWorkService(self.db)
        ancestry = await work_service.policy_ancestry(tasks, collection="agent pipeline task ancestry")
        tasks = [task for task in tasks if not effective_work_flags(task, by_id=ancestry)["effective_is_deferred"]]

        needs_definition = []
        ready_to_assign = []
        assigned_waiting = []
        start_ready = []
        executing = []
        active_outside_run = []
        verification_required = []
        recovery_required = []

        # Query active/running agent runs
        task_ids = [task.id for task in tasks]
        runs_result = await self.db.execute(
            select(AgentRun).where(
                AgentRun.task_id.in_(task_ids),
                AgentRun.status == "running",
            )
        )
        all_runs = runs_result.scalars().all()
        running_run_task_ids = {
            run.task_id for run in all_runs if run.task_id and run.status == "running"
        }
        assignments_result = await self.db.execute(
            select(AgentTaskAssignment).where(
                AgentTaskAssignment.task_id.in_(task_ids),
                AgentTaskAssignment.purpose == "execution",
                AgentTaskAssignment.state.in_(("queued", "accepted")),
            )
        )
        all_assignments = assignments_result.scalars().all()
        assignments_by_task = {
            assignment.task_id: assignment
            for assignment in all_assignments
            if assignment.state in ("queued", "accepted")
        }
        from app.services.review_provenance import ReworkReadCache

        rework_read = ReworkReadCache()
        recovery_events = await work_service.latest_recovery_events([
            task.id for task in tasks
            if task.status == TaskStatus.ACTIVE.value and task.claimed_by is None
            and task.id not in running_run_task_ids and task.id not in assignments_by_task
        ])

        from app.authority import internal_authority
        from app.models.delivery_dependency import DeliveryDependency
        from app.models.iteration import Iteration
        from app.models.task import TaskDependency
        from app.services.delivery_dependency_service import DeliveryDependencyService

        with internal_authority(self.db):
            with_delivery = set((await self.db.scalars(
                select(DeliveryDependency.task_id).where(DeliveryDependency.task_id.in_(task_ids)))).all())
            with_delivery.update((await self.db.scalars(
                select(TaskDependency.task_id).join(Task, Task.id == TaskDependency.task_id)
                .join(Iteration, Iteration.id == Task.iteration_id)
                .where(TaskDependency.task_id.in_(task_ids), Iteration.require_merged_prerequisites.is_(True)))).all())

        for task in tasks:
            task_resp = self.task_service.task_to_response(
                task, effective_flags=effective_work_flags(task, by_id=ancestry))
            if task.id in with_delivery:
                task_resp.delivery_holds = await DeliveryDependencyService(self.db).holds(task.id)

            assignment = assignments_by_task.get(task.id)
            has_live_execution = (
                assignment is not None
                or task.id in running_run_task_ids
                or task.claimed_by is not None
            )

            # 1. Resolved tasks must have clean execution ownership before review.
            if task.status == "resolved":
                from app.services.delivery_merge_gate import merge_hold
                task_resp.merge_hold = await merge_hold(self.db, task)
                if has_live_execution:
                    recovery_required.append(AgentPipelineRecoveryTask(**task_resp.model_dump()))
                else:
                    verification_required.append(task_resp)
                continue

            if assignment is not None and assignment.state == "queued":
                blockers = await work_service._start_blockers(task, assignment, now)
                if not blockers:
                    start_ready.append(task_resp)
                else:
                    assigned_waiting.append(task_resp)
                continue

            # 2. Executing
            is_active_claim = (
                task.claimed_by is not None
                and task.claim_expires_at is not None
                and as_utc(task.claim_expires_at) > now
            )
            is_executing = (
                task.id in running_run_task_ids
                or is_active_claim
                or (assignment is not None and assignment.state == "accepted")
            )
            if is_executing:
                executing.append(task_resp)
                continue

            if task.status == TaskStatus.ACTIVE.value:
                pending, handoff = await work_service.recovery_signal(
                    task, recovery_events.get(task.id), queued=[], now=now, read=rework_read,
                )
                if has_live_execution or pending or handoff is not None:
                    recovery_required.append(AgentPipelineRecoveryTask(
                        **task_resp.model_dump(), rework_handoff=handoff,
                    ))
                else:
                    # Active with no assignment, claim, run or recovery
                    # signal: the work happens outside a WorkChord run. The
                    # capacity owner on the task is the next accountable
                    # person; nothing here can be recovered automatically.
                    active_outside_run.append(task_resp)
                continue

            # 3. Planned work without an execution assignment: ready to
            # assign once defined. Agents never pick work from this stage.
            if task_resp.agent_readiness.definition_ready:
                ready_to_assign.append(task_resp)
            else:
                needs_definition.append(task_resp)

        return {
            "needs_definition": needs_definition,
            "ready_to_assign": ready_to_assign,
            "assigned_waiting": assigned_waiting,
            "start_ready": start_ready,
            "executing": executing,
            "active_outside_run": active_outside_run,
            "verification_required": verification_required,
            "recovery_required": recovery_required,
        }
