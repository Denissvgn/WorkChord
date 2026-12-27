# test_retained_estimate_revalidation Module

**Path:** `backend/tests/test_retained_estimate_revalidation.py`

## Description

An unrelated profile edit preserves reviewed effort, never dispatch authority.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.commands` | `PlanningConflict` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.supplier_quota` | `SupplierQuotaLedgerEntry`, `SupplierQuotaWindowState` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.schemas.agent` | `AgentRetainedEstimate` |
| `app.schemas.iteration` | `QuotaReviewDecision` |
| `app.schemas.team` | `TeamMemberProfileSkillCreate` |
| `app.services` | `quota_review`, `retained_work` |
| `app.services.agent_service` | `AgentConflictError`, `hash_api_key` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.task_service` | `TaskService`, `TaskVersionConflictError` |
| `app.services.team_service` | `TeamService` |
| `datetime` | `date` |
| `decimal` | `Decimal` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_agent_definition_gaps` | `BRIEF` |
| `tests.test_quota_planning` | `MODELS`, `NOW`, `_account`, `_agent`, `_calendar`, `_iteration`, `_row`, `_work`, `clock`, `factory` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_retained_estimate_revalidation.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_retained_estimate_revalidation.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_release` | *(async)* `(db, task, worker, binding, pm)` | — | — |
| `_review` | *(async)* `(db, pm, task, run_id, hours, *, kind = 'local_commit', version = None, key = None)` | — | — |
| `_setup` | *(async)* `(db, count)` | — | — |
| `_revisions` | *(async)* `(db)` | — | — |
| `_summary` | *(async)* `(db, iteration_id, risk)` | — | — |
| `test_profile_edits_preserve_the_forecast_but_expire_the_allowance` | *(async)* `(factory, monkeypatch)` | — | — |
| `test_only_unchanged_review_bases_can_supply_hours` | *(async)* `(factory, change)` | `@pytest.mark.parametrize('change', ['brief', 'dependency', 'assignee', 'effort', 'seal', 'evidence', 'model', 'policy'])` | — |
| `test_old_event_without_review_basis_requires_fresh_pm_action` | *(async)* `(factory)` | — | — |
| `test_other_project_and_replacement_run_cannot_inherit_the_prior_review` | *(async)* `(factory)` | — | — |
| `test_response_replay_and_stale_observation_cannot_replace_a_newer_review` | *(async)* `(factory)` | — | — |
