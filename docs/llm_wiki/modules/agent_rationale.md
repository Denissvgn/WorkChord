# agent_rationale Module

**Path:** `backend/app/utils/agent_rationale.py`

## Description

The reason of an agent command, in any language.

A header value travels as Latin-1, so a reason in other letters is sent as ``X-Agent-Rationale-Base64``: the base64url
form, without padding, of its UTF-8 bytes (RFC 4648 section 5), with an empty ``X-Agent-Rationale`` beside it. A server
that does not know the second header then refuses the empty reason instead of storing the encoded text.

A request without the second header is not touched: ``X-Agent-Rationale`` is the reason, whatever it looks like.

Each route keeps its own declaration of ``X-Agent-Rationale`` and adds one of the two dependencies below, which declare
no parameter. So the published API description and the order of the missing-header errors stay as they were. A decoded
reason then goes through the same command rules as a plain one (length, control characters, outer whitespace).

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `base64` | `base64` |
| `fastapi` | `Depends`, `HTTPException`, `Request`, `status` |
| `re` | `re` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/routers/agent.py"]
    n1["backend/app/routers/agent_catalog.py"]
    n2["backend/app/routers/agent_planning.py"]
    n3["backend/app/utils/agent_rationale.py"]
    n4["backend/tests/test_agent_rationale.py"]
    n5["backend/tests/test_agent_rationale_scripts.py"]
    n0 --> n3
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n0
    n2 --> n3
    n4 --> n0
    n4 --> n3
    n5 --> n3
    click n0 "../modules/routers_agent.md"
    click n1 "../modules/agent_catalog.md"
    click n2 "../modules/routers_agent_planning.md"
    click n3 "../modules/agent_rationale.md"
    click n4 "../modules/test_agent_rationale.md"
    click n5 "../modules/test_agent_rationale_scripts.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_agent](../modules/routers_agent.md) |
| Inbound | [agent_catalog](../modules/agent_catalog.md) |
| Inbound | [routers_agent_planning](../modules/routers_agent_planning.md) |
| Inbound | [test_agent_rationale](../modules/test_agent_rationale.md) |
| Inbound | [test_agent_rationale_scripts](../modules/test_agent_rationale_scripts.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [EncodedAgentRationale](../entities/EncodedAgentRationale.md) | Type alias | 84 | `Annotated[str \| None, Depends(encoded_agent_rationale)]` | — |
| [OptionalEncodedAgentRationale](../entities/OptionalEncodedAgentRationale.md) | Type alias | 85 | `Annotated[str \| None, Depends(optional_encoded_agent_rationale)]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_malformed` | `(why: str) -> HTTPException` | — | — |
| `decode_agent_rationale` | `(value: str) -> str` | — | The reason an ``X-Agent-Rationale-Base64`` value carries; an HTTP 400 for a value that cannot be used. |
| `_decoded` | `(request: Request, values: list[str]) -> str` | — | — |
| `encoded_agent_rationale` | `(request: Request) -> str \| None` | — | For a route that requires ``X-Agent-Rationale``: the decoded reason, or None to use the plain value. |
| `optional_encoded_agent_rationale` | `(request: Request) -> str \| None` | — | For a route where ``X-Agent-Rationale`` is optional: the decoded reason, or None to use the plain value. |
