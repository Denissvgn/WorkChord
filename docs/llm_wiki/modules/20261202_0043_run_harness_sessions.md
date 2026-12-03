# 20261202_0043_run_harness_sessions Module

**Path:** `backend/app/migrations/versions/20261202_0043_run_harness_sessions.py`

## Description

Keep the harness sessions a run declares after its first, in order.

A run's first declared session stays in ``agent_runs.harness_kind`` and
``harness_session_id``; existing runs keep it there unchanged. Rows for later
sessions name the run instead of an assignment.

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
