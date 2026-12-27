# TaskBriefService

**Location:** `backend/app/services/task_brief_service.py:255`
**Kind:** Class
**Bases:** —
**Module:** [task_brief_service](../modules/task_brief_service.md)

## Description

_Auto-generated from `TaskBriefService` in `backend/app/services/task_brief_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `tasks` | `()` | `@property` | — |
| `apply_brief` | *(async)* `(task: Task, brief: TaskBrief, *, provenance = 'structured', enforce = True, resolve_routing = True) -> bool` | — | Apply one canonical representation under the task command's existing fence. |
| `_record_gate_change` | *(async)* `(task, payload, provenance)` | — | — |
| `restore_brief` | *(async)* `(task, snapshot)` | — | Keep restored legacy images inside an already adopted canonical boundary. |
| `write` | *(async)* `(task_id, data)` | `@atomic_command` | — |
| `conversion` | *(async)* `(task_id, data)` | — | — |
| `routing_check` | *(async)* `(task_id, assignee_id = None, *, use_current_assignee = True, routing = None)` | — | Check a routing for the task's current or a proposed assignee without changing anything. |
| `routing_conversion` | *(async)* `(task_id, data)` | — | Preview or apply moving routing that a brief carries as text into its structured routing. |
| `_locked` | *(async)* `(task_id, version)` | — | — |
| `write_progress` | *(async)* `(task_id: int, data: ProgressWrite, *, fenced_submission = False, candidate = None)` | `@atomic_command` | — |
| `require_review` | *(async)* `(task: Task, *, accepting: bool, merge_gate: bool = True, defer_prerequisites: bool = False, probe: str \| None = None)` | — | One independence and evidence boundary for human and assigned-agent review. |
| `record_review` | *(async)* `(task, *, reviewed_task_version, verdict, reason, evidence = '')` | — | — |
| `_acting_contributed` | *(async)* `(task) -> bool` | — | — |
| `_require_finished_leaf` | *(async)* `(task)` | — | Refuse an owner's acceptance of work that is not ready for one, with a step that works in its state. |
| `owner_acceptance_ground` | *(async)* `(task) -> str` | — | Why the caller may accept this task as owner, or the refusal with the step that works for them. |
| `owner_accept` | *(async)* `(task_id: int, data: OwnerAcceptanceWrite)` | — | Accept one resolved task as an owner override of review independence. |
| `_owner_accept` | *(async)* `(task_id, data, reason)` | `@atomic_command` | — |
| `review` | *(async)* `(task_id: int, data: TaskReviewWrite)` | — | Accept or reject resolved work; an accept waits on no merge hold here and is refused by one. |
| `held_acceptance_approver` | `() -> tuple[str, str \| None]` | — | Who records accepted, awaiting merge: the independent reviewer, or an operator with a recorded reason. |
| `require_held_acceptance` | *(async)* `(task: Task, *, defer_prerequisites: bool = False) -> tuple[str, str \| None]` | — | Every acceptance check except the delivery merge, for a person's or operator's accept on a merge hold. |
| `review_or_hold` | *(async)* `(task_id: int, data: TaskReviewWrite, *, hold_on_merge: bool = True)` | `@atomic_command` | Review resolved work; with ``hold_on_merge`` an accept on a merge hold records accepted, awaiting merge. |
| `record_closed_acceptance` | *(async)* `(task_id: int, data: ClosedAcceptanceWrite)` | — | Record an acceptance that was really given for work that is already closed. |
| `_record_closed_acceptance` | *(async)* `(task_id, data, reason, accountable)` | `@atomic_command` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskBriefService (backend/app/services/task_brief_service.py)"]
    n1["check_task_routing (backend/app/mcp_agent_tools.py)"]
    n2["convert_task_routing (backend/app/mcp_agent_tools.py)"]
    n3["write_task_brief (backend/app/mcp_agent_tools.py)"]
    n4["check_proposed_task_routing (backend/app/routers/task_domain.py)"]
    n5["check_task_routing (backend/app/routers/task_domain.py)"]
    n6["convert_task_brief (backend/app/routers/task_domain.py)"]
    n7["convert_task_routing (backend/app/routers/task_domain.py)"]
    n8["owner_accept_task (backend/app/routers/task_domain.py)"]
    n9["record_closed_acceptance (backend/app/routers/task_domain.py)"]
    n10["record_task_progress (backend/app/routers/task_domain.py)"]
    n11["review_task (backend/app/routers/task_domain.py)"]
    n12["write_task_brief (backend/app/routers/task_domain.py)"]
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
    click n0 "../modules/task_brief_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/routers_task_domain.md"
    click n5 "../modules/routers_task_domain.md"
    click n6 "../modules/routers_task_domain.md"
    click n7 "../modules/routers_task_domain.md"
    click n8 "../modules/routers_task_domain.md"
    click n9 "../modules/routers_task_domain.md"
    click n10 "../modules/routers_task_domain.md"
    click n11 "../modules/routers_task_domain.md"
    click n12 "../modules/routers_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_brief_service](../modules/task_brief_service.md) | 24 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `check_task_routing` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `convert_task_routing` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `write_task_brief` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `check_proposed_task_routing` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `check_task_routing` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `convert_task_brief` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `convert_task_routing` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `owner_accept_task` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `record_closed_acceptance` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `record_task_progress` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `review_task` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |
| `write_task_brief` | call | [routers_task_domain](../modules/routers_task_domain.md) | 1 |

> References: showing 12 of 69 logical references; 57 omitted by the 12-row generated summary limit.
