# IdentityChangeRemedy Module

**Path:** `frontend/src/components/team/IdentityChangeRemedy.tsx`

## Description

_Auto-generated from `frontend/src/components/team/IdentityChangeRemedy.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/teamQueries` | `teamStatusOptions`, `useTeamTargets` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/stepUp` | `stepUpRequestFrom` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `IdentityChangeRemedy` |
| Constants | `P` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/team/IdentityChangeRemedy.test.tsx"]
    n2["frontend/src/components/team/IdentityChangeRemedy.tsx"]
    n3["frontend/src/components/team/TeamProfileManager.tsx"]
    n4["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n5["frontend/src/hooks/useAdminAccess.ts"]
    n6["frontend/src/services/agentService.ts"]
    n7["frontend/src/services/stepUp.ts"]
    n8["frontend/src/utils/apiError.ts"]
    n1 --> n2
    n1 --> n7
    n2 --> n0
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n3 --> n0
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n8
    n4 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/IdentityChangeRemedy.test.md"
    click n2 "../modules/IdentityChangeRemedy.md"
    click n3 "../modules/TeamProfileManager.md"
    click n4 "../modules/teamQueries.md"
    click n5 "../modules/useAdminAccess.md"
    click n6 "../modules/agentService.md"
    click n7 "../modules/stepUp.md"
    click n8 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [IdentityChangeRemedy.test](../modules/IdentityChangeRemedy.test.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [teamQueries](../modules/teamQueries.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [stepUp](../modules/stepUp.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `IdentityChangeRemedy` | `({ actorId }: { actorId: number })` | — | The remedy for an agent whose runtime identity changed: both identities, and for an operator the acknowledgement |
