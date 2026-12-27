# TeamConnect Module

**Path:** `frontend/src/components/team/TeamConnect.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TeamConnect.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `newAgentIdentityNamespace` | — | compiler-dependent |
| `../../features/agentTeamSetup/teamQueries` | `TEAM_TARGETS_KEY`, `teamLabel`, `useTeamTargets` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamSetupTarget` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryLoadingState` | — | compiler-dependent |
| `../tasks/DraftDismissalDialog` | `DraftDismissalDialog` | — | compiler-dependent |
| `../tasks/useDraftDismissal` | `useDraftDismissal` | — | compiler-dependent |
| `./ConnectAgentSteps` | `ConnectOrigin` | Specifier | compiler-dependent |
| `./ConnectAgentSteps` | `ConnectAgentSteps` | — | compiler-dependent |
| `./RequestFailureText` | `RequestErrorState` | — | compiler-dependent |
| `@tanstack/react-query` | `useQueryClient` | — | compiler-dependent |
| `react` | `useCallback`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ConnectTeamLocation`, `TeamConnect` |
| Constants | `P`, `initialLocation` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/TeamConnect.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TeamConnect.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ConnectTeamLocation](../entities/ConnectTeamLocation.md) | Interface | 20 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TeamConnect` | <pre><code>&#40;&#123; location&#44; onNavigate&#44; profileId&#44; origin&#44; showTitle &#125;&#58; &#123;&#10;    location&#63;&#58; ConnectTeamLocation&#59;&#10;    onNavigate&#63;&#58; &#40;next&#58; ConnectTeamLocation&#44; options&#63;&#58; &#123; replace&#63;&#58; boolean &#125;&#41; &#61;&#62; void&#59;&#10;    profileId&#63;&#58; number&#59;&#10;    origin&#63;&#58; ConnectOrigin&#59;&#10;    showTitle&#63;&#58; boolean&#59;&#10;&#125;&#41;</code></pre> | — | — |
