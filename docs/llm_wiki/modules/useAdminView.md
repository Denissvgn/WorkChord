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
| Exports | `useAdminView`, `useAgentAdminSession` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/hooks/useAdminView.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/useAdminView.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (10) |
| Outbound | `frontend` (2) |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useAdminView` | `()` | — | Whether the admin view is on in this browser tab. Every surface that explains why it is locked, |
| `useAgentAdminSession` | `()` | — | The agent's read-only admin browser session this tab runs in, or null. |
