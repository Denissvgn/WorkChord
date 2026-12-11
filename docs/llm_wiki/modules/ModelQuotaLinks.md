# ModelQuotaLinks Module

**Path:** `frontend/src/components/team/ModelQuotaLinks.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ModelQuotaLinks.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ModelQuotaLinks` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/feedback/QueryState.tsx"]
    n1["frontend/src/components/team/AgentModelAdministration.tsx"]
    n2["frontend/src/components/team/ModelQuotaLinks.test.tsx"]
    n3["frontend/src/components/team/ModelQuotaLinks.tsx"]
    n4["frontend/src/components/team/TeamRecordLink.tsx"]
    n5["frontend/src/services/supplierQuotaService.ts"]
    n6["frontend/src/utils/protectedQueries.ts"]
    n1 --> n0
    n1 --> n3
    n1 --> n6
    n2 --> n3
    n2 --> n5
    n3 --> n0
    n3 --> n4
    n3 --> n5
    n3 --> n6
    click n0 "../modules/QueryState.md"
    click n1 "../modules/AgentModelAdministration.md"
    click n2 "../modules/ModelQuotaLinks.test.md"
    click n3 "../modules/ModelQuotaLinks.md"
    click n4 "../modules/TeamRecordLink.md"
    click n5 "../modules/supplierQuotaService.md"
    click n6 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [ModelQuotaLinks.test](../modules/ModelQuotaLinks.test.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ModelQuotaLinks` | `({ catalogKey }: { catalogKey: string })` | — | — |
