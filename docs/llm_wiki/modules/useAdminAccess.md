# useAdminAccess Module

**Path:** `frontend/src/hooks/useAdminAccess.ts`

## Description

_Auto-generated from `frontend/src/hooks/useAdminAccess.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../features/identity/adminState` | `isAdminIdentity` | — | compiler-dependent |
| `../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useAdminAccess`, `useCanReadSettings`, `useKeylessReader` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/hooks/useAdminAccess.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/useAdminAccess.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (25) |
| Outbound | `frontend` (2) |

> All 27 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useAdminAccess` | `()` | — | Whether this session holds the admin view; see `isAdminIdentity` for the one rule. |
| `useKeylessReader` | `()` | — | Whether this person may read settings and views of work without the admin view: |
| `useCanReadSettings` | `()` | — | Settings panels load for admins and for readers without the admin view, who see them read-only. |
