# SupplierCapacityRead

**Location:** `backend/app/schemas/supplier_quota.py:471`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierCapacityRead` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `computed_at` | `datetime` | `computed_at` | Yes | No | — | — | — | — |
| `models` | `list[SupplierCapacity]` | `models` | Yes | No | — | — | — | — |
| `agents` | `list[SupplierCapacity]` | `agents` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacityRead (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["read_supplier_capacity (backend/app/routers/supplier_accounts.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/supplier_accounts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `agents`, `computed_at`, `models` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `read_supplier_capacity` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
