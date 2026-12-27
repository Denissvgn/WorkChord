# Host

**Location:** `backend/app/cli/iteration_release.py:500`
**Kind:** Class
**Bases:** —
**Module:** [iteration_release](../modules/iteration_release.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What the coordinator's host adds to a portable plan: its ownership, hook files and credentials.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `actor_id` | `int` | *required* | — |
| `installation_id` | `str` | *required* | — |
| `generation` | `int` | *required* | — |
| `confirm` | `Callable[[], None]` | `field(repr=False)` | — |
| `hooks` | `dict[str, Path]` | `field(default_factory=dict)` | — |
| `secrets` | `tuple[str, ...]` | `field(default=(), repr=False)` | — |
| `repository_root` | `Path \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `identity` | `() -> dict` | `@property` | — |
| `fence` | `() -> str` | `@property` | — |
| `command` | `(name: str, spec: dict) -> list[str]` | — | The approved hook file on this host; another file, even with the same name, is refused. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Host (backend/app/cli/iteration_release.py)"]
    n1["Setup.release_host (backend/app/cli/iteration_delivery.py)"]
    n2["check_owner (backend/app/cli/iteration_release.py)"]
    n3["Context.__init__ (backend/app/cli/iteration_release.py)"]
    n4["Target.on (backend/tests/test_iteration_release_target.py)"]
    n5["test_webhook_that_ships_at_the_provider_release_holds_for_the_pm (backend/tests/test_iteration_release_target.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_delivery.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/iteration_release.md"
    click n4 "../modules/test_iteration_release_target.md"
    click n5 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 3 | `actor_id`, `confirm`, `generation`, `hooks`, `installation_id`, `repository_root`, `secrets` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Setup.release_host` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `check_owner` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `Context.__init__` | type_reference | [iteration_release](../modules/iteration_release.md) | — |
| `Target.on` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
| `test_webhook_that_ships_at_the_provider_release_holds_for_the_pm` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
