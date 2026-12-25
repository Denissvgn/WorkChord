# SetTaskModel

**Location:** `backend/app/schemas/task_model_choice.py:49`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_model_choice](../modules/schemas_task_model_choice.md)

## Description

_Auto-generated from `SetTaskModel` in `backend/app/schemas/task_model_choice.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_version` | `int` | `expected_version` | Yes | No | — | ge=1 | — | — |
| `actor_id` | `int` | `actor_id` | Yes | No | — | gt=0 | — | — |
| `binding_id` | `int` | `binding_id` | Yes | No | — | gt=0 | — | — |
| `revision` | `str` | `revision` | Yes | No | — | pattern='^[a-f0-9]{64}$' | — | — |
| `assignee_id` | `int` | `assignee_id` | Yes | No | — | gt=0 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SetTaskModel (backend/app/schemas/task_model_choice.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_server.py"]
    n3["choose_task_model (backend/app/routers/task_domain.py)"]
    n4["TaskModelChoiceService.options (backend/app/services/task_model_choice.py)"]
    n5["TaskModelChoiceService.save (backend/app/services/task_model_choice.py)"]
    n6["backend/tests/test_agent_skill_routing_guidance.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_task_model_choice.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/services_task_model_choice.md"
    click n5 "../modules/services_task_model_choice.md"
    click n6 "../modules/test_agent_skill_routing_guidance.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_model_choice](../modules/schemas_task_model_choice.md) | 0 | `actor_id`, `assignee_id`, `binding_id`, `expected_version`, `revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_server` | import | [mcp_server](../modules/mcp_server.md) | — |
| `choose_task_model` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `TaskModelChoiceService.options` | type_reference | [services_task_model_choice](../modules/services_task_model_choice.md) | — |
| `TaskModelChoiceService.save` | type_reference | [services_task_model_choice](../modules/services_task_model_choice.md) | — |
| `test_agent_skill_routing_guidance` | import | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) | — |
