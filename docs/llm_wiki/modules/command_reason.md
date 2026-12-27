# command_reason Module

**Path:** `backend/app/utils/command_reason.py`

## Description

The X-Command-Reason header value: plain text, or UTF-8 percent-encoded after a ``utf-8''`` prefix.

Header values travel as Latin-1, so a reason in another script (Russian, for example) cannot be
sent as is. A client sends it as an RFC 8187 extended value instead: ``utf-8''`` (the charset name
is case-insensitive) followed by the reason's UTF-8 bytes, each byte outside the RFC 8187 attr-char
set written as ``%XX``. A value without the prefix is read as plain text, exactly as before.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `re` | `re` |
| `urllib.parse` | `quote`, `unquote_to_bytes` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_release.py"]
    n1["backend/app/http_authority.py"]
    n2["backend/app/utils/command_reason.py"]
    n3["backend/tests/test_agent_rationale.py"]
    n4["backend/tests/test_command_reason_header.py"]
    n0 --> n2
    n1 --> n2
    n3 --> n2
    n4 --> n0
    n4 --> n2
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/http_authority.md"
    click n2 "../modules/command_reason.md"
    click n3 "../modules/test_agent_rationale.md"
    click n4 "../modules/test_command_reason_header.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_release](../modules/iteration_release.md) |
| Inbound | [http_authority](../modules/http_authority.md) |
| Inbound | [test_agent_rationale](../modules/test_agent_rationale.md) |
| Inbound | [test_command_reason_header](../modules/test_command_reason_header.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [MalformedCommandReason](../entities/MalformedCommandReason.md) | 23 | `ValueError` | An encoded reason that is not valid percent-encoded UTF-8, or that does not decode to one line of printable text. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `encode_command_reason` | `(reason: str) -> str` | — | The header value for ``reason``: Latin-1 safe and decoded by the server to the same text. |
| `decode_command_reason` | `(value: str) -> str` | — | The reason a header value carries, plain or encoded. |
| `_printable` | `(reason: str) -> str` | — | — |
