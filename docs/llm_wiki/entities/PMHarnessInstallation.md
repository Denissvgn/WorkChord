# PMHarnessInstallation

**Location:** `backend/app/models/pm.py:12`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_pm](../modules/models_pm.md)

## Description

_Auto-generated from `PMHarnessInstallation` in `backend/app/models/pm.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[str]` | `mapped_column(String(32), primary_key=True)` | — |
| `actor_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='CASCADE'), index=True)` | — |
| `label` | `Mapped[str]` | `mapped_column(String(120))` | — |
| `kind` | `Mapped[str]` | `mapped_column(String(30))` | — |
| `runtime_ref` | `Mapped[str]` | `mapped_column(String(1024))` | — |
| `model_binding_key` | `Mapped[str]` | `mapped_column(String(120))` | — |
| `supplier_account_id` | `Mapped[int \| None]` | *required* | — |
| `key_fingerprint` | `Mapped[str]` | `mapped_column(String(64))` | — |
| `contract_digest` | `Mapped[str]` | `mapped_column(String(64))` | — |
| `credential_ref` | `Mapped[str]` | `mapped_column(String(1100))` | — |
| `grant_hash` | `Mapped[str \| None]` | `mapped_column(String(64))` | — |
| `grant_expires_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime())` | — |
| `credential_hash` | `Mapped[str \| None]` | `mapped_column(String(64), unique=True)` | — |
| `acknowledged_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime())` | — |
| `last_seen_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime())` | — |
| `revoked_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime())` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PMHarnessInstallation (backend/app/models/pm.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["PMHarnessService.attach (backend/app/services/pm_harness_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/models_pm.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/pm_harness_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_pm](../modules/models_pm.md) | 0 | `acknowledged_at`, `actor_id`, `contract_digest`, `credential_hash`, `credential_ref`, `grant_expires_at`, `grant_hash`, `id`, `key_fingerprint`, `kind`, `label`, `last_seen_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `PMHarnessService.attach` | call | [pm_harness_service](../modules/pm_harness_service.md) | 1 |
