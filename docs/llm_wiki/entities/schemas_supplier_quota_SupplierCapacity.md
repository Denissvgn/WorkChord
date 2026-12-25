# SupplierCapacity

**Location:** `backend/app/schemas/supplier_quota.py:546`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

What a model, or an agent bound to it, can still take from its supplier account, with every input used.

``status`` is ``available`` when both the remaining quota and a weight are
known, ``learning`` while the model has no weight yet, and ``unknown`` when
there is no account or no measured quota; a missing input never reads as zero.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `status` | `Literal['available', 'learning', 'unknown']` | `status` | Yes | No | — | — | — | — |
| `reason` | `Optional[str]` | `reason` | Yes | Yes | — | — | — | — |
| `account_id` | `Optional[int]` | `account_id` | No | Yes | `None` | — | — | — |
| `account_key` | `Optional[str]` | `account_key` | No | Yes | `None` | — | — | — |
| `account_kind` | `Optional[Literal['subscription', 'api']]` | `account_kind` | No | Yes | `None` | — | — | — |
| `quota_unit` | `Optional[Literal['percent', 'cost']]` | `quota_unit` | No | Yes | `None` | — | — | — |
| `currency` | `Optional[str]` | `currency` | No | Yes | `None` | — | — | — |
| `account_revision` | `Optional[int]` | `account_revision` | No | Yes | `None` | — | — | — |
| `catalog_entry_id` | `Optional[int]` | `catalog_entry_id` | No | Yes | `None` | — | — | — |
| `catalog_key` | `Optional[str]` | `catalog_key` | No | Yes | `None` | — | — | — |
| `configured_model_alias` | `str \| None` | `configured_model_alias` | No | Yes | `None` | — | — | — |
| `effort` | `str \| None` | `effort` | No | Yes | `None` | — | — | — |
| `actor_id` | `Optional[int]` | `actor_id` | No | Yes | `None` | — | — | — |
| `share` | `Optional[Literal['pool', 'allocation']]` | `share` | No | Yes | `None` | — | — | — |
| `windows` | `list[SupplierCapacityWindow]` | `windows` | No | No | factory: `list` | — | — | — |
| `binding_window` | `Optional[str]` | `binding_window` | No | Yes | `None` | — | — | — |
| `account_remaining_units` | `Optional[Decimal]` | `account_remaining_units` | No | Yes | `None` | — | — | — |
| `allocation_remaining` | `Optional[Decimal]` | `allocation_remaining` | No | Yes | `None` | — | — | — |
| `available_units` | `Optional[Decimal]` | `available_units` | No | Yes | `None` | — | — | — |
| `limited_by` | `Optional[Literal['account']]` | `limited_by` | No | Yes | `None` | — | — | — |
| `weight` | `Optional[SupplierCapacityWeight]` | `weight` | No | Yes | `None` | — | — | — |
| `available_hours` | `Optional[Decimal]` | `available_hours` | No | Yes | `None` | — | — | — |
| `target_utilization_percent` | `Optional[Decimal]` | `target_utilization_percent` | No | Yes | `None` | — | — | — |
| `observation` | `Optional[QuotaObservation]` | `observation` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacity (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["read_supplier_capacity (backend/app/routers/supplier_accounts.py)"]
    n3["set_supplier_model (backend/app/routers/supplier_accounts.py)"]
    n4["backend/app/schemas/agent_routing.py"]
    n5["backend/app/services/agent_model_catalog_service.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/agent_routing.md"
    click n5 "../modules/agent_model_catalog_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `account_key`, `account_kind`, `account_remaining_units`, `account_revision`, `actor_id`, `allocation_remaining`, `available_hours`, `available_units`, `binding_window`, `catalog_entry_id`, `catalog_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `read_supplier_capacity` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `set_supplier_model` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `agent_routing` | import | [agent_routing](../modules/agent_routing.md) | — |
| `agent_model_catalog_service` | import | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
