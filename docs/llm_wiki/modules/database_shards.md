# database_shards Module

**Path:** `backend/tests/support/database_shards.py`

## Description

Partition a fully collected, marker-selected database lane by whole file. The collector assigns three whole files to the heavy partition and every other file to the remaining partition. Each successful partition records its executed cases and a digest covering both planned partitions.

## Imports

| Source | Symbols |
|--------|---------|
| `collections` | `Counter` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |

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
| [DatabaseShard](../entities/DatabaseShard.md) | 31 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `pytest_addoption` | `(parser)` | — | — |
| `pytest_configure` | `(config)` | — | — |
