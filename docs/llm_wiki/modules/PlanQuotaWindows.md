# PlanQuotaWindows Module

**Path:** `frontend/src/components/capacity/PlanQuotaWindows.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/PlanQuotaWindows.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../team/QuotaWindowRow` | `QuotaWindowRow` | — | compiler-dependent |
| `../team/quotaAdminModel` | `QUOTA_POLL_MS` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `ChevronDown`, `ChevronUp` | — | compiler-dependent |
| `react` | `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PlanQuotaWindows` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/capacity/PlanQuotaWindows.tsx"]
    n1["frontend/src/components/capacity/QuotaUtilizationPanel.tsx"]
    n2["frontend/src/components/common/Button.tsx"]
    n3["frontend/src/components/feedback/QueryState.tsx"]
    n4["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n5["frontend/src/components/team/quotaAdminModel.ts"]
    n6["frontend/src/components/team/QuotaWindowRow.tsx"]
    n7["frontend/src/services/supplierQuotaService.ts"]
    n8["frontend/src/utils/protectedQueries.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n1 --> n0
    n1 --> n2
    n1 --> n5
    n3 --> n2
    n4 --> n0
    n4 --> n5
    n6 --> n5
    click n0 "../modules/PlanQuotaWindows.md"
    click n1 "../modules/QuotaUtilizationPanel.md"
    click n2 "../modules/Button.md"
    click n3 "../modules/QueryState.md"
    click n4 "../modules/QuotaAdministration.test.md"
    click n5 "../modules/quotaAdminModel.md"
    click n6 "../modules/QuotaWindowRow.md"
    click n7 "../modules/supplierQuotaService.md"
    click n8 "../modules/protectedQueries.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaUtilizationPanel](../modules/QuotaUtilizationPanel.md) |
| Inbound | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [QuotaWindowRow](../modules/QuotaWindowRow.md) |
| Outbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [protectedQueries](../modules/protectedQueries.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PlanQuotaWindows` | `({ id, name }: { id: number; name: string })` | — | Keep account detail on demand and share the Team query and its permission boundary. |
