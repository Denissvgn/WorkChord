# AgentTeamRuntimeIdentityChangeAcknowledgement

**Location:** `backend/app/schemas/agent_team_setup.py:1065`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

An operator's acknowledgement that a member's runtime identity changed, which settles the change.

Both identities are named as the member's status shows them: the one that
held the seat before (``previous_instance_id``) and the one that
acknowledged since (``acknowledged_instance_id``, null when the new
runtime sent no identity). The command is refused unless both still match,
so an operator never settles a change they have not seen.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `topology_key` | `str \| None` | `topology_key` | No | Yes | `None` | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `previous_instance_id` | `str` | `previous_instance_id` | Yes | No | — | pattern=unknown (RUNTIME_INSTANCE_ID_PATTERN) | — | — |
| `acknowledged_instance_id` | `str \| None` | `acknowledged_instance_id` | Yes | Yes | — | pattern=unknown (RUNTIME_INSTANCE_ID_PATTERN) | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRuntimeIdentityChangeAcknowledgement (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["acknowledge_agent_team_runtime_identity_change (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService.acknowledge_runtime_identity_change (backend/app/services/agent_team_setup_service.py)"]
    n4["settle_request (backend/tests/test_agent_team_runtime_identity_settle.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/test_agent_team_runtime_identity_settle.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `acknowledged_instance_id`, `previous_instance_id`, `topology_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `acknowledge_agent_team_runtime_identity_change` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.acknowledge_runtime_identity_change` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `settle_request` | call | [test_agent_team_runtime_identity_settle](../modules/test_agent_team_runtime_identity_settle.md) | 1 |
| `settle_request` | type_reference | [test_agent_team_runtime_identity_settle](../modules/test_agent_team_runtime_identity_settle.md) | — |
