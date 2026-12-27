# QuotaAccountPanel Module

**Path:** `frontend/src/components/team/QuotaAccountPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaAccountPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/quotaReading` | `refreshQuotaReadings` | — | compiler-dependent |
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../types/supplierQuota` | `SupplierAccount` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/toast` | `useToast` | — | compiler-dependent |
| `../ui/Pill` | `Pill` | — | compiler-dependent |
| `./QuotaAccountAgents` | `QuotaAccountAgents` | — | compiler-dependent |
| `./QuotaCostLimits` | `QuotaCostLimits` | — | compiler-dependent |
| `./QuotaLedger` | `QuotaLedger` | — | compiler-dependent |
| `./QuotaModelWeights` | `QuotaModelWeights` | — | compiler-dependent |
| `./QuotaWindowRow` | `QuotaWindowRow` | — | compiler-dependent |
| `./quotaAdminModel` | `formatReadingTime`, `parseAmount`, `sessionLimited` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react` | `FormEvent` | Specifier | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaAccountPanel` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/QuotaAccountPanel.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (2) |
| Outbound | `frontend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Dialog](../entities/QuotaAccountPanel_Dialog.md) | Type alias | 21 | `'rename' \| 'merge' \| 'observe' \| null` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaAccountPanel` | <pre><code>&#40;&#123;&#10;    account&#44; accounts&#44; canEdit&#44; now&#44; actorId&#44;&#10;&#125;&#58; &#123;&#10;    actorId&#63;&#58; number&#59;&#10;    account&#58; SupplierAccount&#59;&#10;    accounts&#58; SupplierAccount&#91;&#93;&#59;&#10;    canEdit&#58; boolean&#59;&#10;    now&#58; number&#59;&#10;&#125;&#41;</code></pre> | — | One supplier account: its windows, holds, agents, limits, model weights and ledger, with the admin commands when the person may use them. |
