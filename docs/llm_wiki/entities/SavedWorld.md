# SavedWorld

**Location:** `backend/tests/support/saved_work.py:52`
**Kind:** Class
**Bases:** —
**Module:** [saved_work](../modules/saved_work.md)

## Description

The fleet of the delivery tests with a server that also answers the PM's reads and recovery writes.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(fleet)` | — | — |
| `_script_provider` | `()` | — | — |
| `bare` | `()` | `@property` | — |
| `remote_head` | `(branch)` | — | — |
| `branch` | `(name, *files, start = 'origin/main')` | — | A worktree of the host's repository on a new branch with one commit for each file. |
| `publish` | `(name, head = None)` | — | Put a branch at the remote, as the ended attempt did. |
| `pull` | `(number, branch, head, *, state = 'OPEN', draft = True, link = None)` | — | — |
| `link` | `(task_id, kind, **facts)` | — | — |
| `linked` | `(kind, **facts)` | — | — |
| `settle` | `(task_id = 41, *, branches = (), without = (), pulls = ())` | — | The PM links branches to the task, takes links of branches and pull requests away, and assesses the new version. |
| `move_target` | `(*files)` | — | Land something else on the target branch. |
| `save` | `(task_id = 41, *, worker = WORKER, seal = None, session = None, tree = True, kind = RUNTIME, **saved)` | — | A task whose attempt was released with a sealed commit, reviewed and assessed by the PM. |
| `list_entry` | `(task_id, codes = ('retained_output_pending_delivery',), **facts)` | — | Show the task in the recovery list with these codes. |
| `assess` | `(task_id)` | — | The PM assesses the task at its present version. |
| `edit` | `(task_id, **changes)` | — | Any change of a task gives it a new version. |
| `add_worker` | `(actor, account = 3)` | — | One more connected worker with the model of the first. |
| `actor` | `(actor)` | — | — |
| `member` | `(actor)` | — | — |
| `handler` | `(request)` | — | — |
| `operator` | `(path, params)` | — | — |
| `page` | `(params, rows, **extra)` | `@staticmethod` | — |
| `agent` | `(path, params, body, request)` | — | — |
| `judge_reviewer` | `(task, params)` | — | — |
| `write` | `(task, name, body, request)` | — | A write that WorkChord knows from before gets the recorded answer. |
| `requeue` | `(task, body)` | — | — |
| `add_assessment` | `(task, body)` | — | — |
| `add_preview` | `(task, body)` | — | — |
| `note` | `(task_id, title, **payload)` | — | — |
| `run` | `(*extra, host = None)` | — | One pass; its exit code, the whole output, and the rows of the recovery list by task. |
| `decide` | `(task_id = 41, name = 'decision', **changes)` | — | The PM's file: the proposal of a pass with the approval, and what a test changes in it. |
| `file` | `(name, packet)` | — | — |
| `kinds` | `()` | — | The recovery writes of the last pass, in order. |
| `step` | `(task_id = 41, *extra)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SavedWorld (backend/tests/support/saved_work.py)"]
    n1["world (backend/tests/test_iteration_kept_decision.py)"]
    n2["world (backend/tests/test_iteration_resume_saved_work.py)"]
    n3["world (backend/tests/test_iteration_saved_work.py)"]
    n4["world (backend/tests/test_iteration_saved_work_branches.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/saved_work.md"
    click n1 "../modules/test_iteration_kept_decision.md"
    click n2 "../modules/test_iteration_resume_saved_work.md"
    click n3 "../modules/test_iteration_saved_work.md"
    click n4 "../modules/test_iteration_saved_work_branches.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [saved_work](../modules/saved_work.md) | 33 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `world` | call | [test_iteration_kept_decision](../modules/test_iteration_kept_decision.md) | 1 |
| `world` | call | [test_iteration_resume_saved_work](../modules/test_iteration_resume_saved_work.md) | 1 |
| `world` | call | [test_iteration_saved_work](../modules/test_iteration_saved_work.md) | 1 |
| `world` | call | [test_iteration_saved_work_branches](../modules/test_iteration_saved_work_branches.md) | 1 |
