# useOperatingTeamChoices Module

**Path:** `frontend/src/components/projects/useOperatingTeamChoices.ts`

## Description

_Auto-generated from `frontend/src/components/projects/useOperatingTeamChoices.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `actorDirectoryKey`, `operatingTeamKey`, `operatingTeamService` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useOperatingTeamChoices` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/projects/InitiativeForm.tsx"]
    n1["frontend/src/components/projects/OperatingTeamField.tsx"]
    n2["frontend/src/components/projects/ProjectForm.tsx"]
    n3["frontend/src/components/projects/useOperatingTeamChoices.ts"]
    n4["frontend/src/features/firstRun/CreateProjectModal.tsx"]
    n5["frontend/src/services/operatingTeamService.ts"]
    n0 --> n1
    n0 --> n3
    n0 --> n5
    n1 --> n3
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n3 --> n5
    n4 --> n1
    n4 --> n3
    click n0 "../modules/InitiativeForm.md"
    click n1 "../modules/OperatingTeamField.md"
    click n2 "../modules/ProjectForm.md"
    click n3 "../modules/useOperatingTeamChoices.md"
    click n4 "../modules/CreateProjectModal.md"
    click n5 "../modules/operatingTeamService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [InitiativeForm](../modules/InitiativeForm.md) |
| Inbound | [OperatingTeamField](../modules/OperatingTeamField.md) |
| Inbound | [ProjectForm](../modules/ProjectForm.md) |
| Inbound | [CreateProjectModal](../modules/CreateProjectModal.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useOperatingTeamChoices` | `()` | — | — |
