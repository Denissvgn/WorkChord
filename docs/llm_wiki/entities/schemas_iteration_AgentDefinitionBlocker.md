# AgentDefinitionBlocker

**Location:** `backend/app/schemas/iteration.py:174`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

A planned, agent-assigned task that does not pass the agent definition check.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `task_title` | `str` | `task_title` | Yes | No | — | — | — | — |
| `criteria` | `list[AgentDefinitionCriterion]` | `criteria` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentDefinitionBlocker (backend/app/schemas/iteration.py)"]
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
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `criteria`, `task_id`, `task_title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent_definition_gaps` | call | [agent_definition_gaps](../modules/agent_definition_gaps.md) | 1 |
| `agent_definition_gaps` | type_reference | [agent_definition_gaps](../modules/agent_definition_gaps.md) | — |
