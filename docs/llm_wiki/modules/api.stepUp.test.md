# api.stepUp.test Module

**Path:** `frontend/src/services/api.stepUp.test.ts`

## Description

_Auto-generated from `frontend/src/services/api.stepUp.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../utils/adminAccess` | `removeLegacyAdminApiKey` | — | compiler-dependent |
| `./api` | `api`, `setSessionIntegrity` | — | compiler-dependent |
| `./stepUp` | `currentStepUp`, `elevationSignInUrl`, `settleStepUp`, `stepUpRequestFrom` | — | compiler-dependent |
| `axios` | `AxiosResponse`, `InternalAxiosRequestConfig` | Declaration | erased |
| `axios` | `AxiosError` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |
| Unresolved `dynamic-import` | — (line 50; deferred) | — | unclassified |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `originalAdapter`, `server` |
| Module calls | `server = fn`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/services/api.stepUp.test.ts"]
    n1["frontend/src/services/api.ts"]
    n2["frontend/src/services/stepUp.ts"]
    n3["frontend/src/utils/adminAccess.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n1 --> n3
    click n0 "../modules/api.stepUp.test.md"
    click n1 "../modules/api.md"
    click n2 "../modules/stepUp.md"
    click n3 "../modules/adminAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [api](../modules/api.md) |
| Outbound | [stepUp](../modules/stepUp.md) |
| Outbound | [adminAccess](../modules/adminAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
