# useAdminView.test Module

**Path:** `frontend/src/hooks/useAdminView.test.tsx`

## Description

_Auto-generated from `frontend/src/hooks/useAdminView.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../utils/adminAccess` | `clearAdminApiKey`, `setAdminApiKey` | — | compiler-dependent |
| `./useAdminView` | `useAdminView` | — | compiler-dependent |
| `@testing-library/react` | `renderHook` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/features/identity/identityContext.ts"]
    n1["frontend/src/features/identity/identityService.ts"]
    n2["frontend/src/hooks/useAdminView.test.tsx"]
    n3["frontend/src/hooks/useAdminView.ts"]
    n4["frontend/src/utils/adminAccess.ts"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n0
    click n0 "../modules/identityContext.md"
    click n1 "../modules/identityService.md"
    click n2 "../modules/useAdminView.test.md"
    click n3 "../modules/useAdminView.md"
    click n4 "../modules/adminAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [useAdminView](../modules/useAdminView.md) |
| Outbound | [adminAccess](../modules/adminAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
