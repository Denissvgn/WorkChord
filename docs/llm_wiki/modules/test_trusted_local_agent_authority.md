# test_trusted_local_agent_authority Module

**Path:** `backend/tests/test_trusted_local_agent_authority.py`

## Description

Trusted-local agent keys: workspace-wide reads, never the local person's own powers.

On a trusted-local workspace every credential is ``local``. An agent key keeps the
workspace-wide reads that gives it, and an admin-scoped agent stays an operator, but
a check that stands in for the person at the machine admits only ``is_local_person``.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.routers.agent` | `_reads_work_as_person` |
| `app.routers.identity` | `_local_observers` |
| `app.schemas.team` | `TeamMemberProfileSeedKeyBind` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.identity_service` | `acting_principal_id` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.services.supplier_quota_service` | `AGENT`, `FULL`, `read_access` |
| `app.services.task_detail_service` | `TaskDetailService` |
| `app.services.task_reactivation_service` | `require_owner_decision` |
| `app.services.team_service` | `TeamService` |
| `app.settings_read` | `settings_reader` |
| `ast` | `ast` |
| `collections` | `Counter` |
| `httpx` | `httpx` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_trusted_local_agent_authority.py"]
    n1 --> n0
    click n1 "../modules/test_trusted_local_agent_authority.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_settle` | *(async)* `()` | — | — |
| `session` | `(authority)` | — | The authority of a command that never reaches the database. |
| `manages_availability` | *(async)* `(authority)` | — | — |
| `records_owner_decision` | *(async)* `(authority)` | — | — |
| `reads_supplier_quota_in_full` | *(async)* `(authority)` | — | — |
| `reads_work_as_person` | *(async)* `(authority)` | — | — |
| `manages_local_observers` | *(async)* `(authority)` | — | — |
| `binds_profile_seed_key` | *(async)* `(authority)` | — | — |
| `acts_as_local_profile` | *(async)* `(authority)` | — | — |
| `opens_my_work` | *(async)* `(authority)` | — | — |
| `test_only_people_are_local_persons` | `()` | — | — |
| `test_a_trusted_local_agent_key_fails_each_person_check` | *(async)* `(check)` | `@pytest.mark.parametrize('check', PERSON_CHECKS, ids=list(PERSON_CHECKS))` | — |
| `test_a_trusted_local_agent_keeps_workspace_wide_reads` | `()` | — | — |
| `test_admin_scoped_local_agents_keep_operator_authority` | `()` | — | — |
| `test_agent_keys_keep_reads_and_lose_availability_management_over_http` | *(async)* `(delivery_store)` | — | — |
| `bare_local_reads` | `(root)` | — | — |
| `test_a_new_bare_local_check_fails` | `()` | — | — |
| `test_the_guard_sees_a_bare_local_check` | `(tmp_path)` | — | — |
