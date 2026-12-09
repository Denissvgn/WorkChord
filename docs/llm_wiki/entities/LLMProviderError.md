# LLMProviderError

**Location:** `backend/app/services/llm_service.py:58`
**Kind:** Class
**Bases:** `Exception`
**Module:** [llm_service](../modules/llm_service.md)

## Description

A provider answered a chat completion with a non-success HTTP status.

Carries the HTTP status and the provider's own error code, parameter and message (cut to
``PROVIDER_ERROR_MESSAGE_LIMIT`` characters). The API key and any bearer token are removed
before the message is stored, so it is safe to log.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(status_code: int, code: Optional[str], message: str, param: Optional[str] = None)` | — | — |
| `from_response` | `(response: httpx.Response, secret: Optional[str]) -> 'LLMProviderError'` | `@classmethod` | Read the provider's error body: ``{"error": {"code", "message", "param"}}`` or plain text. |
| `unsupported_temperature` | `() -> bool` | `@property` | Whether the model refused the request because of its temperature setting. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LLMProviderError (backend/app/services/llm_service.py)"]
    n1["Exception"]
    n2["LLMProviderError.from_response (backend/app/services/llm_service.py)"]
    n3["backend/tests/test_llm_service.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/llm_service.md"
    click n2 "../modules/llm_service.md"
    click n3 "../modules/test_llm_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [llm_service](../modules/llm_service.md) | 3 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `LLMProviderError.from_response` | call | [llm_service](../modules/llm_service.md) | 1 |
| `LLMProviderError.from_response` | type_reference | [llm_service](../modules/llm_service.md) | — |
| `test_llm_service` | import | [test_llm_service](../modules/test_llm_service.md) | — |
