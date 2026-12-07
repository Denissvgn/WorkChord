# adminAccess Module

**Path:** `frontend/src/utils/adminAccess.ts`

## Description

_Auto-generated from `frontend/src/utils/adminAccess.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminAccessErrorMessages`, `getAdminAccessErrorMessage`, `removeLegacyAdminApiKey` |
| Constants | `LEGACY_ADMIN_API_KEY_STORAGE_KEY` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/settings/EmailSettingsPanel.tsx"]
    n1["frontend/src/components/settings/InterfaceLanguageSettings.tsx"]
    n2["frontend/src/components/settings/OutboundWebhooksPanel.tsx"]
    n3["frontend/src/components/settings/RuntimeConfigSettings.tsx"]
    n4["frontend/src/components/settings/SchedulingRulesSettings.tsx"]
    n5["frontend/src/pages/GanttPage.tsx"]
    n6["frontend/src/services/api.stepUp.test.ts"]
    n7["frontend/src/services/api.ts"]
    n8["frontend/src/utils/adminAccess.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n0 --> n8
    n1 --> n8
    n2 --> n8
    n3 --> n8
    n4 --> n8
    n5 --> n8
    n5 --> n9
    n6 --> n7
    n6 --> n8
    n7 --> n8
    n8 --> n9
    click n0 "../modules/EmailSettingsPanel.md"
    click n1 "../modules/InterfaceLanguageSettings.md"
    click n2 "../modules/OutboundWebhooksPanel.md"
    click n3 "../modules/RuntimeConfigSettings.md"
    click n4 "../modules/SchedulingRulesSettings.md"
    click n5 "../modules/GanttPage.md"
    click n6 "../modules/api.stepUp.test.md"
    click n7 "../modules/api.md"
    click n8 "../modules/adminAccess.md"
    click n9 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [EmailSettingsPanel](../modules/EmailSettingsPanel.md) |
| Inbound | [InterfaceLanguageSettings](../modules/InterfaceLanguageSettings.md) |
| Inbound | [OutboundWebhooksPanel](../modules/OutboundWebhooksPanel.md) |
| Inbound | [RuntimeConfigSettings](../modules/RuntimeConfigSettings.md) |
| Inbound | [SchedulingRulesSettings](../modules/SchedulingRulesSettings.md) |
| Inbound | [GanttPage](../modules/GanttPage.md) |
| Inbound | [api.stepUp.test](../modules/api.stepUp.test.md) |
| Inbound | [api](../modules/api.md) |
| Outbound | [apiError](../modules/apiError.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AdminAccessErrorMessages](../entities/AdminAccessErrorMessages.md) | Interface | 9 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `removeLegacyAdminApiKey` | `()` | — | Remove a key stored by an earlier version, from this tab and from any local storage. |
| `getAdminAccessErrorMessage` | `(error: unknown, messages: AdminAccessErrorMessages)` | — | — |
