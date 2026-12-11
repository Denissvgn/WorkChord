# AgentModelAdministration Module

**Path:** `frontend/src/components/team/AgentModelAdministration.tsx`

## Description

The Models tab. It reads the catalog, the actor bindings and the roster through their separate APIs, and lets an administrator create or edit a catalog entry or binding in a drawer. Every change is confirmed through `AuditedChangeDialog`, which names the operation, the exact model (and actor) and the live assignments it touches, and asks for a rationale. Successful changes invalidate the catalog, bindings, roster and routing previews.

A revision conflict exposes the current revision; taking the latest keeps the draft and only the editable fields count as edits. Each drawer is guarded by `useDraftDismissal`, so closing or leaving with unsaved edits asks first (`DraftDismissalDialog`). Editing a field that makes the entry a different model run clears its verification keys on the server unless the operator keeps them. The admin key is requested on this tab itself.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Select` | `Select` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../hooks/useAdminView` | `useAgentAdminSession` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `AgentModelBindingCreate`, `AgentModelCatalogCreate`, `AgentModelCatalogEntry`, `ModelEffort` | Declaration | erased |
| `../../utils/apiError` | `normalizeApiError` | — | compiler-dependent |
| `../../utils/modelRouting` | `createAgentCommandMetadata`, `parseRoutingTags` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../admin/AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `../admin/AdminUnlockButton` | `AdminUnlockButton` | — | compiler-dependent |
| `../admin/useAdminUnlock` | `useAdminUnlock` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../common/Checkbox` | `Checkbox` | — | compiler-dependent |
| `../common/Input` | `Input`, `RequiredIndicator` | — | compiler-dependent |
| `../common/useConfirmDialog` | `useConfirmDialog` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../feedback/toast` | `useToast` | — | compiler-dependent |
| `../tasks/DraftDismissalDialog` | `DraftDismissalDialog` | — | compiler-dependent |
| `../tasks/useDraftDismissal` | `useDraftDismissal` | — | compiler-dependent |
| `../ui` | `InlineEmptyState` | — | compiler-dependent |
| `../ui/OverflowMenu` | `OverflowMenuItem` | Declaration | erased |
| `../ui/SlideOverDrawer` | `SlideOverDrawer` | — | compiler-dependent |
| `./AuditedChangeDialog` | `AuditedChangeDialog` | — | compiler-dependent |
| `./ModelBindings` | `ModelBindings` | — | compiler-dependent |
| `./ModelCatalog` | `ModelCatalog` | — | compiler-dependent |
| `./ModelCleanupDialog` | `ModelCleanupDialog` | — | compiler-dependent |
| `./ModelQuotaLinks` | `ModelQuotaLinks` | — | compiler-dependent |
| `./auditedChange` | `AuditedChange`, `AuditedOperation` | Specifier | compiler-dependent |
| `./auditedChange` | `catalogLiveAssignments` | — | compiler-dependent |
| `./directoryModel` | `MODEL_EFFORT_LEVELS`, `REASONING_TIERS`, `catalogModelName`, `reasoningTierLabel`, `rosterActorLabel` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `lucide-react` | `AlertTriangle`, `Database`, `Link2`, `Plus`, `X` | — | compiler-dependent |
| `react` | `ReactNode` | Specifier | compiler-dependent |
| `react` | `useCallback`, `useEffect`, `useMemo`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentModelAdministration`, `ModelHeaderActions` |
| Constants | `EMPTY_CATALOG_FORM`, `EMPTY_BINDING_FORM` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/AgentModelAdministration.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/AgentModelAdministration.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (2) |
| Outbound | `frontend` (32) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 34 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [CatalogForm](../entities/CatalogForm.md) | Interface | 54 | — | — |
| [QualificationEvidence](../entities/QualificationEvidence.md) | Interface | 77 | — | — |
| [BindingForm](../entities/BindingForm.md) | Interface | 94 | — | — |
| [ConflictResolution](../entities/ConflictResolution.md) | Interface | 104 | — | — |
| [ModelHeaderActions](../entities/ModelHeaderActions.md) | Interface | 171 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AgentModelAdministration` | <pre><code>&#40;&#123; onHeaderActionsChange&#44; bindingId&#44; catalogKey &#125;&#58; &#123;&#10;    bindingId&#63;&#58; number&#59;&#10;    catalogKey&#63;&#58; string &#124; null&#59;&#10;    onHeaderActionsChange&#63;&#58; &#40;actions&#58; ModelHeaderActions &#124; null&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
