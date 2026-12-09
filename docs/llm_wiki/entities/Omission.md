# Omission

**Location:** `backend/tests/test_compose_settings_coverage.py:86`
**Kind:** Class
**Bases:** —
**Module:** [test_compose_settings_coverage](../modules/test_compose_settings_coverage.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A setting deliberately not passed to the backend in some combinations.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `reason` | `str` | *required* | — |
| `combinations` | `frozenset[str]` | `ALL` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Omission (backend/tests/test_compose_settings_coverage.py)"]
    n1["test_every_setting_is_passed_to_the_backend_or_allow_listed (backend/tests/test_compose_settings_coverage.py)"]
    n1 --> n0
    click n0 "../modules/test_compose_settings_coverage.md"
    click n1 "../modules/test_compose_settings_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_compose_settings_coverage](../modules/test_compose_settings_coverage.md) | 0 | `combinations`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_every_setting_is_passed_to_the_backend_or_allow_listed` | call | [test_compose_settings_coverage](../modules/test_compose_settings_coverage.md) | 1 |
