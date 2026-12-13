# TeamProfileManager Module

**Path:** `frontend/src/components/team/TeamProfileManager.tsx`

## Description

Profile and skill writes send the original complete observed revisions. Deletion confirmations capture independent immutable observations, and conflicts preserve input for explicit reapply. Skill drafts prevent selection from moving their owning profile. The create-profile and add-capability forms open on request, and the selected profile's detail leads the rail. An agent's drawer offers only profiles that route work for the actor's role, and a picked or newly created but not yet linked profile is guarded by `useDraftDismissal`, so Close or Escape asks before dropping it. The drawer also shows the connection steps of its agent through `ConnectionSteps`.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Select` | `Select` | — | compiler-dependent |
| `../../features/agentTeamSetup/teamQueries` | `useTeamTargets`, `teamLabel` | — | compiler-dependent |
| `../../features/agentTeamSetup/useWaitingAgents` | `useWaitingAgents` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../features/mutationFeedback` | `feedbackMessage` | — | compiler-dependent |
| `../../features/usePlanningObservation` | `usePlanningObservation` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/planningInputService` | `ObservedPlanningInput` | Specifier | compiler-dependent |
| `../../services/planningInputService` | `planningInputService` | — | compiler-dependent |
| `../../services/supplierQuotaService` | `supplierQuotaService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentTeamMemberSpec` | Declaration | erased |
| `../../types/supplierQuota` | `SupplierAccount` | Declaration | erased |
| `../../types/team` | `TeamMemberAssignmentMode`, `TeamMemberProfile`, `TeamMemberProfileCreate`, `TeamMemberProfileKind`, `TeamMemberProfileSkill`, `TeamMemberProfileSkillCreate`, `TeamMemberProfileUpdate` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../admin/AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../common/DisabledReason` | `DisabledReason` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/useConfirmDialog` | `useConfirmDialog` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `../tasks/DraftDismissalDialog` | `DraftDismissalDialog` | — | compiler-dependent |
| `../tasks/PersonCapacity` | `PersonCapacity` | — | compiler-dependent |
| `../tasks/useDraftDismissal` | `useDraftDismissal` | — | compiler-dependent |
| `../ui` | `SlideOverDrawer` | — | compiler-dependent |
| `./AgentQuotaCoveragePanel` | `AgentQuotaCoveragePanel` | — | compiler-dependent |
| `./ConnectionState` | `MemberConnectionSummary` | — | compiler-dependent |
| `./ConnectionSteps` | `ConnectionSteps` | — | compiler-dependent |
| `./IdentityChangeRemedy` | `IdentityChangeRemedy` | — | compiler-dependent |
| `./PMHarnessPanel` | `PMHarnessPanel` | — | compiler-dependent |
| `./ProfileMergeDialog` | `ProfileMergeDialog` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./directoryModel` | `AgentStatus`, `DirectoryActor`, `DirectoryRow` | Specifier | compiler-dependent |
| `./directoryModel` | `UNKNOWN_STATUS`, `actorIdentityLabel`, `actorName`, `connectionLabelKey`, `modelName`, `profileBeneath`, `rosterActorLabel`, `rowProfileName`, `statusKnown` | — | compiler-dependent |
| `./quotaAdminModel` | `formatQuotaAmount`, `toNumber` | — | compiler-dependent |
| `./roleAssignmentModes` | `ASSIGNMENT_MODES_FOR_ROLE` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `Plus`, `Trash2` | — | compiler-dependent |
| `react` | `RefObject` | Specifier | compiler-dependent |
| `react` | `useCallback`, `useEffect`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TeamProfileManager` |
| Constants | `PROFILE_KINDS`, `ASSIGNMENT_MODES`, `emptyProfileForm`, `emptySkillForm` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/TeamProfileManager.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TeamProfileManager.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (2) |
| Outbound | `frontend` (37) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 39 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [LinkProfileError](../entities/LinkProfileError.md) | Class | 575 | `Error` | — |
| [LinkStoppedError](../entities/LinkStoppedError.md) | Class | 580 | `Error` | Linking stopped before the agent was linked; the message says why and what, if anything, was left behind. |
| [TeamProfileManagerProps](../entities/TeamProfileManagerProps.md) | Interface | 107 | — | — |
| [FormBase](../entities/FormBase.md) | Interface | 123 | — | The profile as it was observed: the editable values and the revisions they were read at stay together. |
| [ProfileDrawerProps](../entities/ProfileDrawerProps.md) | Interface | 582 | — | — |
| [ObservedProfile](../entities/ObservedProfile.md) | Type alias | 119 | `ObservedPlanningInput<TeamMemberProfile>` | — |
| [ProfileContext](../entities/ProfileContext.md) | Type alias | 120 | `ReturnType<typeof usePlanningObservation<TeamMemberProfile>>` | — |
| [ProfileChoice](../entities/ProfileChoice.md) | Type alias | 386 | `{ kind: 'existing'; profileId: number } \| { kind: 'new' }` | The choice for an agent without a profile: an existing profile by id, or a new profile created for it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TeamProfileManager` | `({ row, ...drawer }: TeamProfileManagerProps)` | — | The drawer for one person or agent: profile, capabilities, default availability and, for an agent, its model. |
