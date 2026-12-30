# DeliveryTimeEntry

**Location:** `backend/app/schemas/delivery_time.py:149`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

One interval, moment or wait. A field that does not apply is null.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `stage` | `str` | `stage` | Yes | No | — | — | — | — |
| `state` | `Literal['timed', 'unfinished', 'unknown', 'released', 'voided', 'moment']` | `state` | Yes | No | — | — | — | timed: counted. unfinished: no recorded end. unknown: its times cannot be used, see code. released: a run that recovery ended, so nobody knows when work stopped. voided: withdrawn by an editor. moment: an instant. |
| `code` | `Optional[str]` | `code` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | — | — | — |
| `started_at` | `Optional[datetime]` | `started_at` | No | Yes | `None` | — | — | — |
| `finished_at` | `Optional[datetime]` | `finished_at` | No | Yes | `None` | — | — | — |
| `queued_at` | `Optional[datetime]` | `queued_at` | No | Yes | `None` | — | — | — |
| `seconds` | `Optional[int]` | `seconds` | No | Yes | `None` | — | — | — |
| `alone_seconds` | `Optional[int]` | `alone_seconds` | No | Yes | `None` | — | — | For a wait: the part during which no stage ran. |
| `outcome` | `Optional[str]` | `outcome` | No | Yes | `None` | — | — | — |
| `pull_request` | `Optional[str]` | `pull_request` | No | Yes | `None` | — | — | — |
| `attempt` | `Optional[int]` | `attempt` | No | Yes | `None` | — | — | — |
| `source` | `str` | `source` | Yes | No | — | — | — | — |
| `instance` | `Optional[str]` | `instance` | No | Yes | `None` | — | — | — |
| `external_id` | `Optional[str]` | `external_id` | No | Yes | `None` | — | — | — |
| `name` | `Optional[str]` | `name` | No | Yes | `None` | — | — | — |
| `target` | `Optional[str]` | `target` | No | Yes | `None` | — | — | — |
| `revision` | `Optional[str]` | `revision` | No | Yes | `None` | — | — | — |
| `run_id` | `Optional[int]` | `run_id` | No | Yes | `None` | — | — | The WorkChord attempt. |
| `assignment_id` | `Optional[int]` | `assignment_id` | No | Yes | `None` | — | — | — |
| `workflow_run` | `Optional[int]` | `workflow_run` | No | Yes | `None` | — | — | The GitHub workflow run of the job. |
| `superseded` | `bool` | `superseded` | No | No | `False` | — | — | — |
| `origin` | `Literal['workchord', 'github', 'reported']` | `origin` | Yes | No | — | — | — | — |
| `evidence_url` | `Optional[str]` | `evidence_url` | No | Yes | `None` | — | — | — |
| `reported_by` | `Optional[DeliveryParty]` | `reported_by` | No | Yes | `None` | — | — | — |
| `received_at` | `Optional[datetime]` | `received_at` | No | Yes | `None` | — | — | — |
| `voided_by` | `Optional[DeliveryParty]` | `voided_by` | No | Yes | `None` | — | — | — |
| `voided_at` | `Optional[datetime]` | `voided_at` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryTimeEntry (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["entry_response (backend/app/schemas/delivery_time.py)"]
    n3["backend/tests/test_delivery_time_routes.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n2 "../modules/schemas_delivery_time.md"
    click n3 "../modules/test_delivery_time_routes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `alone_seconds`, `assignment_id`, `attempt`, `code`, `evidence_url`, `external_id`, `finished_at`, `instance`, `name`, `origin`, `outcome`, `pull_request` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `entry_response` | type_reference | [schemas_delivery_time](../modules/schemas_delivery_time.md) | — |
| `test_delivery_time_routes` | import | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) | — |
