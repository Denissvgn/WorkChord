# agentService.contract.test Module

**Path:** `frontend/src/services/agentService.contract.test.ts`

## Description

_Auto-generated from `frontend/src/services/agentService.contract.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../test/apiContract` | `ContractCall` | Specifier | compiler-dependent |
| `../test/apiContract` | `callFromAxiosArgs`, `contractViolations`, `expectContractCall`, `loadContract` | — | compiler-dependent |
| `../types/agent` | `AgentCommandMetadata`, `AgentTeamMaster`, `AgentTeamPlan`, `ModelCardImportReport` | Declaration | erased |
| `./agentService` | `agentService` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `contract`, `digest`, `manifest`, `plan`, `connection`, `metadata`, `cases` |
| Module calls | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `digest = repeat`, `describe`, `it`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/services/agentService.contract.test.ts"]
    n1["frontend/src/services/agentService.ts"]
    n2["frontend/src/test/apiContract.ts"]
    n3["frontend/src/types/agent.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n1 --> n3
    click n0 "../modules/agentService.contract.test.md"
    click n1 "../modules/agentService.md"
    click n2 "../modules/apiContract.md"
    click n3 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [apiContract](../modules/apiContract.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Method](../entities/agentService.contract.test_Method.md) | Type alias | 10 | `keyof typeof api` | — |
| [Case](../entities/agentService.contract.test_Case.md) | Type alias | 56 | `{ name: string; send: () => Promise<unknown>; method: string; url: string }` | — |
