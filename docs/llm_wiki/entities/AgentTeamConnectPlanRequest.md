# AgentTeamConnectPlanRequest

**Location:** `backend/app/schemas/agent_team_setup.py:1031`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

Review one connection against the saved topology.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_team_display_name` | field | team_display_name | after | — |
| `validate_additional_pm` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `topology_key` | `str` | `topology_key` | Yes | No | — | max_length=100; pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `expected_topology_revision` | `int` | `expected_topology_revision` | Yes | No | — | ge=0 | — | — |
| `member` | `AgentTeamMemberSpec` | `member` | Yes | No | — | — | — | — |
| `existing_actor_id` | `int \| None` | `existing_actor_id` | No | Yes | `None` | gt=0 | — | — |
| `additional_pm` | `bool` | `additional_pm` | No | No | `False` | — | — | — |
| `team_display_name` | `str \| None` | `team_display_name` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_team_display_name` | `(value: str \| None) -> str \| None` | `@field_validator('team_display_name')`, `@classmethod` | — |
| `validate_additional_pm` | `()` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamConnectPlanRequest (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["AgentTeamConnectApplyRequest (backend/app/schemas/agent_team_setup.py)"]
    n3["plan_agent_team_connection (backend/app/routers/agent.py)"]
    n4["AgentTeamSetupService._connection_manifest (backend/app/services/agent_team_setup_service.py)"]
    n5["AgentTeamSetupService._plan_connection (backend/app/services/agent_team_setup_service.py)"]
    n6["AgentTeamSetupService.plan_connection (backend/app/services/agent_team_setup_service.py)"]
    n7["test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor (backend/tests/test_agent_team_removal.py)"]
    n8["test_connect_existing_directory_identity_and_never_provision_from_a_roster (backend/tests/test_agent_team_setup.py)"]
    n9["test_connect_refuses_stored_payload_for_a_different_team (backend/tests/test_agent_team_setup.py)"]
    n10["test_additional_pm_dispatch_is_scoped_and_assignment_provenance_survives_transfer (backend/tests/test_pm_harnesses_and_ownership.py)"]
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
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/agent_team_setup.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/agent_team_setup_service.md"
    click n6 "../modules/agent_team_setup_service.md"
    click n7 "../modules/test_agent_team_removal.md"
    click n8 "../modules/test_agent_team_setup.md"
    click n9 "../modules/test_agent_team_setup.md"
    click n10 "../modules/test_pm_harnesses_and_ownership.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 2 | `additional_pm`, `existing_actor_id`, `expected_topology_revision`, `member`, `team_display_name`, `topology_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |
| Subclass | `AgentTeamConnectApplyRequest` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `plan_agent_team_connection` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService._connection_manifest` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._plan_connection` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.plan_connection` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor` | call | [test_agent_team_removal](../modules/test_agent_team_removal.md) | 1 |
| `test_connect_existing_directory_identity_and_never_provision_from_a_roster` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_connect_refuses_stored_payload_for_a_different_team` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_additional_pm_dispatch_is_scoped_and_assignment_provenance_survives_transfer` | call | [test_pm_harnesses_and_ownership](../modules/test_pm_harnesses_and_ownership.md) | 1 |
