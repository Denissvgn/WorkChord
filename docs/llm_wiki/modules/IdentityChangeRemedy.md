# IdentityChangeRemedy Module

**Path:** `frontend/src/components/team/IdentityChangeRemedy.tsx`

## Description

_Auto-generated from `frontend/src/components/team/IdentityChangeRemedy.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/requestFailure` | `useRequestFailure` | — | compiler-dependent |
| `../../features/agentTeamSetup/teamQueries` | `teamStatusOptions`, `useTeamTargets` | — | compiler-dependent |
| `../../features/agentTeamSetup/useRefocusAfterRefusal` | `useRefocusAfterRefusal` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/stepUp` | `stepUpRequestFrom` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `./RequestFailureText` | `RequestFailureText` | — | compiler-dependent |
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
    n3["frontend/src/components/team/RequestFailureText.tsx"]
    n4["frontend/src/components/team/TeamProfileManager.tsx"]
    n5["frontend/src/components/team/TeamRequestAdvice.test.tsx"]
    n6["frontend/src/features/agentTeamSetup/requestFailure.ts"]
    n7["frontend/src/features/agentTeamSetup/teamQueries.ts"]
    n8["frontend/src/features/agentTeamSetup/useRefocusAfterRefusal.ts"]
    n9["frontend/src/hooks/useAdminAccess.ts"]
    n10["frontend/src/services/agentService.ts"]
    n11["frontend/src/services/stepUp.ts"]
    n1 --> n2
    n1 --> n11
    n2 --> n0
    n2 --> n3
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n2 --> n11
    n3 --> n6
    n4 --> n0
    n4 --> n2
    n4 --> n7
    n4 --> n9
    n4 --> n10
    n5 --> n2
    n5 --> n6
    n7 --> n10
    click n0 "../modules/Button.md"
    click n1 "../modules/IdentityChangeRemedy.test.md"
    click n2 "../modules/IdentityChangeRemedy.md"
    click n3 "../modules/RequestFailureText.md"
    click n4 "../modules/TeamProfileManager.md"
    click n5 "../modules/TeamRequestAdvice.test.md"
    click n6 "../modules/requestFailure.md"
    click n7 "../modules/teamQueries.md"
    click n8 "../modules/useRefocusAfterRefusal.md"
    click n9 "../modules/useAdminAccess.md"
    click n10 "../modules/agentService.md"
    click n11 "../modules/stepUp.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [IdentityChangeRemedy.test](../modules/IdentityChangeRemedy.test.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Inbound | [TeamRequestAdvice.test](../modules/TeamRequestAdvice.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [RequestFailureText](../modules/RequestFailureText.md) |
| Outbound | [requestFailure](../modules/requestFailure.md) |
| Outbound | [teamQueries](../modules/teamQueries.md) |
| Outbound | [useRefocusAfterRefusal](../modules/useRefocusAfterRefusal.md) |
| Outbound | [useAdminAccess](../modules/useAdminAccess.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [stepUp](../modules/stepUp.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `IdentityChangeRemedy` | `({ actorId }: { actorId: number })` | — | The remedy for an agent whose runtime identity changed: both identities, and for an operator the acknowledgement |
