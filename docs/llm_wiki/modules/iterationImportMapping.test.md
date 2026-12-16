# iterationImportMapping.test Module

**Path:** `frontend/src/components/iteration/iterationImportMapping.test.ts`

## Description

_Auto-generated from `frontend/src/components/iteration/iterationImportMapping.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `DirectoryActor` | Declaration | erased |
| `./iterationImportMapping` | `exactImportActor`, `mapIterationImport` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `agent` |
| Module calls | `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/iteration/iterationImportMapping.test.ts"]
    n1["frontend/src/components/iteration/iterationImportMapping.ts"]
    n2["frontend/src/services/operatingTeamService.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    click n0 "../modules/iterationImportMapping.test.md"
    click n1 "../modules/iterationImportMapping.md"
    click n2 "../modules/operatingTeamService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iterationImportMapping](../modules/iterationImportMapping.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
