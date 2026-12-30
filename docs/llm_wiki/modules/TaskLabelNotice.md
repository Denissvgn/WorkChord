# TaskLabelNotice Module

**Path:** `frontend/src/components/tasks/TaskLabelNotice.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskLabelNotice.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../common/Button` | `Button` | — | compiler-dependent |
| `../labels/LabelLookupNotice` | `LabelLookupNotice` | — | compiler-dependent |
| `../labels/labelLookups` | `lookupFailed`, `retryOf` | — | compiler-dependent |
| `./useTaskLabels` | `useTaskLabels` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskLabelNotice` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/labels/LabelLookupNotice.tsx"]
    n2["frontend/src/components/labels/labelLookups.ts"]
    n3["frontend/src/components/tasks/TaskLabelNotice.tsx"]
    n4["frontend/src/components/tasks/TaskList.tsx"]
    n5["frontend/src/components/tasks/useTaskLabels.ts"]
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n5
    n4 --> n0
    n4 --> n2
    n4 --> n3
    n4 --> n5
    click n0 "../modules/Button.md"
    click n1 "../modules/LabelLookupNotice.md"
    click n2 "../modules/labelLookups.md"
    click n3 "../modules/TaskLabelNotice.md"
    click n4 "../modules/TaskList.md"
    click n5 "../modules/useTaskLabels.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskList](../modules/TaskList.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [LabelLookupNotice](../modules/LabelLookupNotice.md) |
| Outbound | [labelLookups](../modules/labelLookups.md) |
| Outbound | [useTaskLabels](../modules/useTaskLabels.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TaskLabelNoticeProps](../entities/TaskLabelNoticeProps.md) | Interface | 7 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskLabelNotice` | `({ labels: { active, all }, withheld, onClearFilters, onLeaveWithFocus }: TaskLabelNoticeProps)` | — | The one label notice of the task list. It names what the missing lookup limits: the rows of a label |
