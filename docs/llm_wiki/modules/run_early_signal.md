# run_early_signal Module

**Path:** `scripts/ci/run_early_signal.py`

## Description

Run a small, fixed set of backend tests that reports shared breakage early.

CI runs this inside one job while the database shards run the whole suite. The
set is an addition to the suite, never a replacement for any part of it: a
broken permission matrix or a migration run that takes over the application's
logging shows within minutes instead of at the end of a shard.

``EARLY_SIGNAL`` names whole test files and, for each, the tests that carry the
signal; ``MINIMUM_CASES`` states how many cases must run on each database path.
The run fails when a named file or test disappears, when a file collects
nothing, when a case is skipped and when fewer cases run than the minimum.
PostgreSQL cases run too, so ``POSTGRES_ADMIN_URL`` must name a disposable
local server.

The numbers do not see everything. A case that only claims to run on PostgreSQL
counts as one that does. A removed ``EARLY_SIGNAL`` entry, a lost parameter or a
lost case passes when cases added since the numbers were set make up for it, or
when a number is lowered with it.

## Imports

| Source | Symbols |
|--------|---------|
| `argparse` | `argparse` |
| `collections` | `Counter` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `run_disposable_checks` | `SHARD_WORKERS`, `runtime_environment`, `validate_admin_url` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 2 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Guard](../entities/Guard.md) | 109 | — | Fail the session when a named test is missing, a case is skipped or too few ran. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `problems` | `(required, collected, skipped, minimum, ran)` | — | Return why a run is not a complete signal; empty when it is one. |
| `run_session` | `(expected, args)` | — | — |
| `run` | `(root, required, *, minimum = None, collect_only = False, timeout = 300, output = None)` | — | Run ``required`` from ``root``/backend in an isolated environment. |
| `main` | `(argv = None)` | — | — |
