# AgentTeamWaitingRemovalPreview

**Location:** `frontend/src/types/agent.ts:1040`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamWaitingRemovalPreview` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `revision` | `string` | Yes | — | — |
| `agent` | `{ actor_id: number; actor_name: string; display_name: string }` | Yes | — | — |
| `blocker` | `'connected' \| 'primary_pm' \| 'project_owner' \| 'held_work' \| 'minimum_workers' \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamWaitingRemovalPreview (frontend/src/types/agent.ts)"]
    n1["frontend/src/services/agentService.ts"]
    n1 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `agent`, `blocker`, `revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentService` | import | [agentService](../modules/agentService.md) | — |
