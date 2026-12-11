# PMHarnessPanel Module

**Path:** `frontend/src/components/team/PMHarnessPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/team/PMHarnessPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `AgentRuntime` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `AGENT_RUNTIMES`, `RUNTIME_PRODUCT_NAMES`, `SETUP_GUIDE_URL` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `PMHarnessAttach`, `PMHarnessHandoff` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./CopyableBlock` | `CopyableBlock` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PMHarnessPanel` |
| Constants | `p` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/common/Select.tsx"]
    n3["frontend/src/components/feedback/QueryState.tsx"]
    n4["frontend/src/components/team/CopyableBlock.tsx"]
    n5["frontend/src/components/team/PMHarnessPanel.tsx"]
    n6["frontend/src/components/team/TeamProfileManager.tsx"]
    n7["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n8["frontend/src/services/agentService.ts"]
    n9["frontend/src/types/agent.ts"]
    n10["frontend/src/utils/apiError.ts"]
    n11["frontend/src/utils/formatDate.ts"]
    n2 --> n1
    n3 --> n0
    n3 --> n10
    n4 --> n0
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n5
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n7 --> n9
    n8 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/Select.md"
    click n3 "../modules/QueryState.md"
    click n4 "../modules/CopyableBlock.md"
    click n5 "../modules/PMHarnessPanel.md"
    click n6 "../modules/TeamProfileManager.md"
    click n7 "../modules/connectAgent.md"
    click n8 "../modules/agentService.md"
    click n9 "../modules/types_agent.md"
    click n10 "../modules/apiError.md"
    click n11 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [CopyableBlock](../modules/CopyableBlock.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PMHarnessPanel` | <pre><code>&#40;&#123; actorId&#44; actorName&#44; server&#44; accountName &#125;&#58; &#123;&#10;    actorId&#58; number&#59;&#10;    actorName&#58; string&#59;&#10;    server&#58; string&#59;&#10;    accountName&#63;&#58; string&#59;&#10;&#125;&#41;</code></pre> | — | — |
