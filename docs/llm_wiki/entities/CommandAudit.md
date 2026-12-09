# CommandAudit

**Location:** `backend/app/models/identity.py:118`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_identity](../modules/models_identity.md)

## Description

Append-only command attribution with principal, source, correlation and reason. When a project has been deleted, the live foreign key is null and immutable details retain its original project identifier; related outbox audit records preserve the same scope without requiring a live project row.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'), index=True)` | — |
| `project_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('projects.id', ondelete='SET NULL'), index=True)` | — |
| `action` | `Mapped[str]` | `mapped_column(String(128), nullable=False)` | — |
| `source` | `Mapped[str]` | `mapped_column(String(32), nullable=False)` | — |
| `correlation_id` | `Mapped[str]` | `mapped_column(String(128), nullable=False)` | — |
| `reason` | `Mapped[str \| None]` | `mapped_column(Text)` | — |
| `details` | `Mapped[dict]` | `mapped_column(JSON, default=dict, nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, index=True)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CommandAudit (backend/app/models/identity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["record_admin_read (backend/app/admin_read.py)"]
    n3["record_admin_read_grant (backend/app/admin_read.py)"]
    n4["append_command_audit (backend/app/authority.py)"]
    n5["backend/app/models/__init__.py"]
    n6["bootstrap (backend/app/routers/identity.py)"]
    n7["claim_admin (backend/app/routers/identity.py)"]
    n8["link_profile (backend/app/routers/identity.py)"]
    n9["project_member (backend/app/routers/identity.py)"]
    n10["recover_principal (backend/app/routers/identity.py)"]
    n11["workspace_member (backend/app/routers/identity.py)"]
    n12["_record_authoring_call (backend/app/routers/llm.py)"]
    n13["record (backend/app/services/admin_elevation.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/models_identity.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/admin_read.md"
    click n3 "../modules/admin_read.md"
    click n4 "../modules/app_authority.md"
    click n5 "../modules/models___init__.md"
    click n6 "../modules/routers_identity.md"
    click n7 "../modules/routers_identity.md"
    click n8 "../modules/routers_identity.md"
    click n9 "../modules/routers_identity.md"
    click n10 "../modules/routers_identity.md"
    click n11 "../modules/routers_identity.md"
    click n12 "../modules/routers_llm.md"
    click n13 "../modules/admin_elevation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_identity](../modules/models_identity.md) | 0 | `action`, `correlation_id`, `created_at`, `details`, `id`, `principal_id`, `project_id`, `reason`, `source` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_admin_read` | call | [admin_read](../modules/admin_read.md) | 1 |
| `record_admin_read_grant` | call | [admin_read](../modules/admin_read.md) | 1 |
| `append_command_audit` | call | [app_authority](../modules/app_authority.md) | 1 |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `bootstrap` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `claim_admin` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `link_profile` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `project_member` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `recover_principal` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `workspace_member` | call | [routers_identity](../modules/routers_identity.md) | 1 |
| `_record_authoring_call` | call | [routers_llm](../modules/routers_llm.md) | 1 |
| `record` | call | [admin_elevation](../modules/admin_elevation.md) | 1 |

> References: showing 12 of 56 logical references; 44 omitted by the 12-row generated summary limit.
