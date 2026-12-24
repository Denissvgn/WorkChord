# taskStateChip Module

**Path:** `frontend/src/components/tasks/taskStateChip.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/taskStateChip.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/deliveryState` | `DeliveryState` | Declaration | erased |
| `../../features/deliveryState` | `deliveryStateOf` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskStatus` | Declaration | erased |
| `../../utils/taskState` | `isStoppedState`, `stateOf` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DefinitionField`, `DefinitionReason`, `TASK_FIELD_PARAM`, `TaskStateChip`, `definitionReasons`, `isDone`, `taskStateChip` |
| Constants | `TASK_FIELD_PARAM`, `DEFINITION_FIELD`, `DEFINITION_KEYS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/taskStateChip.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/taskStateChip.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (13) |
| Outbound | `frontend` (3) |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DefinitionReason](../entities/DefinitionReason.md) | Interface | 23 | — | One failed definition criterion, worded by the server as the task's own readiness states it. |
| [TaskStateChip](../entities/TaskStateChip.md) | Type alias | 8 | <pre><code>&#124; &#123; kind&#58; &#39;blocked&#39; &#125;&#10;    &#124; &#123; kind&#58; &#39;needsDefinition&#39;&#59; taskId&#58; number&#59; reasons&#58; DefinitionReason&#91;&#93; &#125;&#10;    &#124; &#123; kind&#58; &#39;waits&#39;&#59; count&#58; number &#125;&#10;    &#124; &#123; kind&#58; &#39;ready&#39; &#125;&#10;    &#124; &#123; kind&#58; DeliveryState &#125;&#10;    &#124; &#123; kind&#58; &#39;prerequisiteAcceptanceChanged&#39;&#59; count&#58; number &#125;</code></pre> | The one state a row names, chosen by priority: Blocked, Prerequisite acceptance changed, Needs definition, Waits for n, |
| [DefinitionField](../entities/DefinitionField.md) | Type alias | 20 | `'labels' \| 'brief' \| 'effort'` | The editor field a definition reason is fixed in; null when no single field fixes it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `definitionReasons` | `(task: Task) -> DefinitionReason[]` | — | The failed definition criteria of a task, from the same readiness result the server reports. |
| `isDone` | `(status: TaskStatus \| undefined)` | — | — |
| `taskStateChip` | `(task: Task, taskMap?: Map<number, Task>) -> TaskStateChip \| null` | — | Chooses the single state chip for a task; `taskMap` lets Waits count only the dependencies still open. |
