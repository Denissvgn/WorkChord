# modelCardsModel Module

**Path:** `frontend/src/components/team/modelCardsModel.ts`

## Description

_Auto-generated from `frontend/src/components/team/modelCardsModel.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `ModelCard`, `ModelCardPricing`, `SupplierCapacity` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `CardAgent`, `EMPTY_CARD_FILTERS`, `ModelCardFilters`, `capacityFigures`, `cardAgents`, `distinctCardValues`, `domainTitle`, `filterCards`, `formatPrice`, `isPriceExpired`, `localIsoDate`, `normalizeCardDomain`, `taskCardDomain` |
| Constants | `EMPTY_CARD_FILTERS`, `DOMAIN_ALIASES`, `CAPABILITY_DOMAINS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacityTable.tsx"]
    n1["frontend/src/components/tasks/TaskReassign.tsx"]
    n2["frontend/src/components/team/modelCardsModel.ts"]
    n3["frontend/src/components/team/ModelCardsView.test.tsx"]
    n4["frontend/src/components/team/ModelCardsView.tsx"]
    n5["frontend/src/components/team/TaskModelPicker.tsx"]
    n6["frontend/src/types/agent.ts"]
    n7["frontend/src/types/task.ts"]
    n0 --> n2
    n1 --> n2
    n1 --> n4
    n1 --> n7
    n2 --> n6
    n2 --> n7
    n3 --> n2
    n3 --> n4
    n3 --> n6
    n4 --> n2
    n4 --> n6
    n5 --> n2
    n5 --> n4
    n5 --> n7
    n6 --> n7
    click n0 "../modules/CapacityTable.md"
    click n1 "../modules/TaskReassign.md"
    click n2 "../modules/modelCardsModel.md"
    click n3 "../modules/ModelCardsView.test.md"
    click n4 "../modules/ModelCardsView.md"
    click n5 "../modules/TaskModelPicker.md"
    click n6 "../modules/types_agent.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacityTable](../modules/CapacityTable.md) |
| Inbound | [TaskReassign](../modules/TaskReassign.md) |
| Inbound | [ModelCardsView.test](../modules/ModelCardsView.test.md) |
| Inbound | [ModelCardsView](../modules/ModelCardsView.md) |
| Inbound | [TaskModelPicker](../modules/TaskModelPicker.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ModelCardFilters](../entities/ModelCardFilters.md) | Interface | 10 | — | — |
| [CardAgent](../entities/CardAgent.md) | Interface | 67 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `normalizeCardDomain` | `(value: string) -> string` | — | — |
| `filterCards` | `(cards: ModelCard[], filters: ModelCardFilters) -> ModelCard[]` | — | A card with no price states none, so a price limit leaves it out rather than treating it as free. |
| `distinctCardValues` | `(cards: ModelCard[], pick: (card: ModelCard) => string[])` | — | — |
| `domainTitle` | `(cards: ModelCard[], domain: string) -> string` | — | The readable name a card gives a domain key, else the key itself. |
| `taskCardDomain` | `(task: Pick<Task, 'tags'>) -> string` | — | The domain a task asks for: an explicit `domain:` label, else the one its capability label implies. |
| `cardAgents` | `(card: ModelCard, bindings: AgentModelBinding[], actors: AgentActorRosterItem[]) -> CardAgent[]` | — | The agents bound to the routing entries a card describes, with what each can still take. |
| `capacityFigures` | `(capacity: SupplierCapacity \| null)` | — | Hours and percent are all a planning reader may see of capacity; money amounts are never read here. |
| `formatPrice` | `(value: string, pricing: Pick<ModelCardPricing, 'currency'>, language?: string)` | — | — |
| `localIsoDate` | `(now: Date = new Date())` | — | Today's date in the viewer's own calendar, as YYYY-MM-DD. |
| `isPriceExpired` | `(pricing: Pick<ModelCardPricing, 'effective_until'>, today: string = localIsoDate())` | — | Whether the price's last day is before today: runs started now are not charged at it. |
