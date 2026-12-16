# ConnectAgentStepsProps

**Location:** `frontend/src/components/team/ConnectAgentSteps.tsx:100`
**Kind:** Interface
**Bases:** `ConnectActorSelection`
**Module:** [ConnectAgentSteps](../modules/ConnectAgentSteps.md)

## Description

_Auto-generated from `ConnectAgentStepsProps` in `frontend/src/components/team/ConnectAgentSteps.tsx`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `profileId` | `number` | No | — | — |
| `showTitle` | `boolean` | No | — | — |
| `origin` | `ConnectOrigin` | No | — | — |
| `topologyKey` | `string` | No | — | — |
| `teamName` | `string` | No | — | — |
| `newTeamName` | `string` | No | — | — |
| `onCreated` | `(actorKey: string, actorId: number \| null, revision: number) => void` | No | — | — |
| `onDraftChange` | `(dirty: boolean, pending: boolean) => void` | No | — | — |
| `onTeamRemoved` | `() => void` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ConnectAgentStepsProps (frontend/src/components/team/ConnectAgentSteps.tsx)"]
    n1["ConnectActorSelection (frontend/src/components/team/ConnectAgentSteps.tsx)"]
    n2["ConnectAgentSteps (frontend/src/components/team/ConnectAgentSteps.tsx)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/ConnectAgentSteps.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/ConnectAgentSteps.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | 0 | `newTeamName`, `onCreated`, `onDraftChange`, `onTeamRemoved`, `origin`, `profileId`, `showTitle`, `teamName`, `topologyKey` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ConnectActorSelection` | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps` | type_reference | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
