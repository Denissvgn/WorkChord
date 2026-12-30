# test_delivery_time_catch_up Module

**Path:** `backend/tests/test_delivery_time_catch_up.py`

## Description

What catch-up reads from GitHub for the elapsed times: whole answers, a bound, and a name for what stays unread.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.project` | `Project` |
| `app.models.release` | `Release`, `release_tasks` |
| `app.services` | `delivery_time_github`, `delivery_time_service`, `github_status_service` |
| `app.services.delivery_evidence` | `delivery_evidence` |
| `app.services.delivery_time_service` | `DeliveryTimeService` |
| `app.services.github_status_service` | `GitHubReadsDisabled` |
| `httpx` | `httpx` |
| `json` | `json` |
| `logging` | `logging` |
| `pytest` | `pytest` |
| `tests.support.both_databases` | `both_databases`, `both_databases_session_factory` |
| `tests.support.delivery_time_world` | `ACCEPTANCE`, `JOBS`, `MERGE`, `MERGE_2`, `R0`, `R1`, `R2`, `FakeActions`, `World`, `at`, `broken`, `codes`, `hold`, `job`, `local`, `parts`, `rate_limited`, `real_shapes`, `recorded_delivery`, `seconds`, `stage`, `waits`, `z` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/project.py"]
    n1["backend/app/models/release.py"]
    n2["backend/app/services/delivery_evidence.py"]
    n3["backend/app/services/delivery_time_github.py"]
    n4["backend/app/services/delivery_time_service.py"]
    n5["backend/app/services/github_status_service.py"]
    n6["backend/tests/support/both_databases.py"]
    n7["backend/tests/support/delivery_time_world.py"]
    n8["backend/tests/test_delivery_time_catch_up.py"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    n2 --> n5
    n3 --> n4
    n3 --> n5
    n4 --> n1
    n4 --> n2
    n5 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    click n0 "../modules/models_project.md"
    click n1 "../modules/models_release.md"
    click n2 "../modules/services_delivery_evidence.md"
    click n3 "../modules/delivery_time_github.md"
    click n4 "../modules/delivery_time_service.md"
    click n5 "../modules/github_status_service.md"
    click n6 "../modules/both_databases.md"
    click n7 "../modules/delivery_time_world.md"
    click n8 "../modules/test_delivery_time_catch_up.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_project](../modules/models_project.md) |
| Outbound | [models_release](../modules/models_release.md) |
| Outbound | [services_delivery_evidence](../modules/services_delivery_evidence.md) |
| Outbound | [delivery_time_github](../modules/delivery_time_github.md) |
| Outbound | [delivery_time_service](../modules/delivery_time_service.md) |
| Outbound | [github_status_service](../modules/github_status_service.md) |
| Outbound | [both_databases](../modules/both_databases.md) |
| Outbound | [delivery_time_world](../modules/delivery_time_world.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(db_session)` | `@pytest.fixture` | — |
| `github` | `(monkeypatch)` | `@pytest.fixture` | — |
| `test_a_review_that_overlaps_two_concurrent_jobs_keeps_its_own_time` | *(async)* `(world, github)` | — | — |
| `test_waiting_for_a_runner_is_apart_from_running` | *(async)* `(world, github)` | — | — |
| `test_local_and_hosted_checks_count_their_overlap_once` | *(async)* `(world, github)` | — | — |
| `test_a_catch_up_without_news_writes_and_asks_nothing_more` | *(async)* `(world, github)` | — | — |
| `test_a_partial_rerun_replaces_the_answer_and_keeps_the_failure` | *(async)* `(world, github)` | — | — |
| `test_every_head_of_the_pull_request_is_found_submitted_or_not` | *(async)* `(world, github)` | — | — |
| `many_jobs` | `()` | — | — |
| `test_a_read_that_fails_is_named_and_leaves_the_catch_up_as_it_was` | *(async)* `(world, github, case, found)` | `@pytest.mark.parametrize(('case', 'found'), [('page', {('server_error', 1)}), ('limit', {('rate_limited', None)}), ('no_token', {('not_recorded', None)}), ('all', set())])` | — |
| `test_switched_off_reads_stay_refused_and_send_nothing` | *(async)* `(world, github, monkeypatch)` | — | — |
| `test_a_run_in_progress_is_unfinished_until_it_ends` | *(async)* `(world, github)` | — | — |
| `test_only_the_checks_of_this_pull_request_and_this_merge_count` | *(async)* `(world, github)` | — | — |
| `test_equal_jobs_of_two_workflows_are_two_and_jobs_that_never_ran_are_none` | *(async)* `(world, github)` | — | The last two have a runner and steps, which GitHub was never seen to give such jobs. |
| `test_every_conclusion_becomes_one_of_the_recorded_outcomes` | *(async)* `(world, github)` | — | — |
| `test_the_bound_leaves_the_oldest_runs_for_the_next_catch_up` | *(async)* `(world, github)` | — | — |
| `test_the_list_of_runs_is_read_whole_or_not_at_all` | *(async)* `(world, github, second_page)` | `@pytest.mark.parametrize('second_page', ['answers', 'fails'])` | — |
| `test_no_further_read_starts_after_thirty_seconds` | *(async)* `(world, github)` | — | — |
| `shipped` | *(async)* `(world, github, *, accepted = '11:05', **pull)` | — | Merged and accepted work in a release. |
| `test_only_a_deployment_that_contains_the_merge_ends_the_second_span` | *(async)* `(world, github)` | — | — |
| `test_the_merged_revision_itself_needs_no_comparison` | *(async)* `(world, github)` | — | — |
| `test_a_deployment_that_does_not_end_the_span_says_why` | *(async)* `(world, github)` | — | — |
| `test_a_release_for_another_environment_does_not_end_the_span` | *(async)* `(world, github)` | — | — |
| `test_a_release_of_another_project_does_not_end_the_span` | *(async)* `(world, github)` | — | — |
| `test_only_the_merge_ends_the_second_span_of_a_pull_request` | *(async)* `(world, github)` | — | — |
| `test_an_answer_about_an_earlier_merge_does_not_count_for_the_next` | *(async)* `(world, github)` | — | — |
| `test_a_deployment_github_does_not_know_does_not_hide_the_next` | *(async)* `(world, github)` | — | — |
| `test_a_cleared_failure_does_not_keep_a_history_incomplete` | *(async)* `(world, github)` | — | — |
| `test_main_checks_that_never_began_are_not_recorded` | *(async)* `(world, github, runner, end, queue, waited)` | `@pytest.mark.parametrize(('runner', 'end', 'queue', 'waited'), [(0, '13:16', 8160, [8160]), (None, '10:59:59', None, [])], ids=['cancelled-in-the-queue', 'cancelled-at-once'])` | — |
| `outcomes` | `(read, name)` | — | How many listed jobs of a stage ended in each way. |
| `queue` | `(read, name)` | — | — |
| `test_each_shape_of_a_real_job_counts_for_what_it_was` | *(async)* `(world, github)` | — | Three jobs ran, one waited for a runner until it was cancelled, three never began and one is a copy. |
| `test_two_equal_jobs_of_one_attempt_are_two_and_a_rerun_lists_them_again` | *(async)* `(world, github)` | — | — |
| `without` | `(item, *names)` | — | — |
| `test_only_a_job_without_a_runner_and_without_a_step_never_ran` | *(async)* `(world, github, listed, expected)` | `@pytest.mark.parametrize(('listed', 'expected'), [({**HALF_HOUR, 'runner_id': 'x'}, 'unusable'), ({**HALF_HOUR, 'steps': 5}, 'unusable'), (without(HALF_HOUR, 'runner_id', 'steps'), 'ran'), ({**HALF_HOUR, 'steps': []}, 'ran'), ({**HALF_HOUR, 'runner_id': 0, 'steps': [{}]}, 'ran'), (without(WAITED, 'runner_id'), 'ran'), (without(WAITED, 'steps'), 'waited')], ids=['runner-text', 'steps-number', 'neither', 'runner-only', 'step-only', 'no-runner-field', 'no-steps-field'])` | Shapes that no real answer had, apart from what GitHub's description of a job allows. |
| `test_the_answers_of_two_real_runs_read_as_counted_independently` | *(async)* `(world, github, name, attempt, conclusion, expected)` | `@pytest.mark.parametrize(('name', 'attempt', 'conclusion', 'expected'), [('cancelled_in_the_queue', 1, 'cancelled', (7465, 9868, 9, 13183, 41389, {'passed': 7, 'failed': 2})), ('one_job_rerun', 2, 'success', (4224, 25705, 18, 9, 54, {'passed': 17, 'failed': 1}))])` | — |
| `test_a_wait_for_a_runner_that_never_came_is_a_wait_and_no_work` | *(async)* `(world, github)` | — | — |
| `test_the_first_commit_of_a_task_is_its_own_by_author_time` | *(async)* `(world, github, case)` | `@pytest.mark.parametrize('case', ['alone', 'named', 'unnamed'])` | — |
| `test_a_job_shared_by_two_tasks_counts_once_from_its_newest_answer` | *(async)* `(world, github, early)` | `@pytest.mark.parametrize('early', [False, True])` | — |
| `test_a_job_that_never_ran_in_a_shared_run_waited_once` | *(async)* `(world, github)` | — | — |
| `test_a_wait_for_a_runner_names_an_earlier_revision_as_superseded` | *(async)* `(world, github)` | — | Whether the job then ran or not; a wait that names no commit never is. |
| `test_every_entry_says_what_it_belongs_to` | *(async)* `(world, github)` | — | — |
| `test_a_recorded_delivery_reads_the_seconds_counted_by_hand` | *(async)* `(world, github)` | — | — |
| `test_a_link_github_does_not_answer_for_does_not_block_the_others` | *(async)* `(world, github, status)` | `@pytest.mark.parametrize('status', [404, 422])` | — |
| `test_a_timeout_ends_the_further_reads_only` | *(async)* `(world, github)` | — | — |
| `merged_with_three_runs` | *(async)* `(world, github)` | — | One commit, merged at 10:55; two runs of the branch, one of the merge, and a deployment of another revision. |
| `unusable` | `(read)` | — | What the read names as an answer that could not be used. |
| `recorded_answers` | *(async)* `(world, task)` | — | The runs and comparisons that are stored. |
| `merge_is_recorded` | *(async)* `(world, task)` | — | — |
| `test_a_wrong_value_fails_its_own_item_and_is_named` | *(async)* `(world, github, wrong, named, ci)` | `@pytest.mark.parametrize(('wrong', 'named', 'ci'), [(lambda fake: fake.pulls[39]['head'].update(ref=5), ('ci', None), None), (lambda fake: fake.pulls[39]['head'].update(repo='x'), ('ci', None), None), (lambda fake: fake.commits[39][0]['commit'].update(author='x'), ('first_commit', None), 2400), (lambda fake: fake.commits[39][0]['commit'].update(message=5), ('first_commit', None), 2400), (lambda fake: fake.shown.update({2: {**fake.runs[1], 'head_repository': 'x'}}), ('ci', 1), 1800), (lambda fake: fake.shown.update({2: {**fake.runs[1], 'workflow_id': [1]}}), ('ci', 1), 1800), (lambda fake: fake.shown.update({2: {**fake.runs[1], 'created_at': None}}), ('ci', 1), 1800), (lambda fake: fake.compare.update({OTHER: ['ahead']}), ('deployment', None), 2400), (lambda fake: fake.shown.update({2: {**fake.runs[1], 'updated_at': '0001-01-01T00:00:00+01:00'}}), ('ci', 1), 1800), (lambda fake: fake.shown.update({2: 'x'}), ('ci', 1), 1800), (lambda fake: fake.shown.update({2: {}}), ('ci', 1), 1800), (lambda fake: fake.pulls[39]['head'].update(ref=''), ('ci', None), None), (lambda fake: fake.compare.update({OTHER: 'sideways'}), ('deployment', None), 2400)], ids=['head.ref', 'head.repo', 'commit.author', 'commit.message', 'run.head_repository', 'run.workflow_id', 'run.created_at', 'compare.status', 'run.updated_at', 'run', 'run.empty', 'head.ref.empty', 'compare.word'])` | — |
| `test_what_github_may_leave_empty_is_no_wrong_value` | *(async)* `(world, github)` | — | — |
| `test_a_wrong_answer_is_not_stored_and_is_asked_again` | *(async)* `(world, github, wrong)` | `@pytest.mark.parametrize('wrong', [{'run_attempt': 'one'}, {'conclusion': ['success']}, {'started_at': 'soon'}, {'id': '7'}, {'name': 'Backend \ud800'}, {'name': 'Backend \x00'}, {'run_attempt': True}], ids=['run_attempt', 'conclusion', 'started_at', 'id', 'surrogate', 'nul', 'boolean'])` | — |
| `test_runs_that_fail_again_and_again_do_not_keep_the_others_from_being_read` | *(async)* `(world, github)` | — | — |
| `test_failing_runs_of_one_pull_request_wait_behind_the_runs_of_another` | *(async)* `(world, github)` | — | — |
| `test_a_pull_request_that_cannot_be_read_does_not_block_an_older_link` | *(async)* `(world, github, case, code)` | `@pytest.mark.parametrize(('case', 'code'), [('gone', 'not_found'), ('another', 'invalid_answer')])` | — |
| `test_an_unforeseen_error_fails_its_item_and_leaves_a_line_without_its_text` | *(async)* `(world, github, monkeypatch, caplog)` | — | — |
| `test_a_task_past_the_record_limit_still_records_its_merge` | *(async)* `(world, github, monkeypatch)` | — | — |
| `test_a_wrong_value_stored_with_the_merge_breaks_no_read` | *(async)* `(world, github, wrong)` | `@pytest.mark.parametrize('wrong', [lambda pull: pull.update(merged_at='0001-01-01T00:00:00+01:00'), lambda pull: pull['base'].update(ref='main \ud800')], ids=['merged_at', 'base.ref'])` | The pull request itself is stored as GitHub states it; the reads take from it what they can show. |
| `test_the_names_of_a_repository_do_not_matter` | *(async)* `(world, github)` | — | Another target branch, and workflows and jobs of any name. |
| `test_a_repository_without_checks_still_reads_both_spans` | *(async)* `(world, github)` | — | — |
| `three_runs` | *(async)* `(world, github)` | — | — |
| `test_an_answer_that_is_no_json_fails_its_run_alone` | *(async)* `(world, github, body)` | `@pytest.mark.parametrize('body', NOT_JSON.values(), ids=list(NOT_JSON))` | — |
| `test_a_pull_request_answer_that_is_no_json_does_not_block_an_older_link` | *(async)* `(world, github, body)` | `@pytest.mark.parametrize('body', NOT_JSON.values(), ids=list(NOT_JSON))` | — |
| `test_a_run_that_ends_the_reads_each_time_is_asked_after_the_others` | *(async)* `(world, github, trouble, code)` | `@pytest.mark.parametrize(('trouble', 'code'), [(broken(502), 'server_error'), (httpx.ReadTimeout('slow'), 'timeout')], ids=['502', 'timeout'])` | — |
| `test_a_failing_run_of_one_pull_request_does_not_hold_back_a_failed_one_of_another` | *(async)* `(world, github)` | — | Run 1 timed out once. Run 2 belongs to the newer link and never answers. |
| `test_of_the_failed_runs_the_one_that_failed_last_is_asked_last` | *(async)* `(world, github)` | — | — |
| `test_a_limit_or_a_refusal_says_nothing_about_the_run_it_meets` | *(async)* `(world, github, refusal)` | `@pytest.mark.parametrize('refusal', [rate_limited(), broken(401), broken(403), httpx.ConnectError('no route')], ids=['limit', 'credentials', 'forbidden', 'connection'])` | — |
