# test_check_plan Module

**Path:** `scripts/ci/tests/test_check_plan.py`

## Description

One plan names every check with its reason, and only complete evidence of the planned commit satisfies it.

## Imports

| Source | Symbols |
|--------|---------|
| `check_plan` | `plans` |
| `check_results` | `results` |
| `contextlib` | `contextlib` |
| `hashlib` | `hashlib` |
| `io` | `io` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `run_backend_checks` | `run_backend_checks` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tempfile` | `tempfile` |
| `unittest` | `unittest`, `mock` |
| `xml.etree.ElementTree` | `ET` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
*No internal module dependencies detected.*

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 4 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PlanCase](../entities/PlanCase.md) | 202 | `unittest.TestCase` | — |
| [PlanTests](../entities/PlanTests.md) | 294 | `PlanCase` | — |
| [CommittedWorkflowTests](../entities/CommittedWorkflowTests.md) | 563 | `unittest.TestCase` | Every job and step of the workflows of this checkout has its check. |
| [HostedTests](../entities/HostedTests.md) | 606 | `PlanCase` | — |
| [NativeTests](../entities/NativeTests.md) | 902 | `PlanCase` | — |
| [DockerTests](../entities/DockerTests.md) | 1060 | `PlanCase` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(root, *args)` | — | — |
| `text_of` | `(content)` | — | — |
| `write` | `(root, files)` | — | — |
| `commit` | `(root, files, message = 'change')` | — | — |
| `junit` | `(cases)` | — | A report as pytest and vitest write it, from (classname, name, outcome[, opened]) rows. |
| `command` | `(label, *argv, status = 'passed')` | — | — |
| `receipt` | `(revision, scope, commands, **more)` | — | — |
| `complete` | `(files)` | — | The files of a finished run: each command has its log, and the receipt lists every file with its digest. |
| `case_names` | `(paths, scope)` | — | — |
| `shard_list` | `(part, scope)` | — | — |
| `module` | `(path)` | — | — |
| `lane_folder` | `(revision, lane, failing = (), skipped = ())` | — | The files of one artifact for a lane such as ``sqlite heavy`` or ``frontend 2``. |
| `hosted_evidence` | `(folder, plan, revision, *, event = 'push', head = None, attempt = 1, failing = (), skipped = ())` | — | A complete run of the planned jobs in the form that the GitHub API and the artifacts have. |
| `native_evidence` | `(folder, revision, check, files = None, **changes)` | — | The record of one run of the wrapper and the reports it left. |
