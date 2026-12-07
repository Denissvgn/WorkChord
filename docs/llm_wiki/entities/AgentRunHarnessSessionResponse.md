# AgentRunHarnessSessionResponse

**Location:** `backend/app/schemas/agent.py:1330`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

The sessions declared for one run, after a declaration.

``harness`` is the first declared session, ``harness_sessions`` all of them
in order. ``recorded`` is false when the pair was already declared; the
order is unchanged.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `run_id` | `int` | `run_id` | Yes | No | — | — | — | — |
| `task_id` | `int \| None` | `task_id` | No | Yes | `None` | — | — | — |
| `recorded` | `bool` | `recorded` | Yes | No | — | — | — | — |
| `harness` | `AgentHarnessSession` | `harness` | Yes | No | — | — | — | — |
| `harness_sessions` | `list[AgentHarnessSession]` | `harness_sessions` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRunHarnessSessionResponse (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["declare_my_run_harness_session (backend/app/routers/agent.py)"]
    n3["AgentService.declare_run_harness_session (backend/app/services/agent_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `harness`, `harness_sessions`, `recorded`, `run_id`, `task_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `declare_my_run_harness_session` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentService.declare_run_harness_session` | call | [agent_service](../modules/agent_service.md) | 1 |
| `AgentService.declare_run_harness_session` | type_reference | [agent_service](../modules/agent_service.md) | — |
