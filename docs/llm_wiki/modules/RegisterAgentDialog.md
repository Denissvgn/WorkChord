# RegisterAgentDialog Module

**Path:** `frontend/src/components/team/RegisterAgentDialog.tsx`

## Description

_Auto-generated from `frontend/src/components/team/RegisterAgentDialog.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../hooks/useAdminView` | `useAdminView` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/api` | `api` | — | compiler-dependent |
| `../../services/operatingTeamService` | `refreshTeamScope` | — | compiler-dependent |
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRole` | Declaration | erased |
| `../../types/supplierQuota` | `AgentQuotaSource` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../admin/AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./AgentQuotaSourceFields` | `AgentQuotaSourceFields` | — | compiler-dependent |
| `./quotaCoverageModel` | `hasApprovedQuota` | — | compiler-dependent |
| `./roleAssignmentModes` | `ASSIGNMENT_MODES_FOR_ROLE` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `RegisterAgentDialog` |
| Constants | `ROLE_SCOPES`, `STABLE_KEY_PATTERN` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/RegisterAgentDialog.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/RegisterAgentDialog.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (1) |
| Outbound | `frontend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `RegisterAgentDialog` | `({ onClose }: { onClose: () => void })` | — | — |
