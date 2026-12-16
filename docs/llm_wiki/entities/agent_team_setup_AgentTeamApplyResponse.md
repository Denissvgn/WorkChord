# AgentTeamApplyResponse

**Location:** `backend/app/schemas/agent_team_setup.py:1103`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamApplyResponse` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `schema_version` | `Literal['agent-team-apply-receipt-v1']` | `schema_version` | No | No | `'agent-team-apply-receipt-v1'` | — | — | — |
| `apply_id` | `str` | `apply_id` | Yes | No | — | pattern='^[0-9a-f]{32}$' | — | — |
| `topology_key` | `str` | `topology_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `manifest_digest` | `str` | `manifest_digest` | Yes | No | — | pattern=unknown (SHA256_PATTERN) | — | — |
| `plan_digest` | `str` | `plan_digest` | Yes | No | — | pattern=unknown (SHA256_PATTERN) | — | — |
| `expected_topology_revision` | `int` | `expected_topology_revision` | Yes | No | — | ge=0 | — | — |
| `resulting_topology_revision` | `int` | `resulting_topology_revision` | Yes | No | — | ge=0 | — | — |
| `status` | `Literal['completed', 'partial', 'blocked']` | `status` | Yes | No | — | — | — | — |
| `replayed` | `bool` | `replayed` | No | No | `False` | — | — | — |
| `receipts` | `tuple[AgentTeamActionReceipt, ...]` | `receipts` | Yes | No | — | max_length=unknown (MAX_AGENT_TEAM_ACTIONS) | — | — |
| `pending_action_ids` | `tuple[str, ...]` | `pending_action_ids` | No | No | `()` | max_length=unknown (MAX_AGENT_TEAM_ACTIONS) | — | — |
| `blocker_codes` | `tuple[str, ...]` | `blocker_codes` | No | No | `()` | max_length=unknown (MAX_AGENT_TEAM_BLOCKERS) | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamApplyResponse (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["apply_agent_team_connection (backend/app/routers/agent.py)"]
    n3["apply_agent_team_reconciliation (backend/app/routers/agent.py)"]
    n4["AgentTeamSetupService._apply (backend/app/services/agent_team_setup_service.py)"]
    n5["AgentTeamSetupService._finish_apply_run (backend/app/services/agent_team_setup_service.py)"]
    n6["AgentTeamSetupService._replay_apply (backend/app/services/agent_team_setup_service.py)"]
    n7["AgentTeamSetupService.apply (backend/app/services/agent_team_setup_service.py)"]
    n8["AgentTeamSetupService.apply_connection (backend/app/services/agent_team_setup_service.py)"]
    n9["apply_every_action (backend/tests/test_agent_team_setup_stored_contract.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/agent_team_setup_service.md"
    click n6 "../modules/agent_team_setup_service.md"
    click n7 "../modules/agent_team_setup_service.md"
    click n8 "../modules/agent_team_setup_service.md"
    click n9 "../modules/test_agent_team_setup_stored_contract.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `apply_id`, `blocker_codes`, `expected_topology_revision`, `manifest_digest`, `pending_action_ids`, `plan_digest`, `receipts`, `replayed`, `resulting_topology_revision`, `schema_version`, `status`, `topology_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `apply_agent_team_connection` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `apply_agent_team_reconciliation` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService._apply` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService._apply` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._finish_apply_run` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._replay_apply` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.apply` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService.apply_connection` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.apply_connection` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `apply_every_action` | type_reference | [test_agent_team_setup_stored_contract](../modules/test_agent_team_setup_stored_contract.md) | — |
