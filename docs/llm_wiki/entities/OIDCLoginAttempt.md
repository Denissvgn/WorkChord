# OIDCLoginAttempt

**Location:** `backend/app/models/identity.py:78`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_identity](../modules/models_identity.md)

## Description

_Auto-generated from `OIDCLoginAttempt` in `backend/app/models/identity.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `state_hash` | `Mapped[str]` | `mapped_column(String(64), primary_key=True)` | — |
| `purpose` | `Mapped[str]` | `mapped_column(String(16), nullable=False, default='login', server_default='login')` | — |
| `session_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('user_sessions.id', ondelete='CASCADE', name='fk_oidc_login_attempts_session_id'))` | — |
| `browser_hash` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `nonce` | `Mapped[str]` | `mapped_column(String(128), nullable=False)` | — |
| `verifier` | `Mapped[str]` | `mapped_column(String(128), nullable=False)` | — |
| `return_path` | `Mapped[str]` | `mapped_column(String(512), nullable=False)` | — |
| `expires_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False, index=True)` | — |
| `consumed_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime())` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OIDCLoginAttempt (backend/app/models/identity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["IdentityService.begin_login (backend/app/services/identity_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/models_identity.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/identity_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_identity](../modules/models_identity.md) | 0 | `browser_hash`, `consumed_at`, `expires_at`, `nonce`, `purpose`, `return_path`, `session_id`, `state_hash`, `verifier` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `IdentityService.begin_login` | call | [identity_service](../modules/identity_service.md) | 1 |
