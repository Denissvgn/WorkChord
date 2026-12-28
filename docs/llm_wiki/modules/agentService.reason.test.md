# agentService.reason.test Module

**Path:** `frontend/src/services/agentService.reason.test.ts`

## Description

_Auto-generated from `frontend/src/services/agentService.reason.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../utils/modelRouting` | `createAgentCommandMetadata` | — | compiler-dependent |
| `./agentService` | `agentService` | — | compiler-dependent |
| `./api` | `api` | — | compiler-dependent |
| `axios` | `AxiosResponse`, `InternalAxiosRequestConfig` | Declaration | erased |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `METHODS`, `TEXTS`, `originalAdapter`, `sent` |
| Module calls | `sent = fn`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/services/agentService.reason.test.ts"]
    n1["frontend/src/services/agentService.ts"]
    n2["frontend/src/services/api.ts"]
    n3["frontend/src/utils/modelRouting.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n1 --> n2
    click n0 "../modules/agentService.reason.test.md"
    click n1 "../modules/agentService.md"
    click n2 "../modules/api.md"
    click n3 "../modules/modelRouting.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [modelRouting](../modules/modelRouting.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
