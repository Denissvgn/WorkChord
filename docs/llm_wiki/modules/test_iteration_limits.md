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
    n3["backend/tests/test_iteration_limits.py"]
    n1 --> n0
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/iteration_throttle.md"
    click n3 "../modules/test_iteration_limits.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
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
| `test_same_window_decrease_or_small_boundary_shift_requires_reconciliation` | `(server, days)` | `@pytest.mark.parametrize('days', [4, 4.5])` | — |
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
