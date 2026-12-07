# sessionMode Module

**Path:** `frontend/src/utils/sessionMode.ts`

## Description

/**
 * Whether this tab runs on an agent's read-only admin session. Set by the identity provider from
 * `/auth/me`; read where no React context reaches, such as the wording of a refused request.
 */

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `isAgentAdminSessionMode`, `setAgentAdminSessionMode` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/admin/AgentAdminSession.test.tsx"]
    n1["frontend/src/features/identity/IdentityProvider.tsx"]
    n2["frontend/src/utils/apiError.ts"]
    n3["frontend/src/utils/sessionMode.ts"]
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n1 --> n3
    n2 --> n3
    click n0 "../modules/AgentAdminSession.test.md"
    click n1 "../modules/IdentityProvider.md"
    click n2 "../modules/apiError.md"
    click n3 "../modules/sessionMode.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentAdminSession.test](../modules/AgentAdminSession.test.md) |
| Inbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Inbound | [apiError](../modules/apiError.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `setAgentAdminSessionMode` | `(value: boolean)` | — | — |
| `isAgentAdminSessionMode` | `()` | — | — |
