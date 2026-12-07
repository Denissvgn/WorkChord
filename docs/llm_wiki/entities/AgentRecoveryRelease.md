# AgentRecoveryRelease

**Location:** `backend/app/schemas/agent.py:1468`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

PM command to end stale execution ownership without giving the work to anyone.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_task_version` | `int` | `expected_task_version` | Yes | No | — | ge=1 | — | — |
| `expected_live_assignment_ids` | `list[int]` | `expected_live_assignment_ids` | Yes | No | — | max_length=20 | — | — |
| `expected_running_run_ids` | `list[int]` | `expected_running_run_ids` | Yes | No | — | max_length=20 | — | — |
| `expected_claim_generation` | `int` | `expected_claim_generation` | Yes | No | — | ge=0 | — | — |
| `reason` | `str` | `reason` | Yes | No | — | min_length=1; max_length=unknown (MAX_AGENT_TEXT_LENGTH) | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentRecoveryRelease (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["release_agent_recovery (backend/app/mcp_agent_tools.py)"]
    n3["release_agent_recovery_task (backend/app/routers/agent.py)"]
    n4["AgentWorkService.release_recovery (backend/app/services/agent_work_service.py)"]
    n5["backend/tests/test_agent_skill_routing_guidance.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/test_agent_skill_routing_guidance.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `expected_claim_generation`, `expected_live_assignment_ids`, `expected_running_run_ids`, `expected_task_version`, `reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `release_agent_recovery` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `release_agent_recovery_task` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.release_recovery` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `test_agent_skill_routing_guidance` | import | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) | — |
