# agentAccess Module

**Path:** `frontend/src/utils/agentAccess.ts`

## Description

_Auto-generated from `frontend/src/utils/agentAccess.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AGENT_API_KEY_CHANGED_EVENT`, `AGENT_API_KEY_STORAGE_KEY`, `AgentApiKeyChange`, `clearAgentApiKey`, `getAgentApiKey`, `hasAgentApiKey`, `setAgentApiKey` |
| Constants | `AGENT_API_KEY_STORAGE_KEY`, `AGENT_API_KEY_CHANGED_EVENT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/settings/AgentAccessPanel.tsx"]
    n1["frontend/src/components/team/ModelCardManagement.test.tsx"]
    n2["frontend/src/features/identity/IdentityProvider.keepRoute.test.tsx"]
    n3["frontend/src/features/identity/IdentityProvider.tsx"]
    n4["frontend/src/hooks/useAgentAccess.ts"]
    n5["frontend/src/pages/destinationEmptyStates.test.tsx"]
    n6["frontend/src/pages/TeamPage.test.tsx"]
    n7["frontend/src/pages/TeamPage.transport.test.tsx"]
    n8["frontend/src/services/api.ts"]
    n9["frontend/src/utils/agentAccess.ts"]
    n0 --> n4
    n0 --> n9
    n1 --> n9
    n2 --> n3
    n2 --> n8
    n2 --> n9
    n3 --> n8
    n3 --> n9
    n4 --> n9
    n5 --> n8
    n5 --> n9
    n6 --> n9
    n7 --> n3
    n7 --> n8
    n7 --> n9
    n8 --> n9
    click n0 "../modules/AgentAccessPanel.md"
    click n1 "../modules/ModelCardManagement.test.md"
    click n2 "../modules/IdentityProvider.keepRoute.test.md"
    click n3 "../modules/IdentityProvider.md"
    click n4 "../modules/useAgentAccess.md"
    click n5 "../modules/destinationEmptyStates.test.md"
    click n6 "../modules/TeamPage.test.md"
    click n7 "../modules/TeamPage.transport.test.md"
    click n8 "../modules/api.md"
    click n9 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentAccessPanel](../modules/AgentAccessPanel.md) |
| Inbound | [ModelCardManagement.test](../modules/ModelCardManagement.test.md) |
| Inbound | [IdentityProvider.keepRoute.test](../modules/IdentityProvider.keepRoute.test.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [useAgentAccess](../modules/useAgentAccess.md) |
| Inbound | [destinationEmptyStates.test](../modules/destinationEmptyStates.test.md) |
| Inbound | [TeamPage.test](../modules/TeamPage.test.md) |
| Inbound | [TeamPage.transport.test](../modules/TeamPage.transport.test.md) |
| Inbound | [api](../modules/api.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AgentApiKeyChange](../entities/AgentApiKeyChange.md) | Type alias | 3 | `'explicit' \| 'scope-cleanup'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `getAgentApiKey` | `()` | — | — |
| `hasAgentApiKey` | `()` | — | — |
| `setAgentApiKey` | `(apiKey: string)` | — | — |
| `clearAgentApiKey` | `(reason: AgentApiKeyChange = 'explicit')` | — | — |
