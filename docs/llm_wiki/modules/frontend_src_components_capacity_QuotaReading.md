# QuotaReading Module

**Path:** `frontend/src/components/capacity/QuotaReading.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/QuotaReading.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../features/quotaReading` | `readingRule`, `useQuotaReadingClock` | — | compiler-dependent |
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../types/supplierQuota` | `QuotaObservation` | Declaration | erased |
| `../team/quotaAdminModel` | `ageParts`, `formatReadingTime` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaReading` |
| Constants | `COMMAND_ACTIONS` |
| Module calls | `COMMAND_ACTIONS = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/capacity/QuotaReading.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/frontend_src_components_capacity_QuotaReading.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (11) |
| Outbound | `frontend` (6) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Props](../entities/frontend_src_components_capacity_QuotaReading_Props.md) | Interface | 14 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaReading` | `({ observation, receivedAt, subject, accountId, compact = false, brief = false, onQuotas = false }: Props)` | — | How far the recorded supplier reading can be trusted: its state, age and confidence, the time it runs out |
