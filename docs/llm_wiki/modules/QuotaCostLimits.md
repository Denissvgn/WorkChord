# QuotaCostLimits Module

**Path:** `frontend/src/components/team/QuotaCostLimits.tsx`

## Description

_Auto-generated from `frontend/src/components/team/QuotaCostLimits.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../types/supplierQuota` | `SupplierAccount` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../feedback/toast` | `useToast` | — | compiler-dependent |
| `./QuotaChangeDialog` | `QuotaChange` | Specifier | compiler-dependent |
| `./QuotaChangeDialog` | `QuotaChangeDialog` | — | compiler-dependent |
| `./quotaAdminModel` | `checkAllocations`, `formatQuotaAmount`, `monthWindow`, `parseAmount`, `toNumber` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react` | `useMemo`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `QuotaCostLimits` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/feedback/toast.ts"]
    n3["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n4["frontend/src/components/team/quotaAdminModel.ts"]
    n5["frontend/src/components/team/QuotaChangeDialog.tsx"]
    n6["frontend/src/components/team/QuotaCostLimits.tsx"]
    n7["frontend/src/services/supplierQuotaService.ts"]
    n8["frontend/src/types/supplierQuota.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n4 --> n8
    n5 --> n0
    n5 --> n1
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n6 --> n9
    n7 --> n8
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/toast.md"
    click n3 "../modules/QuotaAccountPanel.md"
    click n4 "../modules/quotaAdminModel.md"
    click n5 "../modules/QuotaChangeDialog.md"
    click n6 "../modules/QuotaCostLimits.md"
    click n7 "../modules/supplierQuotaService.md"
    click n8 "../modules/supplierQuota.md"
    click n9 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [toast](../modules/toast.md) |
| Outbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Outbound | [QuotaChangeDialog](../modules/QuotaChangeDialog.md) |
| Outbound | [supplierQuotaService](../modules/supplierQuotaService.md) |
| Outbound | [supplierQuota](../modules/supplierQuota.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Pending](../entities/QuotaCostLimits_Pending.md) | Type alias | 13 | <pre><code>&#124; &#123; kind&#58; &#39;total&#39;&#59; revision&#58; number&#59; amount&#58; number&#59; change&#58; QuotaChange &#125;&#10;    &#124; &#123; kind&#58; &#39;allocation&#39;&#59; revision&#58; number&#59; actorId&#58; number&#59; amount&#58; number&#59; change&#58; QuotaChange &#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `QuotaCostLimits` | `({ account, canEdit, actorId }: { actorId?: number; account: SupplierAccount; canEdit: boolean })` | — | An API account's total cost limit and each agent's share of it. The page refuses shares that sum above the |
