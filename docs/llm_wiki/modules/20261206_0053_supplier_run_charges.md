# 20261206_0053_supplier_run_charges Module

**Path:** `backend/app/migrations/versions/20261206_0053_supplier_run_charges.py`

## Description

Keep what each agent run charged to its supplier account, and the weight samples measured around runs.

Additive only: two new tables. No existing row changes.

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
