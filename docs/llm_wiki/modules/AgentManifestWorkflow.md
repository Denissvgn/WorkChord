# AgentManifestWorkflow Module

**Path:** `frontend/src/components/team/AgentManifestWorkflow.tsx`

## Description

The Advanced manifest workflow: edit, validate, dry-run plan and apply a team manifest as JSON. Each dry run first reads the team status again and sends both the configured team's `topology_key` and its revision. A refusal is shown in its own recovery panel: an identity mismatch (the draft names another topology, so refreshing cannot help and the editor offers to set the draft's `topology_key`) is kept apart from a revision conflict (read the team again). Safe updates can be applied together; authority changes and confirmations keep their own step, and plans that change nothing lead to a summary. This is also where an unconfirmed key delivery is recovered.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `../../components/common/Select` | `Select` | — | compiler-dependent |
| `../../components/feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../../components/feedback/toast` | `useToast` | — | compiler-dependent |
| `../../components/layout/Breadcrumbs` | `Breadcrumbs` | — | compiler-dependent |
| `../../components/settings/AdminAccessGate` | `AdminAccessGate` | — | compiler-dependent |
| `../../components/settings/AgentTeamManifestPreview` | `AgentTeamManifestPreview` | — | compiler-dependent |
| `../../components/settings/AgentTeamStepList` | `AgentTeamStepList` | — | compiler-dependent |
| `../../components/ui/MasterProgress` | `MasterProgress` | — | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `buildRecoveryManifest` | — | compiler-dependent |
| `../../features/agentTeamSetup/manifest` | `parseAgentTeamMasterEditor` | — | compiler-dependent |
| `../../features/agentTeamSetup/manifestCodes` | `useManifestCodeText` | — | compiler-dependent |
| `../../features/agentTeamSetup/manifestLocations` | `EditorIssue` | Declaration | erased |
| `../../features/agentTeamSetup/manifestLocations` | `addManifestSection`, `fieldIssues`, `lineForExactPath`, `lineRange`, `pathIssue`, `syntaxIssue` | — | compiler-dependent |
| `../../features/agentTeamSetup/requestFailure` | `useRequestFailure` | — | compiler-dependent |
| `../../features/agentTeamSetup/statusScopes` | `RuntimeReadinessState`, `SessionAuthorityState`, `TopologyConfigurationState` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/statusScopes` | `deriveAgentTeamStatusScopes` | — | compiler-dependent |
| `../../features/agentTeamSetup/teamQueries` | `TEAM_TARGETS_KEY`, `teamLabel`, `teamStartingPointsKey` | — | compiler-dependent |
| `../../features/agentTeamSetup/useAgentTeamReadiness` | `useAgentTeamReadiness` | — | compiler-dependent |
| `../../features/agentTeamSetup/useRefocusAfterRefusal` | `useRefocusAfterRefusal` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../hooks/useAgentReasonRefusal` | `useAgentReasonRefusal` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentCommandMetadata`, `AgentTeamApplyResponse`, `AgentTeamMaster`, `AgentTeamPlan`, `AgentTeamPlanAction`, `AgentTeamSetupTarget`, `AgentTeamValidation` | Declaration | erased |
| `../../utils/apiError` | `normalizeApiError` | — | compiler-dependent |
| `../../utils/focusLifecycle` | `captureFocusOrigin`, `focusOwnedTarget` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../../utils/modelRouting` | `createAgentCommandMetadata` | — | compiler-dependent |
| `../common/UnsavedLeaveGuard` | `UnsavedLeaveGuard` | — | compiler-dependent |
| `../common/leaveGuardBypass` | `navigateWithoutLeaveGuards` | — | compiler-dependent |
| `./AgentTeamRemovalDialog` | `AgentTeamRemovalDialog` | — | compiler-dependent |
| `./PMProjectOwnership` | `PMProjectOwnership` | — | compiler-dependent |
| `./RequestFailureText` | `RequestErrorState`, `RequestFailureText` | — | compiler-dependent |
| `./RuntimeIdentity` | `RuntimeIdentity` | — | compiler-dependent |
| `./ServerCodes` | `ServerCodes` | — | compiler-dependent |
| `./TeamManifestForm` | `TeamManifestForm` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `axios` | `axios` | — | compiler-dependent |
| `lucide-react` | `ChevronDown`, `CircleAlert`, `KeyRound`, `RefreshCw` | — | compiler-dependent |
| `react` | `useEffect`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `default` |
| Constants | `topologyTone`, `authorityTone`, `runtimeTone`, `AGENT_TEAM_OPERATION_KEYS`, `EXTRA_SCOPE_WARNING_KEYS`, `AGENT_TEAM_RECONCILIATION_KEYS`, `AGENT_TEAM_APPLY_STATUS_KEYS`, `AGENT_TEAM_APPLY_STATUS_TONES`, `AGENT_TEAM_ACTION_STATUS_KEYS`, `AGENT_TEAM_ACTION_STATUS_TONES` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/AgentManifestWorkflow.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (5) |
| Outbound | `frontend` (35) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

> All 40 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [WorkflowFocusIntent](../entities/WorkflowFocusIntent.md) | Interface | 192 | — | — |
| [WorkflowProps](../entities/WorkflowProps.md) | Interface | 245 | — | — |
| [PlanConflict](../entities/PlanConflict.md) | Type alias | 65 | <pre><code>&#124; &#123; kind&#58; &#39;identity&#39;&#59; editor&#58; string&#59; draftKey&#58; string&#59; teamKey&#58; string &#124; null &#125;&#10;    &#124; &#123; kind&#58; &#39;revision&#39;&#59; editor&#58; string&#59; expected&#58; number &#124; null&#59; current&#58; number &#124; null &#125;</code></pre> | Why a dry run was refused before planning. A draft for another topology cannot be |
| [StatusTone](../entities/StatusTone.md) | Type alias | 112 | `'done' \| 'warn' \| 'blocked' \| 'opt' \| 'accent'` | — |
| [AgentTeamActionReceiptStatus](../entities/AgentTeamActionReceiptStatus.md) | Type alias | 189 | `AgentTeamApplyResponse['receipts'][number]['status']` | — |
| [WorkflowFocusTarget](../entities/WorkflowFocusTarget.md) | Type alias | 190 | `'plan' \| 'receipt'` | — |
