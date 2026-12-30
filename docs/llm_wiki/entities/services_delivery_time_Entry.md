# Entry

**Location:** `backend/app/services/delivery_time.py:35`
**Kind:** Class
**Bases:** —
**Module:** [services_delivery_time](../modules/services_delivery_time.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

One stage interval, moment or wait, with what it belongs to and who stated it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `stage` | `str` | *required* | — |
| `task_id` | `Optional[int]` | `None` | — |
| `state` | `str` | `'timed'` | — |
| `code` | `Optional[str]` | `None` | — |
| `reason` | `Optional[str]` | `None` | — |
| `started_at` | `Optional[datetime]` | `None` | — |
| `finished_at` | `Optional[datetime]` | `None` | — |
| `queued_at` | `Optional[datetime]` | `None` | — |
| `outcome` | `Optional[str]` | `None` | — |
| `pull_request` | `Optional[str]` | `None` | — |
| `attempt` | `Optional[int]` | `None` | — |
| `source` | `str` | `'workchord'` | — |
| `instance` | `Optional[str]` | `None` | — |
| `external_id` | `Optional[str]` | `None` | — |
| `name` | `Optional[str]` | `None` | — |
| `target` | `Optional[str]` | `None` | — |
| `revision` | `Optional[str]` | `None` | — |
| `run_id` | `Optional[int]` | `None` | — |
| `assignment_id` | `Optional[int]` | `None` | — |
| `workflow_run` | `Optional[int]` | `None` | — |
| `origin` | `str` | `'workchord'` | — |
| `evidence_url` | `Optional[str]` | `None` | — |
| `reported_by` | `Optional[dict[str, Any]]` | `None` | — |
| `received_at` | `Optional[datetime]` | `None` | — |
| `voided_by` | `Optional[dict[str, Any]]` | `None` | — |
| `voided_at` | `Optional[datetime]` | `None` | — |
| `superseded` | `bool` | `False` | — |
| `queue_stage` | `Optional[str]` | `None` | — |
| `alone_seconds` | `Optional[int]` | `None` | — |
| `rank` | `tuple` | `field(default=(), compare=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `interval` | `() -> Optional[Interval]` | `@property` | — |
| `queue` | `() -> Optional[Interval]` | `@property` | — |
| `seconds` | `() -> Optional[int]` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Entry (backend/app/services/delivery_time.py)"]
    n1["_waits (backend/app/services/delivery_time.py)"]
    n2["_work (backend/app/services/delivery_time.py)"]
    n3["largest (backend/app/services/delivery_time.py)"]
    n4["missing_stages (backend/app/services/delivery_time.py)"]
    n5["open_waits (backend/app/services/delivery_time.py)"]
    n6["queue_waits (backend/app/services/delivery_time.py)"]
    n7["rated_waits (backend/app/services/delivery_time.py)"]
    n8["run_entries (backend/app/services/delivery_time.py)"]
    n9["shared_once (backend/app/services/delivery_time.py)"]
    n10["span (backend/app/services/delivery_time.py)"]
    n11["stage_times (backend/app/services/delivery_time.py)"]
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
    click n0 "../modules/services_delivery_time.md"
    click n1 "../modules/services_delivery_time.md"
    click n2 "../modules/services_delivery_time.md"
    click n3 "../modules/services_delivery_time.md"
    click n4 "../modules/services_delivery_time.md"
    click n5 "../modules/services_delivery_time.md"
    click n6 "../modules/services_delivery_time.md"
    click n7 "../modules/services_delivery_time.md"
    click n8 "../modules/services_delivery_time.md"
    click n9 "../modules/services_delivery_time.md"
    click n10 "../modules/services_delivery_time.md"
    click n11 "../modules/services_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [services_delivery_time](../modules/services_delivery_time.md) | 3 | `alone_seconds`, `assignment_id`, `attempt`, `code`, `evidence_url`, `external_id`, `finished_at`, `instance`, `name`, `origin`, `outcome`, `pull_request` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_waits` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `_work` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `largest` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `missing_stages` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `open_waits` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `queue_waits` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `rated_waits` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `run_entries` | call | [services_delivery_time](../modules/services_delivery_time.md) | 3 |
| `run_entries` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `shared_once` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `span` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `stage_times` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |

> References: showing 12 of 24 logical references; 12 omitted by the 12-row generated summary limit.
