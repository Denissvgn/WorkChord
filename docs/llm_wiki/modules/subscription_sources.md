# subscription_sources Module

**Path:** `backend/app/cli/subscription_sources.py`

## Description

Read-only adapters for observations supplied by subscription runtimes.

The input comes from a host-owned status stream, never an agent prompt. Keep
only normalized window values. No provider settings or credits are changed.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `Hold`, `load_json`, `write_json_atomic` |
| `app.cli.iteration_limits` | `Sample`, `instant`, `now_utc` |
| `app.cli.iteration_profiles` | `_read`, `_service_origin` |
| `app.cli.iteration_publish` | `_journal_lock` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `decimal` | `Decimal`, `InvalidOperation` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `pathlib` | `Path` |
| `re` | `re` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_limits.py"]
    n2["backend/app/cli/iteration_profiles.py"]
    n3["backend/app/cli/iteration_publish.py"]
    n4["backend/app/cli/subscription_sources.py"]
    n5["backend/tests/test_subscription_course.py"]
    n6["backend/tests/test_subscription_sources.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n1
    n5 --> n3
    n5 --> n4
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_limits.md"
    click n2 "../modules/iteration_profiles.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/subscription_sources.md"
    click n5 "../modules/test_subscription_course.md"
    click n6 "../modules/test_subscription_sources.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_limits](../modules/iteration_limits.md) |
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [test_subscription_course](../modules/test_subscription_course.md) |
| Inbound | [test_subscription_sources](../modules/test_subscription_sources.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_limits](../modules/iteration_limits.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_percent` | `(value, *, fraction = False) -> str` | — | — |
| `_reset` | `(value, observed, duration)` | — | — |
| `_claude` | `(packet, observed, mapping)` | — | — |
| `_antigravity` | `(packet, observed, mapping)` | — | — |
| `_windows` | `(packet, observed, mapping)` | — | Portable host observations use WorkChord window keys and absolute times. |
| `normalize` | `(harness, data, observed, mapping, *, portable = False)` | — | — |
| `_binding` | `(args)` | — | — |
| `_mapping` | `(args)` | — | — |
| `capture` | `(args)` | — | Accept a live pipe. Never store the full status line, conversation or session identifiers. |
| `captured_reader` | `(path: Path, actor: int, account: int, harness: str, *, instance: str, clock = now_utc)` | — | Use the newest reading. Supply a distinct confirmation only for the same reset. |
| `add_arguments` | `(commands)` | — | — |
