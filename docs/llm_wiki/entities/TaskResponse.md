# TaskResponse

**Location:** `backend/app/schemas/task.py:251`
**Kind:** Pydantic model
**Bases:** `TaskMetricSignals`
**Module:** [schemas_task](../modules/schemas_task.md)

## Description

Schema for task response.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | config_class |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `iteration_revision` | `Optional[int]` | `iteration_revision` | No | Yes | `None` | — | — | — |
| `baseline_start_date` | `Optional[date]` | `baseline_start_date` | No | Yes | `None` | — | — | — |
| `baseline_end_date` | `Optional[date]` | `baseline_end_date` | No | Yes | `None` | — | — | — |
| `baseline_revision` | `int` | `baseline_revision` | No | No | `0` | — | — | — |
| `baseline_provenance` | `str` | `baseline_provenance` | No | No | `'legacy_unknown'` | — | — | — |
| `started_at` | `Optional[datetime]` | `started_at` | No | Yes | `None` | — | — | — |
| `resolved_at` | `Optional[datetime]` | `resolved_at` | No | Yes | `None` | — | — | — |
| `accepted_at` | `Optional[datetime]` | `accepted_at` | No | Yes | `None` | — | — | — |
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `iteration_id` | `Optional[int]` | `iteration_id` | Yes | Yes | — | — | — | — |
| `project_id` | `Optional[int]` | `project_id` | No | Yes | `None` | — | — | — |
| `milestone_id` | `Optional[int]` | `milestone_id` | No | Yes | `None` | — | — | — |
| `parent_id` | `Optional[int]` | `parent_id` | Yes | Yes | — | — | — | — |
| `title` | `str` | `title` | Yes | No | — | — | — | — |
| `description` | `Optional[str]` | `description` | Yes | Yes | — | — | — | — |
| `priority` | `int` | `priority` | Yes | No | — | — | — | — |
| `effort_days` | `Optional[float]` | `effort_days` | Yes | Yes | — | — | — | — |
| `effort_hours` | `Optional[float]` | `effort_hours` | Yes | Yes | — | — | — | — |
| `nominal_day_hours` | `float` | `nominal_day_hours` | No | No | `8` | — | — | — |
| `estimate_provenance` | `str` | `estimate_provenance` | No | No | `'unknown'` | — | — | — |
| `owner_profile_id` | `Optional[int]` | `owner_profile_id` | No | Yes | `None` | — | — | — |
| `owner` | `Optional[TaskAssignee]` | `owner` | No | Yes | `None` | — | — | — |
| `ownership_provenance` | `str` | `ownership_provenance` | No | No | `'unassigned'` | — | — | — |
| `agent_working` | `Optional[bool]` | `agent_working` | No | Yes | `None` | — | — | — |
| `retained_work` | `RetainedWork \| None` | `retained_work` | No | Yes | `None` | — | — | — |
| `blocked_reason` | `Optional[str]` | `blocked_reason` | No | Yes | `None` | — | — | — |
| `canceled_at` | `Optional[datetime]` | `canceled_at` | No | Yes | `None` | — | — | — |
| `canceled_reason` | `Optional[str]` | `canceled_reason` | No | Yes | `None` | — | — | — |
| `execution_mode` | `str` | `execution_mode` | No | No | `'scheduled'` | — | — | — |
| `brief` | `Optional[TaskBrief]` | `brief` | No | Yes | `None` | — | — | — |
| `brief_revision` | `int` | `brief_revision` | No | No | `0` | — | — | — |
| `brief_provenance` | `str` | `brief_provenance` | No | No | `'legacy_text'` | — | — | — |
| `legacy_description` | `Optional[str]` | `legacy_description` | No | Yes | `None` | — | — | — |
| `brief_migration_notes` | `list[str]` | `brief_migration_notes` | No | No | factory: `list` | — | — | — |
| `artifact_revision` | `int` | `artifact_revision` | No | No | `0` | — | — | — |
| `progress` | `Optional[dict[str, Any]]` | `progress` | No | Yes | `None` | — | — | — |
| `project` | `Optional[TaskProject]` | `project` | No | Yes | `None` | — | — | — |
| `milestone` | `Optional[TaskMilestone]` | `milestone` | No | Yes | `None` | — | — | — |
| `assignee` | `Optional[TaskAssignee]` | `assignee` | No | Yes | `None` | — | — | — |
| `status` | `str` | `status` | Yes | No | — | — | — | — |
| `displayed_state` | `Optional[str]` | `displayed_state` | No | Yes | `None` | — | — | The state to show: the stored status, or canceled / superseded for withdrawn work. Canceled work keeps the status it had when it was canceled; read this instead of status to count or show it. |
| `successor_task_id` | `Optional[int]` | `successor_task_id` | No | Yes | `None` | — | — | The task that delivers this task's work instead, for superseded work. |
| `successor_kind` | `Optional[Literal['replacement', 'supersession']]` | `successor_kind` | No | Yes | `None` | — | — | How the successor delivers it: a clean replacement or an earlier supersession. |
| `start_date` | `Optional[date]` | `start_date` | Yes | Yes | — | — | — | — |
| `end_date` | `Optional[date]` | `end_date` | Yes | Yes | — | — | — | — |
| `actual_start_date` | `Optional[date]` | `actual_start_date` | No | Yes | `None` | — | — | — |
| `actual_end_date` | `Optional[date]` | `actual_end_date` | No | Yes | `None` | — | — | — |
| `min_start_date` | `Optional[date]` | `min_start_date` | No | Yes | `None` | — | — | — |
| `max_end_date` | `Optional[date]` | `max_end_date` | No | Yes | `None` | — | — | — |
| `is_overdue` | `bool` | `is_overdue` | No | No | `False` | — | — | — |
| `is_delayed` | `bool` | `is_delayed` | No | No | `False` | — | — | — |
| `is_composite` | `bool` | `is_composite` | No | No | `False` | — | — | — |
| `is_optional` | `bool` | `is_optional` | No | No | `False` | — | — | — |
| `is_deferred` | `bool` | `is_deferred` | No | No | `False` | — | — | — |
| `is_outside_constraints` | `bool` | `is_outside_constraints` | No | No | `False` | — | — | — |
| `tags` | `list[str]` | `tags` | No | No | `[]` | — | — | — |
| `sort_order` | `int` | `sort_order` | No | No | `0` | — | — | — |
| `external_key` | `Optional[str]` | `external_key` | No | Yes | `None` | — | — | — |
| `source` | `Optional[str]` | `source` | No | Yes | `None` | — | — | — |
| `source_url` | `Optional[str]` | `source_url` | No | Yes | `None` | — | — | — |
| `external_links` | `list[ExternalLinkResponse]` | `external_links` | No | No | factory: `list` | — | — | — |
| `request_count` | `int` | `request_count` | No | No | `0` | — | — | — |
| `agent_readiness` | `TaskAgentReadiness` | `agent_readiness` | No | No | factory: `TaskAgentReadiness` | — | — | — |
| `delivery_holds` | `list[dict[str, Any]]` | `delivery_holds` | No | No | factory: `list` | — | — | Delivery prerequisites not yet satisfied, each with reason, hold case and next owner. Filled on the agent pipeline and task context. |
| `owner_approval_wait` | `Optional[OwnerApprovalWait]` | `owner_approval_wait` | No | Yes | `None` | — | — | Planned work whose start would be refused until the owner's approval of a prerequisite is recorded: the prerequisites and what this caller can do. agent_readiness does not judge it. Filled on task lists, task reads, task detail, the agent pipeline, assigned work and task context; absent when no approval is missing. |
| `merge_hold` | `Optional[dict[str, Any]]` | `merge_hold` | No | Yes | `None` | — | — | Why Implemented work cannot be accepted yet: its delivery pull request is not verified as merged into the intended target. Filled on the agent pipeline, task detail and a pass recorded as a merge approval. |
| `merge_approval` | `Optional[AgentMergeApprovalReceipt]` | `merge_approval` | No | Yes | `None` | — | — | The approval that waits for this task's delivery merge: returned by an accepting review recorded while the merge is not verified, and on the task detail of Implemented work that has one. |
| `accepted_awaiting_merge` | `bool` | `accepted_awaiting_merge` | No | No | `False` | — | — | Implemented work with a current independent approval that waits only for its delivery merge. Work that depends on it may start when an assigned agent verifier gave the approval; on a person's or operator's approval it starts once the merge is verified. None of it can be accepted until this task closes. Filled on iteration task lists, task reads and the Gantt. |
| `delivery_evidence` | `Optional[DeliveryEvidence]` | `delivery_evidence` | No | Yes | `None` | — | — | Verified review, check, merge and deployment facts of Implemented or closed leaf work. Filled on task lists, task reads and the task detail; absent for other work and where it is not read. |
| `prerequisite_acceptance_flags` | `list[PrerequisiteAcceptanceFlag]` | `prerequisite_acceptance_flags` | No | No | factory: `list` | — | — | Prerequisites this open work started on while they were accepted, awaiting merge, whose acceptance was later withdrawn or superseded. The work is not changed; review whether it still builds on the right base. |
| `version` | `int` | `version` | No | No | `1` | — | — | — |
| `claimed_by` | `Optional[TaskClaimedBy]` | `claimed_by` | No | Yes | `None` | — | — | — |
| `claim_expires_at` | `Optional[datetime]` | `claim_expires_at` | No | Yes | `None` | — | — | — |
| `updated_at` | `Optional[datetime]` | `updated_at` | No | Yes | `None` | — | — | — |
| `children` | `list['TaskResponse']` | `children` | No | No | `[]` | — | — | — |
| `dependencies` | `list[int]` | `dependencies` | No | No | `[]` | — | — | — |
| `routing_check` | `Optional[RoutingCheck]` | `routing_check` | No | Yes | `None` | — | — | Present on a single-task read (the task, its detail and the agent task read) and on a write that changed the assignee or routing: whether the routing is consistent, its issues and a consistent replacement with a suggested reviewer. GET /api/tasks/{id}/routing/check reads it alone, also for a proposed assignee. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskResponse (backend/app/schemas/task.py)"]
    n1["TaskMetricSignals (backend/app/schemas/work_metrics.py)"]
    n2["AgentPipelineRecoveryTask (backend/app/schemas/agent.py)"]
    n3["create_agent_task (backend/app/routers/agent.py)"]
    n4["list_ready_tasks (backend/app/routers/agent.py)"]
    n5["patch_agent_task (backend/app/routers/agent.py)"]
    n6["release_task_claim (backend/app/routers/agent.py)"]
    n7["get_project_tasks (backend/app/routers/projects.py)"]
    n8["create_backlog_task (backend/app/routers/task_domain.py)"]
    n9["owner_accept_task (backend/app/routers/task_domain.py)"]
    n10["record_closed_acceptance (backend/app/routers/task_domain.py)"]
    n11["record_task_progress (backend/app/routers/task_domain.py)"]
    n12["restore_backlog (backend/app/routers/task_domain.py)"]
    n13["review_task (backend/app/routers/task_domain.py)"]
    n14["task_command (backend/app/routers/task_domain.py)"]
    n0 --> n1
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
    n13 --> n0
    n14 --> n0
    click n0 "../modules/schemas_task.md"
    click n1 "../modules/schemas_work_metrics.md"
    click n2 "../modules/schemas_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/routers_agent.md"
    click n6 "../modules/routers_agent.md"
    click n7 "../modules/projects.md"
    click n8 "../modules/routers_task_domain.md"
    click n9 "../modules/routers_task_domain.md"
    click n10 "../modules/routers_task_domain.md"
    click n11 "../modules/routers_task_domain.md"
    click n12 "../modules/routers_task_domain.md"
    click n13 "../modules/routers_task_domain.md"
    click n14 "../modules/routers_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task](../modules/schemas_task.md) | 0 | `accepted_at`, `accepted_awaiting_merge`, `actual_end_date`, `actual_start_date`, `agent_readiness`, `agent_working`, `artifact_revision`, `assignee`, `baseline_end_date`, `baseline_provenance`, `baseline_revision`, `baseline_start_date` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TaskMetricSignals` | [schemas_work_metrics](../modules/schemas_work_metrics.md) |
| Subclass | `AgentPipelineRecoveryTask` | [schemas_agent](../modules/schemas_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `create_agent_task` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `list_ready_tasks` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `patch_agent_task` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `release_task_claim` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `get_project_tasks` | type_reference | [projects](../modules/projects.md) | — |
| `create_backlog_task` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `owner_accept_task` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `record_closed_acceptance` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `record_task_progress` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `restore_backlog` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `review_task` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `task_command` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |

> References: showing 12 of 45 logical references; 33 omitted by the 12-row generated summary limit.
