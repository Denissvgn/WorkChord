# AgentCommandMetadata

**Location:** `frontend/src/types/agent.ts:98`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentCommandMetadata` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `idempotencyKey` | `string` | Yes | — | — |
| `rationale` | `string` | Yes | — | — |
| `correlationId` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentCommandMetadata (frontend/src/types/agent.ts)"]
    n1["frontend/src/services/agentService.contract.test.ts"]
    n2["frontend/src/services/agentService.test.ts"]
    n3["frontend/src/services/agentService.ts"]
    n4["createAgentCommandMetadata (frontend/src/utils/modelRouting.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/agentService.contract.test.md"
    click n2 "../modules/agentService.test.md"
    click n3 "../modules/agentService.md"
    click n4 "../modules/modelRouting.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `correlationId`, `idempotencyKey`, `rationale` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentService.contract.test` | import | [agentService.contract.test](../modules/agentService.contract.test.md) | — |
| `agentService.test` | import | [agentService.test](../modules/agentService.test.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |
| `createAgentCommandMetadata` | type_reference | [modelRouting](../modules/modelRouting.md) | — |
