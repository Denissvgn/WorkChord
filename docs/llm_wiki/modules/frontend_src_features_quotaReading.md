# quotaReading Module

**Path:** `frontend/src/features/quotaReading.ts`

## Description

_Auto-generated from `frontend/src/features/quotaReading.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/supplierQuota` | `QuotaObservation` | Declaration | erased |
| `@tanstack/react-query` | `QueryClient`, `InvalidateOptions` | Specifier | compiler-dependent |
| `@tanstack/react-query` | `useQueryClient` | — | compiler-dependent |
| `react` | `useEffect`, `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ReadingRule`, `readingDeadline`, `readingRule`, `refreshQuotaReadings`, `useQuotaReadingClock` |
| Constants | `READING_QUERY_KEYS`, `RULES`, `asked`, `TICK_MS` |
| Module calls | `asked = WeakMap` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n1["frontend/src/components/capacity/QuotaReading.tsx"]
    n2["frontend/src/components/team/AgentQuotaCoveragePanel.tsx"]
    n3["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n4["frontend/src/components/team/quotaAdminModel.ts"]
    n5["frontend/src/features/quotaReading.ts"]
    n6["frontend/src/types/supplierQuota.ts"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n4 --> n5
    n4 --> n6
    n5 --> n6
    click n0 "../modules/QuotaReading.test.md"
    click n1 "../modules/frontend_src_components_capacity_QuotaReading.md"
    click n2 "../modules/AgentQuotaCoveragePanel.md"
    click n3 "../modules/QuotaAccountPanel.md"
    click n4 "../modules/quotaAdminModel.md"
    click n5 "../modules/frontend_src_features_quotaReading.md"
    click n6 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaReading.test](../modules/QuotaReading.test.md) |
| Inbound | [frontend_src_components_capacity_QuotaReading](../modules/frontend_src_components_capacity_QuotaReading.md) |
| Inbound | [AgentQuotaCoveragePanel](../modules/AgentQuotaCoveragePanel.md) |
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Inbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ReadingRule](../entities/ReadingRule.md) | Type alias | 20 | `'validity' \| 'usedUp' \| 'earlierHold' \| 'reserved' \| 'costLimit' \| 'session' \| 'noEnd'` | What holds the work of an observation and what its times mean, by the server's state and reason. The |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `refreshQuotaReadings` | `(client: QueryClient, options?: InvalidateOptions)` | — | — |
| `readingRule` | `(observation: QuotaObservation) -> ReadingRule \| null` | — | — |
| `readingDeadline` | `(observation: QuotaObservation, receivedAt: number) -> number \| null` | — | When, on this device's clock, the server's answer stops holding. The time left is counted from the |
| `useQuotaReadingClock` | `(observation: QuotaObservation \| null \| undefined, receivedAt: number)` | — | The age of a reading as it grows on the open page, and whether the answer has run out since it arrived. |
