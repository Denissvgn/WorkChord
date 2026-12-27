# test_quota_check_journal Module

**Path:** `backend/tests/test_quota_check_journal.py`

## Description

The journal of the quota check: its texts, its order of writes, other processes, and journals of the earlier version.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_limits` |
| `app.cli.iteration_ci` | `Hold` |
| `app.schemas.supplier_quota` | `SupplierAccountMerge` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `asyncio` | `asyncio` |
| `copy` | `deepcopy` |
| `datetime` | `timedelta` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `tests.support.quota_world` | `DAY`, `HOUR`, `MINUTE`, `STEP`, `TEN`, `WEEK`, `clock_time` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_iteration_limits` | `NOW`, `Server`, `snapshot` |
| `tests.test_quota_lost_report` | `ENDED`, `FAR`, `FIRST_LOOK`, `KEPT`, `NEWER`, `RECONCILED`, `UNCONFIRMED`, `world` |
| `tests.test_quota_observation` | `clock` |
| `tests.test_supplier_capacity` | `clock`, `run_clock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_limits.py"]
    n2["backend/app/schemas/supplier_quota.py"]
    n3["backend/app/services/supplier_quota_service.py"]
    n4["backend/tests/support/quota_world.py"]
    n5["backend/tests/test_delivery_scenarios.py"]
    n6["backend/tests/test_iteration_limits.py"]
    n7["backend/tests/test_quota_check_journal.py"]
    n8["backend/tests/test_quota_lost_report.py"]
    n9["backend/tests/test_quota_observation.py"]
    n10["backend/tests/test_supplier_capacity.py"]
    n1 --> n0
    n1 --> n3
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n6
    n6 --> n0
    n6 --> n1
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n7 --> n9
    n7 --> n10
    n8 --> n4
    n8 --> n5
    n8 --> n9
    n8 --> n10
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n5
    n9 --> n6
    n9 --> n10
    n10 --> n2
    n10 --> n3
    n10 --> n5
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/schemas_supplier_quota.md"
    click n3 "../modules/supplier_quota_service.md"
    click n4 "../modules/quota_world.md"
    click n5 "../modules/test_delivery_scenarios.md"
    click n6 "../modules/test_iteration_limits.md"
    click n7 "../modules/test_quota_check_journal.md"
    click n8 "../modules/test_quota_lost_report.md"
    click n9 "../modules/test_quota_observation.md"
    click n10 "../modules/test_supplier_capacity.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_limits](../modules/iteration_limits.md) |
| Outbound | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) |
| Outbound | [supplier_quota_service](../modules/supplier_quota_service.md) |
| Outbound | [quota_world](../modules/quota_world.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_iteration_limits](../modules/test_iteration_limits.md) |
| Outbound | [test_quota_lost_report](../modules/test_quota_lost_report.md) |
| Outbound | [test_quota_observation](../modules/test_quota_observation.md) |
| Outbound | [test_supplier_capacity](../modules/test_supplier_capacity.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Stand](../entities/Stand.md) | 37 | `Server` | The stand-in server with a ledger that is read newest first and holds a peer's readings. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `stand` | `(tmp_path)` | `@pytest.fixture` | — |
| `overtaken` | `(stand)` | — | A request is lost, and a peer reports five minutes later. |
| `test_the_wait_is_ten_minutes_from_the_first_look` | `(stand)` | — | — |
| `test_the_two_texts_name_the_next_step` | `(stand)` | — | — |
| `test_without_report_a_pending_report_changes_nothing` | `(stand, ends)` | `@pytest.mark.parametrize('ends', [False, True])` | — |
| `test_no_look_counts_that_could_not_be_finished` | `(stand, failure, second_look)` | `@pytest.mark.parametrize('second_look', [False, True])`, `@pytest.mark.parametrize('failure', FAILURES)` | — |
| `test_later_journals_keep_every_record` | `(stand)` | — | — |
| `test_an_unreadable_journal_holds_and_stays` | `(stand, name, report)` | `@pytest.mark.parametrize('report', [True, False])`, `@pytest.mark.parametrize('name', UNREADABLE)` | — |
| `test_sound_records_do_not_hold` | `(stand)` | — | — |
| `test_a_foreign_journal_holds_and_stays` | `(stand, other)` | `@pytest.mark.parametrize('other', [{'actor': 6}, {'account': 5}, {'harness': 'other'}, {'instance': 'http://other'}])` | — |
| `lose_by_command` | *(async)* `(world, how, at = TEN, figure = 50, **event)` | — | — |
| `test_the_command_from_the_loss_to_the_fresh_reading` | *(async)* `(world)` | — | — |
| `test_the_command_reads_a_second_page_of_the_ledger` | *(async)* `(world)` | — | — |
| `test_the_command_holds_when_the_ledger_cannot_be_read` | *(async)* `(world)` | — | — |
| `test_a_report_that_the_server_refuses_is_tried_until_its_window_ends` | *(async)* `(world)` | — | — |
| `test_after_a_merge_new_files_go_on_and_the_old_journal_stays` | *(async)* `(world, how)` | `@pytest.mark.parametrize('how', ['request', 'reply'])` | — |
| `test_the_command_holds_on_a_journal_that_it_cannot_use` | *(async)* `(world, name)` | `@pytest.mark.parametrize('name', ['cut', 'pending without a time', 'damaged record 0', 'damaged record 6', 'foreign'])` | — |
| `_ends` | *(async)* `(world, at, end)` | — | — |
| `test_a_process_that_ends_leaves_the_report_or_its_record` | *(async)* `(world, end)` | `@pytest.mark.parametrize('end', ['before the request', 'after the server committed', 'after the repeated request', 'before the note', 'after the note', 'before the move', 'after the move'])` | — |
| `test_a_second_process_waits_for_the_first` | *(async)* `(world, moment)` | `@pytest.mark.parametrize('moment', ['first look', 'second look', 'between request and answer'])` | — |
| `test_two_processes_that_start_together_leave_the_report_or_one_record` | *(async)* `(world)` | — | — |
| `test_earlier_journals_go_on` | *(async)* `(world)` | — | — |
| `test_an_earlier_pending_report_that_arrived_is_reconciled` | *(async)* `(world, wait)` | `@pytest.mark.parametrize('wait', [HOUR, 30 * DAY])` | — |
| `peer_report` | *(async)* `(world, used, at, **options)` | — | — |
| `_many` | *(async)* `(world)` | — | — |
| `_moved` | *(async)* `(world)` | — | — |
| `open_and_reset` | *(async)* `(world, name)` | — | — |
| `test_an_earlier_pending_report_that_never_ended_goes_on` | *(async)* `(world, name)` | `@pytest.mark.parametrize('name', NEVER_ENDED)` | — |
