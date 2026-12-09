# CodedRefusal

**Location:** `backend/app/schemas/task_domain.py:40`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_domain](../modules/schemas_task_domain.md)

## Description

A review or acceptance refused for one specific cause, with the catalogue's next step when it has one.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `code` | `str` | `code` | Yes | No | — | — | — | Stable refusal code. |
| `message` | `str` | `message` | Yes | No | — | — | — | Why the command was refused. |
| `next_step` | `RefusalNextStep \| None` | `next_step` | No | Yes | `None` | — | — | What may be done about it; absent when the code has none. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CodedRefusal (backend/app/schemas/task_domain.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_domain](../modules/schemas_task_domain.md) | 0 | `code`, `message`, `next_step` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
