# RequestPlan

**Location:** `backend/app/cli/iteration_advisory.py:77`
**Kind:** Pydantic model
**Bases:** `_Written`
**Module:** [iteration_advisory](../modules/iteration_advisory.md)

## Description

What the PM supplies: where the change may go, which contracts it touches, and what a reviewer needs.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `allowed_paths` | `list[Text]` | `allowed_paths` | Yes | No | — | — | — | — |
| `contracts` | `dict[str, Literal['changed', 'unchanged']]` | `contracts` | No | No | `{}` | — | — | — |
| `checks` | `list[TargetedCheck]` | `checks` | Yes | No | — | — | — | — |
| `required_tools` | `list[Text]` | `required_tools` | Yes | No | — | — | — | — |
| `required_skills` | `dict[str, int]` | `required_skills` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RequestPlan (backend/app/cli/iteration_advisory.py)"]
    n1["_Written (backend/app/cli/iteration_advisory.py)"]
    n0 --> n1
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_advisory.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_advisory](../modules/iteration_advisory.md) | 0 | `allowed_paths`, `checks`, `contracts`, `required_skills`, `required_tools` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_Written` | [iteration_advisory](../modules/iteration_advisory.md) |
