# AgentHarnessSession

**Location:** `backend/app/schemas/agent.py:465`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

A runtime's own session identifier, as the runtime supplied it: ``{kind, session_id}``.

The actor's declaration; WorkChord checks the shape and does not verify it.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_identity` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `kind` | `str` | `kind` | Yes | No | — | — | — | — |
| `session_id` | `str` | `session_id` | Yes | No | — | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_identity` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentHarnessSession (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["declare_my_review_harness_session (backend/app/routers/agent.py)"]
    n4["declare_my_run_harness_session (backend/app/routers/agent.py)"]
    n5["AgentService.declare_run_harness_session (backend/app/services/agent_service.py)"]
    n6["AgentWorkService.assignment_harness_sessions (backend/app/services/agent_work_service.py)"]
    n7["AgentWorkService.assignment_response (backend/app/services/agent_work_service.py)"]
    n8["AgentWorkService.declare_review_harness_session (backend/app/services/agent_work_service.py)"]
    n9["backend/tests/test_agent_skill_routing_guidance.py"]
    n10["test_a_session_declared_after_begin_takes_the_same_shape (backend/tests/test_harness_session_metadata.py)"]
    n11["backend/tests/test_review_harness_sessions.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/agent_service.md"
    click n6 "../modules/agent_work_service.md"
    click n7 "../modules/agent_work_service.md"
    click n8 "../modules/agent_work_service.md"
    click n9 "../modules/test_agent_skill_routing_guidance.md"
    click n10 "../modules/test_harness_session_metadata.md"
    click n11 "../modules/test_review_harness_sessions.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 1 | `kind`, `session_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `declare_my_review_harness_session` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `declare_my_run_harness_session` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentService.declare_run_harness_session` | type_reference | [agent_service](../modules/agent_service.md) | — |
| `AgentWorkService.assignment_harness_sessions` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.assignment_response` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `AgentWorkService.declare_review_harness_session` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `test_agent_skill_routing_guidance` | import | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) | — |
| `test_a_session_declared_after_begin_takes_the_same_shape` | call | [test_harness_session_metadata](../modules/test_harness_session_metadata.md) | 1 |
| `test_review_harness_sessions` | import | [test_review_harness_sessions](../modules/test_review_harness_sessions.md) | — |
