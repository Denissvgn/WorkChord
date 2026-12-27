# CapacityTable Module

**Path:** `frontend/src/components/capacity/CapacityTable.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/CapacityTable.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/quota` | `QuotaUtilization` | Declaration | erased |
| `../../types/team` | `MemberWorkload`, `TeamMember` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorStatus` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../team/TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `../team/modelCardsModel` | `localIsoDate` | — | compiler-dependent |
| `../team/quotaAdminModel` | `quotaModelName` | — | compiler-dependent |
| `../ui/OverflowMenu` | `OverflowMenu` | — | compiler-dependent |
| `./QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `./QuotaTargetEditor` | `QuotaTargetEditor` | — | compiler-dependent |
| `./quotaPlanning` | `currentEffect`, `quotaKey`, `quotaNumber` | — | compiler-dependent |
| `@tanstack/react-query` | `UseQueryResult` | Specifier | compiler-dependent |
| `@tanstack/react-query` | `useQuery`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `Bot`, `User` | — | compiler-dependent |
| `react` | `Fragment` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `CapacityTable` |
| Constants | `AGENT_READING_MS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/capacity/CapacityTable.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/CapacityTable.md"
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
| typescript | 4 | 0 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `CapacityTable` | <pre><code>&#40;&#123; members&#44; workloads&#44; onEdit&#44; onTimeOff&#44; onRemove&#44; removing&#44; iterationId&#44; quota&#44; editingTarget&#44; onEditTarget&#44; readOnlyReason &#125;&#58; &#123;&#10;    members&#58; TeamMember&#91;&#93;&#59; workloads&#58; UseQueryResult&#60;MemberWorkload&#62;&#91;&#93;&#59;&#10;    onEdit&#58; &#40;member&#58; TeamMember&#41; &#61;&#62; void&#59; onTimeOff&#58; &#40;id&#58; number&#41; &#61;&#62; void&#59;&#10;    onRemove&#58; &#40;member&#58; TeamMember&#41; &#61;&#62; void&#59; removing&#58; boolean&#59;&#10;    iterationId&#63;&#58; number&#59;&#10;    &#47;&#42;&#42; Agent rows that plan by supplier quota&#44; by capacity row id&#46; People and day&#45;based agent rows are not in it&#46; &#42;&#47;&#10;    quota&#63;&#58; Map&#60;number&#44; QuotaUtilization&#62;&#59;&#10;    &#47;&#42;&#42; The supplier model whose target is open for editing &#40;see &#96;&#96;quotaKey&#96;&#96;&#41;&#46; &#42;&#47;&#10;    editingTarget&#63;&#58; string &#124; null&#59;&#10;    onEditTarget&#63;&#58; &#40;key&#58; string &#124; null&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; Why a row cannot be edited&#44; given time off or removed &#40;a read&#45;only session&#41;&#59; each row action says it&#46; &#42;&#47;&#10;    readOnlyReason&#63;&#58; string &#124; null&#59;&#10;&#125;&#41;</code></pre> | — | — |
