# test_iteration_limits Module

**Path:** `backend/tests/test_iteration_limits.py`

## Description

Observe supplier transitions independently of network, account and calendar.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_limits` | `SubscriptionGate`, `RunCheckpoint`, `sample` |
| `app.cli.iteration_throttle` | `ReadThrottle`, `cooldown`, `github_throttle`, `retry_deadline` |
| `copy` | `deepcopy` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `json` | `json` |
| `pytest` | `pytest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_limits.py"]
    n2["backend/app/cli/iteration_throttle.py"]
    n3["backend/tests/support/quota_world.py"]
    n4["backend/tests/test_iteration_limits.py"]
    n5["backend/tests/test_iteration_wake_server.py"]
    n6["backend/tests/test_quota_check_journal.py"]
    n7["backend/tests/test_quota_observation.py"]
    n8["backend/tests/test_session_limit_end.py"]
    n1 --> n0
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n5 --> n0
    n5 --> n4
    n5 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n7
    n7 --> n0
    n7 --> n1
    n7 --> n4
    n8 --> n0
    n8 --> n4
    n8 --> n5
    n8 --> n7
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/iteration_throttle.md"
    click n3 "../modules/quota_world.md"
    click n4 "../modules/test_iteration_limits.md"
    click n5 "../modules/test_iteration_wake_server.md"
    click n6 "../modules/test_quota_check_journal.md"
    click n7 "../modules/test_quota_observation.md"
    click n8 "../modules/test_session_limit_end.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [quota_world](../modules/quota_world.md) |
| Inbound | [test_iteration_wake_server](../modules/test_iteration_wake_server.md) |
| Inbound | [test_quota_check_journal](../modules/test_quota_check_journal.md) |
| Inbound | [test_quota_observation](../modules/test_quota_observation.md) |
| Inbound | [test_session_limit_end](../modules/test_session_limit_end.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_limits](../modules/iteration_limits.md) |
| Outbound | [iteration_throttle](../modules/iteration_throttle.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Server](../entities/test_iteration_limits_Server.md) | 22 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `snapshot` | `(used = 0, reset = NOW + 7 * DAY, short = None)` | — | — |
| `server` | `(tmp_path)` | `@pytest.fixture` | — |
| `test_confirmed_early_reset_preserves_open_estimate` | `(server)` | — | — |
| `test_lazy_reset_needs_actual_report` | `(server)` | — | — |
| `test_lower_usage_in_the_same_window_needs_a_second_agreeing_reading` | `(server, days)` | `@pytest.mark.parametrize('days', [4, 4.5])` | — |
| `test_a_check_shows_the_recorded_figures_beside_the_live_ones` | `(server, row, used, state)` | `@pytest.mark.parametrize(('row', 'used', 'state'), [({}, 34, 'synchronized'), ({}, 35, 'unsynchronized'), ({'stale': True}, 34, 'unsynchronized'), ({'observed_at': (NOW + DAY).isoformat()}, 35, 'superseded'), ({'observed_at': None, 'used': None, 'remaining': None}, 35, 'unavailable'), ({'source': 'window_reset', 'reset_pending': True, 'used': '0'}, 35, 'unavailable')])` | — |
| `test_an_unlikely_weekly_reading_is_named_and_not_asked_for_twice` | `(server)` | — | Less use and a reset within a session's reach: the server would not count it, so nothing is sent. |
| `test_a_server_hold_leaves_no_headroom` | `(server, observation, held)` | `@pytest.mark.parametrize('observation, held', [({'state': 'current'}, False), ({'state': 'exhausted', 'reason': 'supplier_quota_exhausted', 'expires_at': '2026-03-30T00:00:00Z'}, True)])` | — |
| `test_changing_boundary_and_competing_observations_hold` | `(server)` | — | — |
| `test_ambiguous_named_or_missing_buckets_fail_closed` | `()` | — | — |
| `test_unknown_post_outcome_reuses_exact_reading` | `(server, committed)` | `@pytest.mark.parametrize('committed', [True, False])` | — |
| `test_short_session_stop_and_weekly_refusal_are_distinct` | `(server)` | — | — |
| `test_resuming_never_replays_publication_or_adopts_another_claim` | `(server, tmp_path)` | — | — |
| `test_retry_headers_and_capped_probe_count` | `()` | — | — |
| `test_peer_reading_does_not_confirm_lost_post` | `(server)` | — | — |
| `test_boundary_updates_shared_quota_without_clearing_session_stop` | `(server)` | — | — |
| `test_lost_boundary_report_while_session_limited_uses_original_payload` | `(server)` | — | — |
| `test_replay_cannot_shorten_a_newer_session_limit` | `(server)` | — | — |
