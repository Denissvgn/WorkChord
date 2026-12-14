# OperatingTeamField Module

**Path:** `frontend/src/components/projects/OperatingTeamField.tsx`

## Description

_Auto-generated from `frontend/src/components/projects/OperatingTeamField.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./useOperatingTeamChoices` | `useOperatingTeamChoices` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `OperatingTeamField` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/ButtonLink.tsx"]
    n1["frontend/src/components/common/Select.tsx"]
    n2["frontend/src/components/feedback/QueryState.tsx"]
    n3["frontend/src/components/projects/InitiativeForm.tsx"]
    n4["frontend/src/components/projects/OperatingTeamField.tsx"]
    n5["frontend/src/components/projects/ProjectForm.tsx"]
    n6["frontend/src/components/projects/useOperatingTeamChoices.ts"]
    n7["frontend/src/features/firstRun/CreateProjectModal.tsx"]
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n6
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n6
    n5 --> n1
    n5 --> n2
    n5 --> n4
    n5 --> n6
    n7 --> n4
    n7 --> n6
    click n0 "../modules/ButtonLink.md"
    click n1 "../modules/Select.md"
    click n2 "../modules/QueryState.md"
    click n3 "../modules/InitiativeForm.md"
    click n4 "../modules/OperatingTeamField.md"
    click n5 "../modules/ProjectForm.md"
    click n6 "../modules/useOperatingTeamChoices.md"
    click n7 "../modules/CreateProjectModal.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [InitiativeForm](../modules/InitiativeForm.md) |
| Inbound | [ProjectForm](../modules/ProjectForm.md) |
| Inbound | [CreateProjectModal](../modules/CreateProjectModal.md) |
| Outbound | [ButtonLink](../modules/ButtonLink.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [useOperatingTeamChoices](../modules/useOperatingTeamChoices.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `OperatingTeamField` | <pre><code>&#40;&#123; state&#44; value&#44; onChange&#44; allowInherit &#61; false&#44; inheritedTeamId&#44; requireSelection &#61; state&#46;policy&#46;data&#63;&#46;required &#125;&#58; &#123;&#10;    state&#58; ReturnType&#60;typeof useOperatingTeamChoices&#62;&#59;&#10;    value&#58; number &#124; null&#59;&#10;    onChange&#58; &#40;value&#58; number &#124; null&#41; &#61;&#62; void&#59;&#10;    allowInherit&#63;&#58; boolean&#59;&#10;    inheritedTeamId&#63;&#58; number &#124; null&#59;&#10;    requireSelection&#63;&#58; boolean&#59;&#10;&#125;&#41;</code></pre> | — | — |
