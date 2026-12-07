# ReadOnlySessionFieldset Module

**Path:** `frontend/src/components/admin/ReadOnlySessionFieldset.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/ReadOnlySessionFieldset.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../hooks/useAdminView` | `useAgentAdminSession` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `react` | `useId` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ReadOnlySessionFieldset` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/ReadOnlySessionFieldset.tsx"]
    n1["frontend/src/components/common/Modal.tsx"]
    n2["frontend/src/components/ui/SlideOverDrawer.tsx"]
    n3["frontend/src/hooks/useAdminView.ts"]
    n0 --> n3
    n1 --> n0
    n2 --> n0
    click n0 "../modules/ReadOnlySessionFieldset.md"
    click n1 "../modules/Modal.md"
    click n2 "../modules/SlideOverDrawer.md"
    click n3 "../modules/useAdminView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [Modal](../modules/Modal.md) |
| Inbound | [SlideOverDrawer](../modules/SlideOverDrawer.md) |
| Outbound | [useAdminView](../modules/useAdminView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ReadOnlySessionFieldset` | `({ children }: { children: ReactNode })` | — | Wraps the controls that commit a change (a drawer's or dialog's footer). In an agent's read-only |
