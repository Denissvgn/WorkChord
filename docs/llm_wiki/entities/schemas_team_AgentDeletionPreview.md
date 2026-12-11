# AgentDeletionPreview

**Location:** `backend/app/schemas/team.py:59`
**Kind:** Pydantic model
**Bases:** `TeamCleanupConfirmation`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

_Auto-generated from `AgentDeletionPreview` in `backend/app/schemas/team.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_events` | `int` | `task_events` | Yes | No | — | — | — | — |
| `assignments` | `int` | `assignments` | Yes | No | — | — | — | — |
| `action` | `Literal['delete', 'archive', 'blocked']` | `action` | Yes | No | — | — | — | — |
| `protected_reason` | `Literal['enabled', 'profile', 'work', 'archived'] \| None` | `protected_reason` | No | Yes | `None` | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `bindings` | `int` | `bindings` | Yes | No | — | — | — | — |
| `project_grants` | `int` | `project_grants` | Yes | No | — | — | — | — |
| `setup_members` | `int` | `setup_members` | Yes | No | — | — | — | — |
| `setup_receipts` | `int` | `setup_receipts` | Yes | No | — | — | — | — |
| `blockers` | `list[str]` | `blockers` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentDeletionPreview (backend/app/schemas/team.py)"]
    n1["TeamCleanupConfirmation (backend/app/schemas/team.py)"]
    n2["archive_disabled_agent (backend/app/routers/team.py)"]
    n3["delete_disabled_agent (backend/app/routers/team.py)"]
    n4["preview_agent_deletion (backend/app/routers/team.py)"]
    n5["agent_deletion (backend/app/services/agent_deletion.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_team.md"
    click n1 "../modules/schemas_team.md"
    click n2 "../modules/routers_team.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/routers_team.md"
    click n5 "../modules/agent_deletion.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `action`, `assignments`, `bindings`, `blockers`, `name`, `project_grants`, `protected_reason`, `setup_members`, `setup_receipts`, `task_events` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TeamCleanupConfirmation` | [schemas_team](../modules/schemas_team.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `archive_disabled_agent` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `delete_disabled_agent` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `preview_agent_deletion` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `agent_deletion` | call | [agent_deletion](../modules/agent_deletion.md) | 1 |
| `agent_deletion` | type_reference | [agent_deletion](../modules/agent_deletion.md) | — |
