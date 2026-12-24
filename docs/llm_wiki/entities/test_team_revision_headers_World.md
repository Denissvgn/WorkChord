# World

**Location:** `backend/tests/test_team_revision_headers.py:204`
**Kind:** Class
**Bases:** —
**Module:** [test_team_revision_headers](../modules/test_team_revision_headers.md)

**Decorators:** `@dataclass`

## Description

One seeded workspace and the requests that each team write can succeed with.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `client` | `httpx.AsyncClient` | *required* | — |
| `factory` | `Any` | *required* | — |
| `iterations` | `tuple[int, int, int]` | *required* | — |
| `ids` | `dict[str, Any]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `revisions` | *(async)* `(scope) -> dict[str, int]` | — | — |
| `peer_change` | *(async)* `(scope) -> None` | — | — |
| `call` | *(async)* `(request: 'Request', *, header = None, body_context = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["World (backend/tests/test_team_revision_headers.py)"]
    n1["build (backend/tests/test_team_revision_headers.py)"]
    n2["cleanup_of (backend/tests/test_team_revision_headers.py)"]
    n3["hold_work (backend/tests/test_team_revision_headers.py)"]
    n4["operating_team (backend/tests/test_team_revision_headers.py)"]
    n5["reviewed_mapping (backend/tests/test_team_revision_headers.py)"]
    n6["world (backend/tests/test_team_revision_headers.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/test_team_revision_headers.md"
    click n1 "../modules/test_team_revision_headers.md"
    click n2 "../modules/test_team_revision_headers.md"
    click n3 "../modules/test_team_revision_headers.md"
    click n4 "../modules/test_team_revision_headers.md"
    click n5 "../modules/test_team_revision_headers.md"
    click n6 "../modules/test_team_revision_headers.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_team_revision_headers](../modules/test_team_revision_headers.md) | 3 | `client`, `factory`, `ids`, `iterations` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `cleanup_of` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `hold_work` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `operating_team` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `reviewed_mapping` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `world` | call | [test_team_revision_headers](../modules/test_team_revision_headers.md) | 1 |
