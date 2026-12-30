# test_delivery_time Module

**Path:** `backend/tests/test_delivery_time.py`

## Description

Elapsed time is a union of intervals, job time their sum, and what is unknown stays unknown.

## Imports

| Source | Symbols |
|--------|---------|
| `app.services` | `delivery_time` |
| `app.services.delivery_time` | `Current`, `Entry`, `parse_time` |
| `app.services.delivery_time_github` | `_TASK_LINE` |
| `dataclasses` | `replace` |
| `datetime` | `UTC`, `datetime`, `timedelta` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/delivery_time.py"]
    n1["backend/app/services/delivery_time_github.py"]
    n2["backend/tests/test_delivery_time.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/services_delivery_time.md"
    click n1 "../modules/delivery_time_github.md"
    click n2 "../modules/test_delivery_time.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [services_delivery_time](../modules/services_delivery_time.md) |
| Outbound | [delivery_time_github](../modules/delivery_time_github.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `at` | `(clock)` | — | — |
| `entry` | `(stage, start, end, **values)` | — | — |
| `stage` | `(entries, name)` | — | — |
| `parts` | `(span)` | — | — |
| `test_adjacent_jobs_join_and_one_missing_second_stays_unexplained` | `()` | — | — |
| `recorded_window` | `(*, checks_ended = True)` | — | The totals of a recorded 23 h 35 min window laid end to end, with an hour of review inside local work. |
| `test_the_recorded_window_counts_the_overlapping_review_once` | `()` | — | — |
| `test_a_missing_end_leaves_the_recorded_window_incomplete` | `()` | — | — |
| `test_stages_and_waits_are_cut_to_the_span` | `()` | — | — |
| `answer` | `(jobs, *, attempt, updated, read, status = 'completed')` | — | — |
| `test_the_newest_answer_about_a_run_counts_whatever_arrives_later` | `()` | — | — |
| `listed` | `(number, attempt, conclusion = 'success', *, created = '10:00:00', runner = True)` | — | One of several jobs with the same name, start and end, as an answer is stored. |
| `test_equal_jobs_count_as_often_as_the_attempt_that_has_most_of_them` | `(jobs, expected, timed, queue)` | `@pytest.mark.parametrize(('jobs', 'expected', 'timed', 'queue'), [([listed(2, 1, 'failure', created='09:59:50'), listed(1, 1), listed(3, 2), listed(4, 2)], {('2', 'failed'), ('1', 'passed')}, 2, 10), ([listed(1, 1), listed(2, 2), listed(3, 2, 'failure')], {('2', 'passed'), ('3', 'failed')}, 2, None), ([listed(1, None), listed(2, None)], {('1', 'passed'), ('2', 'passed')}, 2, None), ([listed(number, attempt, 'cancelled', runner=False) for number, attempt in ((1, 1), (2, 1), (3, 2))], {('1', None), ('2', None)}, 0, 3600)], ids=['tie', 'most-in-the-second', 'no-attempt', 'never-ran'])` | — |
| `delivered` | `()` | — | — |
| `test_a_history_is_complete_only_with_every_stage` | `(change, expected)` | `@pytest.mark.parametrize(('change', 'expected'), [({}, []), ({'first_commit': False}, [('first_commit', 'not_recorded')]), ({'without': 'local_qualification'}, [('local_qualification', 'not_recorded')]), ({'without': 'ci'}, [('ci', 'not_recorded')]), ({'without': 'review', 'current': {'review_recorded': False}}, [('review', 'not_recorded')]), ({'without': 'main_checks'}, [('main_checks', 'not_recorded')]), ({'deployment': 'revision_not_confirmed'}, [('deployment', 'revision_not_confirmed')]), ({'without': 'main_checks', 'current': {'merge_revision': None}, 'deployment': 'revision_not_confirmed'}, [('merge', 'not_recorded'), ('main_checks', 'not_recorded'), ('deployment', 'revision_not_confirmed')])], ids=['all', 'first-commit', 'local', 'ci', 'review', 'main', 'deployment', 'merge'])` | — |
| `test_a_history_without_its_submitted_attempt_is_incomplete` | `()` | — | — |
| `test_checks_of_an_earlier_revision_do_not_complete_the_history` | `()` | — | — |
| `test_a_commit_s_task_line_does_not_reach_over_the_blank_lines_before_it` | `()` | — | Otherwise each of many blank lines is tried up to the end again, and a long commit message holds the server. |
| `test_a_time_that_no_clock_can_hold_is_no_time` | `(value)` | `@pytest.mark.parametrize('value', ['0001-01-01T00:00:00+01:00', '9999-12-31T23:59:59-01:00', 'soon', '', 5, None, ['2026-12-01']])` | — |
