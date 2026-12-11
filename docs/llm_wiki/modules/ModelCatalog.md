# ModelCatalog Module

**Path:** `frontend/src/components/team/ModelCatalog.tsx`

## Description

The catalog table of the Models tab: one row per model with provider, tiers, effort and verification time, and Edit and Enable or Disable actions for administrators. The first cell is pinned while the table scrolls sideways, and the action labels name the model and key so entries that share an alias stay distinct. `PINNED_HEADER` and `PINNED_CELL` are shared with `ModelBindings`.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentModelCatalogEntry`, `ModelEffort` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./directoryModel` | `catalogModelName`, `reasoningTierLabel` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ModelCatalog`, `PINNED_CELL`, `PINNED_HEADER` |
| Constants | `PINNED_HEADER`, `PINNED_CELL` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/team/AgentModelAdministration.tsx"]
    n2["frontend/src/components/team/directoryModel.ts"]
    n3["frontend/src/components/team/ModelBindings.tsx"]
    n4["frontend/src/components/team/ModelCatalog.tsx"]
    n5["frontend/src/components/team/TeamRecordLink.tsx"]
    n6["frontend/src/types/agent.ts"]
    n7["frontend/src/utils/formatDate.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n6
    n2 --> n6
    n3 --> n0
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n4 --> n0
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    click n0 "../modules/Button.md"
    click n1 "../modules/AgentModelAdministration.md"
    click n2 "../modules/directoryModel.md"
    click n3 "../modules/ModelBindings.md"
    click n4 "../modules/ModelCatalog.md"
    click n5 "../modules/TeamRecordLink.md"
    click n6 "../modules/types_agent.md"
    click n7 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [ModelBindings](../modules/ModelBindings.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [directoryModel](../modules/directoryModel.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ModelCatalog` | <pre><code>&#40;&#123; entries&#44; canAdminister&#44; busy&#44; onEdit&#44; onToggle &#125;&#58; &#123;&#10;    entries&#58; AgentModelCatalogEntry&#91;&#93;&#59; canAdminister&#58; boolean&#59; busy&#58; boolean&#59;&#10;    onEdit&#58; &#40;entry&#58; AgentModelCatalogEntry&#41; &#61;&#62; void&#59; onToggle&#58; &#40;entry&#58; AgentModelCatalogEntry&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
