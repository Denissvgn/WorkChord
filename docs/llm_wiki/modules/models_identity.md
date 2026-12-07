# identity Module

**Path:** `backend/app/models/identity.py`

## Description

Durable authentication subjects, scoped authority and attributable ownership.

Durable human/agent/system principals, unique issuer/subject mappings, memberships, profile ownership, login attempts and ownership/audit records separate authenticated authority from anonymous attribution and iteration capacity. The explicit repair initializer owns control-plane setup; schema-only transfer destinations remain empty.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `sqlalchemy` | `Boolean`, `CheckConstraint`, `ForeignKey`, `Integer`, `JSON`, `String`, `Text`, `UniqueConstraint`, `event` |
| `sqlalchemy.orm` | `Mapped`, `Session`, `mapped_column` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/models/identity.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/models_identity.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (114) |
| Inbound | `scripts` (2) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 118 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Principal](../entities/Principal.md) | 15 | `Base` | — |
| [IdentitySubject](../entities/IdentitySubject.md) | 26 | `Base` | — |
| [WorkspaceMembership](../entities/WorkspaceMembership.md) | 36 | `Base` | — |
| [WorkspaceAuthorityState](../entities/WorkspaceAuthorityState.md) | 48 | `Base` | — |
| [ProjectMembership](../entities/ProjectMembership.md) | 61 | `Base` | — |
| [PrincipalProfileLink](../entities/PrincipalProfileLink.md) | 70 | `Base` | — |
| [OIDCLoginAttempt](../entities/OIDCLoginAttempt.md) | 78 | `Base` | — |
| [LocalAdminCode](../entities/LocalAdminCode.md) | 95 | `Base` | A single-use code minted on the server machine to confirm a trusted-local admin. |
| [OwnershipTransfer](../entities/OwnershipTransfer.md) | 109 | `Base` | — |
| [CommandAudit](../entities/CommandAudit.md) | 118 | `Base` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `retain_command_audit` | `(session, _context, _instances)` | `@event.listens_for(Session, 'before_flush')` | — |
| `reject_command_audit_rewrites` | `(state)` | `@event.listens_for(Session, 'do_orm_execute')` | — |
