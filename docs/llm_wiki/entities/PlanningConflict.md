# PlanningConflict

**Location:** `backend/app/commands.py:66`
**Kind:** Class
**Bases:** `RuntimeError`
**Module:** [commands](../modules/commands.md)

## Description

_Auto-generated from `PlanningConflict` in `backend/app/commands.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code, message, capacity_issues = None)` | — | — |
| `detail` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PlanningConflict (backend/app/commands.py)"]
    n1["RuntimeError"]
    n2["AgentHeldWorkConflict (backend/app/services/agent_work_service.py)"]
    n3["DeliveryMergePending (backend/app/services/delivery_merge_gate.py)"]
    n4["GitHubReadsDisabled (backend/app/services/github_status_service.py)"]
    n5["ImportReviewRefused (backend/app/services/import_review_service.py)"]
    n6["ProvenanceConflict (backend/app/services/manual_provenance_service.py)"]
    n7["MergeApprovalStale (backend/app/services/merge_approval_service.py)"]
    n8["ProfileMergeRefused (backend/app/services/profile_merge_service.py)"]
    n9["ReleaseRefusal (backend/app/services/release_service.py)"]
    n10["MissingCalendarYear (backend/app/services/scheduler_service.py)"]
    n11["RoutingConsistencyConflict (backend/app/services/task_routing_service.py)"]
    n12["TimeEntryVersionConflict (backend/app/services/time_entry_service.py)"]
    n13["lock_iterations (backend/app/commands.py)"]
    n14["lock_planning (backend/app/commands.py)"]
    n15["planning_input_reservation (backend/app/commands.py)"]
    n16["planning_conflict (backend/app/main.py)"]
    n17["backend/app/mcp_server.py"]
    n18["TaskUpdate.refuse_scheduler_dates (backend/app/schemas/task.py)"]
    n19["_owned_rows (backend/app/services/agent_deletion.py)"]
    n20["agent_deletion (backend/app/services/agent_deletion.py)"]
    n21["backend/app/services/agent_planning_service.py"]
    n22["AgentService.create_actor (backend/app/services/agent_service.py)"]
    n23["refuse_person_profile_link (backend/app/services/agent_service.py)"]
    n24["refuse_pm_work_execute (backend/app/services/agent_service.py)"]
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
    n15 --> n0
    n16 --> n0
    n17 --> n0
    n18 --> n0
    n19 --> n0
    n20 --> n0
    n21 --> n0
    n22 --> n0
    n23 --> n0
    n24 --> n0
    click n0 "../modules/commands.md"
    click n2 "../modules/agent_work_service.md"
    click n3 "../modules/delivery_merge_gate.md"
    click n4 "../modules/github_status_service.md"
    click n5 "../modules/import_review_service.md"
    click n6 "../modules/manual_provenance_service.md"
    click n7 "../modules/merge_approval_service.md"
    click n8 "../modules/profile_merge_service.md"
    click n9 "../modules/release_service.md"
    click n10 "../modules/scheduler_service.md"
    click n11 "../modules/task_routing_service.md"
    click n12 "../modules/time_entry_service.md"
    click n13 "../modules/commands.md"
    click n14 "../modules/commands.md"
    click n15 "../modules/commands.md"
    click n16 "../modules/app_main.md"
    click n17 "../modules/mcp_server.md"
    click n18 "../modules/schemas_task.md"
    click n19 "../modules/agent_deletion.md"
    click n20 "../modules/agent_deletion.md"
    click n21 "../modules/agent_planning_service.md"
    click n22 "../modules/agent_service.md"
    click n23 "../modules/agent_service.md"
    click n24 "../modules/agent_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [commands](../modules/commands.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RuntimeError` | — |
| Subclass | `AgentHeldWorkConflict` | [agent_work_service](../modules/agent_work_service.md) |
| Subclass | `DeliveryMergePending` | [delivery_merge_gate](../modules/delivery_merge_gate.md) |
| Subclass | `GitHubReadsDisabled` | [github_status_service](../modules/github_status_service.md) |
| Subclass | `ImportReviewRefused` | [import_review_service](../modules/import_review_service.md) |
| Subclass | `ProvenanceConflict` | [manual_provenance_service](../modules/manual_provenance_service.md) |
| Subclass | `MergeApprovalStale` | [merge_approval_service](../modules/merge_approval_service.md) |
| Subclass | `ProfileMergeRefused` | [profile_merge_service](../modules/profile_merge_service.md) |
| Subclass | `ReleaseRefusal` | [release_service](../modules/release_service.md) |
| Subclass | `MissingCalendarYear` | [scheduler_service](../modules/scheduler_service.md) |
| Subclass | `RoutingConsistencyConflict` | [task_routing_service](../modules/task_routing_service.md) |
| Subclass | `TimeEntryVersionConflict` | [time_entry_service](../modules/time_entry_service.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `lock_iterations` | call | [commands](../modules/commands.md) | 1 |
| `lock_planning` | call | [commands](../modules/commands.md) | 1 |
| `planning_input_reservation` | call | [commands](../modules/commands.md) | 4 |
| `planning_conflict` | type_reference | [app_main](../modules/app_main.md) | — |
| `mcp_server` | import | [mcp_server](../modules/mcp_server.md) | — |
| `TaskUpdate.refuse_scheduler_dates` | call | [schemas_task](../modules/schemas_task.md) | 1 |
| `_owned_rows` | call | [agent_deletion](../modules/agent_deletion.md) | 1 |
| `agent_deletion` | call | [agent_deletion](../modules/agent_deletion.md) | 1 |
| `agent_planning_service` | import | [agent_planning_service](../modules/agent_planning_service.md) | — |
| `AgentService.create_actor` | call | [agent_service](../modules/agent_service.md) | 1 |
| `refuse_person_profile_link` | call | [agent_service](../modules/agent_service.md) | 1 |
| `refuse_pm_work_execute` | call | [agent_service](../modules/agent_service.md) | 1 |

> References: showing 12 of 149 logical references; 137 omitted by the 12-row generated summary limit.
