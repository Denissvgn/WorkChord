# agentAccess Module

**Path:** `frontend/src/utils/agentAccess.ts`

## Description

_Auto-generated from `frontend/src/utils/agentAccess.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AGENT_API_KEY_CHANGED_EVENT`, `AGENT_API_KEY_STORAGE_KEY`, `clearAgentApiKey`, `getAgentApiKey`, `hasAgentApiKey`, `setAgentApiKey` |
| Constants | `AGENT_API_KEY_STORAGE_KEY`, `AGENT_API_KEY_CHANGED_EVENT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/settings/AgentAccessPanel.tsx"]
    n1["frontend/src/components/team/ModelCardManagement.test.tsx"]
    n2["frontend/src/features/identity/IdentityProvider.tsx"]
    n3["frontend/src/hooks/useAgentAccess.ts"]
    n4["frontend/src/pages/destinationEmptyStates.test.tsx"]
    n5["frontend/src/pages/TeamPage.test.tsx"]
    n6["frontend/src/pages/TeamPage.transport.test.tsx"]
    n7["frontend/src/services/api.ts"]
    n8["frontend/src/utils/agentAccess.ts"]
    n0 --> n3
    n0 --> n8
    n1 --> n8
    n2 --> n7
    n2 --> n8
    n3 --> n8
    n4 --> n7
    n4 --> n8
    n5 --> n8
    n6 --> n2
    n6 --> n7
    n6 --> n8
    n7 --> n8
    click n0 "../modules/AgentAccessPanel.md"
    click n1 "../modules/ModelCardManagement.test.md"
    click n2 "../modules/IdentityProvider.md"
    click n3 "../modules/useAgentAccess.md"
    click n4 "../modules/destinationEmptyStates.test.md"
    click n5 "../modules/TeamPage.test.md"
    click n6 "../modules/TeamPage.transport.test.md"
    click n7 "../modules/api.md"
    click n8 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentAccessPanel](../modules/AgentAccessPanel.md) |
| Inbound | [ModelCardManagement.test](../modules/ModelCardManagement.test.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [useAgentAccess](../modules/useAgentAccess.md) |
| Inbound | [destinationEmptyStates.test](../modules/destinationEmptyStates.test.md) |
| Inbound | [TeamPage.test](../modules/TeamPage.test.md) |
| Inbound | [TeamPage.transport.test](../modules/TeamPage.transport.test.md) |
| Inbound | [api](../modules/api.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `getAgentApiKey` | `()` | — | — |
| `hasAgentApiKey` | `()` | — | — |
| `setAgentApiKey` | `(apiKey: string)` | — | — |
| `clearAgentApiKey` | `()` | — | — |
