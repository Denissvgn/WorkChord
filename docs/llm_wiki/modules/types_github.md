# github Module

**Path:** `frontend/src/types/github.ts`

## Description

_Auto-generated from `frontend/src/types/github.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./task` | `TaskStatus` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DeliveryPrerequisite`, `DeliveryPrerequisiteHold`, `DeliveryPrerequisiteHoldCommand`, `GitHubAutomationEventType`, `GitHubAutomationOutcome`, `GitHubAutomationTargetStatus`, `GitHubPullReconciliation`, `GitHubPullSubmission`, `GitHubReconciliation`, `GitHubStatusAutomationResult`, `GitHubStatusAutomationRule`, `GitHubStatusAutomationRuleCreate`, `GitHubStatusAutomationRuleUpdate` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/GitHubSettingsPanel.test.tsx"]
    n1["frontend/src/components/settings/GitHubSettingsPanel.tsx"]
    n2["frontend/src/components/tasks/DeliveryDependencies.test.tsx"]
    n3["frontend/src/components/tasks/DeliveryDependencies.tsx"]
    n4["frontend/src/components/tasks/GitHubReconciliationPanel.test.tsx"]
    n5["frontend/src/components/tasks/GitHubReconciliationPanel.tsx"]
    n6["frontend/src/i18n/seedDisplay.ts"]
    n7["frontend/src/pages/SettingsPage.labels.test.tsx"]
    n8["frontend/src/pages/SettingsPage.readOnlyPanels.test.tsx"]
    n9["frontend/src/services/githubService.ts"]
    n10["frontend/src/types/github.ts"]
    n11["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n10
    n1 --> n6
    n1 --> n9
    n1 --> n10
    n1 --> n11
    n2 --> n3
    n2 --> n10
    n2 --> n11
    n3 --> n9
    n3 --> n10
    n3 --> n11
    n4 --> n5
    n4 --> n10
    n4 --> n11
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n6 --> n10
    n7 --> n10
    n8 --> n10
    n9 --> n10
    n10 --> n11
    click n0 "../modules/GitHubSettingsPanel.test.md"
    click n1 "../modules/GitHubSettingsPanel.md"
    click n2 "../modules/DeliveryDependencies.test.md"
    click n3 "../modules/DeliveryDependencies.md"
    click n4 "../modules/GitHubReconciliationPanel.test.md"
    click n5 "../modules/GitHubReconciliationPanel.md"
    click n6 "../modules/seedDisplay.md"
    click n7 "../modules/SettingsPage.labels.test.md"
    click n8 "../modules/SettingsPage.readOnlyPanels.test.md"
    click n9 "../modules/githubService.md"
    click n10 "../modules/types_github.md"
    click n11 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GitHubSettingsPanel.test](../modules/GitHubSettingsPanel.test.md) |
| Inbound | [GitHubSettingsPanel](../modules/GitHubSettingsPanel.md) |
| Inbound | [DeliveryDependencies.test](../modules/DeliveryDependencies.test.md) |
| Inbound | [DeliveryDependencies](../modules/DeliveryDependencies.md) |
| Inbound | [GitHubReconciliationPanel.test](../modules/GitHubReconciliationPanel.test.md) |
| Inbound | [GitHubReconciliationPanel](../modules/GitHubReconciliationPanel.md) |
| Inbound | [seedDisplay](../modules/seedDisplay.md) |
| Inbound | [SettingsPage.labels.test](../modules/SettingsPage.labels.test.md) |
| Inbound | [SettingsPage.readOnlyPanels.test](../modules/SettingsPage.readOnlyPanels.test.md) |
| Inbound | [githubService](../modules/githubService.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [GitHubStatusAutomationRule](../entities/types_github_GitHubStatusAutomationRule.md) | Interface | 14 | — | — |
| [GitHubStatusAutomationRuleCreate](../entities/types_github_GitHubStatusAutomationRuleCreate.md) | Interface | 30 | — | — |
| [GitHubStatusAutomationResult](../entities/types_github_GitHubStatusAutomationResult.md) | Interface | 45 | — | — |
| [GitHubPullSubmission](../entities/types_github_GitHubPullSubmission.md) | Interface | 54 | — | — |
| [GitHubPullReconciliation](../entities/types_github_GitHubPullReconciliation.md) | Interface | 63 | — | — |
| [GitHubReconciliation](../entities/GitHubReconciliation.md) | Interface | 95 | — | — |
| [DeliveryPrerequisiteHoldCommand](../entities/DeliveryPrerequisiteHoldCommand.md) | Interface | 104 | — | — |
| [DeliveryPrerequisiteHold](../entities/DeliveryPrerequisiteHold.md) | Interface | 112 | — | — |
| [DeliveryPrerequisite](../entities/DeliveryPrerequisite.md) | Interface | 121 | — | — |
| [GitHubAutomationEventType](../entities/types_github_GitHubAutomationEventType.md) | Type alias | 3 | <pre><code>&#124; &#39;github&#95;pr&#95;opened&#39;&#10;    &#124; &#39;github&#95;pr&#95;reopened&#39;&#10;    &#124; &#39;github&#95;pr&#95;ready&#95;for&#95;review&#39;&#10;    &#124; &#39;github&#95;pr&#95;synchronize&#39;&#10;    &#124; &#39;github&#95;pr&#95;closed&#39;&#10;    &#124; &#39;github&#95;pr&#95;merged&#39;</code></pre> | — |
| [GitHubAutomationTargetStatus](../entities/types_github_GitHubAutomationTargetStatus.md) | Type alias | 11 | `Exclude<TaskStatus, 'planned'>` | — |
| [GitHubAutomationOutcome](../entities/types_github_GitHubAutomationOutcome.md) | Type alias | 12 | `'applied' \| 'skipped' \| 'failed'` | — |
| [GitHubStatusAutomationRuleUpdate](../entities/types_github_GitHubStatusAutomationRuleUpdate.md) | Type alias | 43 | `Partial<GitHubStatusAutomationRuleCreate>` | — |
