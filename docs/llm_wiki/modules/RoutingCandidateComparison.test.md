# RoutingCandidateComparison.test Module

**Path:** `frontend/src/components/agent/RoutingCandidateComparison.test.tsx`

## Description

_Auto-generated from `frontend/src/components/agent/RoutingCandidateComparison.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/fixtures/modelAwareRouting` | `eligibleRoutingCandidate`, `modelAwareRoutingPreview`, `modelAwareRoutingRoster` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./RoutingCandidateComparison` | `RoutingCandidateComparison` | — | compiler-dependent |
| `@testing-library/react` | `screen` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `secretSentinels`, `previewWithSecretSentinels` |
| Module calls | `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/agent/RoutingCandidateComparison.test.tsx"]
    n1["frontend/src/components/agent/RoutingCandidateComparison.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/test/fixtures/modelAwareRouting.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n4 --> n2
    click n0 "../modules/RoutingCandidateComparison.test.md"
    click n1 "../modules/RoutingCandidateComparison.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/modelAwareRouting.md"
    click n4 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [RoutingCandidateComparison](../modules/RoutingCandidateComparison.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [modelAwareRouting](../modules/modelAwareRouting.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
