# TemplateLabelSettings.test Module

**Path:** `frontend/src/components/settings/TemplateLabelSettings.test.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/TemplateLabelSettings.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/MutationSuccessFeedback` | `MutationSuccessFeedback` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/label` | `Label`, `LabelGroup` | Declaration | erased |
| `../tasks/taskRowParts` | `EffortValue` | — | compiler-dependent |
| `./TemplateLabelSettings` | `TemplateLabelSettings` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `labelServiceMock`, `templateServiceMock`, `toastMock` |
| Module calls | `labelServiceMock = hoisted`, `templateServiceMock = hoisted`, `toastMock = hoisted`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/TemplateLabelSettings.test.tsx"]
    n1["frontend/src/components/settings/TemplateLabelSettings.tsx"]
    n2["frontend/src/components/tasks/taskRowParts.tsx"]
    n3["frontend/src/features/MutationSuccessFeedback.tsx"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/label.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n6
    n5 --> n4
    click n0 "../modules/TemplateLabelSettings.test.md"
    click n1 "../modules/TemplateLabelSettings.md"
    click n2 "../modules/taskRowParts.md"
    click n3 "../modules/MutationSuccessFeedback.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_label.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TemplateLabelSettings](../modules/TemplateLabelSettings.md) |
| Outbound | [taskRowParts](../modules/taskRowParts.md) |
| Outbound | [MutationSuccessFeedback](../modules/MutationSuccessFeedback.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_label](../modules/types_label.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
