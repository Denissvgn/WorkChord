# systemSettings Module

**Path:** `frontend/src/types/systemSettings.ts`

## Description

_Auto-generated from `frontend/src/types/systemSettings.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AILanguageMode`, `AppRuntimeSettings`, `AppRuntimeSettingsUpdate`, `GitHubRuntimeSettings`, `GitHubRuntimeSettingsUpdate`, `LLMProvider`, `LLMRuntimeSettings`, `LLMRuntimeSettingsUpdate`, `LanguageCode`, `RestartRequiredSetting`, `RuntimeSettingSource`, `SystemSettings`, `WebIntakeRuntimeSettings`, `WebIntakeRuntimeSettingsUpdate` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/EmailSettingsPanel.tsx"]
    n1["frontend/src/components/settings/InterfaceLanguageSettings.tsx"]
    n2["frontend/src/components/settings/RuntimeConfigSettings.test.tsx"]
    n3["frontend/src/components/settings/RuntimeConfigSettings.tsx"]
    n4["frontend/src/features/identity/IdentityProvider.language.test.tsx"]
    n5["frontend/src/pages/SettingsPage.labels.test.tsx"]
    n6["frontend/src/pages/SettingsPage.readOnlyPanels.test.tsx"]
    n7["frontend/src/services/systemSettingsService.ts"]
    n8["frontend/src/types/emailSettings.ts"]
    n9["frontend/src/types/systemSettings.ts"]
    n0 --> n8
    n0 --> n9
    n1 --> n7
    n1 --> n9
    n2 --> n3
    n2 --> n9
    n3 --> n7
    n3 --> n9
    n4 --> n1
    n4 --> n9
    n5 --> n9
    n6 --> n9
    n7 --> n9
    n8 --> n9
    click n0 "../modules/EmailSettingsPanel.md"
    click n1 "../modules/InterfaceLanguageSettings.md"
    click n2 "../modules/RuntimeConfigSettings.test.md"
    click n3 "../modules/RuntimeConfigSettings.md"
    click n4 "../modules/IdentityProvider.language.test.md"
    click n5 "../modules/SettingsPage.labels.test.md"
    click n6 "../modules/SettingsPage.readOnlyPanels.test.md"
    click n7 "../modules/systemSettingsService.md"
    click n8 "../modules/emailSettings.md"
    click n9 "../modules/systemSettings.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [EmailSettingsPanel](../modules/EmailSettingsPanel.md) |
| Inbound | [InterfaceLanguageSettings](../modules/InterfaceLanguageSettings.md) |
| Inbound | [RuntimeConfigSettings.test](../modules/RuntimeConfigSettings.test.md) |
| Inbound | [RuntimeConfigSettings](../modules/RuntimeConfigSettings.md) |
| Inbound | [IdentityProvider.language.test](../modules/IdentityProvider.language.test.md) |
| Inbound | [SettingsPage.labels.test](../modules/SettingsPage.labels.test.md) |
| Inbound | [SettingsPage.readOnlyPanels.test](../modules/SettingsPage.readOnlyPanels.test.md) |
| Inbound | [systemSettingsService](../modules/systemSettingsService.md) |
| Inbound | [emailSettings](../modules/emailSettings.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AppRuntimeSettings](../entities/AppRuntimeSettings.md) | Interface | 6 | — | — |
| [AppRuntimeSettingsUpdate](../entities/systemSettings_AppRuntimeSettingsUpdate.md) | Interface | 12 | — | — |
| [LLMRuntimeSettings](../entities/LLMRuntimeSettings.md) | Interface | 18 | — | — |
| [LLMRuntimeSettingsUpdate](../entities/systemSettings_LLMRuntimeSettingsUpdate.md) | Interface | 28 | — | — |
| [GitHubRuntimeSettings](../entities/GitHubRuntimeSettings.md) | Interface | 39 | — | — |
| [GitHubRuntimeSettingsUpdate](../entities/systemSettings_GitHubRuntimeSettingsUpdate.md) | Interface | 48 | — | — |
| [WebIntakeRuntimeSettings](../entities/WebIntakeRuntimeSettings.md) | Interface | 59 | — | — |
| [WebIntakeRuntimeSettingsUpdate](../entities/systemSettings_WebIntakeRuntimeSettingsUpdate.md) | Interface | 65 | — | — |
| [RestartRequiredSetting](../entities/systemSettings_RestartRequiredSetting.md) | Interface | 72 | — | — |
| [SystemSettings](../entities/SystemSettings.md) | Interface | 77 | — | — |
| [RuntimeSettingSource](../entities/systemSettings_RuntimeSettingSource.md) | Type alias | 1 | `'runtime' \| 'environment' \| 'default'` | — |
| [LLMProvider](../entities/systemSettings_LLMProvider.md) | Type alias | 2 | `'openai' \| 'openrouter' \| 'nvidia' \| 'custom'` | — |
| [LanguageCode](../entities/systemSettings_LanguageCode.md) | Type alias | 3 | `'en' \| 'ru'` | — |
| [AILanguageMode](../entities/systemSettings_AILanguageMode.md) | Type alias | 4 | `'auto' \| LanguageCode` | — |
