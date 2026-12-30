# check_plan Module

**Path:** `scripts/ci/check_plan.py`

## Description

Write one plan of the checks for a pair of commits.

``plan`` asks the code that decides today: the workflow and its documentation
rule for the hosted jobs, the installed planner for the same jobs in Docker, and
the backend selector and the pre-push list for the machine at hand. It puts the answers
side by side, with a reason for each. It has no rule that makes a run smaller,
and nothing reads the plan to decide what runs.

``compare`` hands a plan and saved evidence to ``check_results.py``, which gives each
required check of the named environments a result. Exit 0: all of them passed.
1: not. 2: the input cannot be used, or the plan is stale.

Run both commands through ``scripts/ci/run_backend_checks.sh``, which prepares the
backend environment. ``backend/tests/README.md`` has the commands.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `ci_scope` |
| `app.cli` | `iteration_ci`, `iteration_ci_jobs` |
| `app.cli.iteration_ci_jobs` | `Hold`, `aggregate_components`, `digest` |
| `argparse` | `argparse` |
| `check_results` | `compare` |
| `classify_change_scope` | `predecessor_ran_full` |
| `functools` | `cache` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `run_backend_checks` | `present_tools`, `this_platform` |
| `run_disposable_checks` | `TEST_FILE` |
| `select_backend_tests` | `selector` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/ci_scope.py"]
    n1["backend/app/cli/iteration_ci.py"]
    n2["backend/app/cli/iteration_ci_jobs.py"]
    n3["scripts/ci/check_plan.py"]
    n1 --> n0
    n1 --> n2
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/ci_scope.md"
    click n1 "../modules/iteration_ci.md"
    click n2 "../modules/iteration_ci_jobs.md"
    click n3 "../modules/check_plan.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ci_scope](../modules/ci_scope.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_ci_jobs](../modules/iteration_ci_jobs.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 6 | 6 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(root, *args)` | — | — |
| `lane` | `(matrix, job_id)` | — | The name that connects a job of the workflow with the receipt of its run. |
| `job_checks` | `(name, spec)` | — | The checks of one job, and its steps that JOB_CHECKS does not name. |
| `saved_run` | `(folder)` | — | The saved record of one GitHub run and all its jobs. Jobs of another run and a cut list are refused. |
| `predecessor_run` | `(folder, base)` | — | The id of the saved run of ``base`` when it was a complete, green run on main, else None. |
| `documentation_scope` | `(root, changes, base, event, predecessor, read_blob)` | — | Whether the hosted jobs are those of a documentation change, why, and the run that this rests on. |
| `frontend_reason` | `(changes, shared)` | — | Why the pre-push list asks for the frontend checks, or None. |
| `coverage_gaps` | `(root, changes)` | — | — |
| `build` | `(root, base, candidate = None, event = 'pull_request', predecessor = None)` | — | Return the plan for the commit that ``root`` has checked out. |
| `summary` | `(plan, tools)` | — | — |
| `parse_args` | `(argv)` | — | — |
| `main` | `(argv = None)` | — | — |
