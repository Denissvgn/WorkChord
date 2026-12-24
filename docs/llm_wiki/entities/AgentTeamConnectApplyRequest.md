# AgentTeamConnectApplyRequest

**Location:** `backend/app/schemas/agent_team_setup.py:1055`
**Kind:** Pydantic model
**Bases:** `AgentTeamConnectPlanRequest`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

Confirm the one action returned by Connect.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `plan_digest` | `str` | `plan_digest` | Yes | No | — | pattern=unknown (SHA256_PATTERN) | — | — |
| `confirmed_action_id` | `str` | `confirmed_action_id` | Yes | No | — | max_length=128; pattern=unknown (ACTION_ID_PATTERN) | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamConnectApplyRequest (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamConnectPlanRequest (backend/app/schemas/agent_team_setup.py)"]
    n2["apply_agent_team_connection (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService.apply_connection (backend/app/services/agent_team_setup_service.py)"]
    n4["test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor (backend/tests/test_agent_team_removal.py)"]
    n5["test_connect_existing_directory_identity_and_never_provision_from_a_roster (backend/tests/test_agent_team_setup.py)"]
    n6["test_additional_pm_dispatch_is_scoped_and_assignment_provenance_survives_transfer (backend/tests/test_pm_harnesses_and_ownership.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/test_agent_team_removal.md"
    click n5 "../modules/test_agent_team_setup.md"
    click n6 "../modules/test_pm_harnesses_and_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `confirmed_action_id`, `plan_digest` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamConnectPlanRequest` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `apply_agent_team_connection` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.apply_connection` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor` | call | [test_agent_team_removal](../modules/test_agent_team_removal.md) | 1 |
| `test_connect_existing_directory_identity_and_never_provision_from_a_roster` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_additional_pm_dispatch_is_scoped_and_assignment_provenance_survives_transfer` | call | [test_pm_harnesses_and_ownership](../modules/test_pm_harnesses_and_ownership.md) | 1 |
