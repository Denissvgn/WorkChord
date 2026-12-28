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
| `../../utils/modelRouting` | `toAgentAuditRationale` | — | compiler-dependent |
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
    n0["frontend"]
    n1["frontend/src/components/team/IdentityChangeRemedy.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/IdentityChangeRemedy.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `IdentityChangeRemedy` | `({ actorId }: { actorId: number })` | — | The remedy for an agent whose runtime identity changed: both identities, and for an operator the acknowledgement |
