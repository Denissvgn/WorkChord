# LiveWorld

**Location:** `backend/tests/support/live_saved_work.py:121`
**Kind:** Class
**Bases:** —
**Module:** [live_saved_work](../modules/live_saved_work.md)

## Description

_Auto-generated from `LiveWorld` in `backend/tests/support/live_saved_work.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(team, task, project, iteration, client, factory, root, monkeypatch, capsys)` | — | — |
| `_make_repository` | `()` | — | — |
| `_copy_checks` | `()` | — | The candidate policy that a publication qualifies against, small enough to run here. |
| `write_host` | `(name, installation, credential)` | — | The profiles and the state directory of one host. |
| `branch` | `(name = 'work', *files, start = 'main')` | — | — |
| `publish` | `(name, head = None)` | — | — |
| `move_target` | `(*files)` | — | — |
| `serve` | *(async)* `(request)` | — | — |
| `lose` | `(name, *, committed, method = 'POST')` | — | Lose the next request whose path ends so, or only its answer. |
| `connect` | `()` | — | Send what the commands' own HTTP clients send to the application of this test. |
| `call` | *(async)* `(role, method, path, body = None, *, status = None)` | — | A request of one role, sent past the commands. |
| `by_hand` | *(async)* `(method, path, body = None, *, status = None)` | — | A step of the PM at another desk, which takes the writer session like every PM that writes. |
| `task` | *(async)* `()` | — | — |
| `history` | *(async)* `(title = None)` | — | The task's timeline, oldest first. |
| `assignments` | *(async)* `(purpose = 'execution')` | — | — |
| `reason` | *(async)* `(number)` | — | — |
| `entry` | *(async)* `()` | — | — |
| `assign` | *(async)* `(purpose = 'execution')` | — | — |
| `model` | `(role)` | — | — |
| `begin` | *(async)* `(role = 'worker', kind = KIND, session = None)` | — | — |
| `fence` | `(begun, version = None)` | `@staticmethod` | — |
| `seal` | *(async)* `(begun, commits = ())` | — | — |
| `tuple` | *(async)* `()` | — | — |
| `release` | *(async)* `()` | — | — |
| `estimate` | *(async)* `(run, head, hours = 1.25, kind = 'local_commit')` | — | — |
| `assess` | *(async)* `(**levels)` | — | — |
| `save` | *(async)* `(*files, kind = KIND, session = None, listed = True, published = None, **levels)` | — | An attempt that was sealed, released, estimated and assessed; its run and its commit. |
| `link` | *(async)* `(*places)` | — | The PM links branches or pull requests to the task, each named as in its address, and assesses the new version. |
| `replace_worker` | *(async)* `(reviewer = None)` | — | The PM plans the task for the second worker: its row in the iteration, its model and its skill. |
| `grant_skill` | *(async)* `(role, level)` | — | Set the level of a member of the team in one skill. Each runtime has to confirm a changed profile. |
| `confirm_runtimes` | *(async)* `()` | — | — |
| `show_commits` | `(*commits)` | — | Let WorkChord's own GitHub reads see the pull request with these commits, the last one as its head. |
| `submit` | *(async)* `(begun, head, number = 7, role = 'worker')` | — | — |
| `ask_review` | *(async)* `()` | — | The PM's own step after a submission: assessment, verification preview, assignment. |
| `judge` | *(async)* `(verdict = 'pass', *, status = None, **body)` | — | The reviewer's verdict on the queued review. |
| `merge` | *(async)* `()` | — | The provider confirms the merge of the task's pull request. |
| `close` | *(async)* `(approval)` | — | The provider confirms the merge, and the reviewer closes the task from its approval. |
| `change` | *(async)* `(model, number, **facts)` | — | Change stored facts that no person can change by a request of one step. |
| `add` | *(async)* `(*rows)` | — | — |
| `begin_recovery` | *(async)* `(commit, branch, *, run = 1, reason = None, queue_class = 'recovery', event = True, assignment = None, **saved)` | — | A begun attempt whose assignment WorkChord records as a recovery of saved work. |
| `deliver` | *(async)* `(*extra, host = 'first')` | — | One pass in a thread of its own; its exit code, its output and the row of the task. |
| `step` | *(async)* `(*extra, **options)` | — | — |
| `decide` | *(async)* `(name = 'decision', **changes)` | — | — |
| `packets` | `(begun, tree)` | — | The files that `run` needs for the candidate in this worktree, qualified by the project's own checks. |
| `keep` | `(begun, name, host = 'first')` | — | Put the journal of an attempt's `run` where the passes of a host read it. |
| `status` | `(journal, tree)` | — | What `status` says about a saved journal. |
| `publish_run` | *(async)* `(begun, tree, *, resume = False, journal = None)` | — | `run` or `resume` for a begun attempt; the hold that ended it, and its journal. |
| `sent` | `(*names)` | — | The recovery writes that the last pass sent, in order. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LiveWorld (backend/tests/support/live_saved_work.py)"]
    n1["live_world (backend/tests/support/live_saved_work.py)"]
    n1 --> n0
    click n0 "../modules/live_saved_work.md"
    click n1 "../modules/live_saved_work.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [live_saved_work](../modules/live_saved_work.md) | 48 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `live_world` | call | [live_saved_work](../modules/live_saved_work.md) | 1 |
