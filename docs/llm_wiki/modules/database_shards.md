# database_shards Module

**Path:** `backend/tests/support/database_shards.py`

## Description

Partition a fully collected, marker-selected database lane by whole file. The collector assigns three whole files to the heavy partition and every other file to the remaining partition. Each successful partition records its executed cases and a digest covering both planned partitions.

## Imports

| Source | Symbols |
|--------|---------|
| `collections` | `Counter` |
| `contextlib` | `contextmanager` |
| `fcntl` | `fcntl` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `tempfile` | `tempfile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TurnTaking](../entities/TurnTaking.md) | 57 | — | Let the workers of one run share the machine, except during a ``runs_alone`` test. |
| [WorkerPlans](../entities/WorkerPlans.md) | 85 | — | Collect the plan of each worker; registered only when pytest-xdist runs workers. |
| [DatabaseShard](../entities/DatabaseShard.md) | 95 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `pytest_addoption` | `(parser)` | — | — |
| `pytest_configure` | `(config)` | — | — |
| `locked` | `(file, mode)` | `@contextmanager` | — |
