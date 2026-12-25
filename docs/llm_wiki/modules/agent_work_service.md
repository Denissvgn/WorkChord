# agent_work_service Module

**Path:** `backend/app/services/agent_work_service.py`

## Description

Durable agent assignment, current-work, verification, and recovery services.

People read assignments through a separate projection scoped like tasks; it names the actor and declared model and leaves routing evidence and the assigner's reason with agent-key reads.

Assigned work retains exact actor, assignment, claim generation, model and task-context fences. Public mutation methods own an atomic transaction when called standalone and join their transport owner otherwise. Structured criterion evidence is saved inside the same submission as resolution. Independent rejection records its verdict, invalidates current progress and hands back fresh work without changing the historical executor.

Assigned definition and start decisions use complete inherited deferral policy. Live renewal, successful submission and fence replay recheck execution eligibility; ancestor edits invalidate descendant task context even when a legacy structural parent's summary flag is stale. Old worker fences cannot authorize changed scope, while existing failure, recovery and independent rework paths remain distinct.

Assigned normal execution compares scheduled starts with the project working date at the captured UTC instant, using the same date helper as human lifecycle and schedule signals. Future starts remain blocked across local midnight and DST boundaries. Inherited deferral, exact assignment lineage, dependency readiness, claims and structured verification fences remain mandatory.

A calculated start date in the future does not hold assigned work back. Work may begin once its dependencies are done; only a planning period that has not begun and a real earliest-start date hold it. After an atomic begin or submit, the planned work of the iteration is recalculated around the actual dates inside the same command.

A team controller can advance another actor’s queue only for the revision and scope authorized by the current dispatch or recovery command. Recovery checks the selected worker and every owner whose assignment, run or claim would change. A successful retry returns the original assignment receipt without consuming another planning revision.

When independent review returns work to its original submitter, the assigned-work queue shows the effective reviewer profile and worker binding. The worker starts that exact assignment with its current queue revision and observed model. The new run records the handback while the original assignment, submission and verdict retain their recorded contents.

A worker can continue across a verified planning-only reservation using its current task version and original live claim. It still needs its own current assignment, model and team authority. After expiry, ordinary PM recovery creates a new assignment and claim generation.

A change to a queued verification's reviewer or binding requires fresh evidence for that selection. The PM can cancel or reorder the queue after a receipt expires or is revoked. Both acceptance and rejection require a currently valid receipt when the assignment uses one.

