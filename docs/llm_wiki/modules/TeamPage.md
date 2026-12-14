# TeamPage Module

**Path:** `frontend/src/pages/TeamPage.tsx`

## Description

The Team tabs share the current URL: Members opens the people and agent directory, Models manages catalog entries and actor bindings, and Connect guides the operator through connecting an agent. Switching tabs drops the selected waiting actor, which belongs to the Connect step it was chosen in. The active tab supplies its own header action, and the Members drawer target is held here so the header can open it. Returning to Plan keeps the iteration context.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/common/Button` | `Button` | — | compiler-dependent |
| `../components/common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../components/planning/PlanReturnBar` | `PlanReturnBar` | — | compiler-dependent |
| `../components/team/ActorDirectoryBrowser` | `ActorDirectoryBrowser` | — | compiler-dependent |
| `../components/team/AgentModelAdministration` | `ModelHeaderActions` | Specifier | compiler-dependent |
| `../components/team/AgentModelAdministration` | `AgentModelAdministration` | — | compiler-dependent |
| `../components/team/AgentTeams` | `AgentTeams` | — | compiler-dependent |
| `../components/team/ModelCardManagement` | `ModelCardManagement` | — | compiler-dependent |
| `../components/team/OperatingTeams` | `OperatingTeams` | — | compiler-dependent |
| `../components/team/QuotaAdministration` | `QuotaAdministration` | — | compiler-dependent |
| `../components/team/RegisterAgentDialog` | `RegisterAgentDialog` | — | compiler-dependent |
| `../components/team/TaskModelPicker` | `TaskModelPicker` | — | compiler-dependent |
| `../components/team/TeamConnect` | `ConnectTeamLocation` | Specifier | compiler-dependent |
| `../components/team/TeamConnect` | `TeamConnect` | — | compiler-dependent |
| `../components/team/TeamDirectory` | `DrawerTarget` | Specifier | compiler-dependent |
| `../components/team/TeamDirectory` | `TeamDirectory` | — | compiler-dependent |
| `../components/ui` | `PageHeader`, `PageLayout` | — | compiler-dependent |
| `../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../features/scope/useScopeLink` | `useLinkScope` | — | compiler-dependent |
| `../navigation/teamRecords` | `recordId`, `teamCollection`, `taskReturnHref` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `Plus` | — | compiler-dependent |
| `react` | `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link`, `useSearchParams` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `default` |
| Constants | `TEAM_TABS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/pages/TeamPage.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TeamPage.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (5) |
| Outbound | `frontend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TeamTab](../entities/TeamTab.md) | Type alias | 25 | `(typeof TEAM_TABS)[number]` | — |
