# test_agent_write_route_authority Module

**Path:** `backend/tests/test_agent_write_route_authority.py`

## Description

Every agent write route decides an agent's authority before it validates the request.

The scope check runs as a route dependency, so an agent without the scope gets
403 even when its request has no body or an invalid one, and an agent with the
scope still gets the route's own validation. People and the admin key pass the
dependency unchanged.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.config` | `get_settings` |
| `app.routers.agent` | `refuse_agent_observers`, `require_agent_scopes`, `require_agent_write` |
| `pytest` | `pytest` |
| `re` | `re` |
| `starlette.requests` | `Request` |
| `tests.support.authority` | `as_authority`, `http_authority_override` |
| `tests.support.routes` | `api_mutation_operations` |
| `tests.test_agent_admin_read` | `client`, `create_agent`, `key_client` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/config.py"]
    n2["backend/app/routers/agent.py"]
    n3["backend/tests/support/authority.py"]
    n4["backend/tests/support/routes.py"]
    n5["backend/tests/test_agent_admin_read.py"]
    n6["backend/tests/test_agent_write_route_authority.py"]
    n7["backend/tests/test_delivery_scenarios.py"]
    n8["backend/tests/test_managed_authority.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n5 --> n0
    n5 --> n1
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n6 --> n8
    n8 --> n0
    n8 --> n1
    n8 --> n7
    click n0 "../modules/app_authority.md"
    click n1 "../modules/config.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/support_authority.md"
    click n4 "../modules/routes.md"
    click n5 "../modules/test_agent_admin_read.md"
    click n6 "../modules/test_agent_write_route_authority.md"
    click n7 "../modules/test_delivery_scenarios.md"
    click n8 "../modules/test_managed_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_agent_admin_read](../modules/test_agent_admin_read.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [routers_agent](../modules/routers_agent.md) |
| Outbound | [support_authority](../modules/support_authority.md) |
| Outbound | [routes](../modules/routes.md) |
| Outbound | [test_agent_admin_read](../modules/test_agent_admin_read.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `agent_write_operations` | `()` | — | Every agent write operation as (method, path below the API prefix, route), from the shared walk. |
| `concrete` | `(path)` | — | — |
| `scope_dependency` | `(route)` | — | The scope set a route checks before its body, or None. |
| `test_every_agent_write_route_checks_authority_before_its_body` | `()` | — | — |
| `test_an_agent_without_the_scope_gets_403_on_every_agent_write_route_whatever_the_body` | *(async)* `(managed_store)` | `@pytest.mark.usefixtures('http_authority_override')` | — |
| `test_an_agent_holding_the_scope_reaches_the_route_s_own_validation` | *(async)* `(managed_store)` | — | With the declared scope the dependency lets the agent through; an empty request then fails validation as before. |
| `test_the_admin_key_keeps_its_behaviour_on_agent_write_routes` | *(async)* `(managed_store)` | — | — |
| `_request_with` | `(authority)` | — | — |
| `test_only_an_agent_authority_is_checked` | *(async)* `(authority)` | `@pytest.mark.parametrize('authority', [Authority(1, 'human', workspace_role='member'), Authority(None, 'local', local=True), Authority(2, 'system', workspace_role='operator'), None], ids=['signed-in person', 'trusted-local browser', 'admin key', 'no authority'])` | — |
| `test_admin_satisfies_every_scope_and_the_write_factory_takes_either_task_write_scope` | *(async)* `()` | — | — |
