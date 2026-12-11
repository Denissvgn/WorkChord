# AgentWaitingRemovalDialog Module

**Path:** `frontend/src/components/team/AgentWaitingRemovalDialog.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AgentWaitingRemovalDialog.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMemberSpec` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ConfirmDialog` | `ConfirmDialog` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./AgentTeamRemovalDialog` | `AgentTeamRemovalDialog` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentWaitingRemovalDialog` |
| Constants | `P` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/ConfirmDialog.tsx"]
    n2["frontend/src/components/feedback/QueryState.tsx"]
    n3["frontend/src/components/team/AgentTeamRemovalDialog.tsx"]
    n4["frontend/src/components/team/AgentWaitingRemovalDialog.tsx"]
    n5["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n6["frontend/src/components/team/TeamRecordLink.tsx"]
    n7["frontend/src/services/agentService.ts"]
    n8["frontend/src/types/agent.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n1 --> n0
    n2 --> n0
    n2 --> n9
    n3 --> n1
    n3 --> n2
    n3 --> n7
    n3 --> n9
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n5 --> n0
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n7 --> n8
    click n0 "../modules/Button.md"
    click n1 "../modules/ConfirmDialog.md"
    click n2 "../modules/QueryState.md"
    click n3 "../modules/AgentTeamRemovalDialog.md"
    click n4 "../modules/AgentWaitingRemovalDialog.md"
    click n5 "../modules/ConnectAgentSteps.md"
    click n6 "../modules/TeamRecordLink.md"
    click n7 "../modules/agentService.md"
    click n8 "../modules/types_agent.md"
    click n9 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [ConfirmDialog](../modules/ConfirmDialog.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [AgentTeamRemovalDialog](../modules/AgentTeamRemovalDialog.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AgentWaitingRemovalDialog` | <pre><code>&#40;&#123; teamKey&#44; teamName&#44; actor&#44; onClose&#44; onRemoved&#44; onTeamRemoved &#125;&#58; &#123;&#10;    teamKey&#58; string&#59;&#10;    teamName&#58; string&#59;&#10;    actor&#58; AgentTeamMemberSpec&#59;&#10;    onClose&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onRemoved&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onTeamRemoved&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
