# OperatingTeams.test Module

**Path:** `frontend/src/components/team/OperatingTeams.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/OperatingTeams.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `TeamTransition` | Declaration | erased |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./ActorDirectoryBrowser` | `ActorDirectoryBrowser` | — | compiler-dependent |
| `./OperatingTeams` | `OperatingTeams` | — | compiler-dependent |
| `./TeamReview` | `TeamReview` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `alice`, `assistant`, `report` |
| Module calls | `service = hoisted`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/ActorDirectoryBrowser.tsx"]
    n1["frontend/src/components/team/OperatingTeams.test.tsx"]
    n2["frontend/src/components/team/OperatingTeams.tsx"]
    n3["frontend/src/components/team/TeamReview.tsx"]
    n4["frontend/src/services/operatingTeamService.ts"]
    n5["frontend/src/services/projectService.ts"]
    n6["frontend/src/services/teamService.ts"]
    n7["frontend/src/test/identityFixtures.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n4
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n2 --> n0
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n3 --> n4
    n3 --> n5
    click n0 "../modules/ActorDirectoryBrowser.md"
    click n1 "../modules/OperatingTeams.test.md"
    click n2 "../modules/OperatingTeams.md"
    click n3 "../modules/TeamReview.md"
    click n4 "../modules/operatingTeamService.md"
    click n5 "../modules/projectService.md"
    click n6 "../modules/teamService.md"
    click n7 "../modules/identityFixtures.md"
    click n8 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ActorDirectoryBrowser](../modules/ActorDirectoryBrowser.md) |
| Outbound | [OperatingTeams](../modules/OperatingTeams.md) |
| Outbound | [TeamReview](../modules/TeamReview.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |
| Outbound | [projectService](../modules/projectService.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
