# useRefocusAfterRefusal Module

**Path:** `frontend/src/features/agentTeamSetup/useRefocusAfterRefusal.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/useRefocusAfterRefusal.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../utils/focusLifecycle` | `captureFocusOrigin` | — | compiler-dependent |
| `react` | `useEffect`, `useRef`, `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useRefocusAfterRefusal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n1["frontend/src/components/team/AgentTeams.tsx"]
    n2["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n3["frontend/src/components/team/IdentityChangeRemedy.tsx"]
    n4["frontend/src/components/team/PMProjectOwnership.tsx"]
    n5["frontend/src/features/agentTeamSetup/useRefocusAfterRefusal.test.tsx"]
    n6["frontend/src/features/agentTeamSetup/useRefocusAfterRefusal.ts"]
    n7["frontend/src/utils/focusLifecycle.ts"]
    n0 --> n4
    n0 --> n6
    n0 --> n7
    n1 --> n0
    n1 --> n6
    n2 --> n0
    n2 --> n4
    n2 --> n6
    n3 --> n6
    n4 --> n6
    n5 --> n6
    n6 --> n7
    click n0 "../modules/AgentManifestWorkflow.md"
    click n1 "../modules/AgentTeams.md"
    click n2 "../modules/ConnectAgentSteps.md"
    click n3 "../modules/IdentityChangeRemedy.md"
    click n4 "../modules/PMProjectOwnership.md"
    click n5 "../modules/useRefocusAfterRefusal.test.md"
    click n6 "../modules/useRefocusAfterRefusal.md"
    click n7 "../modules/focusLifecycle.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [AgentTeams](../modules/AgentTeams.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [IdentityChangeRemedy](../modules/IdentityChangeRemedy.md) |
| Inbound | [PMProjectOwnership](../modules/PMProjectOwnership.md) |
| Inbound | [useRefocusAfterRefusal.test](../modules/useRefocusAfterRefusal.test.md) |
| Outbound | [focusLifecycle](../modules/focusLifecycle.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useRefocusAfterRefusal` | `(busy: boolean)` | — | Leaves a person where they were when a request is refused. A browser drops focus from a control that is disabled |
