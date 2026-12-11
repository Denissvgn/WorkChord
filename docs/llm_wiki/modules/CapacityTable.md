# CapacityTable Module

**Path:** `frontend/src/components/capacity/CapacityTable.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/CapacityTable.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/quota` | `QuotaUtilization` | Declaration | erased |
| `../../types/team` | `MemberWorkload`, `TeamMember` | Declaration | erased |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `../team/TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `../ui/OverflowMenu` | `OverflowMenu` | — | compiler-dependent |
| `./QuotaTargetEditor` | `QuotaTargetEditor` | — | compiler-dependent |
| `./quotaPlanning` | `currentEffect`, `quotaKey`, `quotaNumber` | — | compiler-dependent |
| `@tanstack/react-query` | `UseQueryResult` | Declaration | erased |
| `lucide-react` | `Bot`, `User` | — | compiler-dependent |
| `react` | `Fragment` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `CapacityTable` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacityTable.tsx"]
    n1["frontend/src/components/capacity/quotaPlanning.ts"]
    n2["frontend/src/components/capacity/QuotaTargetEditor.tsx"]
    n3["frontend/src/components/capacity/TeamList.tsx"]
    n4["frontend/src/components/common/Button.tsx"]
    n5["frontend/src/components/feedback/QueryState.tsx"]
    n6["frontend/src/components/team/TeamRecordLink.tsx"]
    n7["frontend/src/components/ui/OverflowMenu.tsx"]
    n8["frontend/src/types/quota.ts"]
    n9["frontend/src/types/team.ts"]
    n10["frontend/src/utils/formatDate.ts"]
    n11["frontend/src/utils/workNumbers.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n0 --> n10
    n0 --> n11
    n1 --> n8
    n2 --> n1
    n2 --> n4
    n2 --> n8
    n2 --> n11
    n3 --> n0
    n3 --> n4
    n3 --> n5
    n3 --> n8
    n3 --> n9
    n3 --> n11
    n5 --> n4
    n7 --> n4
    click n0 "../modules/CapacityTable.md"
    click n1 "../modules/quotaPlanning.md"
    click n2 "../modules/QuotaTargetEditor.md"
    click n3 "../modules/TeamList.md"
    click n4 "../modules/Button.md"
    click n5 "../modules/QueryState.md"
    click n6 "../modules/TeamRecordLink.md"
    click n7 "../modules/OverflowMenu.md"
    click n8 "../modules/quota.md"
    click n9 "../modules/types_team.md"
    click n10 "../modules/formatDate.md"
    click n11 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TeamList](../modules/TeamList.md) |
| Outbound | [quotaPlanning](../modules/quotaPlanning.md) |
| Outbound | [QuotaTargetEditor](../modules/QuotaTargetEditor.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [OverflowMenu](../modules/OverflowMenu.md) |
| Outbound | [quota](../modules/quota.md) |
| Outbound | [types_team](../modules/types_team.md) |
| Outbound | [formatDate](../modules/formatDate.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `CapacityTable` | <pre><code>&#40;&#123; members&#44; workloads&#44; onEdit&#44; onTimeOff&#44; onRemove&#44; removing&#44; iterationId&#44; quota&#44; editingTarget&#44; onEditTarget&#44; readOnlyReason &#125;&#58; &#123;&#10;    members&#58; TeamMember&#91;&#93;&#59; workloads&#58; UseQueryResult&#60;MemberWorkload&#62;&#91;&#93;&#59;&#10;    onEdit&#58; &#40;member&#58; TeamMember&#41; &#61;&#62; void&#59; onTimeOff&#58; &#40;id&#58; number&#41; &#61;&#62; void&#59;&#10;    onRemove&#58; &#40;member&#58; TeamMember&#41; &#61;&#62; void&#59; removing&#58; boolean&#59;&#10;    iterationId&#63;&#58; number&#59;&#10;    &#47;&#42;&#42; Agent rows that plan by supplier quota&#44; by capacity row id&#46; People and day&#45;based agent rows are not in it&#46; &#42;&#47;&#10;    quota&#63;&#58; Map&#60;number&#44; QuotaUtilization&#62;&#59;&#10;    &#47;&#42;&#42; The supplier model whose target is open for editing &#40;see &#96;&#96;quotaKey&#96;&#96;&#41;&#46; &#42;&#47;&#10;    editingTarget&#63;&#58; string &#124; null&#59;&#10;    onEditTarget&#63;&#58; &#40;key&#58; string &#124; null&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; Why a row cannot be edited&#44; given time off or removed &#40;a read&#45;only session&#41;&#59; each row action says it&#46; &#42;&#47;&#10;    readOnlyReason&#63;&#58; string &#124; null&#59;&#10;&#125;&#41;</code></pre> | — | — |
