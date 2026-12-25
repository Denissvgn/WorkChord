# QuotaReading.test Module

**Path:** `frontend/src/components/capacity/QuotaReading.test.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/QuotaReading.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/quotaReading` | `refreshQuotaReadings` | — | compiler-dependent |
| `../../features/workspaceQueryPolicy` | `createWorkspaceQueryClient`, `installWorkspaceQueryPolicy` | — | compiler-dependent |
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../i18n/quotaAdmin.en` | `quotaAdminEnglish` | — | compiler-dependent |
| `../../i18n/quotaAdmin.ru` | `quotaAdminRussian` | — | compiler-dependent |
| `../../test/apiContract` | `callFromAxiosArgs`, `contractViolations`, `loadContract` | — | compiler-dependent |
| `../../test/fixtures/modelAwareRouting` | `eligibleRoutingCandidate`, `modelAwareRoutingPreview`, `modelAwareRoutingRoster` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `confirmedLocalIdentity`, `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentModelBinding` | Declaration | erased |
| `../../types/quota` | `QuotaUtilization`, `SupplierQuotaIssue` | Declaration | erased |
| `../../types/supplierQuota` | `QuotaObservation`, `SupplierAccount` | Declaration | erased |
| `../../types/team` | `TeamMember` | Declaration | erased |
| `../agent/RoutingCandidateComparison` | `RoutingCandidateComparison` | — | compiler-dependent |
| `../team/QuotaAccountPanel` | `QuotaAccountPanel` | — | compiler-dependent |
| `../team/QuotaLedger` | `QuotaLedger` | — | compiler-dependent |
| `../team/TaskModelPicker` | `TaskModelPicker` | — | compiler-dependent |
| `../team/quotaAdminModel` | `formatReadingTime` | — | compiler-dependent |
| `./CapacityTable` | `CapacityTable` | — | compiler-dependent |
| `./PlanQuotaWindows` | `PlanQuotaWindows` | — | compiler-dependent |
| `./QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `./QuotaUtilizationPanel` | `QuotaUtilizationPanel` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `http`, `NOW`, `contracts` |
| Module calls | `http = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n1 --> n0
    click n1 "../modules/QuotaReading.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (22) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
