# test_quota_lost_report Module

**Path:** `backend/tests/test_quota_lost_report.py`

## Description

What becomes of a quota report whose request or answer was lost, on the real quota service.

After each test ``check_books`` compares the ledger, the journal and the
requests: see ``tests/support/quota_world.py``.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.supplier_quota` | `SupplierQuotaLedgerEntry` |
| `datetime` | `timedelta` |
| `pytest` | `pytest` |
| `sqlalchemy` | `event` |
| `tests.support.quota_world` | `DAY`, `HOUR`, `MINUTE`, `NO_ANSWER`, `START`, `STEP`, `TEN`, `WEEK`, `World`, `clock_time` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_quota_observation` | `clock` |
| `tests.test_supplier_capacity` | `clock`, `run_clock` |
| `tests.test_supplier_quota` | `_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/supplier_quota.py"]
    n1["backend/tests/support/quota_world.py"]
    n2["backend/tests/test_delivery_scenarios.py"]
    n3["backend/tests/test_quota_check_journal.py"]
    n4["backend/tests/test_quota_lost_report.py"]
    n5["backend/tests/test_quota_observation.py"]
    n6["backend/tests/test_supplier_capacity.py"]
    n7["backend/tests/test_supplier_quota.py"]
    n1 --> n0
    n1 --> n7
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n5 --> n0
    n5 --> n2
    n5 --> n6
    n5 --> n7
    n6 --> n0
    n6 --> n2
    n6 --> n7
    n7 --> n0
    n7 --> n2
    click n0 "../modules/models_supplier_quota.md"
    click n1 "../modules/quota_world.md"
    click n2 "../modules/test_delivery_scenarios.md"
    click n3 "../modules/test_quota_check_journal.md"
    click n4 "../modules/test_quota_lost_report.md"
    click n5 "../modules/test_quota_observation.md"
    click n6 "../modules/test_supplier_capacity.md"
    click n7 "../modules/test_supplier_quota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_quota_check_journal](../modules/test_quota_check_journal.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [quota_world](../modules/quota_world.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_quota_observation](../modules/test_quota_observation.md) |
| Outbound | [test_supplier_capacity](../modules/test_supplier_capacity.md) |
| Outbound | [test_supplier_quota](../modules/test_supplier_quota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | *(async)* `(delivery_store, clock, tmp_path, monkeypatch)` | `@pytest.fixture` | — |
| `used` | `(result, window = 'weekly')` | — | — |
| `set_aside` | `(world, runs, report, reasons, first)` | — | Two runs: the first look, and the look that sets the report aside. The record is complete. |
| `next_runs` | *(async)* `(world, case, *, peer = False, ends = False, how, count)` | — | The loss at ten and the runs after it, with the reading of a peer five minutes before the first. |
| `test_a_lost_request_ends_in_a_fresh_reading` | *(async)* `(world, case, peer, ends)` | `@pytest.mark.parametrize(('case', 'peer', 'ends'), LOST_REQUESTS)` | — |
| `test_the_unchanged_figure_of_a_new_window_is_reported_once` | *(async)* `(world, case, figure)` | `@pytest.mark.parametrize('figure', [50, 0])`, `@pytest.mark.parametrize('case', WAITS)` | 50 is the figure of the lost report, 0 is what WorkChord assumes after a reset that nobody has read. |
| `test_the_journal_between_the_looks_and_the_fresh_reading` | *(async)* `(world)` | — | — |
| `test_a_lost_answer_is_reconciled_at_once` | *(async)* `(world, case, peer, ends)` | `@pytest.mark.parametrize(('case', 'peer', 'ends'), [*((case, peer, ends) for case in ('30 minutes', '1 day') for peer in (False, True) for ends in (False, True)), *((case, peer, True) for case in ('8 days', '30 days') for peer in (False, True))])` | — |
| `test_a_report_that_can_still_count_is_sent_again` | *(async)* `(world, case)` | `@pytest.mark.parametrize('case', ['30 minutes', '1 day'])` | — |
| `test_the_window_of_the_report_ends_before_the_recorded_one` | *(async)* `(world, recorded)` | `@pytest.mark.parametrize('recorded', [40, None])` | The recorded window runs on, or none was ever recorded. |
| `test_only_the_recorded_window_ends` | *(async)* `(world)` | — | — |
| `test_another_window_applies_since` | *(async)* `(world)` | — | — |
| `test_other_figures_with_the_same_time_are_another_report` | *(async)* `(world)` | — | — |
| `test_no_time_alone_releases_work_with_a_capture_file` | *(async)* `(world)` | — | The file still holds the event of the report that was set aside. Only new events count. |
| `test_more_than_a_hundred_later_entries` | *(async)* `(world, how, ends)` | `@pytest.mark.parametrize('ends', [False, True])`, `@pytest.mark.parametrize('how', ['request', 'reply'])` | — |
| `test_no_page_is_read_that_cannot_hold_the_report` | *(async)* `(world)` | — | — |
| `test_an_entry_made_before_the_time_of_its_report_is_found` | *(async)* `(world, later)` | `@pytest.mark.parametrize('later', [1, 100])` | The host's clock is four minutes ahead of the server's. With 100 later entries the report is on page two. |
| `test_a_page_is_compared_whole_when_the_server_clock_was_set_back` | *(async)* `(world)` | — | By the server's clock the newest entry was made long before the report. The report is right behind it. |
| `test_a_session_limit_in_the_lost_report` | *(async)* `(world, how, peer)` | `@pytest.mark.parametrize('peer', [False, True])`, `@pytest.mark.parametrize('how', ['request', 'reply'])` | — |
| `test_a_newer_session_limit_is_not_shortened` | *(async)* `(world, ends)` | `@pytest.mark.parametrize('ends', [False, True])` | — |
| `test_a_confirmed_report_waits_for_the_end_of_a_session_limit_that_was_cleared` | *(async)* `(world)` | — | — |
| `test_an_actor_that_moved_away_and_back` | *(async)* `(world)` | — | — |
| `test_a_report_of_two_windows_is_one_report` | *(async)* `(world, how)` | `@pytest.mark.parametrize('how', ['request', 'reply'])` | — |
| `test_two_journals_of_one_actor` | *(async)* `(world)` | — | — |
| `test_a_request_that_is_finished_between_the_looks` | *(async)* `(world)` | — | — |
| `test_a_request_that_is_finished_after_its_report_was_set_aside` | *(async)* `(world, case)` | `@pytest.mark.parametrize('case', LATE)` | It gets its one entry. The record keeps saying that there was none when the report was set aside. |
| `test_a_report_kept_as_a_possible_session_window_is_not_set_aside` | *(async)* `(world)` | — | — |
| `test_an_account_that_is_off_while_the_report_is_handled` | *(async)* `(world)` | — | The answer records nothing, but the server learns of the session limit. |
