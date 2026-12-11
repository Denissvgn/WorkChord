# SupplierMeasurementResponse

**Location:** `backend/app/schemas/supplier_quota.py:317`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierMeasurementResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | — |
| `quota_recorded` | `bool` | `quota_recorded` | Yes | No | — | — | — | — |
| `reason` | `Optional[str]` | `reason` | Yes | Yes | — | — | — | — |
| `next_step` | `Optional[RefusalNextStep]` | `next_step` | No | Yes | `None` | — | — | — |
| `account_created` | `bool` | `account_created` | Yes | No | — | — | — | — |
| `account` | `Optional[SupplierAccountResponse]` | `account` | Yes | Yes | — | — | — | — |
| `session_limited_until` | `Optional[datetime]` | `session_limited_until` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierMeasurementResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["record_supplier_quota_measurement (backend/app/routers/supplier_accounts.py)"]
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
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account`, `account_created`, `actor_id`, `next_step`, `quota_recorded`, `reason`, `session_limited_until` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `record_supplier_quota_measurement` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
