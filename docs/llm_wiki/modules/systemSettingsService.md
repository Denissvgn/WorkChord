# systemSettingsService Module

**Path:** `frontend/src/services/systemSettingsService.ts`

## Description

_Auto-generated from `frontend/src/services/systemSettingsService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/systemSettings` | `AppRuntimeSettings`, `AppRuntimeSettingsUpdate`, `GitHubRuntimeSettings`, `GitHubRuntimeSettingsUpdate`, `LLMRuntimeSettings`, `LLMRuntimeSettingsUpdate`, `SystemSettings`, `WebIntakeRuntimeSettings`, `WebIntakeRuntimeSettingsUpdate` | Declaration | erased |
| `./api` | `api` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `systemSettingsService` |
| Constants | `systemSettingsService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/InterfaceLanguageSettings.tsx"]
    n1["frontend/src/components/settings/RuntimeConfigSettings.tsx"]
    n2["frontend/src/services/api.ts"]
    n3["frontend/src/services/systemSettingsService.ts"]
    n4["frontend/src/types/systemSettings.ts"]
    n0 --> n3
    n0 --> n4
    n1 --> n3
    n1 --> n4
    n3 --> n2
    n3 --> n4
    click n0 "../modules/InterfaceLanguageSettings.md"
    click n1 "../modules/RuntimeConfigSettings.md"
    click n2 "../modules/api.md"
    click n3 "../modules/systemSettingsService.md"
    click n4 "../modules/systemSettings.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [InterfaceLanguageSettings](../modules/InterfaceLanguageSettings.md) |
| Inbound | [RuntimeConfigSettings](../modules/RuntimeConfigSettings.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [systemSettings](../modules/systemSettings.md) |
