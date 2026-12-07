# Amount

**Location:** `backend/app/models/supplier_quota.py:55`
**Kind:** Class
**Bases:** `TypeDecorator[Decimal]`
**Module:** [models_supplier_quota](../modules/models_supplier_quota.md)

## Description

An exact decimal amount (percent of a window or money), six decimal places.

PostgreSQL stores ``NUMERIC(18, 6)`` natively. SQLite has no decimal type, so
the value is bound as its canonical text and read back through its shortest
representation; amounts are bounded to 15 significant digits, which SQLite
keeps exactly.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `load_dialect_impl` | `(dialect: Dialect) -> Any` | — | — |
| `process_bind_param` | `(value: Any, dialect: Dialect) -> Any` | — | — |
| `process_result_value` | `(value: Any, _dialect: Dialect) -> Optional[Decimal]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Amount (backend/app/models/supplier_quota.py)"]
    n1["TypeDecorator[Decimal]"]
    n0 --> n1
    click n0 "../modules/models_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_supplier_quota](../modules/models_supplier_quota.md) | 3 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TypeDecorator[Decimal]` | — |
