# AgentTeamSetupTarget

**Location:** `frontend/src/types/agent.ts:1033`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamSetupTarget` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `topology_key` | `string` | Yes | — | — |
| `topology_revision` | `number` | Yes | — | — |
| `display_name` | `string` | No | — | — |
| `name_revision` | `number` | No | — | — |
| `members` | `{ actor_id: number; actor_key: string }[]` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamSetupTarget (frontend/src/types/agent.ts)"]
    n1["AgentTeamRemovalPreview (frontend/src/types/agent.ts)"]
    n2["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n3["frontend/src/components/team/AgentTeams.tsx"]
    n4["frontend/src/components/team/TeamConnect.tsx"]
    n5["teamLabel (frontend/src/features/agentTeamSetup/teamQueries.ts)"]
    n6["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/types_agent.md"
    click n2 "../modules/AgentManifestWorkflow.md"
    click n3 "../modules/AgentTeams.md"
    click n4 "../modules/TeamConnect.md"
    click n5 "../modules/teamQueries.md"
    click n6 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `display_name`, `members`, `name_revision`, `topology_key`, `topology_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `AgentTeamRemovalPreview` | [types_agent](../modules/types_agent.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentManifestWorkflow` | import | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) | — |
| `AgentTeams` | import | [AgentTeams](../modules/AgentTeams.md) | — |
| `TeamConnect` | import | [TeamConnect](../modules/TeamConnect.md) | — |
| `teamLabel` | type_reference | [teamQueries](../modules/teamQueries.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
