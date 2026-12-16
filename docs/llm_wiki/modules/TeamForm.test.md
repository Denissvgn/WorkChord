# TeamForm.test Module

**Path:** `frontend/src/components/capacity/TeamForm.test.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/TeamForm.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `DirectoryActor` | Declaration | erased |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/team` | `TeamMember` | Declaration | erased |
| `./TeamForm` | `TeamForm` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `roster`, `people`, `planningMock`, `teamServiceMock` |
| Module calls | `roster = hoisted`, `mock`, `planningMock = hoisted`, `mock`, `teamServiceMock = hoisted`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/TeamForm.test.tsx"]
    n1["frontend/src/components/capacity/TeamForm.tsx"]
    n2["frontend/src/services/operatingTeamService.ts"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n4["frontend/src/types/team.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n2
    n1 --> n4
    click n0 "../modules/TeamForm.test.md"
    click n1 "../modules/TeamForm.md"
    click n2 "../modules/operatingTeamService.md"
    click n3 "../modules/renderWithProviders.md"
    click n4 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TeamForm](../modules/TeamForm.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_team](../modules/types_team.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
