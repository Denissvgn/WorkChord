# taskLabels.en Module

**Path:** `frontend/src/i18n/taskLabels.en.ts`

## Description

/** A label lookup that failed, on the Tasks list and in the label picker. */

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `taskLabelsEnglish` |
| Constants | `taskLabelsEnglish` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/labels/LabelSelector.test.tsx"]
    n1["frontend/src/components/tasks/TaskList.labels.test.tsx"]
    n2["frontend/src/i18n/resources.en.ts"]
    n3["frontend/src/i18n/taskLabels.en.ts"]
    n4["frontend/src/pages/TasksPage.labels.test.tsx"]
    n0 --> n3
    n1 --> n3
    n2 --> n3
    n4 --> n3
    click n0 "../modules/LabelSelector.test.md"
    click n1 "../modules/TaskList.labels.test.md"
    click n2 "../modules/resources.en.md"
    click n3 "../modules/taskLabels.en.md"
    click n4 "../modules/TasksPage.labels.test.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [LabelSelector.test](../modules/LabelSelector.test.md) |
| Inbound | [TaskList.labels.test](../modules/TaskList.labels.test.md) |
| Inbound | [resources.en](../modules/resources.en.md) |
| Inbound | [TasksPage.labels.test](../modules/TasksPage.labels.test.md) |
