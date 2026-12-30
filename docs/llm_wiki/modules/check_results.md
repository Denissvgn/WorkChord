# check_results Module

**Path:** `scripts/ci/check_results.py`

## Description

Read the evidence of finished checks and hold it against a plan of ``check_plan.py``.

Only files are read. A result is ``passed`` only when the evidence is there, names the
planned commit and platform, and holds what was planned. Everything else has its own word.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `_completed_run`, `committed_source_digest` |
| `check_plan` | `DOCKER`, `HOSTED`, `JOBS_RECORD`, `NATIVE`, `build`, `digest`, `git`, `Hold`, `saved_run`, `selector`, `TEST_FILE` |
| `collections` | `Counter` |
| `datetime` | `datetime` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `pathlib` | `Path` |
| `re` | `re` |
| `run_disposable_checks` | `pretest_files` |
| `session_plugins.postgresql_usage` | `OPENED` |
| `xml.etree.ElementTree` | `ET` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["scripts/ci/check_results.py"]
    n1 --> n0
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/check_results.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 4 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `read_json` | `(path)` | — | — |
| `moment` | `(text)` | — | — |
| `row` | `(result, detail = '', seconds = None, cases = None, counts = None)` | — | One result. ``cases`` holds (file, name, outcome, seconds, opened PostgreSQL) tuples. |
| `faulted` | `(item, result, detail)` | — | The same check with a fault of its evidence. Its cases no longer count as run. |
| `lost_evidence` | `(folder, listed, needed)` | — | What is not there of the evidence of a run, or an empty text. This is the only rule about absent evidence. |
| `worse` | `(left, right)` | — | — |
| `junit_cases` | `(path, backend)` | — | — |
| `ended_well` | `(command)` | — | — |
| `judged` | `(cases, well, seconds = None)` | — | — |
| `test_command` | `(path, command, backend)` | — | — |
| `plain_command` | `(command)` | — | — |
| `receipt_lane` | `(receipt)` | — | — |
| `other_cases` | `(folder, name, cases)` | — | How the cases of a report differ from the list that its shard or frontend part wrote, or an empty text. |
| `receipt_rows` | `(folder, receipt)` | — | The result of each check that one run of ``run_disposable_checks.py`` holds. |
| `receipts` | `(folder, name)` | — | Every receipt below ``folder`` once, also when two artifacts have one name. |
| `join_shards` | `(rows)` | — | Two passed shards count only when their lists together are the collection that each of them names. |
| `is_tested` | `(plan, commit, commits)` | — | Whether ``commit`` is the planned one, or a merge of exactly base and candidate with the planned files. |
| `step_row` | `(job, step)` | — | What the jobs record says about one step. A job that did not succeed for a reason of its own decides. |
| `hosted_rows` | `(plan, folder, attempt, commits)` | — | Results of one GitHub run. |
| `docker_rows` | `(plan, root, folder)` | — | Results of a qualification bundle. |
| `native_rows` | `(plan, folder, wanted)` | — | Results of local runs, which must come from the platform ``wanted``. |
| `coverage` | `(planned, cases, ran = ())` | — | — |
| `public` | `(item)` | — | A row for the report: the names of the failed cases instead of all cases. |
| `add_files` | `(rows, area, planned, ran = ())` | — | Hold the executed files of one area against the planned ones, as a check of its own. |
| `smaller_run` | `(plan, rows, backend, planned)` | — | What the smaller selection would have run and missed. ``unknown`` when the complete run is not complete. |
| `against` | `(native, hosted)` | — | The cases of the files that ran here, one by one against the hosted run. ``unknown`` when one side has none. |
| `stale` | `(plan, args)` | — | Build the plan again and name what is no longer the same. |
| `markdown` | `(report)` | — | — |
| `compare` | `(args)` | — | — |
