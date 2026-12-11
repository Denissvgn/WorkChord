# label Module

**Path:** `frontend/src/types/label.ts`

## Description

_Auto-generated from `frontend/src/types/label.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `Label`, `LabelCreate`, `LabelGroup`, `LabelGroupBrief`, `LabelGroupCreate`, `LabelGroupListParams`, `LabelGroupUpdate`, `LabelListParams`, `LabelUpdate` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/labels/LabelSelector.tsx"]
    n1["frontend/src/components/settings/TemplateLabelSettings.test.tsx"]
    n2["frontend/src/components/settings/TemplateLabelSettings.tsx"]
    n3["frontend/src/components/tasks/TaskList.tsx"]
    n4["frontend/src/i18n/seedDisplay.test.ts"]
    n5["frontend/src/i18n/seedDisplay.ts"]
    n6["frontend/src/pages/SettingsPage.labels.test.tsx"]
    n7["frontend/src/pages/SettingsPage.readOnlyPanels.test.tsx"]
    n8["frontend/src/services/labelService.ts"]
    n9["frontend/src/types/label.ts"]
    n10["frontend/src/utils/taskFilters.ts"]
    n11["frontend/src/utils/visibleWork.ts"]
    n0 --> n5
    n0 --> n8
    n0 --> n9
    n1 --> n2
    n1 --> n9
    n2 --> n0
    n2 --> n5
    n2 --> n8
    n2 --> n9
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n3 --> n11
    n4 --> n5
    n4 --> n9
    n5 --> n9
    n6 --> n9
    n7 --> n9
    n8 --> n9
    n10 --> n9
    n11 --> n9
    n11 --> n10
    click n0 "../modules/LabelSelector.md"
    click n1 "../modules/TemplateLabelSettings.test.md"
    click n2 "../modules/TemplateLabelSettings.md"
    click n3 "../modules/TaskList.md"
    click n4 "../modules/seedDisplay.test.md"
    click n5 "../modules/seedDisplay.md"
    click n6 "../modules/SettingsPage.labels.test.md"
    click n7 "../modules/SettingsPage.readOnlyPanels.test.md"
    click n8 "../modules/labelService.md"
    click n9 "../modules/types_label.md"
    click n10 "../modules/taskFilters.md"
    click n11 "../modules/visibleWork.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [LabelSelector](../modules/LabelSelector.md) |
| Inbound | [TemplateLabelSettings.test](../modules/TemplateLabelSettings.test.md) |
| Inbound | [TemplateLabelSettings](../modules/TemplateLabelSettings.md) |
| Inbound | [TaskList](../modules/TaskList.md) |
| Inbound | [seedDisplay.test](../modules/seedDisplay.test.md) |
| Inbound | [seedDisplay](../modules/seedDisplay.md) |
| Inbound | [SettingsPage.labels.test](../modules/SettingsPage.labels.test.md) |
| Inbound | [SettingsPage.readOnlyPanels.test](../modules/SettingsPage.readOnlyPanels.test.md) |
| Inbound | [labelService](../modules/labelService.md) |
| Inbound | [taskFilters](../modules/taskFilters.md) |
| Inbound | [visibleWork](../modules/visibleWork.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [LabelGroupBrief](../entities/types_label_LabelGroupBrief.md) | Interface | 1 | — | — |
| [Label](../entities/types_label_Label.md) | Interface | 9 | — | — |
| [LabelGroup](../entities/types_label_LabelGroup.md) | Interface | 24 | — | — |
| [LabelGroupCreate](../entities/types_label_LabelGroupCreate.md) | Interface | 38 | — | — |
| [LabelCreate](../entities/types_label_LabelCreate.md) | Interface | 49 | — | — |
| [LabelGroupListParams](../entities/LabelGroupListParams.md) | Interface | 61 | — | — |
| [LabelListParams](../entities/LabelListParams.md) | Interface | 65 | — | — |
| [LabelGroupUpdate](../entities/types_label_LabelGroupUpdate.md) | Type alias | 47 | `Partial<LabelGroupCreate>` | — |
| [LabelUpdate](../entities/types_label_LabelUpdate.md) | Type alias | 59 | `Partial<LabelCreate>` | — |
