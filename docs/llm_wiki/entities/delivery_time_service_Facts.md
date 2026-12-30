# Facts

**Location:** `backend/app/services/delivery_time_service.py:139`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_service](../modules/delivery_time_service.md)

**Decorators:** `@dataclass`

## Description

The stored facts of one task that its times are computed from.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `task` | `Task` | *required* | — |
| `recorded` | `Recorded` | `field(default_factory=Recorded)` | — |
| `events` | `list` | `field(default_factory=list)` | — |
| `runs` | `list[AgentRun]` | `field(default_factory=list)` | — |
| `assignments` | `list[AgentTaskAssignment]` | `field(default_factory=list)` | — |
| `reviews` | `list[TaskReviewRecord]` | `field(default_factory=list)` | — |
| `approvals` | `list[TaskMergeApproval]` | `field(default_factory=list)` | — |
| `statuses` | `list[TaskStatusLog]` | `field(default_factory=list)` | — |
| `postponements` | `list[TaskPostponement]` | `field(default_factory=list)` | — |
| `links` | `list[ExternalLink]` | `field(default_factory=list)` | — |
| `deployments` | `list` | `field(default_factory=list)` | — |
| `evidence` | `Any` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `execution_runs` | `() -> list[AgentRun]` | `@cached_property` | — |
| `submissions` | `() -> list[tuple[datetime, AgentRun]]` | `@cached_property` | — |
| `verdicts` | `() -> dict[int, Verdict]` | `@cached_property` | The first verdict or approval of each review assignment. |
| `review_assignments` | `() -> list[AgentTaskAssignment]` | `@cached_property` | A canceled assignment without a verdict reviewed nothing. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Facts (backend/app/services/delivery_time_service.py)"]
    n1["_deployment (backend/app/services/delivery_time_service.py)"]
    n2["_merges (backend/app/services/delivery_time_service.py)"]
    n3["_preparation (backend/app/services/delivery_time_service.py)"]
    n4["_reported (backend/app/services/delivery_time_service.py)"]
    n5["_reviews (backend/app/services/delivery_time_service.py)"]
    n6["_waits (backend/app/services/delivery_time_service.py)"]
    n7["DeliveryTimeService._times (backend/app/services/delivery_time_service.py)"]
    n8["task_time (backend/app/services/delivery_time_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/delivery_time_service.md"
    click n1 "../modules/delivery_time_service.md"
    click n2 "../modules/delivery_time_service.md"
    click n3 "../modules/delivery_time_service.md"
    click n4 "../modules/delivery_time_service.md"
    click n5 "../modules/delivery_time_service.md"
    click n6 "../modules/delivery_time_service.md"
    click n7 "../modules/delivery_time_service.md"
    click n8 "../modules/delivery_time_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_service](../modules/delivery_time_service.md) | 4 | `approvals`, `assignments`, `deployments`, `events`, `evidence`, `links`, `postponements`, `recorded`, `reviews`, `runs`, `statuses`, `task` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_deployment` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `_merges` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `_preparation` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `_reported` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `_reviews` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `_waits` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `DeliveryTimeService._times` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
| `task_time` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
