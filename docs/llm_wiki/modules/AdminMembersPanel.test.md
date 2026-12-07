# AdminMembersPanel.test Module

**Path:** `frontend/src/components/settings/AdminMembersPanel.test.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/AdminMembersPanel.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `memberIdentity`, `ownerIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./AdminMembersPanel` | `AdminMembersPanel` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `people` |
| Module calls | `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/settings/AdminMembersPanel.test.tsx"]
    n1["frontend/src/components/settings/AdminMembersPanel.tsx"]
    n2["frontend/src/features/identity/identityService.ts"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/test/identityFixtures.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n1 --> n2
    n4 --> n2
    n5 --> n2
    n5 --> n3
    click n0 "../modules/AdminMembersPanel.test.md"
    click n1 "../modules/AdminMembersPanel.md"
    click n2 "../modules/identityService.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/identityFixtures.md"
    click n5 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [AdminMembersPanel](../modules/AdminMembersPanel.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
