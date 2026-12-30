# _PullReads

**Location:** `backend/app/services/delivery_time_github.py:230`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_github](../modules/delivery_time_github.md)

## Description

The further reads of one pull request, most useful first.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(reads: FurtherReads, facts: dict[str, Any], known: Recorded, item: FetchedPullRequest, key: str)` | — | — |
| `leave_run` | `(stage: str, code: str) -> None` | — | — |
| `read` | *(async)* `(task_id: int, linked_tasks: int, deployments: list) -> None` | — | Everything except the runs whose last read failed. |
| `name_unread` | `() -> None` | — | — |
| `_merge_commit` | `() -> Optional[str]` | — | The confirmed merge commit; None while there is none. |
| `_first_commit` | *(async)* `(task_id: int, linked_tasks: int) -> None` | — | — |
| `_branch_runs` | *(async)* `() -> list[dict[str, Any]]` | — | The runs of every head this pull request had, also heads that nobody submitted. |
| `_merge_runs` | *(async)* `() -> list[dict[str, Any]]` | — | — |
| `_counted` | `(rows: list[Any], stage: str, target: str, event: str, belongs: Callable[[dict[str, Any]], bool]) -> list[dict[str, Any]]` | — | The automatic runs, and those started by hand of a workflow that also ran by itself here; newest first. |
| `_stored` | `(run: dict[str, Any]) -> bool` | — | Whether the whole answer about this run is known. One that was still going may have changed unseen. |
| `read_jobs` | *(async)* `(run: dict[str, Any]) -> None` | — | — |
| `_run_jobs` | *(async)* `(workflow_run: int) -> list[dict[str, Any]]` | — | — |
| `_containment` | *(async)* `(deployments: list) -> None` | — | Ask in order of time whether each deployment contains the merge, up to the first that does. |
| `_compare` | *(async)* `(merge: str, revision: str) -> bool` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_PullReads (backend/app/services/delivery_time_github.py)"]
    n1["read_further (backend/app/services/delivery_time_github.py)"]
    n1 --> n0
    click n0 "../modules/delivery_time_github.md"
    click n1 "../modules/delivery_time_github.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_github](../modules/delivery_time_github.md) | 14 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `read_further` | call | [delivery_time_github](../modules/delivery_time_github.md) | 1 |
