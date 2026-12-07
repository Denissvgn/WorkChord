# LocalAdminCode

**Location:** `backend/app/models/identity.py:95`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_identity](../modules/models_identity.md)

## Description

A single-use code minted on the server machine to confirm a trusted-local admin.

Only the code's hash is stored. A code is valid for five minutes and only once.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `code_hash` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `expires_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False, index=True)` | — |
| `used_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime())` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LocalAdminCode (backend/app/models/identity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["mint_local_admin_code (backend/app/services/admin_elevation.py)"]
    n3["backend/tests/test_admin_step_up.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/models_identity.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/admin_elevation.md"
    click n3 "../modules/test_admin_step_up.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_identity](../modules/models_identity.md) | 0 | `code_hash`, `created_at`, `expires_at`, `id`, `used_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mint_local_admin_code` | call | [admin_elevation](../modules/admin_elevation.md) | 1 |
| `test_admin_step_up` | import | [test_admin_step_up](../modules/test_admin_step_up.md) | — |
