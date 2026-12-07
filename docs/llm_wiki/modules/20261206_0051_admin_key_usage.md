# 20261206_0051_admin_key_usage Module

**Path:** `backend/app/migrations/versions/20261206_0051_admin_key_usage.py`

## Description

Record when the static admin key was last used and by what kind of client.

Both columns stay empty until the key is next used. The key value and the
full User-Agent are never stored: only the time and one of ``cli``,
``script``, ``browser`` or ``other``.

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
