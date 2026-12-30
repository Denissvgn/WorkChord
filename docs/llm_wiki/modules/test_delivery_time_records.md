# test_delivery_time_records Module

**Path:** `backend/tests/test_delivery_time_records.py`

## Description

Delivery times computed from stored facts and reports, on both databases.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.models.task_postponement` | `TaskPostponement` |
| `app.models.task_replacement` | `TaskReplacement` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.query_limits` | `CollectionLimitExceededError` |
| `app.schemas.delivery_time` | `DeliveryStagesWrite` |
| `app.schemas.task_brief` | `TaskReviewWrite` |
| `app.schemas.task_domain` | `TaskActionRequest` |
| `app.services` | `delivery_time_service` |
| `app.services.delivery_time_service` | `DeliveryTimeService` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_domain_service` | `TaskDomainService` |
| `app.utils.time` | `clock` |
| `datetime` | `timedelta` |
| `itertools` | `permutations` |
| `pytest` | `pytest` |
| `sqlalchemy` | `event`, `select` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |
| `tests.support.delivery_time_world` | `DAY`, `MERGE`, `R1`, `REPO`, `FakeActions`, `World`, `at`, `codes`, `hold`, `job`, `local`, `parts`, `ranked_waits`, `seconds`, `stage`, `waits`, `z` |
| `tests.support.transactions` | `reload_session_fixture` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_delivery_time_records.py"]
    n1 --> n0
    click n1 "../modules/test_delivery_time_records.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(db_session)` | `@pytest.fixture` | — |
| `github` | `(monkeypatch)` | `@pytest.fixture` | — |
| `test_overlapping_jobs_count_once_in_elapsed_and_in_full_in_job_time` | *(async)* `(world, jobs, expected)` | `@pytest.mark.parametrize(('jobs', 'expected'), [([(1, '10:00', '10:30'), (2, '10:20', '10:50')], (3000, 3600)), ([(1, '10:00', '11:00'), (2, '10:10', '10:20')], (3600, 4200)), ([(1, '10:00', '10:30'), (2, '10:00', '10:30')], (1800, 3600))], ids=['partial', 'nested', 'same-times'])` | — |
| `said` | `(read)` | — | The read without who reported and when it arrived. |
| `test_the_order_of_reports_does_not_matter` | *(async)* `(world)` | — | — |
| `test_a_repeated_report_records_nothing` | *(async)* `(world)` | — | — |
| `test_an_end_reported_after_acceptance_completes_the_job_and_changes_no_task` | *(async)* `(world)` | — | — |
| `test_a_job_without_an_end_never_grows_with_the_clock` | *(async)* `(world, monkeypatch)` | — | — |
| `test_an_end_without_a_usable_start_stays_unknown` | *(async)* `(world)` | — | — |
| `test_contradicting_times_count_only_after_an_editor_voids_them` | *(async)* `(world)` | — | — |
| `test_a_failed_attempt_stays_visible_after_its_retry` | *(async)* `(world)` | — | — |
| `test_the_same_external_id_from_two_systems_is_two_jobs` | *(async)* `(world, scope)` | `@pytest.mark.parametrize('scope', ['source', 'instance'])` | — |
| `test_a_run_without_duration_telemetry_keeps_its_qualification_unknown` | *(async)* `(world)` | — | — |
| `test_times_need_a_zone_and_are_not_in_the_future` | *(async)* `(world)` | — | — |
| `test_a_merge_before_its_approval_is_a_clock_order_and_no_wait` | *(async)* `(world, github)` | — | — |
| `test_a_released_attempt_is_listed_and_not_counted_as_work` | *(async)* `(world)` | — | — |
| `test_iteration_samples_leave_out_what_was_not_measured` | *(async)* `(world, github)` | — | — |
| `test_iteration_waits_rank_by_the_time_in_which_nothing_ran` | *(async)* `(world, github)` | — | — |
| `test_reported_ids_of_two_tasks_are_two_jobs` | *(async)* `(world)` | — | — |
| `test_waits_need_evidence_and_open_ones_have_no_length` | *(async)* `(world)` | — | — |
| `test_reads_use_a_fixed_number_of_queries_and_never_cut_a_total` | *(async)* `(world, monkeypatch)` | — | — |
| `test_work_without_a_pull_request_link_names_what_it_cannot_show` | *(async)* `(world)` | — | — |
| `test_only_work_without_a_pull_request_is_delivered_by_its_submitted_commit` | *(async)* `(world, github, linked)` | `@pytest.mark.parametrize('linked', [False, True])` | — |
| `test_a_reopened_task_waited_while_it_was_closed` | *(async)* `(world, github)` | — | Accepted by a review and reopened by the command, as people do it; the times are set afterwards. |
| `test_a_review_starts_with_the_submission_and_a_canceled_one_is_none` | *(async)* `(world)` | — | — |
| `test_a_wait_for_a_worker_ends_and_only_the_worker_blocks` | *(async)* `(world)` | — | — |
| `test_both_merges_of_a_task_with_two_pull_requests_are_listed` | *(async)* `(world, github)` | — | — |
| `test_an_editor_voids_a_false_wait_and_reports_stay_bounded` | *(async)* `(world)` | — | — |
| `test_a_link_to_evidence_stays_a_plain_link` | `(db_session_factory)` | — | — |
| `test_another_task_of_the_iteration_is_never_read_into_a_task` | *(async)* `(world)` | — | — |
