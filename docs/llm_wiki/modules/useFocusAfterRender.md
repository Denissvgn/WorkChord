# useFocusAfterRender Module

**Path:** `frontend/src/components/triage/useFocusAfterRender.ts`

## Description

_Auto-generated from `frontend/src/components/triage/useFocusAfterRender.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react` | `useCallback`, `useEffect`, `useRef`, `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useFocusAfterRender` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/triage/useFocusAfterRender.ts"]
    n1["frontend/src/components/triage/useTriageSavedView.tsx"]
    n1 --> n0
    click n0 "../modules/useFocusAfterRender.md"
    click n1 "../modules/useTriageSavedView.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [useTriageSavedView](../modules/useTriageSavedView.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useFocusAfterRender` | `()` | — | Focuses an element once the next render has drawn it, for one that is disabled or about to change right now. |
