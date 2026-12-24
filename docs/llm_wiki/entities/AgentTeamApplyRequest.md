# AgentTeamApplyRequest

**Location:** `backend/app/schemas/agent_team_setup.py:1121`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamApplyRequest` in `backend/app/schemas/agent_team_setup.py`._

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `normalize_action_ids` | field | approved_action_ids, confirmed_action_ids | after | — |
| `confirmations_are_approved` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `manifest` | `AgentTeamMaster` | `manifest` | Yes | No | — | — | — | — |
| `expected_topology_revision` | `int` | `expected_topology_revision` | Yes | No | — | ge=0 | — | — |
| `plan_digest` | `str` | `plan_digest` | Yes | No | — | pattern=unknown (SHA256_PATTERN) | — | — |
| `review_team_settings` | `bool` | `review_team_settings` | No | No | `False` | — | — | — |
| `approved_action_ids` | `tuple[str, ...]` | `approved_action_ids` | Yes | No | — | min_length=1; max_length=unknown (MAX_AGENT_TEAM_ACTIONS) | — | — |
| `confirmed_action_ids` | `tuple[str, ...]` | `confirmed_action_ids` | No | No | `()` | max_length=unknown (MAX_AGENT_TEAM_ACTIONS) | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `normalize_action_ids` | `(value: tuple[str, ...], info: Any) -> tuple[str, ...]` | `@field_validator('approved_action_ids', 'confirmed_action_ids')`, `@classmethod` | — |
| `confirmations_are_approved` | `() -> 'AgentTeamApplyRequest'` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamApplyRequest (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["_seed_team (backend/app/cli/demo_workspace.py)"]
    n3["apply_agent_team_reconciliation (backend/app/routers/agent.py)"]
    n4["AgentTeamApplyRequest.confirmations_are_approved (backend/app/schemas/agent_team_setup.py)"]
    n5["AgentTeamSetupService._apply (backend/app/services/agent_team_setup_service.py)"]
    n6["AgentTeamSetupService._apply_request_digest (backend/app/services/agent_team_setup_service.py)"]
    n7["AgentTeamSetupService.apply (backend/app/services/agent_team_setup_service.py)"]
    n8["setup_request (backend/tests/test_agent_team_removal.py)"]
    n9["test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor (backend/tests/test_agent_team_removal.py)"]
    n10["_apply_example (backend/tests/test_agent_team_setup.py)"]
    n11["_apply_plan (backend/tests/test_agent_team_setup.py)"]
    n12["team_with_unconfirmed_delivery (backend/tests/test_agent_team_setup.py)"]
    n13["test_adoption_keeps_read_extras_and_drops_unconfirmed_privileged_ones (backend/tests/test_agent_team_setup.py)"]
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
    n13 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_team_setup.md"
    click n5 "../modules/agent_team_setup_service.md"
    click n6 "../modules/agent_team_setup_service.md"
    click n7 "../modules/agent_team_setup_service.md"
    click n8 "../modules/test_agent_team_removal.md"
    click n9 "../modules/test_agent_team_removal.md"
    click n10 "../modules/test_agent_team_setup.md"
    click n11 "../modules/test_agent_team_setup.md"
    click n12 "../modules/test_agent_team_setup.md"
    click n13 "../modules/test_agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 2 | `approved_action_ids`, `confirmed_action_ids`, `expected_topology_revision`, `manifest`, `plan_digest`, `review_team_settings` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `apply_agent_team_reconciliation` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamApplyRequest.confirmations_are_approved` | type_reference | [agent_team_setup](../modules/agent_team_setup.md) | — |
| `AgentTeamSetupService._apply` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._apply_request_digest` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.apply` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `setup_request` | call | [test_agent_team_removal](../modules/test_agent_team_removal.md) | 1 |
| `test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor` | call | [test_agent_team_removal](../modules/test_agent_team_removal.md) | 2 |
| `_apply_example` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `_apply_plan` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `team_with_unconfirmed_delivery` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_adoption_keeps_read_extras_and_drops_unconfirmed_privileged_ones` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |

> References: showing 12 of 21 logical references; 9 omitted by the 12-row generated summary limit.
