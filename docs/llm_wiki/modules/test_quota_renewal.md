# test_quota_renewal Module

**Path:** `backend/tests/test_quota_renewal.py`

## Description

A native status event with unchanged figures renews a quota reading only after another answer of the runtime.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `subscription_sources` |
| `app.cli.iteration_ci` | `Hold` |
| `app.models.supplier_quota` | `SupplierQuotaLedgerEntry` |
| `collections` | `Counter` |
| `datetime` | `timedelta` |
| `io` | `BytesIO` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `random` | `random` |
| `sqlalchemy` | `event` |
| `tests.support.quota_capture_child` | `ENDED`, `HELD`, `capturing` |
| `tests.support.quota_world` | `DAY`, `ORIGIN`, `START`, `World`, `clock_time` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_quota_observation` | `clock` |
| `tests.test_supplier_capacity` | `clock`, `run_clock` |
| `tests.test_supplier_quota` | `_store` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/subscription_sources.py"]
    n3["backend/app/models/supplier_quota.py"]
    n4["backend/tests/support/quota_capture_child.py"]
    n5["backend/tests/support/quota_world.py"]
    n6["backend/tests/test_delivery_scenarios.py"]
    n7["backend/tests/test_quota_observation.py"]
    n8["backend/tests/test_quota_renewal.py"]
    n9["backend/tests/test_quota_window_end.py"]
    n10["backend/tests/test_supplier_capacity.py"]
    n11["backend/tests/test_supplier_quota.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n4 --> n2
    n5 --> n0
    n5 --> n3
    n5 --> n11
    n7 --> n0
    n7 --> n3
    n7 --> n6
    n7 --> n10
    n7 --> n11
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    n8 --> n10
    n8 --> n11
    n9 --> n4
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n10 --> n3
    n10 --> n6
    n10 --> n11
    n11 --> n3
    n11 --> n6
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/subscription_sources.md"
    click n3 "../modules/models_supplier_quota.md"
    click n4 "../modules/quota_capture_child.md"
    click n5 "../modules/quota_world.md"
    click n6 "../modules/test_delivery_scenarios.md"
    click n7 "../modules/test_quota_observation.md"
    click n8 "../modules/test_quota_renewal.md"
    click n9 "../modules/test_quota_window_end.md"
    click n10 "../modules/test_supplier_capacity.md"
    click n11 "../modules/test_supplier_quota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_quota_window_end](../modules/test_quota_window_end.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [subscription_sources](../modules/subscription_sources.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [quota_capture_child](../modules/quota_capture_child.md) |
| Outbound | [quota_world](../modules/quota_world.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_quota_observation](../modules/test_quota_observation.md) |
| Outbound | [test_supplier_capacity](../modules/test_supplier_capacity.md) |
| Outbound | [test_supplier_quota](../modules/test_supplier_quota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Feed](../entities/Feed.md) | 66 | — | The host that passes events to quota-capture at a chosen time. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `at` | `(hour: int, minute: int = 0)` | — | — |
| `status` | `(weekly, short = 10, *, session = 'one', spent = 1000, tokens = None, ends = NOON_END, resets = WEEK_END)` | — | What Claude Code passes to a status line command. ``short`` is nothing when its window is left out. |
| `usage_report` | `(weekly, seconds, *, short = 2, ends = NOON_END)` | — | What one run of the Antigravity usage command prints. |
| `samples` | `(*readings)` | — | — |
| `feed` | `(tmp_path, monkeypatch, capsys)` | `@pytest.fixture` | — |
| `world` | *(async)* `(delivery_store, clock, tmp_path, monkeypatch)` | `@pytest.fixture` | — |
| `team` | `(world, monkeypatch, capsys)` | `@pytest.fixture` | Open the subscription with a recorded weekly figure, and give the host of its events. |
| `check` | *(async)* `(world, moment, *options)` | — | The reason of a hold or nothing, what was sent, and the time of the reading that the command names. |
| `observation` | *(async)* `(world)` | — | — |
| `limit_course` | `(harness)` | — | The events at the limit of ten o'clock, after it, and a later one with the figures of the second. |
| `limit_is_over` | *(async)* `(world, team, harness = 'claude-code', recorded = 40)` | — | A session limit was reported, and the first reading after it is eleven minutes old at the next check. |
| `test_equal_figures_after_a_session_limit_renew_the_reading` | *(async)* `(world, team, harness)` | `@pytest.mark.parametrize('harness', ['claude-code', 'antigravity'])` | — |
| `test_each_later_answer_moves_the_time_again` | *(async)* `(world, team)` | — | — |
| `test_a_new_session_renews_with_its_second_answer` | *(async)* `(world, team)` | — | — |
| `test_unchanged_figures_keep_a_reading_fresh` | *(async)* `(world, team)` | — | — |
| `test_more_api_time_without_another_answer_renews_nothing_after_a_limit` | *(async)* `(world, team)` | — | — |
| `test_one_event_for_each_session_renews_nothing` | *(async)* `(world, team)` | — | — |
| `test_a_renewed_reading_is_a_new_boundary_measurement` | *(async)* `(world, team)` | — | — |
| `test_a_reading_is_confirmed_only_by_two_different_ones` | *(async)* `(world, team, name)` | `@pytest.mark.parametrize('name', CONFIRMATIONS)` | — |
| `test_a_renewal_does_not_confirm_a_changed_reset_time` | *(async)* `(world, team)` | — | — |
| `test_a_renewed_report_leaves_the_earlier_reading_in_place` | *(async)* `(world, team)` | — | — |
| `test_a_lower_figure_after_a_limit_still_needs_two_readings` | *(async)* `(world, team)` | — | — |
| `test_a_repeated_event_after_other_figures_changes_nothing` | *(async)* `(world, team, first, second, third, expected)` | `@pytest.mark.parametrize(('first', 'second', 'third', 'expected'), [(55, 56, 57, (7, 57)), (57, 58, 56, CONFIRM)], ids=['confirms the two readings of the other session', 'no longer confirms'])` | — |
| `test_an_event_from_before_the_renewed_time_is_refused` | *(async)* `(world, team)` | — | — |
| `earlier_file` | `(host, name)` | — | A capture file that an earlier version wrote, for the actor and account of this run. |
| `test_a_file_with_one_reading_goes_on_working` | *(async)* `(world, team)` | — | — |
| `test_a_file_with_two_readings_goes_on_working` | *(async)* `(world, team)` | — | — |
| `test_an_antigravity_file_goes_on_working` | *(async)* `(world, team, name, old, weekly, first)` | `@pytest.mark.parametrize(('name', 'old', 'weekly', 'first'), [('antigravity, one reading', usage_report(50, 1.1), 50, 1.1), ('antigravity, two readings', None, 52, 3.3)], ids=['one reading', 'two readings'])` | — |
| `renewed_once` | `(feed)` | — | Two readings, 50 and 52, the second renewed at twenty past ten. |
| `test_a_repeated_event_renews_nothing` | `(feed)` | — | — |
| `test_a_repeated_event_is_refused_after_two_other_figures` | `(feed)` | — | — |
| `test_a_repeated_report_is_refused_after_two_other_figures` | `(feed)` | — | — |
| `test_an_event_that_is_old_future_or_stale_renews_nothing` | `(feed, weekly, other_answer)` | `@pytest.mark.parametrize(('weekly', 'other_answer'), [(52, DUPLICATE), (53, NEWER)], ids=['equal figures', 'changed figures'])` | — |
| `test_an_event_of_another_profile_renews_nothing` | `(feed, weekly, tmp_path)` | `@pytest.mark.parametrize('weekly', [52, 53], ids=['equal figures', 'changed figures'])` | — |
| `_without` | `(name)` | — | — |
| `_with` | `(part, name, value)` | — | — |
| `test_an_event_that_does_not_say_enough_renews_nothing` | `(feed, packet)` | `@pytest.mark.parametrize('packet', [_without('cost'), _without('session_id'), _without('context_window'), _with(None, 'cost', None), _with(None, 'cost', {}), _with(None, 'cost', '4000'), _with(None, 'session_id', ''), _with(None, 'session_id', 7), _with(None, 'context_window', None), _with('context_window', 'current_usage', None), _with('context_window', 'current_usage', {}), _with('context_window', 'current_usage', [1]), _with('cost', 'total_api_duration_ms', '4000'), _with('cost', 'total_api_duration_ms', 4000.5), _with('cost', 'total_api_duration_ms', True), _with('cost', 'total_api_duration_ms', -1)], ids=['no cost', 'no session', 'no context window', 'cost is null', 'cost is empty', 'cost is a text', 'session is empty', 'session is a number', 'context window is null', 'usage is null', 'usage is empty', 'usage is a list', 'time is a text', 'time is a fraction', 'time is true', 'time is negative'])` | — |
| `test_a_lower_api_time_renews_nothing` | `(feed)` | — | — |
| `test_two_sessions_cannot_renew_each_other_with_repaints` | `(feed)` | — | — |
| `test_more_api_time_alone_renews_nothing` | `(feed)` | — | — |
| `test_token_counts_of_any_earlier_answer_do_not_renew` | `(feed)` | — | After a rewind the last answer is an earlier one again, and a helper call then adds API time. |
| `test_a_passed_session_stop_is_not_renewed` | `(feed)` | — | — |
| `test_the_display_at_the_end_of_a_window_is_not_a_new_reading` | `(feed)` | — | — |
| `test_a_report_that_was_passed_before_renews_nothing` | `(feed)` | — | — |
| `test_a_report_counts_again_once_sixteen_later_ones_were_noted` | `(feed)` | — | — |
| `test_an_event_counts_again_once_sixteen_later_ones_were_noted` | `(feed)` | — | — |
| `test_other_figures_of_a_session_with_a_lower_api_time_are_accepted` | `(feed)` | — | — |
| `test_portable_events_with_equal_figures_still_confirm` | `(feed, harness)` | `@pytest.mark.parametrize('harness', ['pi', 'antigravity', 'claude-code'])` | — |
| `test_the_file_holds_no_session_or_conversation_identifier` | `(feed, harness)` | `@pytest.mark.parametrize('harness', ['claude-code', 'antigravity'])` | — |
| `history` | `(source: random.Random, harness: str)` | — | Answers, calls that only add API time, repeated displays and late events, of one or two sessions. |
| `test_histories_keep_the_readings_that_were_kept_without_renewals` | `(feed, harness)` | `@pytest.mark.parametrize('harness', ['claude-code', 'antigravity'])` | Against the rule that keeps a reading for newer events with figures other than the last two kept. |
| `time_read` | `(feed, moment)` | — | — |
| `test_a_second_capture_at_the_same_time_writes_nothing` | `(feed, held, second)` | `@pytest.mark.parametrize(('held', 'second'), [(status(52, spent=4000), status(53, spent=5000)), (status(53, spent=5000), status(52, spent=4000))], ids=['a renewal, then other figures', 'other figures, then a renewal'])` | — |
| `test_two_first_captures_at_the_same_time_leave_one_reading` | `(feed)` | — | — |
| `test_a_process_that_ends_at_a_write_leaves_the_old_or_the_new_file` | `(feed, tmp_path, write, moment_of_end)` | `@pytest.mark.parametrize('moment_of_end', ['before', 'after'])`, `@pytest.mark.parametrize('write', WRITES)` | — |
