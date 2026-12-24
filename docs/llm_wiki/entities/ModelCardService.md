# ModelCardService

**Location:** `backend/app/services/model_card_service.py:86`
**Kind:** Class
**Bases:** —
**Module:** [model_card_service](../modules/model_card_service.md)

## Description

Read cards and run the audited card commands.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `_require_read` | `(actor: AgentActor) -> None` | `@staticmethod` | — |
| `_require_write` | `(actor: AgentActor) -> None` | `@staticmethod` | — |
| `_content` | `(row: ModelCard) -> dict[str, Any]` | `@staticmethod` | The card's described content, in the shape a create body takes. |
| `_response` | `(row: ModelCard) -> ModelCardResponse` | — | — |
| `_comparable` | `(row: ModelCard) -> dict[str, Any]` | — | The card as a create body would state it, validated against the card rules. |
| `_query` | `()` | — | — |
| `_card` | *(async)* `(key: str, *, for_update: bool = False) -> ModelCard \| None` | — | — |
| `_entries` | *(async)* `(keys: list[str], *, own_card_id: int \| None = None, held_by: dict[str, str \| None] \| None = None, card_key: str \| None = None) -> dict[str, AgentModelCatalogEntry]` | — | Resolve catalog keys, refusing unknown ones and ones another active card holds. |
| `list_cards` | *(async)* `(actor: AgentActor, *, provider: str \| None = None, domain: str \| None = None, modality: str \| None = None, max_input_price: Decimal \| None = None, max_output_price: Decimal \| None = None, catalog_key: str \| None = None, include_retired: bool = False) -> list[ModelCardResponse]` | — | List cards by key. Every filter given must match. |
| `get_card` | *(async)* `(actor: AgentActor, key: str) -> ModelCardResponse` | — | — |
| `_audit` | `(principal: AgentActor, command: AgentPlanningCommandContext, *, operation: str, payload: dict[str, Any]) -> TaskEvent` | — | — |
| `_apply_fields` | `(row: ModelCard, values: dict[str, Any]) -> None` | `@staticmethod` | Set the named fields; ``values`` holds validated schema objects. |
| `_apply_links` | `(row: ModelCard, entries: dict[str, AgentModelCatalogEntry], keys: list[str]) -> None` | — | — |
| `_result` | *(async)* `(row: ModelCard, event: TaskEvent) -> _MutationResult` | — | — |
| `_stale` | `(row: ModelCard, expected: int) -> AgentModelConflictError` | `@staticmethod` | — |
| `_retired` | `(row: ModelCard, message: str) -> AgentModelConflictError` | `@staticmethod` | — |
| `create` | *(async)* `(actor: AgentActor, data: ModelCardCreate, *, command: AgentPlanningCommandContext) -> AgentModelMutationReceipt` | — | — |
| `_typed` | `(data: Any, names: set[str] \| None = None) -> dict[str, Any]` | `@staticmethod` | The schema objects of a body, keeping nested models instead of dumping them. |
| `_target_id` | *(async)* `(key: str) -> int` | — | — |
| `update` | *(async)* `(key: str, actor: AgentActor, data: ModelCardUpdate, *, command: AgentPlanningCommandContext) -> AgentModelMutationReceipt` | — | — |
| `retire` | *(async)* `(key: str, actor: AgentActor, data: ModelCardRetire, *, command: AgentPlanningCommandContext) -> AgentModelMutationReceipt` | — | — |
| `_field_errors` | `(exc: ValidationError) -> list[ModelCardFieldError]` | `@staticmethod` | — |
| `import_cards` | *(async)* `(actor: AgentActor, request: ModelCardImportRequest, *, command: AgentPlanningCommandContext) -> ModelCardImportReport` | — | Create new cards and replace existing ones from a batch. |
| `_import_cards` | *(async)* `(actor: AgentActor, request: ModelCardImportRequest, command: AgentPlanningCommandContext) -> ModelCardImportReport` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardService (backend/app/services/model_card_service.py)"]
    n1["create_model_card (backend/app/mcp_agent_tools.py)"]
    n2["get_model_card (backend/app/mcp_agent_tools.py)"]
    n3["list_model_cards (backend/app/mcp_agent_tools.py)"]
    n4["get_model_card_service (backend/app/routers/agent_catalog.py)"]
    n5["backend/tests/test_model_cards.py"]
    n6["test_a_refusal_inside_an_outer_command_lets_nothing_commit (backend/tests/test_model_command_audit.py)"]
    n7["test_a_rejected_command_leaves_nothing_and_its_key_stays_free (backend/tests/test_model_command_audit.py)"]
    n8["test_an_outer_command_keeps_every_inner_trail_and_alone_commits (backend/tests/test_model_command_audit.py)"]
    n9["test_commands_on_one_session_never_share_a_reason_or_correlation (backend/tests/test_model_command_audit.py)"]
    n10["backend/tests/test_projectless_agent_writes.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/model_card_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/agent_catalog.md"
    click n5 "../modules/test_model_cards.md"
    click n6 "../modules/test_model_command_audit.md"
    click n7 "../modules/test_model_command_audit.md"
    click n8 "../modules/test_model_command_audit.md"
    click n9 "../modules/test_model_command_audit.md"
    click n10 "../modules/test_projectless_agent_writes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [model_card_service](../modules/model_card_service.md) | 25 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `create_model_card` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_model_card` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `list_model_cards` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_model_card_service` | call | [agent_catalog](../modules/agent_catalog.md) | 1 |
| `get_model_card_service` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `test_model_cards` | import | [test_model_cards](../modules/test_model_cards.md) | — |
| `test_a_refusal_inside_an_outer_command_lets_nothing_commit` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_a_rejected_command_leaves_nothing_and_its_key_stays_free` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_an_outer_command_keeps_every_inner_trail_and_alone_commits` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_commands_on_one_session_never_share_a_reason_or_correlation` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_projectless_agent_writes` | import | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | — |
