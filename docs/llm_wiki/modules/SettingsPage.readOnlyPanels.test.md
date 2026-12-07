# SettingsPage.readOnlyPanels.test Module

**Path:** `frontend/src/pages/SettingsPage.readOnlyPanels.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/SettingsPage.readOnlyPanels.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../test/identityFixtures` | `confirmedLocalIdentity` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/github` | `GitHubStatusAutomationRule` | Declaration | erased |
| `../types/label` | `LabelGroup` | Declaration | erased |
| `../types/outboundWebhook` | `OutboundWebhookTarget` | Declaration | erased |
| `../types/schedulingRules` | `SchedulingRulesResponse` | Declaration | erased |
| `../types/systemSettings` | `SystemSettings` | Declaration | erased |
| `../types/template` | `WorkTemplate` | Declaration | erased |
| `./SettingsPage` | `SettingsPage` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `templateServiceMock`, `labelServiceMock`, `rulesServiceMock`, `webhookServiceMock`, `githubServiceMock`, `systemSettingsServiceMock`, `labelGroup`, `rules`, `webhookTarget`, `githubRule`, `systemSettings`, `reader` |
| Module calls | `templateServiceMock = hoisted`, `labelServiceMock = hoisted`, `rulesServiceMock = hoisted`, `webhookServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `githubServiceMock = hoisted`, `systemSettingsServiceMock = hoisted`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/features/identity/identityService.ts"]
    n1["frontend/src/pages/SettingsPage.readOnlyPanels.test.tsx"]
    n2["frontend/src/pages/SettingsPage.tsx"]
    n3["frontend/src/test/identityFixtures.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/types/github.ts"]
    n6["frontend/src/types/label.ts"]
    n7["frontend/src/types/outboundWebhook.ts"]
    n8["frontend/src/types/schedulingRules.ts"]
    n9["frontend/src/types/systemSettings.ts"]
    n10["frontend/src/types/template.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n3 --> n0
    n4 --> n0
    click n0 "../modules/identityService.md"
    click n1 "../modules/SettingsPage.readOnlyPanels.test.md"
    click n2 "../modules/SettingsPage.md"
    click n3 "../modules/identityFixtures.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/types_github.md"
    click n6 "../modules/types_label.md"
    click n7 "../modules/outboundWebhook.md"
    click n8 "../modules/schedulingRules.md"
    click n9 "../modules/systemSettings.md"
    click n10 "../modules/types_template.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_github](../modules/types_github.md) |
| Outbound | [types_label](../modules/types_label.md) |
| Outbound | [outboundWebhook](../modules/outboundWebhook.md) |
| Outbound | [schedulingRules](../modules/schedulingRules.md) |
| Outbound | [systemSettings](../modules/systemSettings.md) |
| Outbound | [types_template](../modules/types_template.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
