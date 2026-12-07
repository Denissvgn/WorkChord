# NetworkAccessCertificate

**Location:** `backend/app/schemas/network_access.py:16`
**Kind:** Pydantic model
**Bases:** `NetworkAccessModel`
**Module:** [schemas_network_access](../modules/schemas_network_access.md)

## Description

Public certificate facts only; a private key is never read or exposed.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `_fill_openssl_form` | model | — | before | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `sha256_fingerprint` | `str` | `sha256_fingerprint` | Yes | No | — | pattern='^[0-9a-f]{64}$' | — | — |
| `issuer` | `str \| None` | `issuer` | No | Yes | `None` | — | — | — |
| `subject` | `str \| None` | `subject` | No | Yes | `None` | — | — | — |
| `not_after` | `str \| None` | `not_after` | No | Yes | `None` | — | — | — |
| `self_signed` | `bool \| None` | `self_signed` | No | Yes | `None` | — | — | — |
| `source` | `Literal['certificate_file', 'configured_fingerprint']` | `source` | Yes | No | — | — | — | — |
| `sha256_fingerprint_openssl` | `str` | `sha256_fingerprint_openssl` | No | No | `''` | — | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `_fill_openssl_form` | `(data: Any) -> Any` | `@model_validator(mode='before')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NetworkAccessCertificate (backend/app/schemas/network_access.py)"]
    n1["NetworkAccessModel (backend/app/schemas/network_access.py)"]
    n2["_configured_certificate (backend/app/services/network_access.py)"]
    n3["_trust_steps (backend/app/services/network_access.py)"]
    n4["read_public_certificate (backend/app/services/network_access.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_network_access.md"
    click n1 "../modules/schemas_network_access.md"
    click n2 "../modules/services_network_access.md"
    click n3 "../modules/services_network_access.md"
    click n4 "../modules/services_network_access.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_network_access](../modules/schemas_network_access.md) | 1 | `issuer`, `not_after`, `self_signed`, `sha256_fingerprint`, `sha256_fingerprint_openssl`, `source`, `subject` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `NetworkAccessModel` | [schemas_network_access](../modules/schemas_network_access.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_configured_certificate` | call | [services_network_access](../modules/services_network_access.md) | 1 |
| `_configured_certificate` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
| `_trust_steps` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
| `read_public_certificate` | call | [services_network_access](../modules/services_network_access.md) | 1 |
| `read_public_certificate` | type_reference | [services_network_access](../modules/services_network_access.md) | — |
