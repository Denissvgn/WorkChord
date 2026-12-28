# LabelSelector.test Module

**Path:** `frontend/src/components/labels/LabelSelector.test.tsx`

## Description

/** The label picker while one of its two lookups is slow, failed or retried. */

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../../i18n/taskLabels.en` | `taskLabelsEnglish` | — | compiler-dependent |
| `../../test/labelLookupFixtures` | `Answer` | Specifier | compiler-dependent |
| `../../test/labelLookupFixtures` | `activeGroups`, `allGroups`, `answering`, `fails`, `held`, `SERVER_WORDS` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/label` | `LabelGroup` | Declaration | erased |
| `./LabelSelector` | `LabelSelector` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `labelServiceMock`, `OPTION_FAILED` |
| Module calls | `labelServiceMock = hoisted`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/labels/LabelSelector.test.tsx"]
    n1["frontend/src/components/labels/LabelSelector.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/i18n/taskLabels.en.ts"]
    n4["frontend/src/test/labelLookupFixtures.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/label.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n6
    n4 --> n6
    n5 --> n2
    click n0 "../modules/LabelSelector.test.md"
    click n1 "../modules/LabelSelector.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/taskLabels.en.md"
    click n4 "../modules/labelLookupFixtures.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_label.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [LabelSelector](../modules/LabelSelector.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [taskLabels.en](../modules/taskLabels.en.md) |
| Outbound | [labelLookupFixtures](../modules/labelLookupFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_label](../modules/types_label.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
