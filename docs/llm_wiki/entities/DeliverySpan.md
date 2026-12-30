# DeliverySpan

**Location:** `backend/app/schemas/delivery_time.py:205`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

working + waiting only + unexplained is always the whole span.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `state` | `Literal['complete', 'open', 'unknown']` | `state` | Yes | No | — | — | — | — |
| `code` | `Optional[str]` | `code` | No | Yes | `None` | — | — | — |
| `started_at` | `Optional[datetime]` | `started_at` | Yes | Yes | — | — | — | — |
| `finished_at` | `Optional[datetime]` | `finished_at` | Yes | Yes | — | — | — | — |
| `seconds` | `Optional[int]` | `seconds` | Yes | Yes | — | — | — | — |
| `working_seconds` | `Optional[int]` | `working_seconds` | Yes | Yes | — | — | — | — |
| `waiting_only_seconds` | `Optional[int]` | `waiting_only_seconds` | Yes | Yes | — | — | — | — |
| `unexplained_seconds` | `Optional[int]` | `unexplained_seconds` | Yes | Yes | — | — | — | Time without any recorded fact. It is not called a wait. |
| `largest_unexplained_seconds` | `Optional[int]` | `largest_unexplained_seconds` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliverySpan (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 0 | `code`, `finished_at`, `largest_unexplained_seconds`, `seconds`, `started_at`, `state`, `unexplained_seconds`, `waiting_only_seconds`, `working_seconds` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
