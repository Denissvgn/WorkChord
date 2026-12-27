# SubscriptionGate

**Location:** `backend/app/cli/iteration_limits.py:253`
**Kind:** Class
**Bases:** —
**Module:** [iteration_limits](../modules/iteration_limits.md)

**Decorators:** `@dataclass`

## Description

Callbacks use the authenticated actor. Keep one protected journal per actor and account.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `actor` | `int` | *required* | — |
| `account` | `int` | *required* | — |
| `state` | `Path` | *required* | — |
| `capacity` | `Callable[[], dict]` | *required* | — |
| `resolve` | `Callable[[], dict]` | *required* | — |
| `measure` | `Callable[[dict], dict]` | *required* | — |
| `read` | `Callable[[], dict]` | `read_codex` | — |
| `clock` | `Callable[[], datetime]` | `now_utc` | — |
| `ledger` | `Callable[[], Iterable[dict]] \| None` | `None` | — |
| `harness` | `str` | `'codex'` | — |
| `readings` | `Path \| None` | `None` | — |
| `instance` | `str` | `''` | — |
| `comparison` | `dict \| None` | `field(default=None, init=False)` | — |
| `since` | `datetime \| None` | `field(default=None, init=False)` | — |
| `set_aside` | `list` | `field(default_factory=list, init=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `check` | `(*, report: bool, boundary: bool = False, buckets: dict[str, str] \| None = None) -> dict` | — | A changed input invalidates prior decisions even after successful reconciliation. |
| `_check` | `(report, boundary, buckets)` | — | — |
| `_save` | `(journal)` | — | — |
| `_not_sent_again` | `(pending, observed, rows) -> set[str]` | — | Why this report is over for the command, whether or not it arrived. |
| `_entries` | `(pending, observed) -> dict[str, dict]` | — | What the ledger says about this report, by window. |
| `_no_entry` | `(saved, observed, reasons)` | — | Set a report without an entry aside, once it is not sent again and had time to arrive. |
| `_confirmed` | `(entry, observed, window)` | — | — |
| `_send` | `(payload, final = None)` | — | Send the report. The refusal named as final is returned; every other one holds. |
| `_not_counted` | `(reason)` | — | The server kept the reading only for the record. Nothing is pending any more: the next check reads again. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SubscriptionGate (backend/app/cli/iteration_limits.py)"]
    n1["quota_check (backend/app/cli/iteration_limits.py)"]
    n2["RunCheckpoint.resume (backend/app/cli/iteration_limits.py)"]
    n3["RunCheckpoint.save (backend/app/cli/iteration_limits.py)"]
    n4["World.run (backend/tests/support/quota_world.py)"]
    n5["Server.gate (backend/tests/test_iteration_limits.py)"]
    n6["_gate (backend/tests/test_quota_observation.py)"]
    n7["test_a_newer_reading_is_shown_before_and_changes_the_plan_after_it_is_recorded (backend/tests/test_quota_observation.py)"]
    n8["test_capture_and_reconcile_via_the_same_gate (backend/tests/test_subscription_sources.py)"]
    n9["test_unidentified_and_missing_readers_cannot_fall_back_to_codex (backend/tests/test_subscription_sources.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/iteration_limits.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/iteration_limits.md"
    click n3 "../modules/iteration_limits.md"
    click n4 "../modules/quota_world.md"
    click n5 "../modules/test_iteration_limits.md"
    click n6 "../modules/test_quota_observation.md"
    click n7 "../modules/test_quota_observation.md"
    click n8 "../modules/test_subscription_sources.md"
    click n9 "../modules/test_subscription_sources.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_limits](../modules/iteration_limits.md) | 9 | `account`, `actor`, `capacity`, `clock`, `comparison`, `harness`, `instance`, `ledger`, `measure`, `read`, `readings`, `resolve` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `quota_check` | call | [iteration_limits](../modules/iteration_limits.md) | 1 |
| `RunCheckpoint.resume` | type_reference | [iteration_limits](../modules/iteration_limits.md) | — |
| `RunCheckpoint.save` | type_reference | [iteration_limits](../modules/iteration_limits.md) | — |
| `World.run` | call | [quota_world](../modules/quota_world.md) | 1 |
| `Server.gate` | call | [test_iteration_limits](../modules/test_iteration_limits.md) | 1 |
| `_gate` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
| `test_a_newer_reading_is_shown_before_and_changes_the_plan_after_it_is_recorded` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |
| `test_capture_and_reconcile_via_the_same_gate` | call | [test_subscription_sources](../modules/test_subscription_sources.md) | 1 |
| `test_unidentified_and_missing_readers_cannot_fall_back_to_codex` | call | [test_subscription_sources](../modules/test_subscription_sources.md) | 1 |
