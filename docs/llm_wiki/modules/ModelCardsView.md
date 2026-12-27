# ModelCardsView Module

**Path:** `frontend/src/components/team/ModelCardsView.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ModelCardsView.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `REPO_BLOB_URL` | — | compiler-dependent |
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../hooks/useAdminAccess` | `useAdminAccess` | — | compiler-dependent |
| `../../hooks/useAdminView` | `useAgentAdminSession` | — | compiler-dependent |
| `../../hooks/useAgentAccess` | `useAgentAccess` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `ModelCard`, `ModelCardPricing` | Declaration | erased |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../../utils/protectedQueries` | `protectedQueryRetry` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../capacity/QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Checkbox` | `Checkbox` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryEmptyState`, `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./directoryModel` | `actorName`, `modelName` | — | compiler-dependent |
| `./modelCardsModel` | `CardAgent`, `ModelCardFilters` | Specifier | compiler-dependent |
| `./modelCardsModel` | `EMPTY_CARD_FILTERS`, `capacityFigures`, `cardAgents`, `distinctCardValues`, `domainTitle`, `filterCards`, `formatPrice`, `isPriceExpired`, `normalizeCardDomain` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `i18next` | `TFunction` | Declaration | erased |
| `lucide-react` | `Archive` | — | compiler-dependent |
| `react` | `ReactNode` | Specifier | compiler-dependent |
| `react` | `useMemo`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `MAX_COMPARED_CARDS`, `ModelCardChoice`, `ModelCardsView` |
| Constants | `MAX_COMPARED_CARDS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/ModelCardsView.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/ModelCardsView.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (4) |
| Outbound | `frontend` (19) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ModelCardChoice](../entities/ModelCardChoice.md) | Interface | 39 | — | The model and agent a person picked in the view. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ModelCardsView` | <pre><code>&#40;&#123; initialDomain &#61; &#39;&#39;&#44; onChoose&#44; cardKey&#44; showBindings &#61; true&#44; defaultState &#61; &#39;&#39;&#44; cardActions&#44; onRetire&#44; eligibleActorIds &#125;&#58; &#123;&#10;    cardKey&#63;&#58; string &#124; null&#59;&#10;    initialDomain&#63;&#58; string&#59;&#10;    onChoose&#63;&#58; &#40;choice&#58; ModelCardChoice&#41; &#61;&#62; void&#59;&#10;    showBindings&#63;&#58; boolean&#59;&#10;    defaultState&#63;&#58; &#39;&#39; &#124; ModelCard&#91;&#39;state&#39;&#93;&#59;&#10;    cardActions&#63;&#58; &#40;card&#58; ModelCard&#41; &#61;&#62; ReactNode&#59;&#10;    onRetire&#63;&#58; &#40;card&#58; ModelCard&#41; &#61;&#62; void&#59;&#10;    eligibleActorIds&#63;&#58; ReadonlySet&#60;number&#62;&#59;&#10;&#125;&#41;</code></pre> | — | Model cards for people choosing a model: filters, a side-by-side comparison and, for each card, the |