Work discovery, fencing and recovery read the same live assignment and run states used by planning-window and allocation checks. An unused allocation can be removed without advancing the versions of unrelated issued tasks.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.admin_read` | `record_admin_read_grant` |
| `app.authority` | `internal_authority`, `internal_authority`, `internal_authority`, `require_project`, `internal_authority` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `commit_or_flush`, `current_command` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentHarnessSession`, `AgentIdempotencyRecord`, `AgentModelBinding`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.identity` | `Principal` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeamMember` |
| `app.models.project` | `Project`, `ProjectUpdateEntry` |
| `app.models.task` | `Task`, `TaskDependency`, `TaskStatus` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.models.triage` | `TriageItem` |
| `app.project_access` | `actor_project_access` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS`, `MAX_ITERATION_TREE_TASKS` |
| `app.schemas.agent` | `declared_harness`, `AgentMergeApprovalReceipt`, `AgentMergeClose`, `AgentMergeCloseResponse`, `AgentActorResponse`, `AgentActorRosterProfile`, `AgentActorUpdate`, `AgentActorRosterProfileSkill`, `AgentDiscoveryTriageCreate`, `AgentDiscoveryTriageResponse`, `AgentProjectUpdateCreate`, `AgentProjectUpdateResponse`, `AgentActorRosterItem`, `AgentActorWarning`, `AgentCollectionPageMetadata`, `AgentDependencyContext`, `AgentPaginationMetadata`, `AgentRecoveryListResponse`, `AgentReviewVerdict`, `AgentReviewVerdictResponse`, `AgentReworkHandoff`, `AgentReviewQueueResponse`, `AgentRecoveryItem`, `AgentActorDrain`, `AgentActorDrainResponse`, `AgentRetainedEstimate`, `AgentRetainedEstimateReceipt`, `AgentRecoveryRelease`, `AgentRecoveryReleaseResponse`, `AgentRecoveryRequeue`, `AgentRecoveryRequeueResponse`, `AgentReviewHarnessSessionResponse`, `AgentAssignmentActorSummary`, `AgentHarnessSession`, `MAX_ASSIGNMENT_HARNESS_SESSIONS`, `AgentAssignmentModelSummary`, `AgentAssignmentReadItem`, `AgentRunResponse`, `AgentTaskAssignmentCreate`, `AgentTaskAssignmentResponse`, `AgentTaskAssignmentUpdate`, `AgentTaskContextResponse`, `AgentWorkBegin`, `AgentWorkBeginResponse`, `AgentWorkDecisionResponse`, `AgentWorkItem`, `AgentWorkPaginationMetadata`, `AgentWorkRenew`, `AgentWorkSubmit`, `AgentWorkTerminal`, `AgentWorkTerminalResponse`, `ModelAwareAgentTaskAssignmentCreate`, `ModelAwareAgentTaskAssignmentUpdate`, `ModelAwareAgentWorkBegin` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.project` | `ProjectUpdateEntryCreate` |
| `app.schemas.task_brief` | `ProgressWrite` |
| `app.schemas.task_routing` | `DEFAULT_FAILED_RUN_LIMIT` |
| `app.schemas.triage` | `TriageItemCreate` |
| `app.services` | `retained_work`, `task_approval_service`, `merge_approval_service`, `merge_approval_service`, `merge_approval_service`, `task_approval_service` |
| `app.services.agent_model_catalog_service` | `AgentModelCatalogService`, `assignment_binding_stale_reasons` |
| `app.services.agent_routing_observability` | `RoutingOperationalEvent`, `opaque_value_digest`, `record_routing_operational_event` |
| `app.services.agent_routing_policy` | `MODEL_FAILURE_CATEGORIES`, `ROUTING_DECISION_AUTHORITY`, `ROUTING_DECISION_LINEAGE_FIELDS`, `ROUTING_LINEAGE_AUTHORITY`, `ROUTING_POLICY_VERSION`, `canonical_routing_json_bytes`, `evaluate_actor_authorization`, `normalize_model_failure_category`, `validate_routing_packet_size` |
| `app.services.agent_routing_rollout` | `AgentRoutingRolloutError`, `AgentRoutingRolloutMode`, `AgentRoutingRolloutService`, `AgentRoutingTopologyReadinessStatus` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingService`, `AgentRoutingService`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError`, `AgentRoutingConflictError` |
| `app.services.agent_run_read_service` | `run_harness_sessions` |
| `app.services.agent_service` | `AGENT_PROFILE_IS_PERSON`, `AGENT_PROFILE_IS_PERSON_WARNING`, `PERSON_PROFILE_KIND`, `PM_HOLDS_WORK_EXECUTE`, `PM_HOLDS_WORK_EXECUTE_WARNING`, `AgentConflictError`, `AgentPermissionError`, `actor_has_scope`, `actor_scopes`, `holds_refused_execution_scope`, `refuse_person_profile_link`, `refuse_pm_work_execute`, `validate_idempotency_key`, `AgentService` |
| `app.services.agent_team_setup_service` | `AgentTeamMembershipBoundary`, `AgentTeamSetupService`, `AgentTeamSetupService`, `AgentTeamSetupService`, `AgentTeamSetupService`, `AgentTeamSetupConflictError`, `AgentTeamSetupService`, `AgentTeamSetupService` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService`, `DeliveryDependencyService`, `DeliveryDependencyService`, `DeliveryDependencyService` |
| `app.services.delivery_merge_gate` | `merge_hold`, `merge_hold`, `require_merged_delivery` |
| `app.services.execution_planning_window` | `LIVE_ASSIGNMENT_STATES`, `LIVE_RUN_STATE`, `assignment_matches`, `current_window`, `require_window_authority`, `task_context`, `window_authority_matches` |
| `app.services.external_link_service` | `ExternalLinkService` |
| `app.services.identity_service` | `IdentityService` |
| `app.services.live_attempt` | `live_attempt_matches`, `live_task_versions`, `only_observed_updates`, `require_observed_head` |
| `app.services.maintenance_window_service` | `require_start_admission` |
| `app.services.model_identity` | `matches_runtime_model` |
| `app.services.operating_teams` | `resolve_project_team` |
| `app.services.profile_merge_service` | `refuse_merged_profile` |
| `app.services.project_service` | `ProjectService` |
| `app.services.quota_coverage` | `require_coverage` |
| `app.services.retained_planning_output` | `REQUIRED`, `REQUIRED`, `recovery_attestation_hint`, `REQUIRED`, `recovery_attestation_hint` |
| `app.services.review_evidence` | `check_supervised_selection`, `check_supervised_selection` |
| `app.services.review_provenance` | `ReworkReadCache`, `actor_provenance`, `different_publisher_required`, `require_independent_profile`, `require_verifiable_candidate`, `rework_binding_identity`, `select_reviewer`, `supervised_rework_evidence`, `record_terminal_observation`, `record_terminal_observation`, `returned_to_work`, `compatibility_submission_candidate`, `latest_submitted_run`, `observe_review_candidate`, `require_recorded_candidate_head`, `verify_verdict`, `worker_submission_receipt`, `actor_provenance`, `latest_submitted_run`, `different_publisher_required`, `mark_server_interruption`, `record_server_end_profile` |
| `app.services.review_workload` | `workload_counts`, `closure_assignments` |
| `app.services.scheduler_service` | `SchedulerService` |
| `app.services.supplier_limit_service` | `SupplierLimitService`, `SupplierLimitService`, `SupplierLimitService`, `SupplierLimitService`, `SupplierLimitService`, `SupplierLimitService` |
| `app.services.supplier_run_service` | `SupplierRunService` |
| `app.services.task_approval_service` | `unmet_approval_gates` |
| `app.services.task_brief_service` | `TaskBriefService`, `TaskBriefService`, `brief_definition_blockers`, `brief_definition_blockers` |
| `app.services.task_service` | `TaskService`, `TaskVersionConflictError` |
| `app.services.team_eligibility` | `require_task_actor`, `project_actors` |
| `app.services.triage_service` | `TriageService` |
| `app.services.work_metrics` | `effective_work_flags`, `effective_work_flags`, `working_today`, `effective_work_flags`, `effective_work_flags`, `effective_work_flags` |
| `app.utils.github_links` | `GitHubLinkError`, `parse_github_url` |
| `app.utils.not_found` | `NotFoundError` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `base64` | `base64` |
| `binascii` | `binascii` |
| `datetime` | `date`, `datetime`, `timedelta` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `logging` | `logging` |
| `secrets` | `secrets` |
| `sqlalchemy` | `and_`, `func`, `or_`, `select`, `text` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `selectinload` |
| `sqlalchemy.orm.attributes` | `set_committed_value` |
| `typing` | `TYPE_CHECKING`, `Any`, `Callable`, `Iterable`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/agent_work_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/agent_work_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (52) |
| Outbound | `backend` (60) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 108 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentHeldWorkConflict](../entities/AgentHeldWorkConflict.md) | 189 | `PlanningConflict` | A typed refusal that names the work an actor or task still holds. |
| [AgentWorkService](../entities/AgentWorkService.md) | 249 | — | Coordinate PM dispatch and low-freedom worker lifecycle commands. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_json_loads` | `(value: Optional[str], fallback: Any) -> Any` | — | — |
| `parse_task_brief` | `(description: Optional[str]) -> dict[str, str]` | — | Parse level-two Markdown sections from the portable task-brief template. |
| `encode_assignment_cursor` | `(last_id: int) -> str` | — | Pack the last returned assignment id into an opaque cursor. |
| `decode_assignment_cursor` | `(cursor: str) -> int` | — | Read a cursor made by this listing; anything else is a validation error. |
