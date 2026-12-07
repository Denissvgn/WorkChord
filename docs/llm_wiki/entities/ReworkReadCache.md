# ReworkReadCache

**Location:** `backend/app/services/review_provenance.py:64`
**Kind:** Class
**Bases:** —
**Module:** [review_provenance](../modules/review_provenance.md)

**Decorators:** `@dataclass`

## Description

Ephemeral evidence for one queue/context request or one locked begin transaction.

Several assignments on one queue page can reuse the same team and binding observations. A new request reads current state again. Worker begin obtains a fresh locked proof, which it reuses only within that transaction.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `assignments` | `dict` | `field(default_factory=dict)` | — |
| `projects` | `dict` | `field(default_factory=dict)` | — |
| `teams` | `dict` | `field(default_factory=dict)` | — |
| `bindings` | `dict` | `field(default_factory=dict)` | — |
| `modes` | `dict` | `field(default_factory=dict)` | — |
| `retained_outputs` | `dict` | `field(default_factory=dict)` | — |
| `supplier_blockers` | `dict` | `field(default_factory=dict)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReworkReadCache (backend/app/services/review_provenance.py)"]
    n1["AgentService.get_pipeline (backend/app/services/agent_service.py)"]
    n2["AgentWorkService._start_blockers (backend/app/services/agent_work_service.py)"]
    n3["AgentWorkService._work_item (backend/app/services/agent_work_service.py)"]
    n4["AgentWorkService.begin (backend/app/services/agent_work_service.py)"]
    n5["AgentWorkService.get_work (backend/app/services/agent_work_service.py)"]
    n6["AgentWorkService.list_recovery_tasks (backend/app/services/agent_work_service.py)"]
    n7["AgentWorkService.recovery_signal (backend/app/services/agent_work_service.py)"]
    n8["AgentWorkService.review (backend/app/services/agent_work_service.py)"]
    n9["supervised_rework_evidence (backend/app/services/review_provenance.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/review_provenance.md"
    click n1 "../modules/agent_service.md"
    click n2 "../modules/agent_work_service.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/agent_work_service.md"
    click n7 "../modules/agent_work_service.md"
    click n8 "../modules/agent_work_service.md"
    click n9 "../modules/review_provenance.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [review_provenance](../modules/review_provenance.md) | 0 | `assignments`, `bindings`, `modes`, `projects`, `retained_outputs`, `supplier_blockers`, `teams` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentService.get_pipeline` | call | [agent_service](../modules/agent_service.md) | 1 |
| `AgentWorkService._start_blockers` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService._start_blockers` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService._work_item` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.begin` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.get_work` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.get_work` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.list_recovery_tasks` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.recovery_signal` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.review` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `supervised_rework_evidence` | call | [review_provenance](../modules/review_provenance.md) | 1 |
