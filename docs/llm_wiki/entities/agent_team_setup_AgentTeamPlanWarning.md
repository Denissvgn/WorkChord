# AgentTeamPlanWarning

**Location:** `backend/app/schemas/agent_team_setup.py:713`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

A condition the plan leaves in place without being blocked by it.

A member whose key delivery is unconfirmed is named here when the plan
neither changes that member nor depends on its credential. Scopes an owner
granted on top of a member's preset are named here too, with ``scopes``:
``keep_extra_scopes`` lists those every apply keeps, and
``privileged_extra_scopes`` those an apply of the member keeps only when
the operator confirms its ``keep_extra_scopes`` action.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `code` | `str` | `code` | Yes | No | — | max_length=128; pattern=unknown (FEATURE_PATTERN) | — | — |
| `actor_key` | `str` | `actor_key` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `actor_name` | `str` | `actor_name` | Yes | No | — | pattern=unknown (STABLE_KEY_PATTERN) | — | — |
| `display_name` | `str` | `display_name` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `scopes` | `tuple[str, ...] \| None` | `scopes` | No | Yes | `None` | max_length=64 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamPlanWarning (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["AgentTeamSetupService._extra_scope_plan_items (backend/app/services/agent_team_setup_service.py)"]
    n3["AgentTeamSetupService._plan_connection (backend/app/services/agent_team_setup_service.py)"]
    n4["AgentTeamSetupService.plan (backend/app/services/agent_team_setup_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/agent_team_setup_service.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/agent_team_setup_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `actor_key`, `actor_name`, `code`, `display_name`, `scopes` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentTeamSetupService._extra_scope_plan_items` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService._extra_scope_plan_items` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `AgentTeamSetupService._plan_connection` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.plan` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 2 |
