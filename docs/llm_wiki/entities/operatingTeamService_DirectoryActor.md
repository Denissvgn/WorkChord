# DirectoryActor

**Location:** `frontend/src/services/operatingTeamService.ts:9`
**Kind:** Interface
**Bases:** `ActorRef`
**Module:** [operatingTeamService](../modules/operatingTeamService.md)

## Description

_Auto-generated from `DirectoryActor` in `frontend/src/services/operatingTeamService.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `profile_id` | `number \| null` | Yes | — | — |
| `display_name` | `string` | Yes | — | — |
| `role` | `string` | Yes | — | — |
| `capabilities` | `string[]` | Yes | — | — |
| `available` | `boolean` | Yes | — | — |
| `reason` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DirectoryActor (frontend/src/services/operatingTeamService.ts)"]
    n1["ActorRef (frontend/src/services/operatingTeamService.ts)"]
    n2["frontend/src/components/capacity/TeamForm.test.tsx"]
    n3["frontend/src/components/iteration/IterationImportDialog.tsx"]
    n4["frontend/src/components/iteration/iterationImportMapping.test.ts"]
    n5["exactImportActor (frontend/src/components/iteration/iterationImportMapping.ts)"]
    n6["mapIterationImport (frontend/src/components/iteration/iterationImportMapping.ts)"]
    n7["AssigneePicker (frontend/src/components/tasks/AssigneePicker.tsx)"]
    n8["frontend/src/components/tasks/TaskForm.tsx"]
    n9["ActorDirectoryBrowser (frontend/src/components/team/ActorDirectoryBrowser.tsx)"]
    n10["frontend/src/components/team/OperatingTeams.tsx"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/operatingTeamService.md"
    click n1 "../modules/operatingTeamService.md"
    click n2 "../modules/TeamForm.test.md"
    click n3 "../modules/IterationImportDialog.md"
    click n4 "../modules/iterationImportMapping.test.md"
    click n5 "../modules/iterationImportMapping.md"
    click n6 "../modules/iterationImportMapping.md"
    click n7 "../modules/AssigneePicker.md"
    click n8 "../modules/TaskForm.md"
    click n9 "../modules/ActorDirectoryBrowser.md"
    click n10 "../modules/OperatingTeams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [operatingTeamService](../modules/operatingTeamService.md) | 0 | `available`, `capabilities`, `display_name`, `profile_id`, `reason`, `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ActorRef` | [operatingTeamService](../modules/operatingTeamService.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamForm.test` | import | [TeamForm.test](../modules/TeamForm.test.md) | — |
| `IterationImportDialog` | import | [IterationImportDialog](../modules/IterationImportDialog.md) | — |
| `iterationImportMapping.test` | import | [iterationImportMapping.test](../modules/iterationImportMapping.test.md) | — |
| `exactImportActor` | type_reference | [iterationImportMapping](../modules/iterationImportMapping.md) | — |
| `mapIterationImport` | type_reference | [iterationImportMapping](../modules/iterationImportMapping.md) | — |
| `AssigneePicker` | type_reference | [AssigneePicker](../modules/AssigneePicker.md) | — |
| `TaskForm` | import | [TaskForm](../modules/TaskForm.md) | — |
| `ActorDirectoryBrowser` | type_reference | [ActorDirectoryBrowser](../modules/ActorDirectoryBrowser.md) | — |
| `OperatingTeams` | import | [OperatingTeams](../modules/OperatingTeams.md) | — |
