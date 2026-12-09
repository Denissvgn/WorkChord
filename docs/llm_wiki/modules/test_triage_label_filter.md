# test_triage_label_filter Module

**Path:** `backend/tests/test_triage_label_filter.py`

## Description

The triage label filter is matched in SQL before paging, on REST, MCP and saved views.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_agent_tools` |
| `app.main` | `app` |
| `app.models.triage` | `TriageItem` |
| `app.schemas.saved_view` | `SavedViewType` |
| `app.services.saved_view_service` | `SavedViewService` |
| `app.services.triage_service` | `TriageService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/mcp_agent_tools.py"]
    n2["backend/app/models/triage.py"]
    n3["backend/app/schemas/saved_view.py"]
    n4["backend/app/services/saved_view_service.py"]
    n5["backend/app/services/triage_service.py"]
    n6["backend/app/utils/time.py"]
    n7["backend/tests/test_delivery_scenarios.py"]
    n8["backend/tests/test_triage_label_filter.py"]
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n6
    n4 --> n3
    n4 --> n5
    n5 --> n2
    n5 --> n6
    n7 --> n0
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    click n0 "../modules/app_main.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/models_triage.md"
    click n3 "../modules/schemas_saved_view.md"
    click n4 "../modules/saved_view_service.md"
    click n5 "../modules/triage_service.md"
    click n6 "../modules/time.md"
    click n7 "../modules/test_delivery_scenarios.md"
    click n8 "../modules/test_triage_label_filter.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Outbound | [models_triage](../modules/models_triage.md) |
| Outbound | [schemas_saved_view](../modules/schemas_saved_view.md) |
| Outbound | [saved_view_service](../modules/saved_view_service.md) |
| Outbound | [triage_service](../modules/triage_service.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_seed` | *(async)* `(factory, scenario) -> dict[str, int]` | — | Two labelled items older than 110 newer unlabelled ones, so the labelled items fall beyond the first page. |
| `test_label_filter_reaches_items_beyond_the_first_page_on_rest_and_mcp` | *(async)* `(delivery_store)` | — | — |
| `test_saved_triage_view_keeps_labels_and_needs_details_and_its_count_respects_them` | *(async)* `(delivery_store)` | — | — |
| `test_saved_triage_view_refuses_malformed_labels_and_needs_details` | `()` | — | — |
