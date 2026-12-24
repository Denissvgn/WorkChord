# ModelCardImportRequest

**Location:** `backend/app/schemas/model_card.py:343`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelCardImportRequest` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `dry_run` | `bool` | `dry_run` | No | No | `False` | — | — | Report what would change without writing. |
| `cards` | `list[Annotated[dict[str, Any] \| ModelCardImportItem, Field(union_mode='left_to_right')]]` | `cards` | Yes | No | — | min_length=1; max_length=unknown (MAX_IMPORT_CARDS) | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardImportRequest (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["import_model_cards (backend/app/routers/agent_catalog.py)"]
    n3["ModelCardService._import_cards (backend/app/services/model_card_service.py)"]
    n4["ModelCardService.import_cards (backend/app/services/model_card_service.py)"]
    n5["test_a_refusal_inside_an_outer_command_lets_nothing_commit (backend/tests/test_model_command_audit.py)"]
    n6["test_an_outer_command_keeps_every_inner_trail_and_alone_commits (backend/tests/test_model_command_audit.py)"]
    n7["test_commands_on_one_session_never_share_a_reason_or_correlation (backend/tests/test_model_command_audit.py)"]
    n8["test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects (backend/tests/test_projectless_agent_writes.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/agent_catalog.md"
    click n3 "../modules/model_card_service.md"
    click n4 "../modules/model_card_service.md"
    click n5 "../modules/test_model_command_audit.md"
    click n6 "../modules/test_model_command_audit.md"
    click n7 "../modules/test_model_command_audit.md"
    click n8 "../modules/test_projectless_agent_writes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `cards`, `dry_run` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `import_model_cards` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `ModelCardService._import_cards` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService.import_cards` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `test_a_refusal_inside_an_outer_command_lets_nothing_commit` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_an_outer_command_keeps_every_inner_trail_and_alone_commits` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_commands_on_one_session_never_share_a_reason_or_correlation` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 1 |
| `test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects` | call | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | 1 |
