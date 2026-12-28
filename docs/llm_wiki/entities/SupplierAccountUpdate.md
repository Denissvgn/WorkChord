# SupplierAccountUpdate

**Location:** `backend/app/schemas/supplier_quota.py:128`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierAccountUpdate` in `backend/app/schemas/supplier_quota.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `int` | `expected_revision` | Yes | No | — | ge=1 | — | — |
| `key` | `Optional[AccountKey]` | `key` | No | Yes | `None` | — | — | — |
| `name` | `Optional[str]` | `name` | No | Yes | `None` | max_length=255; min_length=1 | — | — |
| `harness` | `Optional[HarnessKind]` | `harness` | No | Yes | `None` | — | — | — |
| `state` | `Optional[Literal['active', 'disabled']]` | `state` | No | Yes | `None` | — | — | — |
| `billing_cycle_day` | `Optional[int]` | `billing_cycle_day` | No | Yes | `None` | ge=0; le=28 | — | 0 returns to the calendar month |
| `default_target_utilization_percent` | `Optional[Percent]` | `default_target_utilization_percent` | No | Yes | `None` | — | — | — |
| `default_run_percent` | `Optional[Percent]` | `default_run_percent` | No | Yes | `None` | — | — | — |
| `default_run_charge` | `Optional[Amount]` | `default_run_charge` | No | Yes | `None` | — | — | — |
| `min_reservation` | `Optional[Amount]` | `min_reservation` | No | Yes | `None` | — | — | API only; null returns to 1% of the total |
| `reason` | `Optional[Reason]` | `reason` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAccountUpdate (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["update_supplier_account (backend/app/routers/supplier_accounts.py)"]
    n3["SupplierQuotaService.update_account (backend/app/services/supplier_quota_service.py)"]
    n4["World.turn (backend/tests/support/quota_world.py)"]
    n5["test_report_and_versioned_admin_repair (backend/tests/test_quota_coverage.py)"]
    n6["backend/tests/test_supplier_quota.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_quota_service.md"
    click n4 "../modules/quota_world.md"
    click n5 "../modules/test_quota_coverage.md"
    click n6 "../modules/test_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `billing_cycle_day`, `default_run_charge`, `default_run_percent`, `default_target_utilization_percent`, `expected_revision`, `harness`, `key`, `min_reservation`, `name`, `reason`, `state` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `update_supplier_account` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierQuotaService.update_account` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `World.turn` | call | [quota_world](../modules/quota_world.md) | 1 |
| `test_report_and_versioned_admin_repair` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 1 |
| `test_supplier_quota` | import | [test_supplier_quota](../modules/test_supplier_quota.md) | — |
