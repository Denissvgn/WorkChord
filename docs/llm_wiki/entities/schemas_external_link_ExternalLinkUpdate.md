# ExternalLinkUpdate

**Location:** `backend/app/schemas/external_link.py:102`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_external_link](../modules/schemas_external_link.md)

## Description

Schema for updating an external link.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_url` | field | url | after | — |
| `validate_metadata_json` | field | metadata_json | before | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `provider` | `Optional[ExternalLinkProvider]` | `provider` | No | Yes | `None` | — | — | — |
| `external_key` | `Optional[str]` | `external_key` | No | Yes | `None` | max_length=255 | — | — |
| `url` | `Optional[str]` | `url` | No | Yes | `None` | max_length=1000 | — | — |
| `title` | `Optional[str]` | `title` | No | Yes | `None` | max_length=500 | — | — |
| `status` | `Optional[str]` | `status` | No | Yes | `None` | max_length=100 | — | — |
| `metadata_json` | `Optional[dict[str, Any]]` | `metadata_json` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_url` | `(value: Optional[str], info: ValidationInfo) -> Optional[str]` | `@field_validator('url')`, `@classmethod` | — |
| `validate_metadata_json` | `(value)` | `@field_validator('metadata_json', mode='before')`, `@classmethod` | Require metadata_json updates to be JSON objects. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ExternalLinkUpdate (backend/app/schemas/external_link.py)"]
    n1["BaseModel"]
    n2["backend/app/routers/tasks.py"]
    n3["backend/app/schemas/__init__.py"]
    n4["ExternalLinkService.update (backend/app/services/external_link_service.py)"]
    n5["test_shared_pull_merge_evaluates_each_tasks_own_project (backend/tests/database/test_github_closure_concurrency.py)"]
    n6["test_shared_pull_merge_retry_recovers_link_missing_from_legacy_receipt (backend/tests/database/test_github_closure_concurrency.py)"]
    n7["test_other_providers_keep_refusing_loopback_links (backend/tests/test_agdash_link_provider.py)"]
    n8["test_a_refresh_records_only_the_links_it_applied (backend/tests/test_delivery_evidence.py)"]
    n9["backend/tests/test_delivery_merge_prerequisites.py"]
    n10["test_a_rebound_link_keeps_no_failure_of_the_other_pull_request (backend/tests/test_github_reconciliation.py)"]
    n11["update_link (backend/tests/test_live_attempt_updates.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/schemas_external_link.md"
    click n2 "../modules/tasks.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/external_link_service.md"
    click n5 "../modules/test_github_closure_concurrency.md"
    click n6 "../modules/test_github_closure_concurrency.md"
    click n7 "../modules/test_agdash_link_provider.md"
    click n8 "../modules/test_delivery_evidence.md"
    click n9 "../modules/test_delivery_merge_prerequisites.md"
    click n10 "../modules/test_github_reconciliation.md"
    click n11 "../modules/test_live_attempt_updates.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_external_link](../modules/schemas_external_link.md) | 2 | `external_key`, `metadata_json`, `provider`, `status`, `title`, `url` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `tasks` | import | [tasks](../modules/tasks.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `ExternalLinkService.update` | type_reference | [external_link_service](../modules/external_link_service.md) | — |
| `test_shared_pull_merge_evaluates_each_tasks_own_project` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_shared_pull_merge_retry_recovers_link_missing_from_legacy_receipt` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_other_providers_keep_refusing_loopback_links` | call | [test_agdash_link_provider](../modules/test_agdash_link_provider.md) | 1 |
| `test_a_refresh_records_only_the_links_it_applied` | call | [test_delivery_evidence](../modules/test_delivery_evidence.md) | 1 |
| `test_delivery_merge_prerequisites` | import | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | — |
| `test_a_rebound_link_keeps_no_failure_of_the_other_pull_request` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |
| `update_link` | call | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | 1 |
