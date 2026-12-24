# ProjectDetailPage.test Module

**Path:** `frontend/src/pages/ProjectDetailPage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/ProjectDetailPage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/common/Button` | `Button` | — | compiler-dependent |
| `../test/fixtures/deliveryEvidence` | `deliveryEvidence` | — | compiler-dependent |
| `../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `./ProjectDetailPage` | `ProjectDetailPage` | — | compiler-dependent |
| `@testing-library/react` | `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react-router-dom` | `Route`, `Routes`, `useLocation`, `useNavigate` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `services`, `project`, `revisions` |
| Module calls | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `it`, `it`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/pages/ProjectDetailPage.test.tsx"]
    n2["frontend/src/pages/ProjectDetailPage.tsx"]
    n3["frontend/src/test/fixtures/deliveryEvidence.ts"]
    n4["frontend/src/test/identityFixtures.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n0
    click n0 "../modules/Button.md"
    click n1 "../modules/ProjectDetailPage.test.md"
    click n2 "../modules/ProjectDetailPage.md"
    click n3 "../modules/deliveryEvidence.md"
    click n4 "../modules/identityFixtures.md"
    click n5 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [Button](../modules/Button.md) |
| Outbound | [ProjectDetailPage](../modules/ProjectDetailPage.md) |
| Outbound | [deliveryEvidence](../modules/deliveryEvidence.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
