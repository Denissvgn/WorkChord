# test_not_found_error Module

**Path:** `backend/tests/test_not_found_error.py`

## Description

The typed not-found error is a lookup error for the MCP layer and keeps the status of the value error it replaces over REST.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.authority` | `Authority` |
| `app.main` | `app` |
| `app.models.identity` | `WorkspaceAuthorityState` |
| `app.models.iteration` | `Iteration` |
| `app.models.recovery` | `ApplicationSnapshot` |
| `app.routers` | `agent`, `agent_catalog`, `agent_planning` |
| `app.routers.task_domain` | `domain_result` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.utils.not_found` | `NotFoundError`, `is_plain_lookup_error` |
| `fastapi` | `HTTPException` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `sqlalchemy.orm.attributes` | `flag_modified` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_not_found_error.py"]
    n1 --> n0
    click n1 "../modules/test_not_found_error.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_a_not_found_error_is_both_a_lookup_and_a_value_error` | `()` | — | — |
| `test_agent_routes_keep_the_status_a_value_error_had` | `(handler)` | `@pytest.mark.parametrize('handler', [agent._handle_agent_error, agent_planning._handle_agent_error, agent_catalog._handle_model_error])` | — |
| `test_the_task_domain_routes_keep_the_status_a_value_error_had` | *(async)* `()` | — | — |
| `test_the_mcp_layer_reports_the_type_and_ignores_the_message` | `()` | — | — |
| `test_restoring_a_snapshot_that_names_a_missing_milestone_is_still_a_bad_request` | *(async)* `(managed_store)` | — | — |
