# Authority

**Location:** `backend/app/authority.py:53`
**Kind:** Class
**Bases:** —
**Module:** [app_authority](../modules/app_authority.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Authority` in `backend/app/authority.py`._

Managed authority combines a durable principal, workspace/project roles, and actor scopes. ORM reads constrain related records and writes require the relevant action; review is distinct from execution. Trusted-local collaboration is an explicit deployment mode. A read-only authority (a paired observer) is allowed reads only: `allows` refuses every other action and ORM writes under it are refused with no personal-record exemption. Narrow internal identity resolution and verified system integrations are server-owned boundaries, not caller-provided identity claims.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `principal_id` | `int \| None` | *required* | — |
| `kind` | `str` | *required* | — |
| `workspace_role` | `str \| None` | `None` | — |
| `projects` | `dict[int, str]` | `field(default_factory=dict)` | — |
| `actor_id` | `int \| None` | `None` | — |
| `actor_role` | `str \| None` | `None` | — |
| `session_id` | `int \| None` | `None` | — |
| `profile_id` | `int \| None` | `None` | — |
| `source` | `str` | `'rest'` | — |
| `correlation_id` | `str` | `field(default_factory=lambda: uuid4().hex)` | — |
| `reason` | `str \| None` | `None` | — |
| `review_override` | `bool` | `False` | — |
| `local` | `bool` | `False` | — |
| `scopes` | `frozenset[str]` | `frozenset()` | — |
| `read_only` | `bool` | `False` | — |
| `elevated_until` | `datetime \| None` | `None` | — |
| `local_admin_confirmed` | `bool` | `False` | — |
| `local_admin` | `bool` | `False` | — |
| `local_integrity` | `tuple[str, str \| None] \| None` | `None` | — |
| `admin_read` | `bool` | `False` | — |
| `pm_ownership` | `'PMOwnership \| None'` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `is_local_person` | `()` | `@property` | A person on a trusted-local workspace: the local browser or a signed-in person. |
| `no_membership` | `()` | `@property` | An agent on a managed workspace whose principal holds no project role. |
| `operator` | `()` | `@property` | — |
| `allows` | `(project_id, action = 'read')` | — | — |
| `allows_project_role` | `(project_id, action)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Authority (backend/app/authority.py)"]
    n1["resolve_http_identity (backend/app/http_authority.py)"]
    n2["backend/app/routers/identity.py"]
    n3["bind_verified_system (backend/app/services/identity_service.py)"]
    n4["IdentityService.actor_context (backend/app/services/identity_service.py)"]
    n5["IdentityService.context (backend/app/services/identity_service.py)"]
    n6["_operator_authority (backend/app/services/import_review_service.py)"]
    n7["_operator_simulation (backend/app/services/import_review_service.py)"]
    n8["_seed (backend/tests/database/test_github_closure_concurrency.py)"]
    n9["_session (backend/tests/database/test_github_closure_concurrency.py)"]
    n10["test_retargeted_pull_uses_its_own_observations (backend/tests/database/test_github_closure_concurrency.py)"]
    n11["as_authority (backend/tests/support/authority.py)"]
    n1 --> n0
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
    click n0 "../modules/app_authority.md"
    click n1 "../modules/http_authority.md"
    click n2 "../modules/routers_identity.md"
    click n3 "../modules/identity_service.md"
    click n4 "../modules/identity_service.md"
    click n5 "../modules/identity_service.md"
    click n6 "../modules/import_review_service.md"
    click n7 "../modules/import_review_service.md"
    click n8 "../modules/test_github_closure_concurrency.md"
    click n9 "../modules/test_github_closure_concurrency.md"
    click n10 "../modules/test_github_closure_concurrency.md"
    click n11 "../modules/support_authority.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [app_authority](../modules/app_authority.md) | 5 | `actor_id`, `actor_role`, `admin_read`, `correlation_id`, `elevated_until`, `kind`, `local`, `local_admin`, `local_admin_confirmed`, `local_integrity`, `pm_ownership`, `principal_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `resolve_http_identity` | call | [http_authority](../modules/http_authority.md) | 5 |
| `identity` | import | [routers_identity](../modules/routers_identity.md) | — |
| `bind_verified_system` | call | [identity_service](../modules/identity_service.md) | 1 |
| `IdentityService.actor_context` | call | [identity_service](../modules/identity_service.md) | 1 |
| `IdentityService.context` | call | [identity_service](../modules/identity_service.md) | 1 |
| `_operator_authority` | call | [import_review_service](../modules/import_review_service.md) | 1 |
| `_operator_authority` | type_reference | [import_review_service](../modules/import_review_service.md) | — |
| `_operator_simulation` | type_reference | [import_review_service](../modules/import_review_service.md) | — |
| `_seed` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `_session` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `test_retargeted_pull_uses_its_own_observations` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `as_authority` | call | [support_authority](../modules/support_authority.md) | 1 |

> References: showing 12 of 148 logical references; 136 omitted by the 12-row generated summary limit.
