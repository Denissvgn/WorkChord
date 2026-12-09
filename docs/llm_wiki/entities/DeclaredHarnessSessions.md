# _DeclaredHarnessSessions

**Location:** `backend/app/schemas/agent.py:486`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

``harness`` is the first declared session and ``harness_sessions`` all of them, in order.

Assignment and run reads always carry both (``harness`` is null before any
declaration). A response that did not read the declarations omits both
rather than reporting none.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `harness` | `AgentHarnessSession \| None` | `harness` | No | Yes | `None` | — | — | — |
| `harness_sessions` | `list[AgentHarnessSession] \| None` | `harness_sessions` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `_omit_unread_harness_sessions` | `(handler)` | `@model_serializer(mode='wrap')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_DeclaredHarnessSessions (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["AgentAssignmentReadItem (backend/app/schemas/agent.py)"]
    n3["AgentRunResponse (backend/app/schemas/agent.py)"]
    n4["AgentTaskAssignmentResponse (backend/app/schemas/agent.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/schemas_agent.md"
    click n3 "../modules/schemas_agent.md"
    click n4 "../modules/schemas_agent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 1 | `harness`, `harness_sessions` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `AgentAssignmentReadItem` | [schemas_agent](../modules/schemas_agent.md) |
| Subclass | `AgentRunResponse` | [schemas_agent](../modules/schemas_agent.md) |
| Subclass | `AgentTaskAssignmentResponse` | [schemas_agent](../modules/schemas_agent.md) |
