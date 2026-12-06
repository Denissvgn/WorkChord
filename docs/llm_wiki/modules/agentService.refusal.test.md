# agentService.refusal.test Module

**Path:** `frontend/src/services/agentService.refusal.test.ts`

## Description

_Auto-generated from `frontend/src/services/agentService.refusal.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./agentService` | `agentService` | — | compiler-dependent |
| `./api` | `api`, `IDENTITY_EXPIRED_EVENT`, `setSessionIntegrity` | — | compiler-dependent |
| `axios` | `AxiosAdapter`, `InternalAxiosRequestConfig` | Declaration | erased |
| `axios` | `AxiosError` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `originalAdapter`, `ended`, `keyGatedReads`, `sessionReads` |
| Module calls | `ended = fn`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/services/agentService.refusal.test.ts"]
    n1["frontend/src/services/agentService.ts"]
    n2["frontend/src/services/api.ts"]
    n0 --> n1
    n0 --> n2
    n1 --> n2
    click n0 "../modules/agentService.refusal.test.md"
    click n1 "../modules/agentService.md"
    click n2 "../modules/api.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [api](../modules/api.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
