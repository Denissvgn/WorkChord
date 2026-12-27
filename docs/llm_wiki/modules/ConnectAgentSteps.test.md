# ConnectAgentSteps.test Module

**Path:** `frontend/src/components/team/ConnectAgentSteps.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ConnectAgentSteps.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `currentPM`, `hasPM`, `runtimeSnippet` | — | compiler-dependent |
| `../../features/agentTeamSetup/masters` | `AGENT_TEAM_STEP_DEFINITIONS` | — | compiler-dependent |
| `../../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../test/adminAccessMock` | `adminAccess`, `keylessReader` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelCatalogEntry`, `AgentTeamApplyResponse`, `AgentTeamConnectRequest`, `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentTeamPlan`, `AgentTeamStatus` | Declaration | erased |
| `../../types/team` | `TeamMemberProfile` | Declaration | erased |
| `../ui/SlideOverDrawer` | `SlideOverDrawer` | — | compiler-dependent |
| `./ConnectAgentSteps` | `ConnectAgentSteps` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `axios` | `AxiosError` | — | compiler-dependent |
| `node:crypto` | `createHash` | — | compiler-dependent |
| `react-router-dom` | `useLocation`, `useNavigate`, `useSearchParams` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `teams`, `current`, `status`, `model` |
| Module calls | `mock`, `mock`, `mock`, `service = mocked`, `teams = mocked`, `beforeEach`, `afterEach`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/ConnectAgentSteps.test.tsx"]
    n1 --> n0
    click n1 "../modules/ConnectAgentSteps.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
