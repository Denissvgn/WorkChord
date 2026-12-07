# SettingsPage.unlock.test Module

**Path:** `frontend/src/pages/SettingsPage.unlock.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/SettingsPage.unlock.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../test/identityFixtures` | `adminIdentity`, `confirmedLocalIdentity` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./SettingsPage` | `SettingsPage` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |
| Unresolved `dynamic-import` | — (line 15; deferred) | — | unclassified |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `{ field, selfLockingField }`, `PROTECTED` |
| Module calls | `{ field, selfLockingField } = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/features/identity/identityService.ts"]
    n1["frontend/src/pages/SettingsPage.tsx"]
    n2["frontend/src/pages/SettingsPage.unlock.test.tsx"]
    n3["frontend/src/test/identityFixtures.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n0
    n4 --> n0
    click n0 "../modules/identityService.md"
    click n1 "../modules/SettingsPage.md"
    click n2 "../modules/SettingsPage.unlock.test.md"
    click n3 "../modules/identityFixtures.md"
    click n4 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [SettingsPage](../modules/SettingsPage.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
