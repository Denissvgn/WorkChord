# AgentTeamRuntimeHandoff

**Location:** `backend/app/schemas/agent_team_setup.py:1209`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamRuntimeHandoff` in `backend/app/schemas/agent_team_setup.py`._

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_handoff` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `schema_version` | `Literal['agent-team-runtime-handoff-v1']` | `schema_version` | No | No | `AGENT_TEAM_HANDOFF_SCHEMA_VERSION` | — | — | — |
| `topology_key` | `str` | `topology_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `topology_revision` | `int` | `topology_revision` | Yes | No | — | ge=1 | — | — |
| `actor_key` | `str` | `actor_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `actor_id` | `int` | `actor_id` | Yes | No | — | ge=1 | — | — |
| `previous_acknowledgement_digest` | `str \| None` | `previous_acknowledgement_digest` | No | Yes | `None` | pattern=unknown (SHA256_PATTERN) | — | — |
| `role` | `Literal['pm', 'worker', 'verifier']` | `role` | Yes | No | — | — | — | — |
| `server_url` | `str` | `server_url` | Yes | No | — | — | — | — |
| `network_access` | `NetworkAccess` | `network_access` | Yes | No | — | — | — | — |
| `required_server_features` | `tuple[str, ...]` | `required_server_features` | Yes | No | — | — | — | — |
| `skill_package` | `AgentTeamSkillPackage` | `skill_package` | Yes | No | — | — | — | — |
| `profile_key` | `str` | `profile_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `profile_revision` | `str` | `profile_revision` | Yes | No | — | — | — | — |
| `model_binding_revisions` | `dict[str, int]` | `model_binding_revisions` | Yes | No | — | — | — | — |
| `supported_assignment_modes` | `tuple[str, ...]` | `supported_assignment_modes` | Yes | No | — | — | — | — |
| `runtime_instance_id` | `str` | `runtime_instance_id` | Yes | No | — | pattern=unknown (RUNTIME_INSTANCE_ID_PATTERN) | — | — |
| `startup_instructions` | `tuple[str, ...]` | `startup_instructions` | Yes | No | — | max_length=16; min_length=1 | — | — |
| `credential_ref` | `str` | `credential_ref` | Yes | No | — | max_length=1024; min_length=1 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_handoff` | `() -> 'AgentTeamRuntimeHandoff'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRuntimeHandoff (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["AgentTeamRuntimeHandoff.validate_handoff (backend/app/schemas/agent_team_setup.py)"]
    n3["AgentTeamSetupService._handoff (backend/app/services/agent_team_setup_service.py)"]
    n4["acknowledgement_for (backend/tests/test_agent_team_runtime_identity.py)"]
    n5["refused_acknowledgement (backend/tests/test_agent_team_runtime_identity.py)"]
    n6["acknowledgement_for (backend/tests/test_agent_team_setup_stored_contract.py)"]
    n7["_declare_alternate_worker_queue (backend/tests/test_iteration_coordinator.py)"]
    n8["backend/tests/test_network_access.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/agent_team_setup.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/test_agent_team_runtime_identity.md"
    click n5 "../modules/test_agent_team_runtime_identity.md"
    click n6 "../modules/test_agent_team_setup_stored_contract.md"
    click n7 "../modules/test_iteration_coordinator.md"
    click n8 "../modules/test_network_access.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 1 | `actor_id`, `actor_key`, `credential_ref`, `model_binding_revisions`, `network_access`, `previous_acknowledgement_digest`, `profile_key`, `profile_revision`, `required_server_features`, `role`, `runtime_instance_id`, `schema_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentTeamRuntimeHandoff.validate_handoff` | type_reference | [agent_team_setup](../modules/agent_team_setup.md) | — |
| `AgentTeamSetupService._handoff` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService._handoff` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `acknowledgement_for` | type_reference | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | — |
| `refused_acknowledgement` | type_reference | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | — |
| `acknowledgement_for` | type_reference | [test_agent_team_setup_stored_contract](../modules/test_agent_team_setup_stored_contract.md) | — |
| `_declare_alternate_worker_queue` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_network_access` | import | [test_network_access](../modules/test_network_access.md) | — |
