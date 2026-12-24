# SupplierQuotaMeasurement

**Location:** `backend/app/schemas/supplier_quota.py:78`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

What the connected agent read from its harness usage display.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `unique_windows` | field | windows | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `windows` | `list[MeasuredWindow]` | `windows` | No | No | factory: `list` | max_length=10 | — | — |
| `observed_at` | `AwareDatetime` | `observed_at` | Yes | No | — | — | — | — |
| `session_limited_until` | `Optional[AwareDatetime]` | `session_limited_until` | No | Yes | `None` | — | — | — |
| `harness` | `Optional[HarnessKind]` | `harness` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `unique_windows` | `(value: list[MeasuredWindow]) -> list[MeasuredWindow]` | `@field_validator('windows')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaMeasurement (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["record_supplier_quota_measurement (backend/app/routers/supplier_accounts.py)"]
    n4["SupplierQuotaService.record_measurement (backend/app/services/supplier_quota_service.py)"]
    n5["backend/tests/test_supplier_cost_limits.py"]
    n6["test_a_measurement_in_flight_rechecks_the_link_and_state_under_the_lock (backend/tests/test_supplier_quota.py)"]
    n7["test_a_passed_reset_reads_as_reset_and_the_next_write_materializes_it (backend/tests/test_supplier_quota.py)"]
    n8["test_an_admin_confirms_an_automatic_assignment_in_place (backend/tests/test_supplier_quota.py)"]
    n9["test_measurement_validation_and_refusals (backend/tests/test_supplier_quota.py)"]
    n10["test_window_keys_and_session_limits_are_bounded (backend/tests/test_supplier_quota.py)"]
    n11["_measure (backend/tests/test_supplier_run_charges.py)"]
    n12["test_reset_between_observations_cannot_yield_a_rate (backend/tests/test_supplier_run_charges.py)"]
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
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/supplier_quota_service.md"
    click n5 "../modules/test_supplier_cost_limits.md"
    click n6 "../modules/test_supplier_quota.md"
    click n7 "../modules/test_supplier_quota.md"
    click n8 "../modules/test_supplier_quota.md"
    click n9 "../modules/test_supplier_quota.md"
    click n10 "../modules/test_supplier_quota.md"
    click n11 "../modules/test_supplier_run_charges.md"
    click n12 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 1 | `harness`, `observed_at`, `session_limited_until`, `windows` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `record_supplier_quota_measurement` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `SupplierQuotaService.record_measurement` | type_reference | [supplier_quota_service](../modules/supplier_quota_service.md) | — |
| `test_supplier_cost_limits` | import | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | — |
| `test_a_measurement_in_flight_rechecks_the_link_and_state_under_the_lock` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 2 |
| `test_a_passed_reset_reads_as_reset_and_the_next_write_materializes_it` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 2 |
| `test_an_admin_confirms_an_automatic_assignment_in_place` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 1 |
| `test_measurement_validation_and_refusals` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 5 |
| `test_window_keys_and_session_limits_are_bounded` | call | [test_supplier_quota](../modules/test_supplier_quota.md) | 3 |
| `_measure` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
| `test_reset_between_observations_cannot_yield_a_rate` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
