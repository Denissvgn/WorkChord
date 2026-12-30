# time_entry Module

**Path:** `backend/app/models/time_entry.py`

## Description

Private explicit work records and retained corrections, independent of task state.

The ledger retains original project/task/principal IDs without deletion-cascading foreign keys. Current records can be corrected or voided only through authorized versioned commands; revisions are append-only. ORM guards reject physical deletion, scope/authorship rewrites and unjournaled mutation. Full database transfer/backup preserves the tables, while task recovery leaves them intact.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `date`, `datetime` |
| `sqlalchemy` | `CheckConstraint`, `Date`, `Index`, `Integer`, `String`, `Text`, `UniqueConstraint`, `event`, `inspect` |
| `sqlalchemy.orm` | `Mapped`, `Session`, `mapped_column` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/models/time_entry.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/models_time_entry.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (9) |
| Inbound | `scripts` (1) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TimeEntry](../entities/models_time_entry_TimeEntry.md) | 12 | `Base` | — |
| [TimeEntryRevision](../entities/TimeEntryRevision.md) | 40 | `Base` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `retain_time_entry_history` | `(session, _context, _instances)` | `@event.listens_for(Session, 'before_flush')` | — |
| `reject_time_history_rewrites` | `(state)` | `@event.listens_for(Session, 'do_orm_execute')` | — |
