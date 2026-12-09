# AdminViewIndicator Module

**Path:** `frontend/src/components/admin/AdminViewIndicator.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/AdminViewIndicator.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../hooks/useAdminView` | `useAdminView` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `lucide-react` | `Eye`, `LockKeyhole`, `ShieldCheck` | — | compiler-dependent |
| `react` | `useEffect`, `useId`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AdminViewIndicator` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AdminViewIndicator.test.tsx"]
    n1["frontend/src/components/admin/AdminViewIndicator.tsx"]
    n2["frontend/src/components/admin/AgentAdminSession.test.tsx"]
    n3["frontend/src/components/common/Button.tsx"]
    n4["frontend/src/components/layout/AppTopNav.tsx"]
    n5["frontend/src/hooks/useAdminView.ts"]
    n0 --> n1
    n1 --> n3
    n1 --> n5
    n2 --> n1
    n4 --> n1
    n4 --> n3
    click n0 "../modules/AdminViewIndicator.test.md"
    click n1 "../modules/AdminViewIndicator.md"
    click n2 "../modules/AgentAdminSession.test.md"
    click n3 "../modules/Button.md"
    click n4 "../modules/AppTopNav.md"
    click n5 "../modules/useAdminView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AdminViewIndicator.test](../modules/AdminViewIndicator.test.md) |
| Inbound | [AgentAdminSession.test](../modules/AgentAdminSession.test.md) |
| Inbound | [AppTopNav](../modules/AppTopNav.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [useAdminView](../modules/useAdminView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AdminViewIndicator` | `()` | — | Says in the page chrome whether the admin view is on. The state is always in text for assistive |
