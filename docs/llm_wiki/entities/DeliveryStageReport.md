# DeliveryStageReport

**Location:** `backend/app/schemas/delivery_time.py:70`
**Kind:** Pydantic model
**Bases:** `DeliveryStageKey`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

What one stage reports. Start and end may arrive in separate reports, in any order.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `within_the_calendar` | field | started_at, finished_at | after | — |
| `plain_link` | field | evidence_url | after | — |
| `consistent` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `stage` | `Literal['local_qualification', 'ci', 'main_checks', 'wait']` | `stage` | Yes | No | — | — | — | local_qualification: checks before the work was pushed or submitted. ci: checks of the pull request. main_checks: checks of its merge commit on the target branch, whatever that branch is called. wait: time spent waiting. |
| `run_id` | `Optional[int]` | `run_id` | No | Yes | `None` | ge=1 | — | The WorkChord attempt it belongs to, a run of this task. |
| `revision` | `Optional[str]` | `revision` | No | Yes | `None` | pattern='^([0-9a-f]{40}\|[0-9a-f]{64})$' | — | The full commit that was checked. Required except for a wait. |
| `started_at` | `Optional[ReportedTime]` | `started_at` | No | Yes | `None` | — | — | A text in ISO 8601 form with a zone, not a number. |
| `finished_at` | `Optional[ReportedTime]` | `finished_at` | No | Yes | `None` | — | — | As started_at. |
| `outcome` | `Optional[Literal['passed', 'failed', 'timed_out', 'cancelled']]` | `outcome` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[WaitReason]` | `reason` | No | Yes | `None` | — | — | Why the delivery waited. Required for a wait. |
| `evidence_url` | `Optional[str]` | `evidence_url` | No | Yes | `None` | max_length=1000 | — | Where the wait is recorded, without a query. Required for a wait. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `within_the_calendar` | `(value: Optional[datetime]) -> Optional[datetime]` | `@field_validator('started_at', 'finished_at')`, `@classmethod` | — |
| `plain_link` | `(value: Optional[str]) -> Optional[str]` | `@field_validator('evidence_url')`, `@classmethod` | — |
| `consistent` | `() -> 'DeliveryStageReport'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryStageReport (backend/app/schemas/delivery_time.py)"]
    n1["DeliveryStageKey (backend/app/schemas/delivery_time.py)"]
    n2["DeliveryStageReport.consistent (backend/app/schemas/delivery_time.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n1 "../modules/schemas_delivery_time.md"
    click n2 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 3 | `evidence_url`, `finished_at`, `outcome`, `reason`, `revision`, `run_id`, `stage`, `started_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `DeliveryStageKey` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `DeliveryStageReport.consistent` | type_reference | [schemas_delivery_time](../modules/schemas_delivery_time.md) | — |
