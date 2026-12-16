# AgentActorUpdate

**Location:** `backend/app/schemas/agent.py:231`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Administrative update for a provisioned actor.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_scopes` | field | scopes | after | — |
| `reject_null_for_non_nullable_fields` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `display_name` | `Optional[str]` | `display_name` | No | Yes | `None` | max_length=255; min_length=1 | — | — |
| `scopes` | `Optional[list[str]]` | `scopes` | No | Yes | `None` | max_length=unknown (len(SUPPORTED_AGENT_SCOPES)) | — | — |
| `enabled` | `Optional[bool]` | `enabled` | No | Yes | `None` | — | — | — |
| `role` | `Optional[Literal['pm', 'worker', 'verifier']]` | `role` | No | Yes | `None` | — | — | — |
| `profile_id` | `Optional[int]` | `profile_id` | No | Yes | `None` | — | — | — |
| `work_policy` | `Optional[Literal['assigned_only']]` | `work_policy` | No | Yes | `None` | — | — | — |
| `max_parallel_work` | `Optional[Literal[1]]` | `max_parallel_work` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_scopes` | `(value: Optional[list[str]]) -> Optional[list[str]]` | `@field_validator('scopes')`, `@classmethod` | — |
| `reject_null_for_non_nullable_fields` | `()` | `@model_validator(mode='after')` | Use [] to clear scopes; explicit null is invalid for required columns. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentActorUpdate (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["update_agent_actor (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService.remove_team (backend/app/services/agent_team_setup_service.py)"]
    n4["AgentWorkService.update_actor (backend/app/services/agent_work_service.py)"]
    n5["apply_team_cleanup (backend/app/services/team_cleanup.py)"]
    n6["test_activation_for_each_role_and_source (backend/tests/test_quota_coverage.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/team_cleanup.md"
    click n6 "../modules/test_quota_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 2 | `display_name`, `enabled`, `max_parallel_work`, `profile_id`, `role`, `scopes`, `work_policy` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `update_agent_actor` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.remove_team` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentWorkService.update_actor` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
| `apply_team_cleanup` | call | [team_cleanup](../modules/team_cleanup.md) | 1 |
| `test_activation_for_each_role_and_source` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 1 |
