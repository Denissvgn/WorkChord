# AgentAdminSessionBanner Module

**Path:** `frontend/src/components/admin/AgentAdminSessionBanner.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/AgentAdminSessionBanner.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../hooks/useAdminView` | `useAgentAdminSession` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `lucide-react` | `Eye` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentAdminSessionBanner` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AgentAdminSession.test.tsx"]
    n1["frontend/src/components/admin/AgentAdminSessionBanner.tsx"]
    n2["frontend/src/components/layout/AppShell.tsx"]
    n3["frontend/src/features/identity/identityContext.ts"]
    n4["frontend/src/hooks/useAdminView.ts"]
    n5["frontend/src/utils/formatDate.ts"]
    n0 --> n1
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n1
    n2 --> n3
    n4 --> n3
    click n0 "../modules/AgentAdminSession.test.md"
    click n1 "../modules/AgentAdminSessionBanner.md"
    click n2 "../modules/AppShell.md"
    click n3 "../modules/identityContext.md"
    click n4 "../modules/useAdminView.md"
    click n5 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentAdminSession.test](../modules/AgentAdminSession.test.md) |
| Inbound | [AppShell](../modules/AppShell.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [useAdminView](../modules/useAdminView.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AgentAdminSessionBanner` | `()` | — | Stands at the top of every page while an agent's read-only admin session is the credential of |
