# UndispatchableAgentRows Module

**Path:** `frontend/src/components/capacity/UndispatchableAgentRows.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/UndispatchableAgentRows.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../types/iteration` | `UndispatchableAgentRow` | Declaration | erased |
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `lucide-react` | `ArrowRight` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `UndispatchableAgentRows` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacitySection.tsx"]
    n1["frontend/src/components/capacity/UndispatchableAgentRows.tsx"]
    n2["frontend/src/components/common/ButtonLink.tsx"]
    n3["frontend/src/features/scope/useScopeLink.ts"]
    n4["frontend/src/types/iteration.ts"]
    n0 --> n1
    n0 --> n4
    n1 --> n2
    n1 --> n3
    n1 --> n4
    click n0 "../modules/CapacitySection.md"
    click n1 "../modules/UndispatchableAgentRows.md"
    click n2 "../modules/ButtonLink.md"
    click n3 "../modules/useScopeLink.md"
    click n4 "../modules/types_iteration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacitySection](../modules/CapacitySection.md) |
| Outbound | [ButtonLink](../modules/ButtonLink.md) |
| Outbound | [useScopeLink](../modules/useScopeLink.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `UndispatchableAgentRows` | `({ rows }: { rows: UndispatchableAgentRow[] })` | — | Agent rows that carry open work but have no agent a PM can dispatch, as planning readiness reports them. |
