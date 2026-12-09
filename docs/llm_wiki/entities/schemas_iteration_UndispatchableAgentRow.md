# UndispatchableAgentRow

**Location:** `backend/app/schemas/iteration.py:185`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

An agent capacity row carrying open work whose profile has no agent the team's PM can dispatch.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `team_member_id` | `int` | `team_member_id` | Yes | No | — | — | — | — |
| `row_name` | `str` | `row_name` | Yes | No | — | — | — | — |
| `profile_id` | `int` | `profile_id` | Yes | No | — | — | — | — |
| `profile_name` | `str \| None` | `profile_name` | No | Yes | `None` | — | — | — |
| `reason` | `Literal['no_agent', 'agent_disabled', 'agent_not_active', 'agent_not_authorized', 'agent_team_disabled', 'agent_outside_team', 'no_model_binding']` | `reason` | Yes | No | — | — | — | no_agent: no agent actor is bound to the profile; agent_disabled: every bound actor is disabled; agent_not_active: the bound actor is still onboarding; agent_not_authorized: its role or scopes do not allow execution; agent_team_disabled: its team or team membership is disabled; agent_outside_team: it belongs to another team than the reading PM's; no_model_binding: model-aware routing is enforced and no otherwise dispatchable actor has an enabled model binding. Runtime presence is not judged. |
| `open_task_count` | `int` | `open_task_count` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["UndispatchableAgentRow (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["IterationService._undispatchable_agent_rows (backend/app/services/iteration_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/iteration_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `open_task_count`, `profile_id`, `profile_name`, `reason`, `row_name`, `team_member_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `IterationService._undispatchable_agent_rows` | call | [iteration_service](../modules/iteration_service.md) | 1 |
