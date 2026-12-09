# Topology

**Location:** `backend/tests/test_client_address_forwarding.py:260`
**Kind:** Class
**Bases:** —
**Module:** [test_client_address_forwarding](../modules/test_client_address_forwarding.md)

## Description

_Auto-generated from `Topology` in `backend/tests/test_client_address_forwarding.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(names: dict[str, str], addresses: dict[str, str]) -> None` | — | — |
| `fetch` | `(url: str, *, via: str \| None = None) -> tuple[str, str]` | — | Send a spoofed X-Forwarded-For from the client; return what the backend saw. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Topology (backend/tests/test_client_address_forwarding.py)"]
    n1["test_frontend_gateway_as_first_hop_records_the_client (backend/tests/test_client_address_forwarding.py)"]
    n2["test_lan_gateway_drops_the_spoof_and_the_client_is_recorded (backend/tests/test_client_address_forwarding.py)"]
    n3["test_production_gateway_drops_the_spoof_on_both_backend_paths (backend/tests/test_client_address_forwarding.py)"]
    n4["topology (backend/tests/test_client_address_forwarding.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/test_client_address_forwarding.md"
    click n1 "../modules/test_client_address_forwarding.md"
    click n2 "../modules/test_client_address_forwarding.md"
    click n3 "../modules/test_client_address_forwarding.md"
    click n4 "../modules/test_client_address_forwarding.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_client_address_forwarding](../modules/test_client_address_forwarding.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_frontend_gateway_as_first_hop_records_the_client` | type_reference | [test_client_address_forwarding](../modules/test_client_address_forwarding.md) | — |
| `test_lan_gateway_drops_the_spoof_and_the_client_is_recorded` | type_reference | [test_client_address_forwarding](../modules/test_client_address_forwarding.md) | — |
| `test_production_gateway_drops_the_spoof_on_both_backend_paths` | type_reference | [test_client_address_forwarding](../modules/test_client_address_forwarding.md) | — |
| `topology` | call | [test_client_address_forwarding](../modules/test_client_address_forwarding.md) | 1 |
