# AgentActorRosterItem

**Location:** `backend/app/schemas/agent.py:1011`
**Kind:** Pydantic model
**Bases:** `AgentActorResponse`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Secret-free actor dispatch roster item.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_revision` | `int` | `actor_revision` | No | No | `1` | — | — | — |
| `directory_archived` | `bool` | `directory_archived` | No | No | `False` | — | — | — |
| `profile_revision` | `Optional[str]` | `profile_revision` | No | Yes | `None` | — | — | — |
| `profile` | `Optional[AgentActorRosterProfile]` | `profile` | No | Yes | `None` | — | — | — |
| `eligible_model_bindings` | `list[AgentModelBindingResponse]` | `eligible_model_bindings` | No | No | factory: `list` | — | — | — |
| `queued_assignments` | `int` | `queued_assignments` | No | No | `0` | — | — | — |
| `accepted_assignments` | `int` | `accepted_assignments` | No | No | `0` | — | — | — |
| `running_runs` | `int` | `running_runs` | No | No | `0` | — | — | — |
| `roster_scope` | `Literal['team', 'workspace']` | `roster_scope` | No | No | `'workspace'` | — | — | — |
| `topology_key` | `Optional[str]` | `topology_key` | No | Yes | `None` | — | — | — |
| `topology_revision` | `Optional[int]` | `topology_revision` | No | Yes | `None` | — | — | — |
| `project_access` | `bool` | `project_access` | No | No | `True` | — | — | — |
| `warnings` | `list[AgentActorWarning]` | `warnings` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentActorRosterItem (backend/app/schemas/agent.py)"]
    n1["AgentActorResponse (backend/app/schemas/agent.py)"]
    n2["list_agent_actors (backend/app/routers/agent.py)"]
    n3["AgentWorkService.list_actor_roster (backend/app/services/agent_work_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_agent.md"
    click n1 "../modules/schemas_agent.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_work_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `accepted_assignments`, `actor_revision`, `directory_archived`, `eligible_model_bindings`, `profile`, `profile_revision`, `project_access`, `queued_assignments`, `roster_scope`, `running_runs`, `topology_key`, `topology_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentActorResponse` | [schemas_agent](../modules/schemas_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_agent_actors` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentWorkService.list_actor_roster` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.list_actor_roster` | type_reference | [agent_work_service](../modules/agent_work_service.md) | — |
