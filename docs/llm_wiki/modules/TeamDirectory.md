# TeamDirectory Module

**Path:** `frontend/src/components/team/TeamDirectory.tsx`

## Description

The Members tab: one table of everyone who can do work, people and agents together, built by `buildDirectory` from the profiles, the actor roster, the bound models and the server's team status. Selecting a row opens the member drawer (a profile editor with connection steps for an agent), and the drawer target is held by the page so the header can open it.

Agent connection cells show the shared state from the team status where it covers the actor and fall back to the roster's last contact otherwise; when the roster cannot be read every agent shows Unknown rather than a cached state. The roster, bindings and team status are read again on a timer while the page is open. Last contact never says an agent is connected or can take work.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/teamQueries` | `refusedRead` | — | compiler-dependent |
| `../../features/firstRun/NextStepEmptyState` | `NextStepEmptyState` | — | compiler-dependent |
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../admin/AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../ui` | `PillTone` | Declaration | erased |
| `../ui` | `Pill`, `TableFrame` | — | compiler-dependent |
| `./AgentDeletionDialog` | `AgentDeletionDialog` | — | compiler-dependent |
| `./TeamCleanupDialog` | `TeamCleanupDialog` | — | compiler-dependent |
| `./TeamProfileManager` | `TeamProfileManager` | — | compiler-dependent |
| `./directoryModel` | `AgentStatus`, `DirectoryActor`, `DirectoryConnection`, `DirectoryRow`, `RosterState` | Specifier | compiler-dependent |
| `./directoryModel` | `actorName`, `actorShortLabel`, `buildDirectory`, `connectionKey`, `connectionLabelKey`, `heldRoles`, `modelKey`, `modelName`, `profileBeneath`, `singleAgent`, `rosterActorLabel`, `sameForAllActors` | — | compiler-dependent |
| `./teamDirectory.css` | — | — | present |
| `./useDirectoryTeams` | `useDirectoryTeams` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `AlertTriangle`, `Bot`, `User` | — | compiler-dependent |
| `react` | `ReactNode`, `RefObject` | Specifier | compiler-dependent |
| `react` | `useEffect`, `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DrawerTarget`, `TeamDirectory` |
| Constants | `MAX_CHIPS`, `PM_HOLDS_WORK_EXECUTE`, `CLOCK_TICK_MS` |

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
| Outbound | `frontend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DrawerTarget](../entities/DrawerTarget.md) | Type alias | 56 | `{ mode: 'add' } \| { mode: 'edit'; key: string } \| null` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TeamDirectory` | <pre><code>&#40;&#123; drawer&#44; onDrawerChange&#44; onEmptyChange&#44; drawerFallbackFocusRef &#125;&#58; &#123;&#10;    drawer&#58; DrawerTarget&#59;&#10;    onDrawerChange&#58; &#40;target&#58; DrawerTarget&#41; &#61;&#62; void&#59;&#10;    onEmptyChange&#63;&#58; &#40;empty&#58; boolean&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; Where focus goes when the drawer closes and the control that opened it is gone&#46; &#42;&#47;&#10;    drawerFallbackFocusRef&#63;&#58; RefObject&#60;HTMLElement &#124; null&#62;&#59;&#10;&#125;&#41;</code></pre> | — | Everyone who can do work in one table; a row opens the drawer for that person or agent. |
