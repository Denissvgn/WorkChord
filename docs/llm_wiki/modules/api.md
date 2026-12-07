# api Module

**Path:** `frontend/src/services/api.ts`

## Description

_Auto-generated from `frontend/src/services/api.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../utils/adminAccess` | `removeLegacyAdminApiKey` | — | compiler-dependent |
| `../utils/agentAccess` | `getAgentApiKey` | — | compiler-dependent |
| `./stepUp` | `requestStepUp`, `stepUpRequestFrom` | — | compiler-dependent |
| `axios` | `axios`, `AxiosHeaders` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `IDENTITY_EXPIRED_EVENT`, `default`, `setSessionIntegrity` |
| Constants | `IDENTITY_EXPIRED_EVENT`, `api` |
| Module calls | `removeLegacyAdminApiKey`, `api = create`, `use`, `use` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/services/api.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/api.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (51) |
| Outbound | `frontend` (3) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 54 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `setSessionIntegrity` | `(token: string \| null, sessionOnly: boolean)` | — | `sessionOnly`: the session is the credential (a person's, or an agent's read-only admin session), |
