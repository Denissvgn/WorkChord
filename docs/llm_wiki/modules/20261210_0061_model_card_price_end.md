# 20261210_0061_model_card_price_end Module

**Path:** `backend/app/migrations/versions/20261210_0061_model_card_price_end.py`

## Description

Let a model card price state its last day.

Additive only: one nullable date column and a check that it does not fall before the
price's start date. Existing cards keep an open-ended price. Undated benchmarks and
domain titles live in the cards' JSON lists and need no column.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `op` |
| `json` | `json` |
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
| `_items` | `(value)` | — | — |
| `downgrade` | `() -> None` | — | — |
