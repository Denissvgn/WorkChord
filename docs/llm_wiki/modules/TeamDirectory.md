# TeamDirectory Module

**Path:** `frontend/src/components/team/TeamDirectory.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TeamDirectory.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/useWaitingAgents` | `useWaitingAgents` | — | compiler-dependent |
| `../../features/firstRun/NextStepEmptyState` | `NextStepEmptyState` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../feedback/toast` | `useToast` | — | compiler-dependent |
| `../settings/AdminAccessPanel` | `AdminAccessPanel` | — | compiler-dependent |
| `../ui` | `PillTone` | Declaration | erased |
| `../ui` | `Pill`, `TableFrame` | — | compiler-dependent |
| `./TeamProfileManager` | `TeamProfileManager` | — | compiler-dependent |
| `./directoryModel` | `AgentStatus`, `DirectoryActor`, `DirectoryConnection`, `DirectoryRow`, `RosterState` | Specifier | compiler-dependent |
| `./directoryModel` | `buildDirectory`, `connectionLabelKey`, `distinctRole`, `indexTeamStatus`, `modelName`, `rosterActorLabel` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `Bot`, `User` | — | compiler-dependent |
| `react` | `ReactNode`, `RefObject` | Specifier | compiler-dependent |
| `react` | `useEffect`, `useMemo`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DrawerTarget`, `TeamDirectory` |
| Constants | `MAX_CHIPS`, `CLOCK_TICK_MS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/TeamDirectory.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TeamDirectory.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (1) |
| Outbound | `frontend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DrawerTarget](../entities/DrawerTarget.md) | Type alias | 54 | `{ mode: 'add' } \| { mode: 'edit'; key: string } \| null` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TeamDirectory` | <pre><code>&#40;&#123; drawer&#44; onDrawerChange&#44; onEmptyChange&#44; drawerFallbackFocusRef &#125;&#58; &#123;&#10;    drawer&#58; DrawerTarget&#59;&#10;    onDrawerChange&#58; &#40;target&#58; DrawerTarget&#41; &#61;&#62; void&#59;&#10;    onEmptyChange&#63;&#58; &#40;empty&#58; boolean&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; Where focus goes when the drawer closes and the control that opened it is gone&#46; &#42;&#47;&#10;    drawerFallbackFocusRef&#63;&#58; RefObject&#60;HTMLElement &#124; null&#62;&#59;&#10;&#125;&#41;</code></pre> | — | Everyone who can do work in one table; a row opens the drawer for that person or agent. |
