# 20261206_0056_iteration_model_targets Module

**Path:** `backend/app/migrations/versions/20261206_0056_iteration_model_targets.py`

## Description

Keep each iteration's planning target per catalog model and supplier account.

Additive only: one new table. No existing row changes; capacity rows keep every column.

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
| `upgrade` | `() -> None` | — | — |
| `downgrade` | `() -> None` | — | — |
