# ReviewerFeasibilityPanel Module

**Path:** `frontend/src/components/agent/ReviewerFeasibilityPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/agent/ReviewerFeasibilityPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentProfileSkillCatalogItem` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `./useReviewerFeasibility` | `useReviewerFeasibility` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ReviewerFeasibilityPanel` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/agent/ReviewerFeasibilityPanel.tsx"]
    n1["frontend/src/components/agent/TaskRoutingPanel.tsx"]
    n2["frontend/src/components/agent/useReviewerFeasibility.ts"]
    n3["frontend/src/components/common/Button.tsx"]
    n4["frontend/src/components/common/Select.tsx"]
    n5["frontend/src/components/feedback/QueryState.tsx"]
    n6["frontend/src/types/agent.ts"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n6
    n5 --> n3
    click n0 "../modules/ReviewerFeasibilityPanel.md"
    click n1 "../modules/TaskRoutingPanel.md"
    click n2 "../modules/useReviewerFeasibility.md"
    click n3 "../modules/Button.md"
    click n4 "../modules/Select.md"
    click n5 "../modules/QueryState.md"
    click n6 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) |
| Outbound | [useReviewerFeasibility](../modules/useReviewerFeasibility.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Props](../entities/ReviewerFeasibilityPanel_Props.md) | Interface | 8 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ReviewerFeasibilityPanel` | `({ check, skills, busy }: Props)` | — | — |
