# ProjectlessWrite

**Location:** `backend/app/authority.py:188`
**Kind:** Class
**Bases:** —
**Module:** [app_authority](../modules/app_authority.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Which agent, short of an operator, may write a table that belongs to no project.

The agent writes through the agent protocol (REST or MCP) and holds ``scope``
(``admin`` includes it), or, for a table a command opens to one agent, is the
agent ``grant`` names in the session. Removing rows needs ``deletes``. ``rows``
narrows an entry to the project-less rows of a shared table; such an entry
never covers a bulk statement, whose rows it cannot see.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `scope` | `str \| None` | `None` | — |
| `grant` | `str \| None` | `None` | — |
| `deletes` | `bool` | `False` | — |
| `rows` | `Callable[[Any], bool] \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `covers` | `(obj)` | — | — |
| `permits` | `(session, authority, *, deleting = False)` | — | — |
| `refusal` | `(table)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [app_authority](../modules/app_authority.md) | 3 | `deletes`, `grant`, `rows`, `scope` |
