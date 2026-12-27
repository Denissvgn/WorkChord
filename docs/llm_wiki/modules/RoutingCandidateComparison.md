# RoutingCandidateComparison Module

**Path:** `frontend/src/components/agent/RoutingCandidateComparison.tsx`

## Description

_Auto-generated from `frontend/src/components/agent/RoutingCandidateComparison.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `AgentRoutingCandidate`, `AgentRoutingExclusion`, `AgentRoutingPreviewResponse` | Declaration | erased |
| `../../utils/modelRouting` | `formatRoutingCode` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../capacity/QuotaReading` | `QuotaReading` | — | compiler-dependent |
| `../team/directoryModel` | `reasoningTierLabel` | — | compiler-dependent |
| `lucide-react` | `CheckCircle2`, `ShieldX` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `RoutingCandidateComparison` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/agent/RoutingCandidateComparison.test.tsx"]
    n1["frontend/src/components/agent/RoutingCandidateComparison.tsx"]
    n2["frontend/src/components/agent/TaskRoutingPanel.tsx"]
    n3["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n4["frontend/src/components/capacity/QuotaReading.tsx"]
    n5["frontend/src/components/team/directoryModel.ts"]
    n6["frontend/src/types/agent.ts"]
    n7["frontend/src/utils/modelRouting.ts"]
    n8["frontend/src/utils/workNumbers.ts"]
    n0 --> n1
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n2 --> n1
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n1
    n3 --> n4
    n3 --> n6
    n5 --> n6
    n7 --> n6
    click n0 "../modules/RoutingCandidateComparison.test.md"
    click n1 "../modules/RoutingCandidateComparison.md"
    click n2 "../modules/TaskRoutingPanel.md"
    click n3 "../modules/QuotaReading.test.md"
    click n4 "../modules/frontend_src_components_capacity_QuotaReading.md"
    click n5 "../modules/directoryModel.md"
    click n6 "../modules/types_agent.md"
    click n7 "../modules/modelRouting.md"
    click n8 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [RoutingCandidateComparison.test](../modules/RoutingCandidateComparison.test.md) |
| Inbound | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) |
| Inbound | [QuotaReading.test](../modules/QuotaReading.test.md) |
| Outbound | [frontend_src_components_capacity_QuotaReading](../modules/frontend_src_components_capacity_QuotaReading.md) |
| Outbound | [directoryModel](../modules/directoryModel.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [modelRouting](../modules/modelRouting.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RoutingCandidateComparisonProps](../entities/RoutingCandidateComparisonProps.md) | Interface | 19 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `RoutingCandidateComparison` | <pre><code>&#40;&#123;&#10;    preview&#44;&#10;    roster&#44;&#10;    selectedCandidateKey&#44;&#10;    onSelectCandidate&#44;&#10;    selectionDisabled &#61; false&#44;&#10;    bindings&#44;&#10;    bindingsReceivedAt &#61; 0&#44;&#10;&#125;&#58; RoutingCandidateComparisonProps&#41;</code></pre> | — | — |
