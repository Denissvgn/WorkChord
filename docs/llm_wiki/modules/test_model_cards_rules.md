# test_model_cards_rules Module

**Path:** `backend/tests/test_model_cards_rules.py`

## Description

Model card rules that span a batch or several fields.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.database` | `get_db` |
| `app.main` | `app` |
| `pytest` | `pytest` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `tests.test_model_cards` | `ADMIN_KEY`, `CARDS`, `READER_KEY`, `_card`, `_client`, `_create`, `_headers`, `_setup` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/main.py"]
    n2["backend/tests/test_model_cards.py"]
    n3["backend/tests/test_model_cards_rules.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/app_database.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/test_model_cards.md"
    click n3 "../modules/test_model_cards_rules.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [test_model_cards](../modules/test_model_cards.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_import_dry_run_matches_the_real_import_when_a_batch_moves_a_catalog_key` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
| `test_patch_that_breaks_a_cross_field_rule_is_a_422_naming_the_field` | *(async)* `(db_session: AsyncSession) -> None` | `@pytest.mark.sqlite`, `@pytest.mark.asyncio` | — |
