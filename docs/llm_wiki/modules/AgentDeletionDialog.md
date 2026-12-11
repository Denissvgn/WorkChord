# AgentDeletionDialog Module

**Path:** `frontend/src/components/team/AgentDeletionDialog.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AgentDeletionDialog.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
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
    n3["frontend/src/components/team/AgentDeletionDialog.tsx"]
    n4["frontend/src/components/team/TeamDirectory.tsx"]
    n5["frontend/src/services/teamService.ts"]
    n6["frontend/src/utils/apiError.ts"]
    n1 --> n6
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n5
    n3 --> n6
    n4 --> n1
    n4 --> n3
    n4 --> n5
    click n0 "../modules/ConfirmDialog.md"
    click n1 "../modules/QueryState.md"
    click n2 "../modules/toast.md"
    click n3 "../modules/AgentDeletionDialog.md"
    click n4 "../modules/TeamDirectory.md"
    click n5 "../modules/teamService.md"
    click n6 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Outbound | [ConfirmDialog](../modules/ConfirmDialog.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [toast](../modules/toast.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AgentDeletionDialog` | `({ actor, onClose }: { actor: { id: number; name: string }; onClose: () => void })` | — | — |
