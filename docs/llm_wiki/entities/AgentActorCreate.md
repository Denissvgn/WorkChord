# AgentActorCreate

**Location:** `backend/app/schemas/agent.py:207`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

Request for creating an agent actor.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `validate_scopes` | field | scopes | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `name` | `str` | `name` | Yes | No | — | max_length=100; min_length=1 | — | — |
| `display_name` | `str` | `display_name` | Yes | No | — | max_length=255; min_length=1 | — | — |
| `scopes` | `list[str]` | `scopes` | No | No | factory: `list` | max_length=unknown (len(SUPPORTED_AGENT_SCOPES)) | — | — |
| `enabled` | `bool` | `enabled` | No | No | `True` | — | — | — |
| `role` | `Literal['pm', 'worker', 'verifier']` | `role` | No | No | `'worker'` | — | — | — |
| `profile_id` | `Optional[int]` | `profile_id` | No | Yes | `None` | — | — | — |
| `work_policy` | `Literal['assigned_only']` | `work_policy` | No | No | `'assigned_only'` | — | — | — |
| `max_parallel_work` | `Literal[1]` | `max_parallel_work` | No | No | `1` | — | — | — |
| `model_binding` | `Optional[AgentActorModelBindingCreate]` | `model_binding` | No | Yes | `None` | — | — | — |
| `quota` | `Optional[AgentQuotaSource]` | `quota` | No | Yes | `None` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `validate_scopes` | `(value: list[str]) -> list[str]` | `@field_validator('scopes')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentActorCreate (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["_seed_team (backend/app/cli/demo_workspace.py)"]
    n3["create_agent_actor (backend/app/routers/agent.py)"]
    n4["AgentService.create_actor (backend/app/services/agent_service.py)"]
    n5["backend/tests/test_agent_model_catalog_api.py"]
    n6["test_actor_provisioning_does_not_require_or_invent_runtime_binding (backend/tests/test_client_contract.py)"]
    n7["test_activation_for_each_role_and_source (backend/tests/test_quota_coverage.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_service.md"
    click n5 "../modules/test_agent_model_catalog_api.md"
    click n6 "../modules/test_client_contract.md"
    click n7 "../modules/test_quota_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 1 | `display_name`, `enabled`, `max_parallel_work`, `model_binding`, `name`, `profile_id`, `quota`, `role`, `scopes`, `work_policy` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `create_agent_actor` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentService.create_actor` | type_reference | [agent_service](../modules/agent_service.md) | — |
| `test_agent_model_catalog_api` | import | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) | — |
| `test_actor_provisioning_does_not_require_or_invent_runtime_binding` | call | [test_client_contract](../modules/test_client_contract.md) | 1 |
| `test_activation_for_each_role_and_source` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 4 |
