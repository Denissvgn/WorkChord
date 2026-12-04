# ConnectionState Module

**Path:** `frontend/src/components/team/ConnectionState.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ConnectionState.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `MemberConnection` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `MemberConnectionSummary` |
| Constants | `P` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/ConnectionState.tsx"]
    n1["frontend/src/components/team/ConnectionSteps.tsx"]
    n2["frontend/src/components/team/TeamProfileManager.tsx"]
    n3["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n0 --> n3
    n1 --> n0
    n1 --> n3
    n2 --> n0
    n2 --> n1
    click n0 "../modules/ConnectionState.md"
    click n1 "../modules/ConnectionSteps.md"
    click n2 "../modules/TeamProfileManager.md"
    click n3 "../modules/connectAgent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ConnectionSteps](../modules/ConnectionSteps.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `MemberConnectionSummary` | `({ connection, announce = false }: { connection: MemberConnection; announce?: boolean })` | — | A team member's connection state, what remains to do and any runtime identity condition, in the words |
