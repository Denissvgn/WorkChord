# LabelGroup

**Location:** `frontend/src/types/label.ts:24`
**Kind:** Interface
**Bases:** —
**Module:** [types_label](../modules/types_label.md)

## Description

_Auto-generated from `LabelGroup` in `frontend/src/types/label.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `key` | `string` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `description` | `string \| null` | No | — | — |
| `color` | `string` | Yes | — | — |
| `is_active` | `boolean` | Yes | — | — |
| `sort_order` | `number` | Yes | — | — |
| `seed_key` | `string \| null` | No | — | — |
| `labels` | `Label[]` | Yes | — | — |
| `created_at` | `string` | Yes | — | — |
| `updated_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LabelGroup (frontend/src/types/label.ts)"]
    n1["frontend/src/components/labels/LabelSelector.test.tsx"]
    n2["frontend/src/components/settings/TemplateLabelSettings.test.tsx"]
    n3["frontend/src/components/settings/TemplateLabelSettings.tsx"]
    n4["frontend/src/components/tasks/TaskList.labels.test.tsx"]
    n5["frontend/src/pages/SettingsPage.labels.test.tsx"]
    n6["frontend/src/pages/SettingsPage.readOnlyPanels.test.tsx"]
    n7["frontend/src/pages/TasksPage.labels.test.tsx"]
    n8["frontend/src/pages/TasksPage.toolbar.test.tsx"]
    n9["frontend/src/services/labelService.ts"]
    n10["frontend/src/test/labelLookupFixtures.ts"]
    n11["filterTaskWithChildren (frontend/src/utils/taskFilters.ts)"]
    n12["taskMatchesFilters (frontend/src/utils/taskFilters.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/types_label.md"
    click n1 "../modules/LabelSelector.test.md"
    click n2 "../modules/TemplateLabelSettings.test.md"
    click n3 "../modules/TemplateLabelSettings.md"
    click n4 "../modules/TaskList.labels.test.md"
    click n5 "../modules/SettingsPage.labels.test.md"
    click n6 "../modules/SettingsPage.readOnlyPanels.test.md"
    click n7 "../modules/TasksPage.labels.test.md"
    click n8 "../modules/TasksPage.toolbar.test.md"
    click n9 "../modules/labelService.md"
    click n10 "../modules/labelLookupFixtures.md"
    click n11 "../modules/taskFilters.md"
    click n12 "../modules/taskFilters.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_label](../modules/types_label.md) | 0 | `color`, `created_at`, `description`, `id`, `is_active`, `key`, `labels`, `name`, `seed_key`, `sort_order`, `updated_at` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `LabelSelector.test` | import | [LabelSelector.test](../modules/LabelSelector.test.md) | — |
| `TemplateLabelSettings.test` | import | [TemplateLabelSettings.test](../modules/TemplateLabelSettings.test.md) | — |
| `TemplateLabelSettings` | import | [TemplateLabelSettings](../modules/TemplateLabelSettings.md) | — |
| `TaskList.labels.test` | import | [TaskList.labels.test](../modules/TaskList.labels.test.md) | — |
| `SettingsPage.labels.test` | import | [SettingsPage.labels.test](../modules/SettingsPage.labels.test.md) | — |
| `SettingsPage.readOnlyPanels.test` | import | [SettingsPage.readOnlyPanels.test](../modules/SettingsPage.readOnlyPanels.test.md) | — |
| `TasksPage.labels.test` | import | [TasksPage.labels.test](../modules/TasksPage.labels.test.md) | — |
| `TasksPage.toolbar.test` | import | [TasksPage.toolbar.test](../modules/TasksPage.toolbar.test.md) | — |
| `labelService` | import | [labelService](../modules/labelService.md) | — |
| `labelLookupFixtures` | import | [labelLookupFixtures](../modules/labelLookupFixtures.md) | — |
| `filterTaskWithChildren` | type_reference | [taskFilters](../modules/taskFilters.md) | — |
| `taskMatchesFilters` | type_reference | [taskFilters](../modules/taskFilters.md) | — |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
