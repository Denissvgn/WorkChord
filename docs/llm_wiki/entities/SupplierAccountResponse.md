# SupplierAccountResponse

**Location:** `backend/app/schemas/supplier_quota.py:202`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierAccountResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `key` | `str` | `key` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `provider` | `str` | `provider` | Yes | No | — | — | — | — |
| `harness` | `Optional[str]` | `harness` | Yes | Yes | — | — | — | — |
| `kind` | `Literal['subscription', 'api']` | `kind` | Yes | No | — | — | — | — |
| `quota_unit` | `Literal['percent', 'cost']` | `quota_unit` | Yes | No | — | — | — | — |
| `currency` | `Optional[str]` | `currency` | Yes | Yes | — | — | — | — |
| `billing_cycle_day` | `Optional[int]` | `billing_cycle_day` | Yes | Yes | — | — | — | — |
| `default_target_utilization_percent` | `Decimal` | `default_target_utilization_percent` | Yes | No | — | — | — | — |
| `default_run_percent` | `Decimal` | `default_run_percent` | Yes | No | — | — | — | — |
| `default_run_charge` | `Optional[Decimal]` | `default_run_charge` | Yes | Yes | — | — | — | — |
| `state` | `Literal['active', 'disabled']` | `state` | Yes | No | — | — | — | — |
| `created_by` | `Literal['auto', 'person']` | `created_by` | Yes | No | — | — | — | — |
| `revision` | `int` | `revision` | Yes | No | — | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `updated_at` | `datetime` | `updated_at` | Yes | No | — | — | — | — |
| `amounts_visible` | `bool` | `amounts_visible` | Yes | No | — | — | — | — |
| `flagged_runs` | `Optional[dict[str, int]]` | `flagged_runs` | No | Yes | `None` | — | — | — |
| `windows` | `list[SupplierWindowResponse]` | `windows` | Yes | No | — | — | — | — |
| `actors` | `list[SupplierActorSummary]` | `actors` | Yes | No | — | — | — | — |
| `min_reservation` | `Optional[Decimal]` | `min_reservation` | No | Yes | `None` | — | — | — |
| `cost_limits` | `Optional['SupplierCostLimits']` | `cost_limits` | No | Yes | `None` | — | — | — |
| `dispatch_holds` | `list['SupplierDispatchHoldResponse']` | `dispatch_holds` | No | No | factory: `list` | — | — | — |
| `limit_notices` | `list['SupplierLimitNoticeResponse']` | `limit_notices` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAccountResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["create_supplier_account (backend/app/routers/supplier_accounts.py)"]
    n4["get_supplier_account (backend/app/routers/supplier_accounts.py)"]
    n5["link_supplier_actor (backend/app/routers/supplier_accounts.py)"]
    n6["list_supplier_accounts (backend/app/routers/supplier_accounts.py)"]
    n7["merge_supplier_accounts (backend/app/routers/supplier_accounts.py)"]
    n8["record_supplier_correction (backend/app/routers/supplier_accounts.py)"]
    n9["record_supplier_observation (backend/app/routers/supplier_accounts.py)"]
    n10["remove_supplier_allocation (backend/app/routers/supplier_accounts.py)"]
    n11["set_supplier_allocation (backend/app/routers/supplier_accounts.py)"]
    n12["unlink_supplier_actor (backend/app/routers/supplier_accounts.py)"]
    n13["update_supplier_account (backend/app/routers/supplier_accounts.py)"]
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
    n13 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/supplier_accounts.md"
    click n5 "../modules/supplier_accounts.md"
    click n6 "../modules/supplier_accounts.md"
    click n7 "../modules/supplier_accounts.md"
    click n8 "../modules/supplier_accounts.md"
    click n9 "../modules/supplier_accounts.md"
    click n10 "../modules/supplier_accounts.md"
    click n11 "../modules/supplier_accounts.md"
    click n12 "../modules/supplier_accounts.md"
    click n13 "../modules/supplier_accounts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `actors`, `amounts_visible`, `billing_cycle_day`, `cost_limits`, `created_at`, `created_by`, `currency`, `default_run_charge`, `default_run_percent`, `default_target_utilization_percent`, `dispatch_holds`, `flagged_runs` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `create_supplier_account` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `get_supplier_account` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `link_supplier_actor` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `list_supplier_accounts` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `merge_supplier_accounts` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `record_supplier_correction` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `record_supplier_observation` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `remove_supplier_allocation` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `set_supplier_allocation` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `unlink_supplier_actor` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `update_supplier_account` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
