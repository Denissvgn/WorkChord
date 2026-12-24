# AgentRetainedEstimate

**Location:** `backend/app/schemas/agent.py:1518`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Reviewed effort through delivery, separate from the original estimate.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `check_evidence` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_task_version` | `int` | `expected_task_version` | Yes | No | — | ge=1 | — | — |
| `run_id` | `int` | `run_id` | Yes | No | — | gt=0 | — | — |
| `kind` | `Literal['draft', 'local_commit']` | `kind` | Yes | No | — | — | — | — |
| `evidence_revision` | `str` | `evidence_revision` | Yes | No | — | pattern='^(?:[a-f0-9]{40}\|[a-f0-9]{64})$' | — | — |
| `remaining_hours` | `float` | `remaining_hours` | Yes | No | — | allow_inf_nan=False; gt=0; le=10000 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `check_evidence` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRetainedEstimate (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["AgentRetainedEstimateReceipt (backend/app/schemas/agent.py)"]
    n3["estimate_agent_retained_work (backend/app/mcp_agent_tools.py)"]
    n4["estimate_agent_retained_work_task (backend/app/routers/agent.py)"]
    n5["AgentWorkService.estimate_retained_work (backend/app/services/agent_work_service.py)"]
    n6["backend/app/services/retained_work.py"]
    n7["backend/tests/test_agent_skill_routing_guidance.py"]
    n8["_review (backend/tests/test_retained_estimate_revalidation.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/schemas_agent.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/retained_work.md"
    click n7 "../modules/test_agent_skill_routing_guidance.md"
    click n8 "../modules/test_retained_estimate_revalidation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 1 | `evidence_revision`, `expected_task_version`, `kind`, `remaining_hours`, `run_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `AgentRetainedEstimateReceipt` | [schemas_agent](../modules/schemas_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `estimate_agent_retained_work` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `estimate_agent_retained_work_task` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.estimate_retained_work` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `retained_work` | import | [retained_work](../modules/retained_work.md) | — |
| `test_agent_skill_routing_guidance` | import | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) | — |
| `_review` | call | [test_retained_estimate_revalidation](../modules/test_retained_estimate_revalidation.md) | 1 |
