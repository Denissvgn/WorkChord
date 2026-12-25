# QuotaObservation

**Location:** `backend/app/schemas/supplier_quota.py:210`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

How far the recorded quota evidence can be trusted for a start. It holds no amounts.

Only ``current`` and ``not_applicable`` allow a start. ``current`` covers what
WorkChord recorded: it cannot know whether the provider shows a newer figure
(reason ``newer_reading_unknown``), so compare the live reading before dispatch.
A client that finds no observation treats it as not known.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `state` | `Literal['current', 'expired', 'reset', 'unavailable', 'exhausted', 'paused', 'not_applicable', 'restricted']` | `state` | Yes | No | — | — | — | — |
| `reason` | `Optional[str]` | `reason` | Yes | Yes | — | — | — | — |
| `confidence` | `Literal['measured', 'person', 'estimated', 'assumed', 'booked', 'none']` | `confidence` | Yes | No | — | — | — | — |
| `source` | `Optional[Literal['measured', 'person', 'estimated', 'window_reset']]` | `source` | Yes | Yes | — | — | — | — |
| `observed_at` | `Optional[datetime]` | `observed_at` | Yes | Yes | — | — | — | — |
| `age_seconds` | `Optional[int]` | `age_seconds` | Yes | Yes | — | — | — | — |
| `expires_at` | `Optional[datetime]` | `expires_at` | Yes | Yes | — | — | — | — |
| `resets_at` | `Optional[datetime]` | `resets_at` | Yes | Yes | — | — | — | — |
| `window_key` | `Optional[str]` | `window_key` | Yes | Yes | — | — | — | — |
| `revision` | `Optional[int]` | `revision` | Yes | Yes | — | — | — | — |
| `next_action` | `Literal['none', 'report_reading', 'wait_for_reset', 'wait_for_session', 'link_account', 'review_cost_limit']` | `next_action` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaObservation (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/task_model_choice.py"]
    n3["test_a_reader_without_quota_access_learns_no_reading_times (backend/tests/test_quota_observation.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/schemas_task_model_choice.md"
    click n3 "../modules/test_quota_observation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `age_seconds`, `confidence`, `expires_at`, `next_action`, `observed_at`, `reason`, `resets_at`, `revision`, `source`, `state`, `window_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `task_model_choice` | import | [schemas_task_model_choice](../modules/schemas_task_model_choice.md) | — |
| `test_a_reader_without_quota_access_learns_no_reading_times` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
