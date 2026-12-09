# 20261208_0057_confirmed_privileged_scopes Module

**Path:** `backend/app/migrations/versions/20261208_0057_confirmed_privileged_scopes.py`

## Description

Remember the privileged extra scopes an operator confirmed keeping for each team member.

Additive only: one column with an empty-list default. Every existing member starts with no
confirmation, so the next plan asks about privileged extras its actor holds.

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
