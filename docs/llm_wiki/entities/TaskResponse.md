# TaskResponse

**Location:** `backend/app/schemas/task.py:250`
**Kind:** Class
**Bases:** `TaskMetricSignals`
**Module:** [schemas_task](../modules/schemas_task.md)

## Description

Schema for task response.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | config_class |

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `iteration_revision` | `Optional[int]` | `None` | — |
| `baseline_start_date` | `Optional[date]` | `None` | — |
| `baseline_end_date` | `Optional[date]` | `None` | — |
| `baseline_revision` | `int` | `0` | — |
| `baseline_provenance` | `str` | `'legacy_unknown'` | — |
| `started_at` | `Optional[datetime]` | `None` | — |
| `resolved_at` | `Optional[datetime]` | `None` | — |
| `accepted_at` | `Optional[datetime]` | `None` | — |
| `id` | `int` | *required* | — |
| `iteration_id` | `Optional[int]` | *required* | — |
| `project_id` | `Optional[int]` | `None` | — |
| `milestone_id` | `Optional[int]` | `None` | — |
| `parent_id` | `Optional[int]` | *required* | — |
| `title` | `str` | *required* | — |
| `description` | `Optional[str]` | *required* | — |
| `priority` | `int` | *required* | — |
| `effort_days` | `Optional[float]` | *required* | — |
| `effort_hours` | `Optional[float]` | *required* | — |
| `nominal_day_hours` | `float` | `8` | — |
| `estimate_provenance` | `str` | `'unknown'` | — |
| `owner_profile_id` | `Optional[int]` | `None` | — |
| `owner` | `Optional[TaskAssignee]` | `None` | — |
| `ownership_provenance` | `str` | `'unassigned'` | — |
| `agent_working` | `Optional[bool]` | `None` | — |
| `retained_work` | `RetainedWork \| None` | `None` | — |
| `blocked_reason` | `Optional[str]` | `None` | — |
| `canceled_at` | `Optional[datetime]` | `None` | — |
| `canceled_reason` | `Optional[str]` | `None` | — |
| `execution_mode` | `str` | `'scheduled'` | — |
| `brief` | `Optional[TaskBrief]` | `None` | — |
| `brief_revision` | `int` | `0` | — |
| `brief_provenance` | `str` | `'legacy_text'` | — |
| `legacy_description` | `Optional[str]` | `None` | — |
| `brief_migration_notes` | `list[str]` | *required* | — |
| `artifact_revision` | `int` | `0` | — |
| `progress` | `Optional[dict[str, Any]]` | `None` | — |
| `project` | `Optional[TaskProject]` | `None` | — |
| `milestone` | `Optional[TaskMilestone]` | `None` | — |
| `assignee` | `Optional[TaskAssignee]` | `None` | — |
| `status` | `str` | *required* | — |
| `displayed_state` | `Optional[str]` | `None` | The state to show: the stored status, or canceled / superseded for withdrawn work. Canceled work keeps the status it had when it was canceled; read this instead of status to count or show it. |
| `successor_task_id` | `Optional[int]` | `None` | The task that delivers this task's work instead, for superseded work. |
| `successor_kind` | `Optional[Literal['replacement', 'supersession']]` | `None` | How the successor delivers it: a clean replacement or an earlier supersession. |
| `start_date` | `Optional[date]` | *required* | — |
| `end_date` | `Optional[date]` | *required* | — |
| `actual_start_date` | `Optional[date]` | `None` | — |
| `actual_end_date` | `Optional[date]` | `None` | — |
| `min_start_date` | `Optional[date]` | `None` | — |
| `max_end_date` | `Optional[date]` | `None` | — |
| `is_overdue` | `bool` | `False` | — |
| `is_delayed` | `bool` | `False` | — |
| `is_composite` | `bool` | `False` | — |
| `is_optional` | `bool` | `False` | — |
| `is_deferred` | `bool` | `False` | — |
| `is_outside_constraints` | `bool` | `False` | — |
| `tags` | `list[str]` | `[]` | — |
| `sort_order` | `int` | `0` | — |
| `external_key` | `Optional[str]` | `None` | — |
| `source` | `Optional[str]` | `None` | — |
| `source_url` | `Optional[str]` | `None` | — |
| `external_links` | `list[ExternalLinkResponse]` | *required* | — |
| `request_count` | `int` | `0` | — |
| `agent_readiness` | `TaskAgentReadiness` | *required* | — |
| `delivery_holds` | `list[dict[str, Any]]` | *required* | Delivery prerequisites not yet satisfied, each with reason, hold case and next owner. Filled on the agent pipeline and task context. |
| `merge_hold` | `Optional[dict[str, Any]]` | `None` | Why Implemented work cannot be accepted yet: its delivery pull request is not verified as merged into the intended target. Filled on the agent pipeline, task detail and a pass recorded as a merge approval. |
| `merge_approval` | `Optional[AgentMergeApprovalReceipt]` | `None` | The approval that waits for this task's delivery merge: returned by an accepting review recorded while the merge is not verified, and on the task detail of Implemented work that has one. |
| `accepted_awaiting_merge` | `bool` | `False` | Implemented work with a current independent approval that waits only for its delivery merge. Work that depends on it may start when an assigned agent verifier gave the approval; on a person's or operator's approval it starts once the merge is verified. None of it can be accepted until this task closes. Filled on iteration task lists, task reads and the Gantt. |
| `delivery_evidence` | `Optional[DeliveryEvidence]` | `None` | Verified review, check, merge and deployment facts of Implemented or closed leaf work. Filled on task lists, task reads and the task detail; absent for other work and where it is not read. |
| `prerequisite_acceptance_flags` | `list[PrerequisiteAcceptanceFlag]` | *required* | Prerequisites this open work started on while they were accepted, awaiting merge, whose acceptance was later withdrawn or superseded. The work is not changed; review whether it still builds on the right base. |
| `version` | `int` | `1` | — |
| `claimed_by` | `Optional[TaskClaimedBy]` | `None` | — |
| `claim_expires_at` | `Optional[datetime]` | `None` | — |
| `updated_at` | `Optional[datetime]` | `None` | — |
| `children` | `list['TaskResponse']` | `[]` | — |
| `dependencies` | `list[int]` | `[]` | — |
| `routing_check` | `Optional[RoutingCheck]` | `None` | Present on a single-task read (the task, its detail and the agent task read) and on a write that changed the assignee or routing: whether the routing is consistent, its issues and a consistent replacement with a suggested reviewer. GET /api/tasks/{id}/routing/check reads it alone, also for a proposed assignee. |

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

> References: showing 12 of 44 logical references; 32 omitted by the 12-row generated summary limit.
