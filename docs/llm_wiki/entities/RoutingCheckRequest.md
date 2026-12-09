# RoutingCheckRequest

**Location:** `backend/app/schemas/task_routing.py:103`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [task_routing](../modules/task_routing.md)

## Description

A routing and an assignee to check together, without saving either.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `assignee_id` | `int \| None` | `assignee_id` | No | Yes | `None` | ge=1 | — | A proposed assignee row; the current assignee when omitted. |
| `routing` | `TaskRouting \| None` | `routing` | No | Yes | `None` | — | — | A proposed routing, resolved against the model catalog; the stored routing when omitted. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RoutingCheckRequest (backend/app/schemas/task_routing.py)"]
    n1["BaseModel"]
    n2["check_proposed_task_routing (backend/app/routers/task_domain.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/task_routing.md"
    click n2 "../modules/routers_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_routing](../modules/task_routing.md) | 0 | `assignee_id`, `routing` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `check_proposed_task_routing` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
