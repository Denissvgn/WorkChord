# QuotaUtilization

**Location:** `backend/app/schemas/supplier_quota.py:588`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

One supplier model's planned utilization in an iteration whose agent rows plan by quota.

``target_percent`` is the iteration's share of the account's projected quota for the model (100 when no
target is set); ``utilization_percent`` is how much of that share the scheduler fills. Available hours are
projected units × target × utilization ÷ weight. Planning readers see hours and percentages only: units of
API (money) accounts and the weight are null for them.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `account_id` | `int` | `account_id` | Yes | No | — | — | — | — |
| `account_key` | `str` | `account_key` | Yes | No | — | — | — | — |
| `account_name` | `str` | `account_name` | Yes | No | — | — | — | — |
| `account_kind` | `Literal['subscription', 'api']` | `account_kind` | Yes | No | — | — | — | — |
| `quota_unit` | `Literal['percent', 'cost']` | `quota_unit` | Yes | No | — | — | — | — |
| `currency` | `Optional[str]` | `currency` | No | Yes | `None` | — | — | — |
| `catalog_entry_id` | `int` | `catalog_entry_id` | Yes | No | — | — | — | — |
| `catalog_key` | `str` | `catalog_key` | Yes | No | — | — | — | — |
| `configured_model_alias` | `str \| None` | `configured_model_alias` | No | Yes | `None` | — | — | — |
| `effort` | `str \| None` | `effort` | No | Yes | `None` | — | — | — |
| `team_member_ids` | `list[int]` | `team_member_ids` | Yes | No | — | — | — | — |
| `status` | `Literal['available', 'unknown']` | `status` | Yes | No | — | — | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | — | — | — |
| `target_percent` | `Decimal` | `target_percent` | Yes | No | — | — | — | — |
| `target_source` | `Literal['iteration', 'default']` | `target_source` | Yes | No | — | — | — | — |
| `target_revision` | `Optional[int]` | `target_revision` | No | Yes | `None` | — | — | — |
| `utilization_percent` | `Decimal` | `utilization_percent` | Yes | No | — | — | — | — |
| `weight_per_hour` | `Optional[Decimal]` | `weight_per_hour` | No | Yes | `None` | — | — | — |
| `binding_window` | `Optional[str]` | `binding_window` | No | Yes | `None` | — | — | — |
| `projected_units` | `Optional[Decimal]` | `projected_units` | No | Yes | `None` | — | — | — |
| `allotment_units` | `Optional[Decimal]` | `allotment_units` | No | Yes | `None` | — | — | — |
| `capacity_hours` | `Optional[Decimal]` | `capacity_hours` | No | Yes | `None` | — | — | — |
| `available_units` | `Optional[Decimal]` | `available_units` | No | Yes | `None` | — | — | — |
| `available_hours` | `Optional[Decimal]` | `available_hours` | No | Yes | `None` | — | — | — |
| `planned_hours` | `Decimal` | `planned_hours` | Yes | No | — | — | — | — |
| `planned_units` | `Optional[Decimal]` | `planned_units` | No | Yes | `None` | — | — | — |
| `planned_percent` | `Optional[Decimal]` | `planned_percent` | No | Yes | `None` | — | — | — |
| `unknown_effort_task_count` | `int` | `unknown_effort_task_count` | No | No | `0` | — | — | — |
| `pace_hours` | `Decimal` | `pace_hours` | Yes | No | — | — | — | — |
| `limited_by` | `Optional[Literal['quota', 'pace']]` | `limited_by` | No | Yes | `None` | — | — | — |
| `observation` | `Optional[QuotaObservation]` | `observation` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaUtilization (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/gantt.py"]
    n3["backend/app/schemas/iteration.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/schemas_gantt.md"
    click n3 "../modules/schemas_iteration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `account_key`, `account_kind`, `account_name`, `allotment_units`, `available_hours`, `available_units`, `binding_window`, `capacity_hours`, `catalog_entry_id`, `catalog_key`, `configured_model_alias` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `gantt` | import | [schemas_gantt](../modules/schemas_gantt.md) | — |
| `iteration` | import | [schemas_iteration](../modules/schemas_iteration.md) | — |
