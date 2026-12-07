# 20261206_0055_supplier_cost_limits Module

**Path:** `backend/app/migrations/versions/20261206_0055_supplier_cost_limits.py`

## Description

Keep per-agent cost allocations of API supplier accounts, weekly dispatch holds and limit notices.

Additive only: three new tables and one nullable account column. No existing row changes.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `op` |
| `sqlalchemy` | `sa` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_amount` | `()` | — | — |
| `upgrade` | `() -> None` | — | — |
| `downgrade` | `() -> None` | — | — |
