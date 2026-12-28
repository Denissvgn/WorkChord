# AdvisoryFinding

**Location:** `backend/app/cli/iteration_advisory.py:92`
**Kind:** Pydantic model
**Bases:** `_Written`
**Module:** [iteration_advisory](../modules/iteration_advisory.md)

## Description

_Auto-generated from `AdvisoryFinding` in `backend/app/cli/iteration_advisory.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `Annotated[str, Field(pattern='^[A-Za-z0-9_-]{1,40}$')]` | `id` | Yes | No | — | pattern='^[A-Za-z0-9_-]{1,40}$' | — | — |
| `kind` | `Literal['blocking', 'question', 'optional']` | `kind` | Yes | No | — | — | — | — |
| `criterion` | `CriterionReference` | `criterion` | Yes | No | — | — | — | — |
| `statement` | `Text` | `statement` | Yes | No | — | — | — | — |
| `reproduction` | `Text` | `reproduction` | Yes | No | — | — | — | — |
| `expected` | `Text` | `expected` | Yes | No | — | — | — | — |
| `observed` | `Text` | `observed` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AdvisoryFinding (backend/app/cli/iteration_advisory.py)"]
    n1["_Written (backend/app/cli/iteration_advisory.py)"]
    n0 --> n1
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_advisory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_advisory](../modules/iteration_advisory.md) | 0 | `criterion`, `expected`, `id`, `kind`, `observed`, `reproduction`, `statement` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_Written` | [iteration_advisory](../modules/iteration_advisory.md) |
