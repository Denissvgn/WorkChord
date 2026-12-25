# AgentWorkService

**Location:** `backend/app/services/agent_work_service.py:249`
**Kind:** Class
**Bases:** —
**Module:** [agent_work_service](../modules/agent_work_service.md)

## Description

Coordinate PM dispatch and low-freedom worker lifecycle commands.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession, *, rollout_service: AgentRoutingRolloutService \| None = None)` | — | — |
| `_resolve_rollout` | *(async)* `(actor: AgentActor, *, observed_boundaries: dict \| None = None, project_id: int \| None = None) -> AgentRoutingRolloutService` | — | — |
| `_resolve_rework_mode` | *(async)* `(worker, *, project_id = None, observed_boundaries = None)` | — | Evaluate handback policy from the worker's topology for each caller. |
| `_require_enforced_rollout` | `(rollout_service: AgentRoutingRolloutService)` | `@staticmethod` | Require effective enforcement and return its bounded status. |
| `_require_enforced_routing` | `()` | — | Preserve the explicit/static rollout guard for compatibility. |
| `_verification_rollout` | *(async)* `(actor: AgentActor, verifier_actor_id: int, project_id: int \| None) -> tuple[AgentRoutingRolloutService, dict]` | — | Rollout for verification work, judged by the verifier's presence (not cached) with refusal detail. |
| `_require_enforced_routing_for_actor` | *(async)* `(actor: AgentActor, *, verifier_actor_id: int \| None = None, project_id: int \| None = None)` | — | Require enforcement using the actor's authoritative topology. |
| `_require_supervised_rollout` | `(rollout_service: AgentRoutingRolloutService)` | `@staticmethod` | Permit legacy/supervised dispatch only while enforcement is inactive. |
| `_require_supervised_routing` | `()` | — | Preserve the explicit/static rollout guard for compatibility. |
| `_require_supervised_routing_for_actor` | *(async)* `(actor: AgentActor, *, project_id: int \| None = None)` | — | Require supervised mode using the actor's authoritative topology. |
| `_require_team_dispatch_member` | *(async)* `(principal: AgentActor, target_actor_id: int, *, project_id: int \| None = None) -> AgentTeamMembershipBoundary \| None` | — | — |
| `_team_boundary` | *(async)* `(principal: AgentActor, *, project_id: int \| None = None) -> AgentTeamMembershipBoundary \| None` | — | Return the caller's team boundary without requiring any member to be ready. |
| `_pm_decision` | `(principal: AgentActor, project_id: int \| None) -> dict \| None` | — | — |
| `_require_dispatch_owners` | `(boundary: AgentTeamMembershipBoundary \| None, actor_ids: Iterable[int]) -> None` | `@staticmethod` | Require every work owner to belong to the caller's team, ready or not. |
| `_advance_dispatch_queue` | `(principal: AgentActor, actor: AgentActor, boundary: AgentTeamMembershipBoundary \| None, *, scope: str = 'assignments:write', project_id: int \| None = None) -> None` | — | Advance a locked team queue on behalf of its controller. |
| `_audited_command_request` | `(data: Any, *, idempotency_key: str, rationale: str, correlation_id: str, exclude_unset: bool = False) -> tuple[AgentPlanningCommandContext, dict[str, Any]]` | `@staticmethod` | Validate PM audit metadata and bind it into the exact request hash. |
| `_require_any_scope` | `(actor: AgentActor, *scopes: str) -> None` | `@staticmethod` | — |
| `actor_response` | `(actor: AgentActor) -> AgentActorResponse` | `@staticmethod` | — |
| `assignment_response` | `(assignment: AgentTaskAssignment, *, model_binding: AgentModelBinding \| None = None, binding_loaded: bool = False, harness_sessions: list[AgentHarnessSession] \| None = None) -> AgentTaskAssignmentResponse` | `@staticmethod` | — |
| `_serialize_routing_snapshot` | `(snapshot: dict[str, Any]) -> str` | `@staticmethod` | Use the same bounded canonical encoding validated by the schema. |
| `_routing_snapshot` | `(assignment: AgentTaskAssignment) -> dict[str, Any]` | `@staticmethod` | — |
| `_record_routing_selection` | *(async)* `(*, assignment: AgentTaskAssignment, routing_validation: Any, principal: AgentActor, correlation_id: str, idempotency_key: str) -> None` | — | Stage bounded selection and governed escalation evidence. |
| `_record_routing_stale_conflict` | *(async)* `(*, task: Task, principal: AgentActor, data: Any, conflict: Any, assignment_id: int \| None = None, correlation_id: str \| None = None) -> None` | — | Durably record a failed selection attempt without mutating work state. |
| `_selection_pending` | `(assignment: AgentTaskAssignment) -> bool` | `@classmethod` | — |
| `_supervised_recovery` | `(assignment: AgentTaskAssignment) -> bool` | `@classmethod` | — |
| `_supervised_rework_ids` | *(async)* `(task_id, task_assignments) -> set[int]` | — | Find server-issued legacy handbacks and runs with strict handback provenance. |
| `_legacy_rework_issued` | `(assignment)` | `@classmethod` | — |
| `_shadow_recovery_refusal` | `(principal, boundary, target, task_assignments, reviewer_ids, supervised_reworks, *, project_id)` | `@classmethod` | Name the first condition that keeps a shadow recovery from being supervised. |
| `_show_rework` | `(assignment_view, actor_id, evidence)` | `@staticmethod` | Project the effective handback without rewriting the issued assignment. |
| `_execution_assignment_view` | `(assignment, run, **binding_options)` | `@classmethod` | — |
| `_supervised_handoff` | *(async)* `(task, assignment, worker, mode, cache, *, lock = False)` | — | Decide whether pending lineage may begin as supervised legacy work. |
| `_is_model_aware_assignment` | `(assignment: AgentTaskAssignment) -> bool` | `@classmethod` | — |
| `_failure_category` | `(evidence: Any) -> str` | `@staticmethod` | Recognize only explicit governed model-failure evidence. |
| `_routing_lineage_snapshot` | `(*, task: Task, source_assignments: Iterable[AgentTaskAssignment], transition: str, provisional_actor_id: int, reason: str, evidence: Any = None) -> dict[str, Any]` | `@classmethod` | Build bounded pending-selection evidence without copying opaque payloads. |
| `run_response` | `(run: AgentRun, harness_sessions: list[tuple[str, str]] \| None = None) -> AgentRunResponse` | `@staticmethod` | A run; ``harness_sessions`` are its declared sessions, when the caller read them. |
| `_profile_roster_response` | `(profile: TeamMemberProfile) -> AgentActorRosterProfile` | `@staticmethod` | — |
| `list_actor_roster` | *(async)* `(actor: AgentActor, *, include_disabled: bool = False, directory_only: bool = False) -> list[AgentActorRosterItem]` | — | Return bounded exact-actor/profile/binding evidence without key material. |
| `_assignment_count` | *(async)* `(actor_id: int, state: str) -> int` | — | — |
| `_assignment_lock_hint` | *(async)* `(assignment_id: int) -> Optional[tuple[int, int]]` | — | Read immutable lock-routing keys before taking canonical row locks. |
| `_lock_task` | *(async)* `(task_id: int) -> Optional[Task]` | — | Lock a task first and then load its complete response relationships. |
| `_lock_actors` | *(async)* `(actor_ids: Iterable[int]) -> dict[int, AgentActor]` | — | Lock actor rows in primary-key order, refreshing identity-map state. |
| `_lock_task_assignments` | *(async)* `(task_id: int, *, states: Optional[Iterable[str]] = None) -> list[AgentTaskAssignment]` | — | Lock a task's selected assignment rows in primary-key order. |
| `_lock_task_runs` | *(async)* `(task_id: int, *, run_ids: Optional[Iterable[int]] = None, status: Optional[str] = None) -> list[AgentRun]` | — | Lock selected run rows last and in primary-key order. |
| `_latest_recovery_event` | *(async)* `(task_id: int) -> TaskEvent \| None` | — | Return the latest event that can establish recovery ownership. |
| `latest_recovery_events` | *(async)* `(task_ids: list[int]) -> dict[int, TaskEvent]` | — | Load the latest recovery lifecycle event for each selected task. |
| `recovery_signal` | *(async)* `(task: Task, event: TaskEvent \| None, *, queued: list[AgentTaskAssignment], now: datetime, read: ReworkReadCache) -> tuple[bool, AgentReworkHandoff \| None]` | — | Interpret the latest lifecycle event after execution has released ownership. |
| `_validate_assignment_actor` | `(actor: AgentActor, purpose: str) -> None` | `@staticmethod` | Require authority before separate profile/model compatibility evidence. |
| `_rework_worker_blocker` | *(async)* `(worker: AgentActor \| None, project_id: int \| None) -> str \| None` | — | — |
| `_validate_assignment_context` | *(async)* `(task: Task, *, team_member_id: Optional[int], reviewer_profile_id: Optional[int]) -> None` | — | Validate optional capacity and reviewer references against live records. |
| `list_assignments` | *(async)* `(principal: AgentActor, *, task_id: Optional[int] = None, actor_id: Optional[int] = None, purpose: Optional[str] = None, state: Optional[str] = None, limit: int = 200, after_id: Optional[int] = None) -> list[AgentTaskAssignmentResponse]` | — | Return a secret-free durable assignment projection for restart-safe reads. |
| `assignment_harness_sessions` | *(async)* `(assignment_ids: Iterable[int]) -> dict[int, list[AgentHarnessSession]]` | — | The declared harness sessions of each assignment, in declaration order. |
| `list_assignments_page` | *(async)* `(principal: AgentActor, *, task_id: Optional[int] = None, actor_id: Optional[int] = None, purpose: Optional[str] = None, state: Optional[str] = None, limit: int = 200, cursor: Optional[str] = None) -> dict[str, Any]` | — | One page ordered by assignment id; every row present throughout is returned once. |
| `list_assignments_for_people_page` | *(async)* `(*, task_id: Optional[int] = None, actor_id: Optional[int] = None, purpose: Optional[str] = None, state: Optional[str] = None, limit: int = 200, cursor: Optional[str] = None) -> dict[str, Any]` | — | One page ordered by assignment id; every row present throughout is returned once. |
| `list_assignments_for_people` | *(async)* `(*, task_id: Optional[int] = None, actor_id: Optional[int] = None, purpose: Optional[str] = None, state: Optional[str] = None, limit: int = 200, after_id: Optional[int] = None) -> list[AgentAssignmentReadItem]` | — | List the assignments of the tasks this request's reader can see. |
| `create_assignment` | *(async)* `(principal: AgentActor, data: AgentTaskAssignmentCreate \| ModelAwareAgentTaskAssignmentCreate, *, idempotency_key: Optional[str] = None, rationale: str, correlation_id: str) -> AgentTaskAssignmentResponse` | `@atomic_command` | Dispatch one task to one provisioned actor. |
| `_assignment_update_only_removes_or_orders` | `(data: AgentTaskAssignmentUpdate \| ModelAwareAgentTaskAssignmentUpdate, assignment: AgentTaskAssignment) -> bool` | `@staticmethod` | Whether an update keeps the owner and only cancels, reorders or defers the work. |
| `update_assignment` | *(async)* `(assignment_id: int, principal: AgentActor, data: AgentTaskAssignmentUpdate \| ModelAwareAgentTaskAssignmentUpdate, *, idempotency_key: Optional[str] = None, rationale: str, correlation_id: str) -> AgentTaskAssignmentResponse` | `@atomic_command` | Reassign, reorder, or cancel queued work. |
| `get_work` | *(async)* `(actor: AgentActor, *, limit: int = 20, cursor: Optional[str] = None, _rework_read: ReworkReadCache \| None = None) -> AgentWorkDecisionResponse` | — | Return the authoritative resume/begin/wait/recovery decision. |
| `get_reviews` | *(async)* `(actor: AgentActor, *, limit: int = 50, cursor: Optional[str] = None) -> AgentReviewQueueResponse` | — | Return the separate verifier-assignment queue. |
| `declare_review_harness_session` | *(async)* `(actor: AgentActor, assignment_id: int, session: AgentHarnessSession) -> AgentReviewHarnessSessionResponse` | `@atomic_command` | Record a runtime session the assigned verifier works in, before its verdict. |
| `get_task_context` | *(async)* `(actor: AgentActor, task_id: int, *, assignment_id: Optional[int] = None) -> AgentTaskContextResponse` | — | Return complete worker context with brief and dependency states. |
| `begin` | *(async)* `(actor: AgentActor, data: AgentWorkBegin \| ModelAwareAgentWorkBegin, *, idempotency_key: str) -> AgentWorkBeginResponse` | `@atomic_command` | Atomically accept, fence, claim, run, and activate selected work. |
| `submit` | *(async)* `(actor: AgentActor, data: AgentWorkSubmit, *, idempotency_key: str) -> AgentWorkTerminalResponse` | `@atomic_command` | Atomically finish, resolve, fulfill, and release assigned work. |
| `renew_work` | *(async)* `(actor: AgentActor, data: AgentWorkRenew, *, idempotency_key: str) -> AgentWorkBeginResponse` | `@atomic_command` | Atomically renew an accepted assignment's live claim and heartbeat. |
| `fail` | *(async)* `(actor: AgentActor, data: AgentWorkTerminal, *, idempotency_key: str) -> AgentWorkTerminalResponse` | `@atomic_command` | Atomically finish failure, release the fence, and signal recovery. |
| `_terminal_work` | *(async)* `(actor: AgentActor, data: AgentWorkSubmit \| AgentWorkTerminal, *, idempotency_key: str, success: bool) -> AgentWorkTerminalResponse` | — | — |
| `_reviewed_submission` | `(task, run, submission, candidate, submission_sha256)` | `@staticmethod` | — |
| `_criterion_revisions` | `(brief)` | `@staticmethod` | — |
| `_findings_basis` | *(async)* `(task, submitted_run, reviewed_submission)` | — | The criteria that review findings must name. |
| `_review_findings` | `(evidence)` | `@staticmethod` | — |
| `_validate_review_findings` | `(findings, criteria)` | `@staticmethod` | — |
| `_rework_disposition` | `(worker_id, pm_id, mode, reasons, budget)` | `@staticmethod` | — |
| `review` | *(async)* `(actor: AgentActor, data: AgentReviewVerdict, *, idempotency_key: str, rationale: str, correlation_id: str) -> AgentReviewVerdictResponse` | `@atomic_command` | Apply an independent verification verdict and optional rework handback. |
| `_record_merge_approval` | *(async)* `(*, task, assignment, actor, data, candidate, submitted_run, hold, command, idempotency_key, request_payload) -> AgentReviewVerdictResponse` | — | Keep a verified pass as a non-closing approval while the delivery merge is not verified. |
| `get_merge_approval` | *(async)* `(actor: AgentActor, assignment_id: int) -> AgentMergeApprovalReceipt` | — | Read this reviewer's latest merge approval for one review assignment. |
| `close_after_merge` | *(async)* `(actor: AgentActor, data: AgentMergeClose, *, idempotency_key: str, rationale: str, correlation_id: str) -> AgentMergeCloseResponse` | `@atomic_command` | Close a task from the reviewer's pending approval once the merge of that candidate is verified. |
| `list_my_claims` | *(async)* `(actor: AgentActor) -> list[dict[str, Any]]` | — | Return current claims owned by an actor. |
| `list_my_runs` | *(async)* `(actor: AgentActor, *, limit: int = 50) -> list[AgentRunResponse]` | — | Return recent runs owned by an actor. |
| `policy_ancestry` | *(async)* `(tasks: list[Task], *, collection: str) -> dict[int, Any]` | — | Load the complete ancestry of listed tasks in one bounded read. |
| `list_recovery_tasks` | *(async)* `(actor: AgentActor, *, limit: int = 50, cursor: Optional[str] = None) -> AgentRecoveryListResponse` | — | Return typed active/resolved recovery diagnoses and ownership tuples. |
| `_rework_recovery` | *(async)* `(task, queued, verdict, now, read)` | — | Diagnose both blocked handbacks and rejected work whose queue entry was released. |
| `_live_claim` | `(task: Task, locked_actors: dict[int, AgentActor], now: datetime) -> bool` | — | Whether the task's claim is unexpired and held by an actor that may still execute. |
| `_interrupted` | `(runs: list[AgentRun]) -> bool` | `@staticmethod` | — |
| `_healthy_execution` | *(async)* `(task: Task, accepted_assignments: list[AgentTaskAssignment], running_runs: list[AgentRun], live_claim: bool, *, lock: bool = True) -> bool` | — | Whether one accepted assignment, one run and a live claim form current, uninterrupted ownership. |
| `_end_recovered_run` | *(async)* `(task: Task, run: AgentRun, now: datetime, error: str) -> None` | — | End a stale run with its server-recorded profile, as recovery does. |
| `requeue_recovery` | *(async)* `(principal: AgentActor, task_id: int, data: AgentRecoveryRequeue, *, idempotency_key: str, rationale: str, correlation_id: str) -> AgentRecoveryRequeueResponse` | `@atomic_command` | Cancel stale ownership and create one ordered recovery assignment. |
| `estimate_retained_work` | *(async)* `(principal: AgentActor, task_id: int, data: AgentRetainedEstimate, *, idempotency_key: str, rationale: str, correlation_id: str) -> AgentRetainedEstimateReceipt` | `@atomic_command` | Review one retained candidate without starting work or changing its baseline. |
| `release_recovery` | *(async)* `(principal: AgentActor, task_id: int, data: AgentRecoveryRelease, *, idempotency_key: str, rationale: str, correlation_id: str) -> AgentRecoveryReleaseResponse` | `@atomic_command` | End stale execution ownership and leave the task active and unowned. |
| `_held_task_ids` | *(async)* `(actor_id: int) -> set[int]` | — | Tasks on which an actor holds a live assignment, a running run or a claim. |
| `held_work` | *(async)* `(actor_id: int) -> dict[str, list[int]]` | — | List the live assignments, running runs and claims an actor still holds. |
| `_lock_actor_holdings` | *(async)* `(actor_id: int) -> tuple[AgentActor, dict[int, Task]]` | — | Lock every task an actor holds work on, then the actor, in the canonical order. |
| `_release_actor_holdings` | *(async)* `(principal: AgentActor, actor: AgentActor, tasks: dict[int, Task], boundary: AgentTeamMembershipBoundary \| None, *, reason: str, release_healthy: bool, preserve_other_work: bool = False) -> AgentActorDrainResponse` | — | Cancel an actor's live assignments, end its runs and clear its claims on locked tasks. |
| `_record_drain` | *(async)* `(principal: AgentActor, result: AgentActorDrainResponse, *, reason: str, rationale: str \| None, correlation_id: str \| None, idempotency_key: str \| None, disabled: bool) -> None` | — | Record one audit event for the whole drain. |
| `drain_actor` | *(async)* `(principal: AgentActor, actor_id: int, data: AgentActorDrain, *, idempotency_key: str, rationale: str, correlation_id: str) -> AgentActorDrainResponse` | `@atomic_command` | Take every queued assignment, stale run and stale claim away from one team actor. |
| `update_actor` | *(async)* `(principal: AgentActor, actor_id: int, data: AgentActorUpdate, *, drain_held_work: bool = False, preserve_other_work: bool = False, reason: str = 'The actor was disabled', expected_queue_revision: int \| None = None) -> AgentActorResponse` | `@atomic_command` | Apply an administrative actor update in one transaction, never leaving a disabled actor holding work. |
| `create_project_update` | *(async)* `(actor: AgentActor, project_id: int, data: AgentProjectUpdateCreate, *, idempotency_key: str, rationale: str, correlation_id: str) -> AgentProjectUpdateResponse` | `@atomic_command` | Append one evidence-backed project update with agent attribution. |
| `report_discovery` | *(async)* `(actor: AgentActor, data: AgentDiscoveryTriageCreate, *, idempotency_key: str) -> AgentDiscoveryTriageResponse` | `@atomic_command` | Create one claim-bound discovery Triage item without expanding scope. |
| `_definition_blockers` | `(task: Task, *, started: bool = False) -> list[str]` | — | — |
| `_working_today` | *(async)* `(task: Task, now: datetime) -> date` | — | Today in the task's project time zone, as the schedule counts days. |
| `_follow_actual_dates` | *(async)* `(task: Task, *, started: bool) -> None` | — | Recalculate planned work around a task that just started or was submitted. |
| `_started_blockers` | *(async)* `(task: Task, assignment: AgentTaskAssignment) -> list[str]` | — | Blockers that remain for an accepted assignment whose run already began. |
| `_start_blockers` | *(async)* `(task: Task, assignment: Optional[AgentTaskAssignment], now: datetime, *, assignment_view: AgentTaskAssignmentResponse \| None = None, rework_read: ReworkReadCache \| None = None, effective_deferred: bool \| None = None) -> list[str]` | — | — |
| `_work_item` | *(async)* `(assignment: AgentTaskAssignment, position: int, now: datetime, *, running: Optional[Iterable[AgentRun]] = None, rework_read: ReworkReadCache \| None = None) -> AgentWorkItem` | — | — |
| `_current_recovery_codes` | *(async)* `(actor: AgentActor, accepted: list[AgentTaskAssignment], running: list[AgentRun], now: datetime) -> list[str]` | — | — |
| `_validate_fence` | `(task: Task, actor: AgentActor, claim_id: str, claim_generation: int) -> None` | `@staticmethod` | — |
| `_idempotent_replay` | *(async)* `(actor: AgentActor, operation: str, target_type: str, target_id: int, idempotency_key: Optional[str], request_payload: dict[str, Any]) -> Optional[dict[str, Any]]` | — | — |
| `_record_work_links` | *(async)* `(task: Task, urls: list[str]) -> None` | — | Link the worker's GitHub branch, commits, and pull request to its task. |
| `_submitted_github_links` | `(data: AgentWorkSubmit) -> list[str]` | `@staticmethod` | Return the submitted GitHub URLs to link, branch first, then commits, then the PR. |
| `_live_fence_receipt` | `(response: AgentWorkBeginResponse) -> dict[str, Any]` | `@staticmethod` | Store an exact live response without retaining the plaintext claim secret. |
| `_replay_live_fence_receipt` | *(async)* `(actor: AgentActor, payload: dict[str, Any]) -> AgentWorkBeginResponse` | — | Replay a fence receipt only while its original authority is still exact. |
| `_require_current_execution_policy` | `(task)` | `@staticmethod` | — |
| `_record_idempotency` | *(async)* `(actor: AgentActor, operation: str, target_type: str, target_id: int, idempotency_key: Optional[str], request_payload: dict[str, Any], response_payload: dict[str, Any]) -> None` | — | — |
| `_request_hash` | `(payload: dict[str, Any]) -> str` | `@staticmethod` | — |
| `_snapshot_revision` | `(kind: str, records: list[dict[str, Any]], *, queue_revision: Optional[int]) -> str` | `@staticmethod` | — |
| `_validate_page_limit` | `(limit: int) -> None` | `@staticmethod` | — |
| `_encode_page_cursor` | `(*, kind: str, actor_id: int, queue_revision: Optional[int], snapshot_revision: str, positions: dict[str, Optional[list[Any]]]) -> str` | `@staticmethod` | — |
| `_decode_page_cursor` | `(cursor: Optional[str], *, kind: str, actor_id: int, queue_revision: Optional[int], snapshot_revision: str) -> dict[str, Optional[list[Any]]]` | `@staticmethod` | — |
| `_keyset_page` | `(items: list[Any], *, last_key: Optional[list[Any]], limit: int, key: Callable[[Any], list[Any]]) -> tuple[list[Any], bool, Optional[list[Any]]]` | `@staticmethod` | — |
| `_work_item_key` | `(item: AgentWorkItem) -> list[Any]` | `@staticmethod` | — |
| `_work_snapshot_record` | `(bucket: str, item: AgentWorkItem) -> dict[str, Any]` | `@staticmethod` | — |
| `_recovery_snapshot_record` | `(task: Any, fields: dict[str, Any]) -> dict[str, Any]` | `@staticmethod` | Snapshot a candidate from its identity and recovery fields, without hierarchy-derived flags. |
| `_paginate_work_collections` | `(*, actor_id: int, queue_revision: int, ready: list[AgentWorkItem], blocked: list[AgentWorkItem], limit: int, cursor: Optional[str], extra_records: Optional[list[dict[str, Any]]] = None) -> tuple[list[AgentWorkItem], list[AgentWorkItem], AgentWorkPaginationMetadata]` | — | — |
| `_paginate_single_collection` | `(*, kind: str, actor_id: int, queue_revision: Optional[int], items: list[Any], records: list[dict[str, Any]], limit: int, cursor: Optional[str], key: Callable[[Any], list[Any]]) -> tuple[list[Any], AgentPaginationMetadata]` | — | — |
| `_read_actor_queue_revision` | *(async)* `(actor_id: int) -> int` | — | — |
| `work_etag` | `(decision: AgentWorkDecisionResponse, *, cursor: Optional[str], limit: int) -> str` | `@staticmethod` | Build a weak validator for ownership-equivalent work representations. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentWorkService (backend/app/services/agent_work_service.py)"]
    n1["begin_my_work (backend/app/mcp_agent_tools.py)"]
    n2["close_review_after_merge (backend/app/mcp_agent_tools.py)"]
    n3["create_agent_assignment (backend/app/mcp_agent_tools.py)"]
    n4["create_agent_project_update (backend/app/mcp_agent_tools.py)"]
    n5["declare_review_harness_session (backend/app/mcp_agent_tools.py)"]
    n6["drain_agent_actor (backend/app/mcp_agent_tools.py)"]
    n7["estimate_agent_retained_work (backend/app/mcp_agent_tools.py)"]
    n8["fail_my_work (backend/app/mcp_agent_tools.py)"]
    n9["get_agent_capabilities (backend/app/mcp_agent_tools.py)"]
    n10["get_complete_task_context (backend/app/mcp_agent_tools.py)"]
    n11["get_merge_approval (backend/app/mcp_agent_tools.py)"]
    n12["get_my_reviews (backend/app/mcp_agent_tools.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/agent_work_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/mcp_agent_tools.md"
    click n5 "../modules/mcp_agent_tools.md"
    click n6 "../modules/mcp_agent_tools.md"
    click n7 "../modules/mcp_agent_tools.md"
    click n8 "../modules/mcp_agent_tools.md"
    click n9 "../modules/mcp_agent_tools.md"
    click n10 "../modules/mcp_agent_tools.md"
    click n11 "../modules/mcp_agent_tools.md"
    click n12 "../modules/mcp_agent_tools.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_work_service](../modules/agent_work_service.md) | 125 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `begin_my_work` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `close_review_after_merge` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `create_agent_assignment` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `create_agent_project_update` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `declare_review_harness_session` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `drain_agent_actor` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `estimate_agent_retained_work` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `fail_my_work` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_agent_capabilities` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_complete_task_context` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_merge_approval` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_my_reviews` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |

> References: showing 12 of 117 logical references; 105 omitted by the 12-row generated summary limit.
