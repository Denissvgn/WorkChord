# AgentTeamRemovalPreview

**Location:** `frontend/src/types/agent.ts:1015`
**Kind:** Interface
**Bases:** `AgentTeamSetupTarget`
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamRemovalPreview` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `revision` | `string` | Yes | — | — |
| `agents` | `{ actor_id: number; actor_name: string; display_name: string }[]` | Yes | — | — |
| `assignments` | `number` | Yes | — | — |
| `runs` | `number` | Yes | — | — |
| `claims` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamRemovalPreview (frontend/src/types/agent.ts)"]
    n1["AgentTeamSetupTarget (frontend/src/types/agent.ts)"]
    n2["frontend/src/services/agentService.ts"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/types_agent.md"
    click n2 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `agents`, `assignments`, `claims`, `revision`, `runs` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupTarget` | [types_agent](../modules/types_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentService` | import | [agentService](../modules/agentService.md) | — |
