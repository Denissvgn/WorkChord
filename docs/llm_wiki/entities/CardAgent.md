# CardAgent

**Location:** `frontend/src/components/team/modelCardsModel.ts:58`
**Kind:** Interface
**Bases:** —
**Module:** [modelCardsModel](../modules/modelCardsModel.md)

## Description

_Auto-generated from `CardAgent` in `frontend/src/components/team/modelCardsModel.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `binding` | `AgentModelBinding` | Yes | — | — |
| `actor` | `AgentActorRosterItem \| null` | Yes | — | — |
| `capacity` | `SupplierCapacity \| null` | Yes | — | — |
| `chooseable` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CardAgent (frontend/src/components/team/modelCardsModel.ts)"]
    n1["cardAgents (frontend/src/components/team/modelCardsModel.ts)"]
    n2["frontend/src/components/team/ModelCardsView.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/modelCardsModel.md"
    click n1 "../modules/modelCardsModel.md"
    click n2 "../modules/ModelCardsView.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [modelCardsModel](../modules/modelCardsModel.md) | 0 | `actor`, `binding`, `capacity`, `chooseable` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `cardAgents` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `ModelCardsView` | import | [ModelCardsView](../modules/ModelCardsView.md) | — |
