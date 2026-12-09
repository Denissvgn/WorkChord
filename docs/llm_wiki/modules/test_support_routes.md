# test_support_routes Module

**Path:** `backend/tests/test_support_routes.py`

## Description

The route enumeration helper finds included-router routes and refuses a thin walk.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `fastapi` | `APIRouter`, `FastAPI` |
| `pytest` | `pytest` |
| `tests.support.routes` | `API_ROUTE_FLOOR`, `MUTATION_OPERATION_FLOOR`, `RouteEnumerationError`, `api_mutation_operations`, `api_operations`, `api_routes` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/app/main.py"]
    n2["backend/tests/support/routes.py"]
    n3["backend/tests/test_support_routes.py"]
    n1 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/config.md"
    click n1 "../modules/app_main.md"
    click n2 "../modules/routes.md"
    click n3 "../modules/test_support_routes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [config](../modules/config.md) |
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [routes](../modules/routes.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_helper_finds_a_route_of_an_included_router_with_its_prefix` | `()` | — | — |
| `test_operations_list_each_method_of_a_route` | `()` | — | — |
| `test_walk_below_the_minimum_raises` | `()` | — | — |
| `test_a_thin_application_is_refused_by_the_default_floor` | `()` | — | — |
| `test_helper_descends_into_a_router_included_in_another_router` | `()` | — | — |
| `test_mutation_operations_keep_a_floor_of_non_read_operations` | `()` | — | — |
| `test_a_read_only_application_has_no_mutation_operations` | `()` | — | — |
