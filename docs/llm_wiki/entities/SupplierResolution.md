# SupplierResolution

**Location:** `backend/app/schemas/supplier_quota.py:398`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

Which account an actor or a catalog model draws on: set, none, or ambiguous.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `status` | `Literal['set', 'none', 'ambiguous']` | `status` | Yes | No | — | — | — | — |
| `reason` | `Optional[str]` | `reason` | Yes | Yes | — | — | — | — |
| `actor_id` | `Optional[int]` | `actor_id` | No | Yes | `None` | — | — | — |
| `catalog_key` | `Optional[str]` | `catalog_key` | No | Yes | `None` | — | — | — |
| `account_id` | `Optional[int]` | `account_id` | Yes | Yes | — | — | — | — |
| `account_key` | `Optional[str]` | `account_key` | Yes | Yes | — | — | — | — |
| `candidates` | `list[dict[str, Any]]` | `candidates` | No | No | factory: `list` | — | — | — |
| `session_limited_until` | `Optional[datetime]` | `session_limited_until` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierResolution (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["resolve_supplier_account (backend/app/routers/supplier_accounts.py)"]
    n3["backend/tests/support/quota_world.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/quota_world.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `account_key`, `actor_id`, `candidates`, `catalog_key`, `reason`, `session_limited_until`, `status` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `resolve_supplier_account` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
| `quota_world` | import | [quota_world](../modules/quota_world.md) | — |
