# test_profile_merge Module

**Path:** `backend/tests/test_profile_merge.py`

## Description

Merging a duplicate profile: a preview of every conflict and every move, then an atomic apply.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `AggregateVersionConflict`, `PlanningConflict` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `TaskEvent` |
| `app.models.identity` | `CommandAudit` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.recovery` | `ApplicationSnapshot` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberCapacityAdjustment`, `TeamMemberProfile`, `TeamMemberProfileSkill`, `Vacation` |
| `app.schemas.task_routing` | `RoutingReviewer`, `TaskRouting` |
| `app.schemas.team` | `TeamMemberCreate`, `TeamMemberProfileMerge` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.profile_merge_service` | `MERGE_AUDIT_ACTION`, `ProfileMergeService` |
| `app.services.task_routing_service` | `resolve_routing` |
| `app.services.team_service` | `TeamService` |
| `datetime` | `date` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_profile_merge.py"]
    n1 --> n0
    click n1 "../modules/test_profile_merge.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_agent` | *(async)* `(db, name, model_key, profile, modes)` | — | — |
| `_duplicates` | *(async)* `(db, scenario, *, shared_iteration = False)` | — | Two per-model profiles of one agent: Opus survives, Sonnet is merged into it. |
| `_request` | `(preview, reason = 'Consolidate the per-model duplicates', **changes)` | — | — |
| `_state` | *(async)* `(db, ids)` | — | — |
| `test_preview_lists_moves_and_clean_merge_applies_atomically` | *(async)* `(delivery_store)` | — | — |
| `test_conflicting_rows_block_the_merge_and_change_nothing` | *(async)* `(delivery_store)` | — | — |
| `test_a_stale_preview_is_refused_and_changes_nothing` | *(async)* `(delivery_store)` | — | — |
| `test_only_an_operator_merges_over_http` | *(async)* `(managed_store)` | — | — |
| `_merged_person` | *(async)* `(db)` | — | Two profiles of one person, the second merged into the first; returns (survivor, tombstone) ids. |
| `_assert_merged_refusal` | `(response, survivor_id)` | — | — |
| `test_a_merged_profile_is_refused_as_an_owner_over_http` | *(async)* `(managed_store)` | — | — |
| `test_a_merged_profile_is_refused_as_a_reviewer` | *(async)* `(delivery_store)` | — | — |
