# connectAgent.test Module

**Path:** `frontend/src/features/agentTeamSetup/connectAgent.test.ts`

## Description

_Auto-generated from `frontend/src/features/agentTeamSetup/connectAgent.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentTeamRuntimeIdentityStatus`, `AgentTeamStatus` | Declaration | erased |
| `./connectAgent` | `STEP_INDEX`, `connectIssue`, `connectivityCheck`, `isConnected`, `isLoopbackAddress`, `memberConnection`, `recoveryMembers`, `waitingMembers` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `waiting` |
| Module calls | `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/features/agentTeamSetup/connectAgent.test.ts"]
    n1["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n2["frontend/src/types/agent.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    click n0 "../modules/connectAgent.test.md"
    click n1 "../modules/connectAgent.md"
    click n2 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |
