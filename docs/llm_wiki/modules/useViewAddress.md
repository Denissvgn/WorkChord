# useViewAddress Module

**Path:** `frontend/src/components/triage/useViewAddress.ts`

## Description

_Auto-generated from `frontend/src/components/triage/useViewAddress.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `react` | `useEffect`, `useRef` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useViewAddress` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/triage/useTriageSavedView.tsx"]
    n1["frontend/src/components/triage/useViewAddress.ts"]
    n0 --> n1
    click n0 "../modules/useTriageSavedView.md"
    click n1 "../modules/useViewAddress.md"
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
| `useViewAddress` | `(raw: string \| null, returned: (view: string) => void)` | — | The view the page last asked the address for, which the address follows a moment later. |
