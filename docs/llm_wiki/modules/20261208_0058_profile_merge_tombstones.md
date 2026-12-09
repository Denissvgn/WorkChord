# 20261208_0058_profile_merge_tombstones Module

**Path:** `backend/app/migrations/versions/20261208_0058_profile_merge_tombstones.py`

## Description

Let a merged profile stay as a tombstone that points to the profile it was merged into.

Additive only: two nullable columns. Every existing profile is live (nothing points
anywhere), so no row changes. SQLite adds the reference in place instead of rebuilding
the table, so the profile id sequence and every dependent row stay as they are. The
reference has no ON DELETE action: a profile cannot be deleted while a tombstone points to it,
and the check runs at the end of each statement, so deleting both together still works.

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
