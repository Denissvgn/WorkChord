# test_principal_roles_listing Module

**Path:** `backend/tests/test_principal_roles_listing.py`

## Description

The principal list tells an admin each person's workspace role, so an admin screen
offers only changes that mean something.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.identity` | `WorkspaceMembership` |
| `app.utils.time` | `utc_now` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |
| `tests.test_workspace_admin_authority` | `client`, `key_client`, `set_role` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/identity.py"]
    n1["backend/app/utils/time.py"]
    n2["backend/tests/test_delivery_scenarios.py"]
    n3["backend/tests/test_managed_authority.py"]
    n4["backend/tests/test_principal_roles_listing.py"]
    n5["backend/tests/test_workspace_admin_authority.py"]
    n0 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    click n0 "../modules/models_identity.md"
    click n1 "../modules/time.md"
    click n2 "../modules/test_delivery_scenarios.md"
    click n3 "../modules/test_managed_authority.md"
    click n4 "../modules/test_principal_roles_listing.md"
    click n5 "../modules/test_workspace_admin_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |
| Outbound | [test_workspace_admin_authority](../modules/test_workspace_admin_authority.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_principal_list_names_each_workspace_role_for_admin_readers` | *(async)* `(managed_store)` | — | — |
| `test_principal_list_stays_closed_to_a_person_without_admin_access` | *(async)* `(managed_store)` | — | — |
