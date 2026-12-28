# TargetedCheck

**Location:** `backend/app/cli/iteration_advisory.py:68`
**Kind:** Pydantic model
**Bases:** `_Written`
**Module:** [iteration_advisory](../modules/iteration_advisory.md)

## Description

_Auto-generated from `TargetedCheck` in `backend/app/cli/iteration_advisory.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `Text` | `id` | Yes | No | — | — | — | — |
| `command` | `Text` | `command` | Yes | No | — | — | — | — |
| `head` | `Revision` | `head` | Yes | No | — | — | — | — |
| `base_head` | `Revision` | `base_head` | Yes | No | — | — | — | — |
| `result` | `Literal['passed', 'failed']` | `result` | Yes | No | — | — | — | — |
| `observed` | `str` | `observed` | No | No | `''` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TargetedCheck (backend/app/cli/iteration_advisory.py)"]
    n1["_Written (backend/app/cli/iteration_advisory.py)"]
    n0 --> n1
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_advisory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_advisory](../modules/iteration_advisory.md) | 0 | `base_head`, `command`, `head`, `id`, `observed`, `result` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_Written` | [iteration_advisory](../modules/iteration_advisory.md) |
