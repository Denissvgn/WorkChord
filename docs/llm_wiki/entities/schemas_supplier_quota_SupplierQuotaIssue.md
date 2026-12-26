# SupplierQuotaIssue

**Location:** `backend/app/schemas/supplier_quota.py:657`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

A supplier quota planning finding.

``message`` is worded in the reader's (workspace) language; ``message_key`` and ``params`` carry the same
finding for a client that words it itself (raw numbers, ISO 8601 times). ``percent_base`` names what 100% of
``planned_units`` and ``available_units`` stands for: ``weekly_window`` (one weekly window of a subscription
account), or null when the amounts are money (API accounts). ``planned_percent`` is the planned amount as a
percentage of ``available_units``; ``target_percent`` is the model's share of the supplier's projected quota
and ``utilization_percent`` how much of that share the scheduler fills. Money is null for planning readers.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `profile_id` | `Optional[int]` | `profile_id` | No | Yes | `None` | — | — | — |
| `code` | `Literal['supplier_quota_overcommitted', 'supplier_quota_shared_overcommit', 'supplier_quota_drift', 'supplier_quota_unknown']` | `code` | Yes | No | — | — | — | — |
| `message_key` | `Literal['supplier_quota_overcommitted', 'supplier_quota_overcommitted_account', 'supplier_quota_shared_overcommit', 'supplier_quota_drift', 'supplier_quota_unknown']` | `message_key` | Yes | No | — | — | — | — |
| `params` | `dict[str, Any]` | `params` | No | No | factory: `dict` | — | — | — |
| `message` | `str` | `message` | Yes | No | — | — | — | — |
| `account_id` | `int` | `account_id` | Yes | No | — | — | — | — |
| `account_key` | `str` | `account_key` | Yes | No | — | — | — | — |
| `account_name` | `str` | `account_name` | Yes | No | — | — | — | — |
| `catalog_key` | `Optional[str]` | `catalog_key` | No | Yes | `None` | — | — | — |
| `quota_unit` | `Literal['percent', 'cost']` | `quota_unit` | Yes | No | — | — | — | — |
| `percent_base` | `Optional[Literal['weekly_window']]` | `percent_base` | No | Yes | `None` | — | — | — |
| `currency` | `Optional[str]` | `currency` | No | Yes | `None` | — | — | — |
| `team_member_ids` | `list[int]` | `team_member_ids` | No | No | factory: `list` | — | — | — |
| `planned_hours` | `Optional[float]` | `planned_hours` | No | Yes | `None` | — | — | — |
| `available_hours` | `Optional[float]` | `available_hours` | No | Yes | `None` | — | — | — |
| `planned_units` | `Optional[float]` | `planned_units` | No | Yes | `None` | — | — | — |
| `available_units` | `Optional[float]` | `available_units` | No | Yes | `None` | — | — | — |
| `planned_percent` | `Optional[float]` | `planned_percent` | No | Yes | `None` | — | — | — |
| `target_percent` | `Optional[float]` | `target_percent` | No | Yes | `None` | — | — | — |
| `utilization_percent` | `Optional[float]` | `utilization_percent` | No | Yes | `None` | — | — | — |
| `reason` | `Optional[str]` | `reason` | No | Yes | `None` | — | — | — |
| `window_key` | `Optional[str]` | `window_key` | No | Yes | `None` | — | — | — |
| `instance_starts_at` | `Optional[str]` | `instance_starts_at` | No | Yes | `None` | — | — | — |
| `instance_resets_at` | `Optional[str]` | `instance_resets_at` | No | Yes | `None` | — | — | — |
| `current_instance` | `Optional[bool]` | `current_instance` | No | Yes | `None` | — | — | — |
| `iterations` | `list[SupplierQuotaIssueIteration]` | `iterations` | No | No | factory: `list` | — | — | — |
| `hidden_iteration_count` | `int` | `hidden_iteration_count` | No | No | `0` | — | — | — |
| `tasks_at_risk` | `list[SupplierQuotaTaskAtRisk]` | `tasks_at_risk` | No | No | factory: `list` | — | — | — |
| `observed_at` | `datetime \| None` | `observed_at` | No | Yes | `None` | — | — | — |
| `observation_revision` | `int \| None` | `observation_revision` | No | Yes | `None` | — | — | — |
| `observation_stale` | `bool` | `observation_stale` | No | No | `True` | — | — | — |
| `observation` | `Optional[QuotaObservation]` | `observation` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaIssue (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/iteration.py"]
    n3["backend/tests/test_quota_drift_projection.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/schemas_iteration.md"
    click n3 "../modules/test_quota_drift_projection.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `account_key`, `account_name`, `available_hours`, `available_units`, `catalog_key`, `code`, `currency`, `current_instance`, `hidden_iteration_count`, `instance_resets_at`, `instance_starts_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iteration` | import | [schemas_iteration](../modules/schemas_iteration.md) | — |
| `test_quota_drift_projection` | import | [test_quota_drift_projection](../modules/test_quota_drift_projection.md) | — |
