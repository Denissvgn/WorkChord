# run_disposable_checks Module

**Path:** `scripts/ci/run_disposable_checks.py`

## Description

Runs explicit SQLite, PostgreSQL, frontend or browser scopes through native executables. The browser-only mode starts an isolated SQLite-backed API and frontend without repeating database or frontend result suites. Legacy combined and backend-only invocations remain supported. Only the PostgreSQL scope requires a validated loopback admin endpoint; URL overrides cannot escape that boundary. Python processes in the same job share compiled bytecode under the disposable workspace. Cleanup removes the cache with the workspace. Each database can run in two whole-file partitions after marker selection. The remaining-files PostgreSQL partition also owns schema parity.

The shared runner checkpoints receipts, streams logs and enforces deadlines. Selected scopes own their required evidence: nonempty successful JUnit records for database/frontend scopes, explicit browser write/read/reload evidence or completed managed assertions for browser scope, and schema parity for the full PostgreSQL scope. Source drift, failed commands, incomplete evidence and cleanup errors prevent success. Browser writes retain the invocation nonce fence. Frontend worker concurrency is bounded.

The managed browser receives the runner's exact Python executable through `WORKCHORD_BROWSER_PYTHON`. Its copied `browser_worker.mjs` helper dispatches inbox delivery with that absolute path, preserving virtual-environment identity independently of `PATH`. Missing or relative interpreter paths fail explicitly; the disposable database and invocation nonce remain required.

An optional strict planning browser fixture uses a distinct synthetic workspace owner and enables strict mutation policy. Browser assertions, source bindings and owned-service cleanup must all complete; provider and installed-client acceptance remain separate.

## Imports

| Source | Symbols |
|--------|---------|
| `argparse` | `argparse` |
| `ci_runtime` | `RunReceipt`, `junit_counts`, `positive_seconds`, `stop_process_group` |
| `collections` | `Counter` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `lane_report` | `report`, `report_frontend` |
| `os` | `os` |
| `pathlib` | `Path` |
| `posixpath` | `posixpath` |
| `re` | `re` |
| `shlex` | `shlex` |
| `shutil` | `shutil` |
| `socket` | `socket` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `urllib.parse` | `urlsplit` |
| `uuid` | `uuid4` |
| `xml.etree.ElementTree` | `ET` |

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
| `runtime_environment` | `()` | — | Inherit toolchain settings without inheriting an operator's application secrets. |
| `require_free_browser_ports` | `(ports = (8001, 8002, 4173))` | — | — |
| `validate_admin_url` | `(value)` | — | Keep libpq connection overrides from escaping the loopback fixture boundary. |
| `source_digest` | `(check_cancel = None, *, root = None)` | — | — |
| `bind_source` | `(run, digest = source_digest)` | — | — |
| `validate_results` | `(run, selected, managed)` | — | — |
| `pretest_files` | `(package)` | — | The test files that the scripts run by ``pretest:run`` name. |
| `partition_problems` | `(frontend, listed, shards)` | — | Why the parts would not run every test file of the tree exactly once. |
| `list_test_files` | `(run, label, frontend, env, *, shard = None, check = True)` | — | Ask vitest for the test files of the whole suite or of one shard, relative to ``frontend``. |
| `check_part_ran` | `(junit, listed, ran)` | — | Require that the report holds one suite for each listed file and no other; keep its totals. |
| `run_frontend` | `(run, frontend, env, part, also, state, ran)` | — | Run the unit tests, lint and build; ``part`` limits the tests to one shard and adds one other step. |
| `parse_args` | `()` | — | — |
| `main` | `()` | — | — |
