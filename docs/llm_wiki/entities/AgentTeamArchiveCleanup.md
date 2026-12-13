# AgentTeamArchiveCleanup

**Location:** `backend/app/schemas/agent_team_setup.py:927`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

_Auto-generated from `AgentTeamArchiveCleanup` in `backend/app/schemas/agent_team_setup.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `topology_revision` | `int` | `topology_revision` | Yes | No | — | ge=0 | — | — |
| `actor_ids` | `tuple[int, ...]` | `actor_ids` | Yes | No | — | — | — | — |
| `manifest` | `dict[str, Any] \| None` | `manifest` | Yes | Yes | — | — | — | — |
| `needs_replacement` | `bool` | `needs_replacement` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamArchiveCleanup (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n0 --> n1
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `actor_ids`, `manifest`, `needs_replacement`, `topology_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |
