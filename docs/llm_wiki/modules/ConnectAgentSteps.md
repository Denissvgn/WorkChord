# ConnectAgentSteps Module

**Path:** `frontend/src/components/team/ConnectAgentSteps.tsx`

## Description

The Connect tab: connects one agent through five answers (role, runtime, model, review, connect). The flow is: read the team status, topology and model catalog; build the manifest as the current topology plus the new member (`buildConnectedMember`); validate and request a plan fenced to the topology revision just read; the operator reviews the plan; apply only the create action with one idempotency key per candidate, so a retry after an unknown outcome reads the first receipt instead of creating a second agent. The server writes the member's key only to its credential folder, so no key reaches the page.

After an apply the page shows `ConnectionSteps` for the new member: install the package, start the runtime, let it acknowledge, then Check connection. A configured member and a connected one are separate states. A member whose key delivery was not confirmed is shown as needing recovery in Advanced instead of a handoff. Members that still wait are listed from the team's own status, so a handoff can be resumed after the page was left; the selected actor is held in the address, and choosing another actor while answers exist asks before replacing them. Server codes map to the step to fix through `connectIssue`, and the model choice keeps the runtime it was made for.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `AgentRuntime`, `ConnectIssue`, `MemberConnection` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `AGENT_RUNTIMES`, `CONNECT_STEPS`, `RUNTIME_PRODUCT_NAMES`, `SETUP_GUIDE_URL`, `STEP_INDEX`, `applyOutcomeUnknown`, `buildConnectedMember`, `connectIssue`, `currentPM`, `hasPM`, `memberConnection`, `hasPendingPM`, `newAgentIdentityNamespace`, `recoveryMembers`, `roleTemplate`, `runtimeOfMember`, `waitingMembers` | — | compiler-dependent |
| `../../features/agentTeamSetup/manifest` | `assertAgentTeamMasterSecretFree` | — | compiler-dependent |
| `../../features/agentTeamSetup/manifestLocations` | `ruleItems` | — | compiler-dependent |
| `../../features/agentTeamSetup/requestFailure` | `RequestFailure` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/requestFailure` | `codeLines`, `describeRuleItems`, `useRequestFailure` | — | compiler-dependent |
| `../../features/agentTeamSetup/teamQueries` | `TEAM_TARGETS_KEY`, `teamStartingPointsKey`, `teamStatusKey` | — | compiler-dependent |
| `../../features/agentTeamSetup/useRefocusAfterRefusal` | `useRefocusAfterRefusal` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/agent` | `AgentModelCatalogCreate`, `AgentModelCatalogEntry`, `AgentTeamMemberSpec`, `AgentTeamPlan`, `AgentTeamRole`, `ModelEffort` | Declaration | erased |
| `../../utils/agentReason` | `generatedAgentReason` | — | compiler-dependent |
| `../../utils/apiError` | `normalizeApiError` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../../utils/modelRouting` | `createAgentCommandMetadata` | — | compiler-dependent |
| `../admin/AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `../admin/AdminUnlockButton` | `AdminUnlockButton` | — | compiler-dependent |
| `../admin/useAdminUnlock` | `useAdminUnlock` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../settings/sharedUnlock` | `SharedUnlockContext` | — | compiler-dependent |
| `../ui/SlideOverDrawer` | `SlideOverDrawer` | — | compiler-dependent |
| `./AgentManifestWorkflow` | `AgentManifestWorkflow` | — | compiler-dependent |
| `./AgentWaitingRemovalDialog` | `AgentWaitingRemovalDialog` | — | compiler-dependent |
| `./ConnectSupplierAccount` | `ConnectSupplierAccount` | — | compiler-dependent |
| `./ConnectionState` | `MemberConnectionSummary` | — | compiler-dependent |
| `./ConnectionSteps` | `ConnectionSteps` | — | compiler-dependent |
| `./PMProjectOwnership` | `PMProjectOwnership` | — | compiler-dependent |
| `./ProfileSetupKey` | `ProfileSetupKey` | — | compiler-dependent |
| `./RequestFailureText` | `RequestFailureText` | — | compiler-dependent |
| `./ServerCodes` | `ServerCodes` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./directoryModel` | `actorIdentityLabel`, `catalogModelName`, `MODEL_EFFORT_LEVELS`, `REASONING_TIERS`, `reasoningTierLabel` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery`, `useQueryClient` | — | compiler-dependent |
| `axios` | `axios` | — | compiler-dependent |
| `react` | `useEffect`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ConnectActorSelection`, `ConnectAgentSteps`, `ConnectOrigin` |
| Constants | `emptyModel`, `tierOptions`, `tierLabels`, `P`, `MODEL_ERROR_MESSAGES`, `PREREQUISITES_URL`, `PAGE_CODES`, `OWN_SENTENCE`, `PLAN_OUT_OF_DATE`, `DELIVERY_UNCONFIRMED`, `DELIVERY_WARNING_CODE`, `PACKAGE_ISSUES` |
| Module calls | `PAGE_CODES = Set`, `OWN_SENTENCE = Set`, `PLAN_OUT_OF_DATE = Set`, `PACKAGE_ISSUES = Map` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/ConnectAgentSteps.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (2) |
| Outbound | `frontend` (33) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 35 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ConnectAgentStepsProps](../entities/ConnectAgentStepsProps.md) | Interface | 105 | `ConnectActorSelection` | — |
| [Candidate](../entities/ConnectAgentSteps_Candidate.md) | Type alias | 43 | `ReturnType<typeof buildConnectedMember> & { plan?: AgentTeamPlan; additionalPM?: boolean; existingActorId?: number }` | A member the Connect steps are working on. A resumed member has no plan: it already exists and only waits for its runtime. |
| [ModelErrorKind](../entities/ModelErrorKind.md) | Type alias | 66 | `'refused' \| 'input' \| 'unavailable'` | — |
| [ConnectOrigin](../entities/ConnectOrigin.md) | Type alias | 97 | `{ project?: string \| null; iteration?: string \| null }` | Where Connect was opened from, shown apart from the team it would change. |
| [ConnectActorSelection](../entities/ConnectActorSelection.md) | Type alias | 103 | `{ selectedActor?: string \| null; onSelectActor?: (actorKey: string \| null, options?: { replace?: boolean }) => void }` | Which waiting actor a handoff is open for. A host that keeps it in the address passes `selectedActor` (the actor key) and |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ConnectAgentSteps` | <pre><code>&#40;&#123;&#10;    showTitle &#61; true&#44; origin&#44; selectedActor&#44; onSelectActor&#44; profileId&#44; topologyKey&#44; teamName&#44; newTeamName&#44;&#10;    onCreated&#44; onDraftChange&#44; onTeamRemoved&#44;&#10;&#125;&#58; ConnectAgentStepsProps&#41;</code></pre> | — | — |
