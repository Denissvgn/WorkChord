# test_frontend_parts Module

**Path:** `scripts/ci/tests/test_frontend_parts.py`

## Description

The frontend tests run in parts: every file exactly once, and a stop by a time limit says so.

## Imports

| Source | Symbols |
|--------|---------|
| `contextlib` | `contextlib` |
| `io` | `io` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `run_disposable_checks` | `checks` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `time` | `time` |
| `types` | `SimpleNamespace` |
| `unittest` | `unittest` |
| `unittest.mock` | `patch` |
| `yaml` | `yaml` |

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
| [Replaced](../entities/Replaced.md) | 78 | `unittest.TestCase` | main() with RunReceipt.run replaced: it records each command and writes what vitest would write. |
| [Parts](../entities/Parts.md) | 122 | `Replaced` | — |
| [Warnings](../entities/Warnings.md) | 204 | `Replaced` | — |
| [Stops](../entities/Stops.md) | 295 | `unittest.TestCase` | Real processes: the runner, its limits and its signals are not replaced. |
| [Reporter](../entities/Reporter.md) | 394 | `unittest.TestCase` | — |
| [WorkflowShape](../entities/WorkflowShape.md) | 423 | `Replaced` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `fixture_repository` | `(directory, files)` | — | A repository root with only what the runner copies and checks. |
| `option` | `(argv, name)` | — | — |
| `junit_report` | `(suites)` | — | ``suites`` maps a file to (tests, skipped), as vitest writes one suite per file. |
| `runner` | `(root, output, arguments, directory, environ = None)` | `@contextlib.contextmanager` | Run main() against the fixture repository, away from the settings of a real CI job. |
| `fake_tools` | `(directory, files, *, install = ':', tests = ':', build = ':')` | — | Stand-ins for npm, npx and node on PATH; the shell parts are the commands of one step each. |
| `progress` | `(event, name, state)` | — | — |
| `listed_under` | `(text, heading)` | — | The file names that follow a heading of the stop report, up to the next blank line or heading. |
