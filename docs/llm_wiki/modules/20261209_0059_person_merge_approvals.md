# 20261209_0059_person_merge_approvals Module

**Path:** `backend/app/migrations/versions/20261209_0059_person_merge_approvals.py`

## Description

Let a person or an operator record an approval that waits for the delivery merge.

An agent's approval keeps its review assignment and actor. A person's or an
operator's approval has neither: it names the approving principal, and an
operator's also the reason of its review override. Existing rows are agents'.

## Imports

| Source | Symbols |
|--------|---------|
| `alembic` | `op` |
| `sqlalchemy` | `sa` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `upgrade` | `()` | — | — |
| `downgrade` | `()` | — | — |
