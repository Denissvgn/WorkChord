# AgentTeamRuntimeIdentityChangeReceipt

**Location:** `backend/app/schemas/agent_team_setup.py:1070`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamRuntimeIdentityChangeReceipt` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `schema_version` | `Literal['agent-team-runtime-identity-change-receipt-v1']` | `schema_version` | No | No | `'agent-team-runtime-identity-change-receipt-v1'` | — | — | — |
| `topology_key` | `str` | `topology_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `actor_key` | `str` | `actor_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `actor_id` | `int \| None` | `actor_id` | No | Yes | `None` | ge=1 | — | — |
| `previous_instance_id` | `str` | `previous_instance_id` | Yes | No | — | pattern=unknown (RUNTIME_INSTANCE_ID_PATTERN) | — | — |
| `acknowledged_instance_id` | `str \| None` | `acknowledged_instance_id` | No | Yes | `None` | pattern=unknown (RUNTIME_INSTANCE_ID_PATTERN) | — | — |
| `changed_at` | `datetime` | `changed_at` | Yes | No | — | — | — | — |
| `settled_at` | `datetime` | `settled_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRuntimeIdentityChangeReceipt (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["acknowledge_agent_team_runtime_identity_change (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService.acknowledge_runtime_identity_change (backend/app/services/agent_team_setup_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `acknowledged_instance_id`, `actor_id`, `actor_key`, `changed_at`, `previous_instance_id`, `schema_version`, `settled_at`, `topology_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `acknowledge_agent_team_runtime_identity_change` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.acknowledge_runtime_identity_change` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.acknowledge_runtime_identity_change` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
