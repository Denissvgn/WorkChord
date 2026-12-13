# AgentDeletionDialog Module

**Path:** `frontend/src/components/team/AgentDeletionDialog.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AgentDeletionDialog.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `actorDirectoryKey` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |
| `../common/ConfirmDialog` | `ConfirmDialog` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../feedback/toast` | `useToast` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentDeletionDialog` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/ConfirmDialog.tsx"]
    n1["frontend/src/components/feedback/QueryState.tsx"]
    n2["frontend/src/components/feedback/toast.ts"]
    n3["frontend/src/components/team/ActorDirectoryBrowser.tsx"]
    n4["frontend/src/components/team/AgentDeletionDialog.tsx"]
    n5["frontend/src/components/team/TeamDirectory.tsx"]
    n6["frontend/src/services/operatingTeamService.ts"]
    n7["frontend/src/services/teamService.ts"]
    n8["frontend/src/utils/apiError.ts"]
    n1 --> n8
    n3 --> n1
    n3 --> n4
    n3 --> n6
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n5 --> n1
    n5 --> n4
    n5 --> n7
    click n0 "../modules/ConfirmDialog.md"
    click n1 "../modules/QueryState.md"
    click n2 "../modules/toast.md"
    click n3 "../modules/ActorDirectoryBrowser.md"
    click n4 "../modules/AgentDeletionDialog.md"
    click n5 "../modules/TeamDirectory.md"
    click n6 "../modules/operatingTeamService.md"
    click n7 "../modules/teamService.md"
    click n8 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ActorDirectoryBrowser](../modules/ActorDirectoryBrowser.md) |
| Inbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Outbound | [ConfirmDialog](../modules/ConfirmDialog.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [toast](../modules/toast.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AgentDeletionDialog` | <pre><code>&#40;&#123; actor&#44; onClose&#44; onRemoved &#125;&#58; &#123;&#10;    actor&#58; &#123; id&#58; number&#59; name&#58; string &#125;&#59; onClose&#58; &#40;&#41; &#61;&#62; void&#59; onRemoved&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
