# postgresql_usage Module

**Path:** `scripts/ci/session_plugins/postgresql_usage.py`

## Description

Pytest plugin: record which tests really opened a PostgreSQL database.

A ``postgresql`` marker and a configured server address say what a test is meant
to do, not what it did. ``run_backend_checks.py`` loads this plugin and counts a
test as run on PostgreSQL only when Psycopg opened a connection while it ran.
The record travels on the test report, so it also arrives from pytest-xdist
workers. A connection that only a child process opens is not seen.

## Imports

| Source | Symbols |
|--------|---------|
| `functools` | `functools` |
| `psycopg` | `psycopg` |
| `pytest` | `pytest` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_record` | `()` | — | — |
| `_recording` | `(connect)` | — | — |
| `_recording_async` | `(connect)` | — | — |
| `_replace` | `(owner, value)` | — | — |
| `pytest_configure` | `(config)` | — | — |
| `pytest_unconfigure` | `(config)` | — | — |
| `pytest_runtest_protocol` | `(item)` | `@pytest.hookimpl(hookwrapper=True)` | — |
