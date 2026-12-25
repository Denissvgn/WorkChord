# test_early_signal Module

**Path:** `scripts/ci/tests/test_early_signal.py`

## Description

The early backend signal fails on a lost, skipped or failing case.

## Imports

| Source | Symbols |
|--------|---------|
| `os` | `os` |
| `pathlib` | `Path` |
| `run_early_signal` | `early` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `unittest` | `unittest`, `mock` |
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
| [CheckedInSet](../entities/CheckedInSet.md) | 39 | `unittest.TestCase` | — |
| [SampleRun](../entities/SampleRun.md) | 47 | — | Run the signal on a one-file checkout of its own. |
| [IncompleteSignal](../entities/IncompleteSignal.md) | 68 | `SampleRun`, `unittest.TestCase` | — |
| [MinimumCases](../entities/MinimumCases.md) | 104 | `SampleRun`, `unittest.TestCase` | — |
| [WorkflowStep](../entities/test_early_signal_WorkflowStep.md) | 137 | `unittest.TestCase` | — |
