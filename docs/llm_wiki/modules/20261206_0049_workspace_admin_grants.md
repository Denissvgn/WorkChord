# 20261206_0049_workspace_admin_grants Module

**Path:** `backend/app/migrations/versions/20261206_0049_workspace_admin_grants.py`

## Description

Record who granted a workspace role and when.

A principal is a workspace admin while its workspace role is ``owner`` or
``operator``. Rows that existed before this revision keep both columns empty:
the role was granted before grants were tracked.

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
| `upgrade` | `()` | — | — |
| `downgrade` | `()` | — | — |
