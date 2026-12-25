# test_subscription_sources Module

**Path:** `backend/tests/test_subscription_sources.py`

## Description

Meter events from different subscription profiles must stay isolated.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `subscription_sources` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_limits` | `SubscriptionGate` |
| `copy` | `deepcopy` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `httpx` | `httpx` |
| `io` | `BytesIO` |
| `json` | `json` |
| `pytest` | `pytest` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_limits.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/subscription_sources.py"]
    n4["backend/tests/test_subscription_sources.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/subscription_sources.md"
    click n4 "../modules/test_subscription_sources.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_limits](../modules/iteration_limits.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [subscription_sources](../modules/subscription_sources.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `claude` | `(weekly = 20.25, short = 10)` | — | — |
| `agy` | `()` | — | — |
| `portable` | `()` | — | — |
| `test_only_the_mapped_group_and_its_session_stop_apply` | `()` | — | — |
| `test_bad_or_incomplete_limits_never_become_a_fresh_balance` | `(event)` | `@pytest.mark.parametrize('event', [claude(-1), claude(101), claude(None), claude('NaN'), {}, {'rate_limits': {'spend_limit': {}}}])` | — |
| `test_capture_and_reconcile_via_the_same_gate` | `(harness, make, argv, recorded_reset, monkeypatch, tmp_path)` | `@pytest.mark.parametrize('harness,make,argv', [('claude-code', claude, []), ('antigravity', agy, ['--window', 'a-weekly=weekly']), ('lab-runtime', portable, ['--portable'])])`, `@pytest.mark.parametrize('recorded_reset', [NOW + timedelta(days=1), WEEK])` | A new window, and lower usage in the recorded one, both wait for a second fresh event. |
| `test_session_and_weekly_reset_are_separate_for_claude` | `()` | — | — |
| `test_unidentified_and_missing_readers_cannot_fall_back_to_codex` | `(tmp_path)` | — | — |
| `test_cli_uses_only_bound_workchord_routes_and_no_provider_writes` | `(monkeypatch, tmp_path, capsys)` | — | — |
| `test_malformed_session_deadlines_hold` | `(value)` | `@pytest.mark.parametrize('value', ['', False, 0, 'no deadline'])` | — |
| `test_non_exhausted_session_does_not_ignore_invalid_deadlines` | `(value)` | `@pytest.mark.parametrize('value', ['', False, 0, 'not-a-time'])` | — |
| `test_native_replay_cannot_be_redated_after_the_history_rotates` | `(monkeypatch, tmp_path)` | — | — |
