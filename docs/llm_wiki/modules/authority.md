# authority Module

**Path:** `backend/app/authority.py`

## Description

Execution usage inserts require a short-lived authorization marker from the attributable command, then use normal scoped authorization and command audit. A generic ORM write cannot replace ownership, digest and attempt-window checks. Usage grants no task mutation or acceptance authority.

Principal-bound authorization shared by transport adapters and ORM commands.

Managed authority combines a durable principal, workspace/project roles, and actor scopes. ORM reads constrain related records and writes require the relevant action; review is distinct from execution. Trusted-local collaboration is an explicit deployment mode. A read-only authority (a paired observer) is allowed reads only: `allows` refuses every other action and ORM writes under it are refused with no personal-record exemption. Narrow internal identity resolution and verified system integrations are server-owned boundaries, not caller-provided identity claims. Recovery retention resolves scheduled snapshots through their owning iteration and backlog snapshots through their explicit project, preserving action permissions across both scopes.

Principal-bound policy scopes task, project, backlog and triage reads/writes across transport adapters and ORM operations. Human ownership IDs never authenticate a caller. Narrow protocol bookkeeping permissions cover an actor’s own runs, assignments, claims and idempotency records; verifier rework uses a server-owned review marker. Triage command scope is carried into its event/outbox records without granting workspace access.

Deletion fences are internal recovery metadata and are excluded from ordinary managed principal-scoped ORM reads. Authorized recovery performs its narrowly scoped fence lookup through the internal authority boundary.

Project removal requires management permission. Audit append checks live scope existence after the owning flush, retaining deleted scope identifiers in details and using null live foreign keys. Project domain changes, audit attribution and queued outbox records remain in the same transaction, and ordinary ORM commands cannot rewrite audit details.

A validated controller command grants one queue-revision update for a named actor. A worker’s live claim can grant one change to the blocked reason reported by its event. These grants are consumed during the write. Workspace operators control changes to the project’s review-publisher policy.

Workspace admin authority (`operator`) is an owner or operator workspace role, the static admin key, a trusted-local agent with the `admin` scope, or a trusted-local browser session confirmed with a local admin code whose write carries its CSRF token. A confirmed local session also carries its elevation end. An agent request admitted under `admin:read` is marked `admin_read` and read-only: it passes only the read half of the workspace-admin check, on the listed admin reads.

## Imports

| Source | Symbols |
|--------|---------|
| `app.config` | `get_settings` |
| `app.database` | `Base`, `Base`, `Base` |
| `app.http_authority` | `require_workspace_admin_authority` |
| `app.models.agent` | `AgentTaskAssignment` |
| `app.models.identity` | `CommandAudit`, `CommandAudit` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.refusal_next_steps` | `with_next_step` |
| `contextlib` | `contextmanager` |
| `dataclasses` | `dataclass`, `field` |
| `datetime` | `datetime` |
| `json` | `json` |
| `sqlalchemy` | `and_`, `event`, `false`, `func`, `inspect`, `or_`, `select`, `true` |
| `sqlalchemy.orm` | `Session`, `with_loader_criteria` |
| `sqlalchemy.sql.elements` | `TextClause` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/authority.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/authority.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (145) |
| Inbound | `scripts` (1) |
| Outbound | `backend` (8) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 153 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AuthorityError](../entities/AuthorityError.md) | 22 | `RuntimeError` | — |
| [Authority](../entities/Authority.md) | 35 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `require_project` | `(db, project_id, action = 'read')` | — | — |
| `require_operator` | `(db)` | — | Require a workspace admin for a command on this session. |
| `require_owner_override` | `(db)` | — | Only a signed-in workspace owner or operator may set aside publisher independence. |
| `internal_authority` | `(db)` | `@contextmanager` | Allow identity resolution or verified automation inside a trusted server boundary. |
| `_scope_conditions` | `(authority)` | — | — |
| `scope_orm_operation` | `(state)` | `@event.listens_for(Session, 'do_orm_execute')` | — |
| `_guard_bulk_project_review_policy` | `(state)` | — | Protect policy columns in explicit SQLAlchemy writes as well as ORM flushes. |
| `_check_bulk_write` | `(state, authority)` | — | — |
| `_object_project` | `(session, obj)` | — | — |
| `authorize_domain_writes` | `(session, _flush_context, _instances)` | `@event.listens_for(Session, 'before_flush')` | — |
| `append_command_audit` | `(session, _flush_context)` | `@event.listens_for(Session, 'after_flush_postexec')` | — |
