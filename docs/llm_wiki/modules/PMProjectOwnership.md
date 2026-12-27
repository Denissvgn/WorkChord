# PMProjectOwnership Module

**Path:** `frontend/src/components/team/PMProjectOwnership.tsx`

## Description

_Auto-generated from `frontend/src/components/team/PMProjectOwnership.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/requestFailure` | `useRequestFailure` | — | compiler-dependent |
| `../../features/agentTeamSetup/useRefocusAfterRefusal` | `useRefocusAfterRefusal` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamStatus` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryLoadingState` | — | compiler-dependent |
| `./RequestFailureText` | `RequestErrorState`, `RequestFailureText` | — | compiler-dependent |
| `./directoryModel` | `actorIdentityLabel` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PMProjectOwnership` |
| Constants | `p` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/PMProjectOwnership.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/PMProjectOwnership.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (4) |
| Outbound | `frontend` (10) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PMProjectOwnership` | `({ status }: { status: AgentTeamStatus })` | — | — |
