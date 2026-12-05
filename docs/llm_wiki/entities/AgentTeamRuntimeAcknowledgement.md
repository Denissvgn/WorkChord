# AgentTeamRuntimeAcknowledgement

**Location:** `backend/app/schemas/agent_team_setup.py:900`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

Revision-bound runtime self-report for an exact actor, role package, profile, bindings, topology, features and assignment modes. A refresh supplies the exact previous acknowledgement digest; the control field is excluded from semantic hashing so existing replay receipts remain compatible. Current configuration must still match before any updated receipt is accepted.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `normalize_ack_sequences` | field | server_features, supported_assignment_modes | after | — |
| `validate_binding_revisions` | field | model_binding_revisions | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `schema_version` | `Literal['agent-team-runtime-ack-v1']` | `schema_version` | No | No | `AGENT_TEAM_ACK_SCHEMA_VERSION` | — | — | — |
| `expected_previous_acknowledgement_digest` | `str \| None` | `expected_previous_acknowledgement_digest` | No | Yes | `None` | pattern=unknown (SHA256_PATTERN) | — | — |
| `topology_key` | `str` | `topology_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `topology_revision` | `int` | `topology_revision` | Yes | No | — | ge=1 | — | — |
| `actor_key` | `str` | `actor_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `role` | `Literal['pm', 'worker', 'verifier']` | `role` | Yes | No | — | — | — | — |
| `skill_package` | `AgentTeamSkillPackage` | `skill_package` | Yes | No | — | — | — | — |
| `profile_revision` | `str` | `profile_revision` | Yes | No | — | max_length=128; min_length=1 | — | — |
| `model_binding_revisions` | `dict[str, int]` | `model_binding_revisions` | Yes | No | — | max_length=16; min_length=1 | — | — |
| `server_features` | `tuple[str, ...]` | `server_features` | Yes | No | — | max_length=64; min_length=1 | — | — |
| `supported_assignment_modes` | `tuple[str, ...]` | `supported_assignment_modes` | Yes | No | — | max_length=4; min_length=1 | — | — |
| `runtime_instance_id` | `str \| None` | `runtime_instance_id` | No | Yes | `None` | pattern=unknown (RUNTIME_INSTANCE_ID_PATTERN) | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `stored_content` | `() -> dict[str, Any]` | — | What is digested and stored: no previous-digest pointer, and no empty identity. |
| `normalize_ack_sequences` | `(value: tuple[str, ...], info: Any) -> tuple[str, ...]` | `@field_validator('server_features', 'supported_assignment_modes')`, `@classmethod` | — |
| `validate_binding_revisions` | `(value: dict[str, int]) -> dict[str, int]` | `@field_validator('model_binding_revisions')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRuntimeAcknowledgement (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["acknowledge_agent_team_runtime (backend/app/routers/agent.py)"]
    n3["reconcile_run_provenance (backend/app/routers/agent_catalog.py)"]
    n4["AgentTeamSetupService._acknowledge_runtime_locked (backend/app/services/agent_team_setup_service.py)"]
    n5["AgentTeamSetupService.acknowledge_runtime (backend/app/services/agent_team_setup_service.py)"]
    n6["backend/app/services/execution_reconciliation.py"]
    n7["acknowledge_over_http (backend/tests/test_agent_team_runtime_identity.py)"]
    n8["acknowledgement_for (backend/tests/test_agent_team_runtime_identity.py)"]
    n9["refused_acknowledgement (backend/tests/test_agent_team_runtime_identity.py)"]
    n10["test_fresh_apply_replay_onboarding_and_runtime_readiness (backend/tests/test_agent_team_setup.py)"]
    n11["acknowledge_member (backend/tests/test_agent_team_setup_qualification.py)"]
    n12["test_setup_scenario_03_runtime_handoff_failure_resumes_in_place (backend/tests/test_agent_team_setup_qualification.py)"]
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
    n12 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_catalog.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/agent_team_setup_service.md"
    click n6 "../modules/execution_reconciliation.md"
    click n7 "../modules/test_agent_team_runtime_identity.md"
    click n8 "../modules/test_agent_team_runtime_identity.md"
    click n9 "../modules/test_agent_team_runtime_identity.md"
    click n10 "../modules/test_agent_team_setup.md"
    click n11 "../modules/test_agent_team_setup_qualification.md"
    click n12 "../modules/test_agent_team_setup_qualification.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 3 | `actor_key`, `expected_previous_acknowledgement_digest`, `model_binding_revisions`, `profile_revision`, `role`, `runtime_instance_id`, `schema_version`, `server_features`, `skill_package`, `supported_assignment_modes`, `topology_key`, `topology_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `acknowledge_agent_team_runtime` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `reconcile_run_provenance` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `AgentTeamSetupService._acknowledge_runtime_locked` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.acknowledge_runtime` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `execution_reconciliation` | import | [execution_reconciliation](../modules/execution_reconciliation.md) | — |
| `acknowledge_over_http` | type_reference | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | — |
| `acknowledgement_for` | call | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | 1 |
| `acknowledgement_for` | type_reference | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | — |
| `refused_acknowledgement` | type_reference | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | — |
| `test_fresh_apply_replay_onboarding_and_runtime_readiness` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 2 |
| `acknowledge_member` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |
| `test_setup_scenario_03_runtime_handoff_failure_resumes_in_place` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |

> References: showing 12 of 15 logical references; 3 omitted by the 12-row generated summary limit.
