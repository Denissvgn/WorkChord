# test_quota_window_end Module

**Path:** `backend/tests/test_quota_window_end.py`

## Description

The status line at the end of a window is not a new reading.

Claude Code leaves a window out of its status line input once the window has ended. The figures it then shows can
be from before the end, so such an event frees no agent and confirms no lower figure until the runtime has
answered again.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.supplier_quota` | `SupplierObservationCreate` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `collections` | `Counter` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `json` | `json` |
| `pytest` | `pytest` |
| `random` | `random` |
| `tests.support.quota_capture_child` | `ENDED`, `HELD`, `capturing` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_quota_observation` | `clock` |
| `tests.test_quota_renewal` | `AFTER_LIMIT`, `BUSY`, `CONFIRM`, `DUPLICATE`, `LIMIT`, `NEWER`, `OTHER_END`, `STALE_READING`, `WEEK_END`, `at`, `check`, `earlier_file`, `feed`, `observation`, `samples`, `status`, `team`, `usage_report`, `world` |
| `tests.test_supplier_capacity` | `clock`, `run_clock` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/supplier_quota.py"]
    n1["backend/app/services/supplier_quota_service.py"]
    n2["backend/tests/support/quota_capture_child.py"]
    n3["backend/tests/test_delivery_scenarios.py"]
    n4["backend/tests/test_quota_observation.py"]
    n5["backend/tests/test_quota_renewal.py"]
    n6["backend/tests/test_quota_window_end.py"]
    n7["backend/tests/test_supplier_capacity.py"]
    n1 --> n0
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n4 --> n7
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n7 --> n0
    n7 --> n1
    n7 --> n3
    click n0 "../modules/schemas_supplier_quota.md"
    click n1 "../modules/supplier_quota_service.md"
    click n2 "../modules/quota_capture_child.md"
    click n3 "../modules/test_delivery_scenarios.md"
    click n4 "../modules/test_quota_observation.md"
    click n5 "../modules/test_quota_renewal.md"
    click n6 "../modules/test_quota_window_end.md"
    click n7 "../modules/test_supplier_capacity.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) |
| Outbound | [supplier_quota_service](../modules/supplier_quota_service.md) |
| Outbound | [quota_capture_child](../modules/quota_capture_child.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_quota_observation](../modules/test_quota_observation.md) |
| Outbound | [test_quota_renewal](../modules/test_quota_renewal.md) |
| Outbound | [test_supplier_capacity](../modules/test_supplier_capacity.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Expected](../entities/Expected.md) | 363 | — | The rules of a Claude Code capture, restated: what each event gets and what the file then holds. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `claude` | `(weekly, short, session = 'one', spent = 1000, **changes)` | — | A status line input. A five-hour window at 100 ends at eleven, another one at two. |
| `display` | `(weekly = 50, session = 'one', spent = 1000, **changes)` | — | The input once the five-hour window has ended: it is left out. |
| `answered` | `(weekly = 50, session = 'one', spent = 2000, short = 2, **changes)` | — | After another answer, in the five-hour window that started when the limit ended. |
| `unmarked` | `(weekly, short, ends = None)` | — | From a host that passes neither the session nor the answer. |
| `taken` | `(packet, observed, *, run = None, kept = None, renewed = None)` | — | — |
| `refused` | `(packet, observed, reason = DUPLICATE, *, run = None)` | — | Refused, and the capture file stays as it is. |
| `noted` | `(packet, observed)` | — | Refused as a repeat; only the event itself is noted. |
| `checked` | `(moment, held = '', sent = (), seen = ON_HOLD)` | — | — |
| `freed` | `(moment, reading, used)` | — | — |
| `waiting` | `(moment)` | — | The check finds no fresh reading and the agent stays on hold. |
| `entered` | `(used, moment)` | — | — |
| `limited` | `(weekly = 50, packet = None)` | — | A session limit until eleven, read and reported at ten. |
| `follow` | *(async)* `(world, host, steps)` | — | — |
| `test_a_course_at_the_end_of_a_window` | *(async)* `(world, team, name)` | `@pytest.mark.parametrize('name', COURSES)` | — |
| `test_a_file_of_an_earlier_version_goes_on_working` | *(async)* `(world, team, name, steps)` | `@pytest.mark.parametrize(('name', 'steps'), [('claude-code, one reading', [noted(display(), at(10, 5)), refused(display(), at(10, 6)), taken(display(spent=2000), at(10, 8), kept=[(at(10), 50), (at(10, 8), 50)])]), ('claude-code, two readings', [noted(display(55), at(10, 7)), refused(display(56), at(10, 8)), taken(display(57), at(10, 9), kept=[(at(10, 6), 56), (at(10, 9), 57)])]), ('claude-code, a display taken', [refused(display(), at(11, 12))])], ids=['one reading', 'two readings', 'a display already taken'])` | — |
| `test_a_week_that_neither_kept_reading_has_counts_as_before` | `(feed)` | — | — |
| `test_events_with_a_five_hour_window_and_older_ones_are_judged_as_before` | `(feed)` | — | — |
| `test_the_end_of_the_week_records_nothing` | `(feed)` | — | — |
| `test_the_end_of_the_week_records_nothing_for_antigravity` | `(feed)` | — | — |
| `test_a_process_before_its_first_answer_and_without_figures_records_nothing` | `(feed)` | — | — |
| `test_the_note_of_a_display_adds_nothing_that_an_earlier_version_does_not_read` | `(feed)` | — | — |
| `test_an_antigravity_report_after_the_five_hour_window` | *(async)* `(world, team, bucket, expected)` | `@pytest.mark.parametrize(('bucket', 'expected'), [('without a reset time', ''), ('with its passed reset', PASSED)])` | Its command prints a report only when the host runs it, so another report is a new reading. |
| `test_a_portable_event_is_taken_at_its_word` | *(async)* `(world, team)` | — | It carries its own time, so the runtime has to send one only for figures that it has read. |
| `events` | `(source: random.Random)` | — | Answers, calls that only add API time, earlier displays again with or without their window, late events. |
| `test_generated_histories_follow_the_rules` | `(feed)` | — | — |
| `test_a_second_capture_during_the_note_of_a_display_writes_nothing` | `(feed)` | — | — |
| `test_a_process_that_ends_at_the_note_of_a_display_leaves_the_old_file` | `(feed)` | — | — |
