# test_triage_required_fields Module

**Path:** `backend/tests/test_triage_required_fields.py`

## Description

Filing a triage item requires what is needed to find and plan it.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_agent_tools` |
| `app.main` | `app` |
| `app.mcp_server` | `mcp` |
| `app.models.agent` | `AgentActor` |
| `app.models.label` | `Label`, `LabelGroup` |
| `app.models.project` | `Project` |
| `app.models.triage` | `TriageItem` |
| `app.schemas.intake` | `WebIntakeRequest` |
| `app.schemas.triage` | `TriageItemCreate` |
| `app.services.identity_service` | `IdentityService` |
| `app.services.triage_service` | `TriageService` |
| `app.services.web_intake_service` | `WebIntakeService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_triage_required_fields.py"]
    n1 --> n0
    click n1 "../modules/test_triage_required_fields.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_seed_labels` | *(async)* `(factory)` | — | — |
| `_full` | `(scenario, **changes)` | — | — |
| `_agent_headers` | *(async)* `(factory, scenario)` | — | — |
| `_assert_refusal` | `(text, missing, project_name)` | — | — |
| `_project_name` | *(async)* `(factory, scenario)` | — | — |
| `test_http_create_refuses_naming_every_missing_field` | *(async)* `(delivery_store)` | — | — |
| `test_agent_route_refuses_and_requires_source` | *(async)* `(delivery_store)` | — | — |
| `test_mcp_handler_refuses_and_accepts` | *(async)* `(delivery_store)` | — | — |
| `test_tool_schema_marks_required_fields` | *(async)* `()` | — | — |
| `test_imported_and_existing_items_are_accepted_and_report_needs_details` | *(async)* `(delivery_store)` | — | — |
| `test_web_intake_without_fields_is_accepted_as_needing_details` | *(async)* `(delivery_store)` | — | — |
| `test_needs_details_filter_pages_through_open_items_on_rest_and_mcp` | *(async)* `(delivery_store)` | — | — |
| `test_list_tool_schema_offers_the_needs_details_filter` | *(async)* `()` | — | — |
