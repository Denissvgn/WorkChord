# test_start_on_accepted_prerequisite Module

**Path:** `backend/tests/test_start_on_accepted_prerequisite.py`

## Description

Work may start on a prerequisite that is accepted and only waits for its merge.

Accepting the dependant still waits until its prerequisites close, an iteration that
requires merged prerequisites keeps refusing, and a start whose prerequisite later
loses that acceptance is flagged without changing the dependant.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.cli` | `iteration_dispatch` |
| `app.cli.iteration_ci` | `Hold` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.schemas.agent` | `AgentTaskPatch` |
| `app.schemas.task` | `TaskCreate` |
| `app.schemas.task_domain` | `TaskActionRequest` |
| `app.services.accepted_prerequisites` | `START_EVENT`, `PrerequisitesNotClosed`, `acceptance_flags`, `awaiting_merge_approval`, `require_closed_prerequisites` |
| `app.services.agent_service` | `AgentService`, `hash_api_key` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.execution_planning_window` | `task_context` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_domain_service` | `TaskDomainService` |
| `app.services.task_root_blocker_service` | `TaskRootBlockerService` |
| `app.services.task_service` | `TaskService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_schedule_follows_actual_dates` | `TODAY`, `_begin_next`, `_client`, `_headers`, `_seed`, `_submit`, `fixed_clock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_start_on_accepted_prerequisite.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_start_on_accepted_prerequisite.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (23) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 25 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `approve` | *(async)* `(db, task, verifier_id, *, sha = SHA_A, number = 71)` | — | Implemented work whose verifier passed the exact submitted candidate while its pull request is open. |
| `work` | *(async)* `(db, scenario, title, *, depends_on = (), iteration = None)` | — | — |
| `start` | *(async)* `(db, task)` | — | — |
| `refuse` | *(async)* `(factory, task_id, match)` | — | A refused start, in its own session: the refusal rolls its transaction back. |
| `start_records` | *(async)* `(db, task_id)` | — | — |
| `test_admin_starts_on_accepted_prerequisites_and_the_start_records_them` | *(async)* `(delivery_store)` | — | — |
| `test_a_start_on_closed_or_merely_implemented_prerequisites_records_nothing` | *(async)* `(delivery_store)` | — | — |
| `test_a_prerequisite_that_is_not_accepted_is_still_refused` | *(async)* `(delivery_store)` | — | — |
| `test_the_dependant_is_accepted_only_after_its_prerequisites_close` | *(async)* `(delivery_store)` | — | — |
| `test_other_actions_on_a_dependant_with_open_prerequisites_still_apply` | *(async)* `(delivery_store)` | — | Only accepting waits for closed prerequisites; the availability probe of every command does not. |
| `test_the_refusal_names_only_prerequisites_the_reviewer_can_read` | *(async)* `(delivery_store)` | — | — |
| `test_the_project_tree_and_status_change_show_the_acceptance_state` | *(async)* `(delivery_store)` | — | — |
| `test_an_iteration_that_requires_merged_prerequisites_still_refuses` | *(async)* `(delivery_store)` | — | — |
| `test_a_withdrawn_or_superseded_acceptance_flags_the_dependant_without_changing_it` | *(async)* `(delivery_store)` | — | — |
| `test_a_worker_and_a_pm_agent_start_on_an_accepted_prerequisite` | *(async)* `(delivery_store, fixed_clock)` | — | — |
| `_forget_commit` | *(async)* `(factory, task_id, *started)` | — | Leave the approval, its submission and the start records as an earlier server kept them without a commit. |
| `test_work_started_on_an_approval_without_a_commit_is_flagged_and_goes_on` | *(async)* `(delivery_store, fixed_clock)` | — | — |
| `_state` | *(async)* `(factory, task_id)` | — | — |
| `test_no_work_starts_on_an_approval_without_a_commit` | *(async)* `(delivery_store, fixed_clock)` | — | — |
| `test_an_ordinary_link_counts_once_when_it_is_also_a_delivery_prerequisite` | *(async)* `(delivery_store)` | — | — |
| `test_the_dispatcher_follows_the_server_start_decision_and_strict_merges_still_hold` | `()` | — | — |
