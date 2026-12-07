# 20261206_0052_supplier_accounts Module

**Path:** `backend/app/migrations/versions/20261206_0052_supplier_accounts.py`

## Description

Keep supplier accounts, their quota windows and window states, and an append-only quota ledger.

Additive only: new tables and nullable (or defaulted) agent actor columns. No
existing row changes; every agent stays day-based until it is linked to an
account.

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
