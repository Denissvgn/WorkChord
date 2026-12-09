# agent_service Module

**Path:** `backend/app/services/agent_service.py`

## Description

Agent integration services.

The supervision pipeline places every open task in exactly one stage, in the order the shared workflow vocabulary lists them; defined but unassigned planned work is `ready_to_assign`. A claim-fenced `agent.blocker` task event from an assigned worker sets the task's `blocked_reason` from the payload's first readable text field, bounded to 1,000 characters, without advancing the task version, so the blocker people see and the one agents report are the same state.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `record_admin_read_grant` |
| `app.authority` | `internal_authority`, `AuthorityError`, `internal_authority`, `internal_authority` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `commit_or_flush`, `current_command` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentHarnessSession`, `AgentIdempotencyRecord`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun`, `AgentRunEvent`, `AgentTaskAssignment`, `AgentTeamTopologyMember`, `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.identity` | `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.label` | `Label`, `LabelGroup` |
| `app.models.task` | `Task`, `TaskDependency`, `TaskStatus`, `Task`, `TaskDependency`, `TaskDependency` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.agent` | `declared_harness`, `AgentActorCreate`, `AgentPipelineRecoveryTask`, `AgentHarnessSession`, `AgentRunCreate`, `AgentRunEventCreate`, `AgentRunFinish`, `AgentRunHarnessSessionResponse`, `MAX_RUN_HARNESS_SESSIONS`, `AgentTaskCreate`, `AgentTaskPatch`, `SUPPORTED_AGENT_SCOPES`, `TaskClaimRequest`, `TaskEventCreate` |
| `app.schemas.task` | `TaskCreate`, `TaskUpdate`, `TaskResponse` |
| `app.services.agent_readiness` | `evaluate_agent_readiness` |
| `app.services.agent_routing_policy` | `EXECUTION_REFUSED_ROLE`, `EXECUTION_SCOPE` |
| `app.services.agent_run_read_service` | `run_harness_sessions` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.delivery_merge_gate` | `merge_hold` |
| `app.services.maintenance_window_service` | `require_start_admission`, `require_start_admission` |
| `app.services.outbound_webhook_service` | `emit_outbound_webhook_event` |
| `app.services.profile_merge_service` | `refuse_merged_profile` |
| `app.services.review_provenance` | `ReworkReadCache` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_run_service` | `SupplierRunService` |
| `app.services.task_service` | `TaskService` |
| `app.services.task_timeline_service` | `TaskTimelineService` |
| `app.services.work_metrics` | `effectively_deferred_ids`, `effective_work_flags` |
| `app.utils.not_found` | `NotFoundError` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `datetime`, `timedelta` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `secrets` | `secrets` |
| `sqlalchemy` | `select`, `text`, `update`, `and_`, `select` |
| `sqlalchemy.exc` | `IntegrityError` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `selectinload`, `selectinload` |
| `typing` | `Any`, `Optional`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/agent_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/agent_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (100) |
| Outbound | `backend` (31) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 129 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentConflictError](../entities/AgentConflictError.md) | 80 | `Exception` | Raised when an agent operation conflicts with current task state. |
| [AgentPermissionError](../entities/AgentPermissionError.md) | 88 | `Exception` | Raised when an agent lacks a required scope. |
| [AgentService](../entities/AgentService.md) | 240 | — | Service for agent authentication, task control, and run tracing. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `blocker_reason_from_payload` | `(payload: Any) -> str` | — | Derive the bounded, human-readable blocker reason from an agent.blocker payload. |
| `refuse_person_profile_link` | `(profile: TeamMemberProfile) -> None` | — | Refuse a new link between an agent actor and a person's profile. |
| `holds_refused_execution_scope` | `(role: str \| None, scopes: Sequence[str]) -> bool` | — | Whether an actor of this role with these scopes holds the scope its role may not hold. |
| `refuse_pm_work_execute` | `(role: str \| None, scopes: Sequence[str]) -> None` | — | Refuse a PM actor that would hold work:execute. |
| `hash_api_key` | `(api_key: str) -> str` | — | Hash an agent API key for storage and lookup. |
| `actor_scopes` | `(actor: AgentActor) -> list[str]` | — | Parse an actor scope list. |
| `actor_has_scope` | `(actor: AgentActor, scope: str) -> bool` | — | Return whether an actor has the requested scope. |
| `is_admin_key_principal` | `(actor: AgentActor) -> bool` | — | Return whether the actor is the transient operator behind the admin key. |
| `person_operator_name` | `(principal_id: int) -> str` | — | The transient actor name of a signed-in workspace admin acting in person. |
| `is_operator_principal` | `(actor: AgentActor) -> bool` | — | Return whether the actor is a transient workspace operator. |
| `is_admin_reader` | `(actor: AgentActor) -> bool` | — | Whether the actor is the transient reader of an agent's admin:read request. |
| `acts_as_authenticated_operator` | `(actor: AgentActor, authority) -> bool` | — | Whether a transient operator actor belongs to this request's own credential. |
| `require_scope` | `(actor: AgentActor, scope: str) -> None` | — | Raise if actor does not have scope. |
| `validate_idempotency_key` | `(value: Optional[str], *, required: bool = False) -> Optional[str]` | — | Validate one persistence-safe, log-safe idempotency key. |
