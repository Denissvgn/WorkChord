# iterationImportMapping Module

**Path:** `frontend/src/components/iteration/iterationImportMapping.ts`

## Description

_Auto-generated from `frontend/src/components/iteration/iterationImportMapping.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `DirectoryActor` | Specifier | compiler-dependent |
| `../../services/operatingTeamService` | `actorRefKey` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ImportMember`, `IterationImportSource`, `exactImportActor`, `mapIterationImport`, `readIterationImport` |
| Constants | `MAX_JSON_IMPORT_BYTES` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/iteration/IterationImportDialog.tsx"]
    n1["frontend/src/components/iteration/iterationImportMapping.test.ts"]
    n2["frontend/src/components/iteration/iterationImportMapping.ts"]
    n3["frontend/src/services/operatingTeamService.ts"]
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n1 --> n3
    n2 --> n3
    click n0 "../modules/IterationImportDialog.md"
    click n1 "../modules/iterationImportMapping.test.md"
    click n2 "../modules/iterationImportMapping.md"
    click n3 "../modules/operatingTeamService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [IterationImportDialog](../modules/IterationImportDialog.md) |
| Inbound | [iterationImportMapping.test](../modules/iterationImportMapping.test.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [IterationImportSource](../entities/IterationImportSource.md) | Interface | 5 | — | — |
| [JsonObject](../entities/iterationImportMapping_JsonObject.md) | Type alias | 3 | `Record<string, unknown>` | — |
| [ImportMember](../entities/ImportMember.md) | Type alias | 4 | `JsonObject & { name?: unknown; profile_id?: unknown; agent_id?: unknown }` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `readIterationImport` | *(async)* `(file: File) -> Promise<IterationImportSource>` | — | — |
| `exactImportActor` | `(row: ImportMember, actors: DirectoryActor[])` | — | — |
| `mapIterationImport` | `(source: IterationImportSource, actors: DirectoryActor[])` | — | — |
