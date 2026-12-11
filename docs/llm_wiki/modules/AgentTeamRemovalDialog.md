# AgentTeamRemovalDialog Module

**Path:** `frontend/src/components/team/AgentTeamRemovalDialog.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AgentTeamRemovalDialog.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/ConfirmDialog` | `ConfirmDialog` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentTeamRemovalDialog` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/ConfirmDialog.tsx"]
    n1["frontend/src/components/feedback/QueryState.tsx"]
    n2["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n3["frontend/src/components/team/AgentTeamRemovalDialog.tsx"]
    n4["frontend/src/components/team/AgentWaitingRemovalDialog.tsx"]
    n5["frontend/src/services/agentService.ts"]
    n6["frontend/src/utils/apiError.ts"]
    n1 --> n6
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n2 --> n6
    n3 --> n0
    n3 --> n1
    n3 --> n5
    n3 --> n6
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n4 --> n5
    n4 --> n6
    click n0 "../modules/ConfirmDialog.md"
    click n1 "../modules/QueryState.md"
    click n2 "../modules/AgentManifestWorkflow.md"
    click n3 "../modules/AgentTeamRemovalDialog.md"
    click n4 "../modules/AgentWaitingRemovalDialog.md"
    click n5 "../modules/agentService.md"
    click n6 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [AgentWaitingRemovalDialog](../modules/AgentWaitingRemovalDialog.md) |
| Outbound | [ConfirmDialog](../modules/ConfirmDialog.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AgentTeamRemovalDialog` | <pre><code>&#40;&#123; teamKey&#44; onClose&#44; onRemoved &#125;&#58; &#123;&#10;    teamKey&#58; string&#59;&#10;    onClose&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onRemoved&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
