# test_agent_person_profile_links Module

**Path:** `backend/tests/test_agent_person_profile_links.py`

## Description

An agent actor is never newly linked to a person's profile; a link it already has is kept and reported.

## Imports

| Source | Symbols |
|--------|---------|
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.services.agent_service` | `hash_api_key` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/models/team_member.py"]
    n3["backend/app/services/agent_service.py"]
    n4["backend/tests/test_agent_person_profile_links.py"]
    n5["backend/tests/test_delivery_scenarios.py"]
    n6["backend/tests/test_managed_authority.py"]
    n1 --> n2
    n2 --> n1
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n5 --> n0
    n5 --> n2
    n5 --> n3
    n6 --> n0
    n6 --> n1
    n6 --> n5
    click n0 "../modules/app_main.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/team_member.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/test_agent_person_profile_links.md"
    click n5 "../modules/test_delivery_scenarios.md"
    click n6 "../modules/test_managed_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `operator_client` | `()` | — | — |
| `_profiles` | *(async)* `(factory)` | — | — |
| `_actor` | *(async)* `(factory, name, profile_id = None, *, enabled = True)` | — | — |
| `_refused` | `(response, code, kind)` | — | — |
| `test_creating_an_agent_on_a_persons_profile_is_refused_with_a_next_step` | *(async)* `(managed_store)` | — | — |
| `test_a_new_link_is_refused_and_an_existing_link_is_kept_and_reported` | *(async)* `(managed_store)` | — | — |
| `test_a_profile_with_a_linked_agent_cannot_become_a_persons` | *(async)* `(managed_store, enabled)` | `@pytest.mark.parametrize('enabled', [True, False])` | — |
