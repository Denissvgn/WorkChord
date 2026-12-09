# test_llm_service Module

**Path:** `backend/tests/test_llm_service.py`

## Description

AI provider calls against a fake OpenAI-compatible provider: request bodies, retry and failure logs.

## Imports

| Source | Symbols |
|--------|---------|
| `app.services` | `llm_service` |
| `app.services.llm_service` | `LLMProviderError`, `LLMService` |
| `httpx` | `httpx` |
| `json` | `json` |
| `logging` | `logging` |
| `pytest` | `pytest` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/llm_service.py"]
    n1["backend/tests/test_llm_service.py"]
    n1 --> n0
    click n0 "../modules/llm_service.md"
    click n1 "../modules/test_llm_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [llm_service](../modules/llm_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [FakeProvider](../entities/test_llm_service_FakeProvider.md) | 39 | — | Answers chat completions from a queue of (status, body) pairs and records every request. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `provider_log` | `(caplog)` | `@pytest.fixture` | Capture the service's warnings even when an earlier migration run disabled its logger. |
| `service` | `(provider = 'openai', **values)` | — | — |
| `completion` | `(content, finish_reason = 'stop')` | — | — |
| `refusal` | `(code, message, param = None)` | — | — |
| `test_the_token_limit_field_follows_the_provider` | *(async)* `(monkeypatch, provider, sent, absent)` | `@pytest.mark.parametrize('provider, sent, absent', [('openai', 'max_completion_tokens', 'max_tokens'), ('openrouter', 'max_tokens', 'max_completion_tokens'), ('nvidia', 'max_tokens', 'max_completion_tokens'), ('custom', 'max_tokens', 'max_completion_tokens')])` | — |
| `test_a_refused_temperature_is_retried_once_without_it` | *(async)* `(monkeypatch)` | — | — |
| `test_a_second_failure_is_raised_with_the_providers_error` | *(async)* `(monkeypatch)` | — | — |
| `test_any_other_failure_sends_exactly_one_request` | *(async)* `(monkeypatch, answer)` | `@pytest.mark.parametrize('answer', [refusal('unsupported_parameter', "Unsupported parameter: 'max_tokens' is not supported with this model.", 'max_tokens'), refusal('invalid_value', "Invalid value for 'temperature'.", 'temperature'), (500, {'error': {'message': 'temperature service unavailable', 'code': 'unsupported_value'}})])` | — |
| `test_a_failed_call_logs_the_providers_error_without_credentials` | *(async)* `(monkeypatch, provider_log)` | — | — |
| `test_a_long_provider_message_is_cut` | *(async)* `(monkeypatch)` | — | — |
| `test_a_suggestion_cut_by_the_token_limit_is_truncated` | *(async)* `(monkeypatch)` | — | — |
| `test_classification_with_a_failing_provider_falls_back` | *(async)* `(monkeypatch, provider_log)` | — | — |
