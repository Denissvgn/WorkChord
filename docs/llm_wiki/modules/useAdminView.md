# useAdminView Module

**Path:** `frontend/src/hooks/useAdminView.ts`

## Description

_Auto-generated from `frontend/src/hooks/useAdminView.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `./useAdminAccess` | `useAdminAccess` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useAdminView` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminLockedSurface.tsx"]
    n1["frontend/src/components/admin/AdminViewIndicator.tsx"]
    n2["frontend/src/features/identity/identityContext.ts"]
    n3["frontend/src/hooks/useAdminAccess.ts"]
    n4["frontend/src/hooks/useAdminView.test.tsx"]
    n5["frontend/src/hooks/useAdminView.ts"]
    n6["frontend/src/pages/TasksPage.tsx"]
    n0 --> n5
    n1 --> n5
    n3 --> n2
    n4 --> n2
    n4 --> n5
    n5 --> n2
    n5 --> n3
    n6 --> n0
    n6 --> n3
    n6 --> n5
    click n0 "../modules/AdminLockedSurface.md"
    click n1 "../modules/AdminViewIndicator.md"
    click n2 "../modules/identityContext.md"
    click n3 "../modules/useAdminAccess.md"
    click n4 "../modules/useAdminView.test.md"
    click n5 "../modules/useAdminView.md"
    click n6 "../modules/TasksPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminLockedSurface](../modules/AdminLockedSurface.md) |
| Inbound | [AdminViewIndicator](../modules/AdminViewIndicator.md) |
| Inbound | [useAdminView.test](../modules/useAdminView.test.md) |
| Inbound | [TasksPage](../modules/TasksPage.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useAdminView` | `()` | — | Whether the admin view is on in this browser tab. Every surface that explains why it is |
