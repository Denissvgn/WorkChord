# SupplierActorLink

**Location:** `backend/app/schemas/supplier_quota.py:193`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierActorLink` in `backend/app/schemas/supplier_quota.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | ge=1 | — | — |
| `expected_account_id` | `Optional[int]` | `expected_account_id` | No | Yes | `None` | gt=0 | — | Require the actor's current account to match. An explicit null requires an unassigned actor. |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierActorLink (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["link_supplier_actor (backend/app/routers/supplier_accounts.py)"]
    n3["unlink_supplier_actor (backend/app/routers/supplier_accounts.py)"]
    n4["QuotaCoverageService.configure (backend/app/services/quota_coverage.py)"]
    n5["SupplierQuotaService.link_actor (backend/app/services/supplier_quota_service.py)"]
    n6["SupplierQuotaService.unlink_actor (backend/app/services/supplier_quota_service.py)"]
    n7["World.link (backend/tests/support/quota_world.py)"]
    n8["World.new_account (backend/tests/support/quota_world.py)"]
    n9["test_plan_changes_of_the_service_move_the_revision_a_task_reports (backend/tests/test_iteration_coordinator.py)"]
    n10["test_report_and_versioned_admin_repair (backend/tests/test_quota_coverage.py)"]
    n11["test_late_future_and_foreign_readings_allow_nothing (backend/tests/test_quota_observation.py)"]
    n12["test_two_adapters_share_one_reading_and_missing_exhausted_and_inapplicable_differ (backend/tests/test_quota_observation.py)"]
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
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/quota_coverage.md"
    click n5 "../modules/supplier_quota_service.md"
    click n6 "../modules/supplier_quota_service.md"
    click n7 "../modules/quota_world.md"
    click n8 "../modules/quota_world.md"
    click n9 "../modules/test_iteration_coordinator.md"
    click n10 "../modules/test_quota_coverage.md"
    click n11 "../modules/test_quota_observation.md"
    click n12 "../modules/test_quota_observation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `expected_account_id`, `expected_revision`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `link_supplier_actor` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `link_supplier_actor` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `unlink_supplier_actor` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `QuotaCoverageService.configure` | call | [quota_coverage](../modules/quota_coverage.md) | 1 |
| `SupplierQuotaService.link_actor` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `SupplierQuotaService.unlink_actor` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `World.link` | call | [quota_world](../modules/quota_world.md) | 1 |
| `World.new_account` | call | [quota_world](../modules/quota_world.md) | 1 |
| `test_plan_changes_of_the_service_move_the_revision_a_task_reports` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_report_and_versioned_admin_repair` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 1 |
| `test_late_future_and_foreign_readings_allow_nothing` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
| `test_two_adapters_share_one_reading_and_missing_exhausted_and_inapplicable_differ` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |

> References: showing 12 of 20 logical references; 8 omitted by the 12-row generated summary limit.
