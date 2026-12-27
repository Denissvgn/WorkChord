# QuotaAccountAgents Module

**Path:** `frontend/src/components/team/QuotaAccountAgents.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaAccountAgents.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../types/supplierQuota` | `SupplierAccount`, `SupplierActorSummary` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../capacity/QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../feedback/toast` | `useToast` | — | compiler-dependent |
| `../ui/Pill` | `Pill` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./directoryModel` | `actorIdentityLabel` | — | compiler-dependent |
| `./quotaAdminModel` | `formatReadingTime`, `invalidateSupplierAssignments`, `quotaModelName`, `sessionLimited`, `supplierAccountLabel`, `supplierCapacityKey` | — | compiler-dependent |
| `@tanstack/react-query` | `keepPreviousData`, `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaAccountAgents` |
| Constants | `prefix` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/QuotaAccountAgents.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/QuotaAccountAgents.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (1) |
| Outbound | `frontend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ActorName](../entities/ActorName.md) | Type alias | 20 | `Pick<SupplierActorSummary, 'id' \| 'name' \| 'display_name'>` | — |
| [Action](../entities/Action.md) | Type alias | 21 | `{ kind: 'link' } \| { kind: 'move' \| 'unlink' \| 'confirm'; actor: ActorName }` | — |
| [Assignment](../entities/Assignment.md) | Type alias | 22 | `{ actor: ActorName; from: SupplierAccount \| null; to: SupplierAccount \| null }` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaAccountAgents` | <pre><code>&#40;&#123; account&#44; accounts&#44; canEdit&#44; now &#125;&#58; &#123;&#10;    account&#58; SupplierAccount&#59;&#10;    accounts&#58; SupplierAccount&#91;&#93;&#59;&#10;    canEdit&#58; boolean&#59;&#10;    now&#58; number&#59;&#10;&#125;&#41;</code></pre> | — | — |
