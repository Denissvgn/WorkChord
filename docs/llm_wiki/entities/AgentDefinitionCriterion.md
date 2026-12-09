# AgentDefinitionCriterion

**Location:** `backend/app/schemas/iteration.py:171`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

One failed definition criterion, worded as the task's own readiness states it.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `key` | `str` | `key` | Yes | No | — | — | — | — |
| `label` | `str` | `label` | Yes | No | — | — | — | — |
| `reason` | `str` | `reason` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentDefinitionCriterion (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["agent_definition_gaps (backend/app/services/agent_definition_gaps.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/agent_definition_gaps.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `key`, `label`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent_definition_gaps` | call | [agent_definition_gaps](../modules/agent_definition_gaps.md) | 1 |
