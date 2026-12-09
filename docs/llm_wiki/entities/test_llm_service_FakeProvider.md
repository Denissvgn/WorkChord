# FakeProvider

**Location:** `backend/tests/test_llm_service.py:39`
**Kind:** Class
**Bases:** —
**Module:** [test_llm_service](../modules/test_llm_service.md)

## Description

Answers chat completions from a queue of (status, body) pairs and records every request.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(monkeypatch, *answers)` | — | — |
| `handle` | `(request)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FakeProvider (backend/tests/test_llm_service.py)"]
    n1["test_a_failed_call_logs_the_providers_error_without_credentials (backend/tests/test_llm_service.py)"]
    n2["test_a_long_provider_message_is_cut (backend/tests/test_llm_service.py)"]
    n3["test_a_refused_temperature_is_retried_once_without_it (backend/tests/test_llm_service.py)"]
    n4["test_a_second_failure_is_raised_with_the_providers_error (backend/tests/test_llm_service.py)"]
    n5["test_a_suggestion_cut_by_the_token_limit_is_truncated (backend/tests/test_llm_service.py)"]
    n6["test_any_other_failure_sends_exactly_one_request (backend/tests/test_llm_service.py)"]
    n7["test_classification_with_a_failing_provider_falls_back (backend/tests/test_llm_service.py)"]
    n8["test_the_token_limit_field_follows_the_provider (backend/tests/test_llm_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/test_llm_service.md"
    click n1 "../modules/test_llm_service.md"
    click n2 "../modules/test_llm_service.md"
    click n3 "../modules/test_llm_service.md"
    click n4 "../modules/test_llm_service.md"
    click n5 "../modules/test_llm_service.md"
    click n6 "../modules/test_llm_service.md"
    click n7 "../modules/test_llm_service.md"
    click n8 "../modules/test_llm_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_llm_service](../modules/test_llm_service.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_a_failed_call_logs_the_providers_error_without_credentials` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
| `test_a_long_provider_message_is_cut` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
| `test_a_refused_temperature_is_retried_once_without_it` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
| `test_a_second_failure_is_raised_with_the_providers_error` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
| `test_a_suggestion_cut_by_the_token_limit_is_truncated` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
| `test_any_other_failure_sends_exactly_one_request` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
| `test_classification_with_a_failing_provider_falls_back` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
| `test_the_token_limit_field_follows_the_provider` | call | [test_llm_service](../modules/test_llm_service.md) | 1 |
