# delivery_evidence Module

**Path:** `backend/app/services/delivery_evidence.py`

## Description

Project the current review and delivery evidence of submitted work, in batches.

A read only: it reuses the submitted runs, verification assignments, merge
approvals, linked pull request observations and recorded release deployments,
and never calls GitHub. The number of queries does not depend on the number of
tasks. A fact is shown only when it is bound to the task's current evidence, the
submitted commit and the intended target; everything else stays unknown.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AGENT_TASK_READ_SCOPES` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.release` | `Release`, `ReleaseDeployment`, `release_tasks` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskProgressRecord` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.delivery_evidence` | `DeliveryChecks`, `DeliveryDeployment`, `DeliveryEvidence`, `DeliveryMerge`, `DeliveryReview`, `DeliverySubmission` |
| `app.services.accepted_prerequisites` | `awaiting_merge_approvals` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.delivery_merge_gate` | `evaluate_delivery`, `submitted_commit`, `target_branches_by_project` |
| `app.services.execution_planning_window` | `assignment_matches` |
| `app.services.external_link_service` | `current_link_observation` |
| `app.services.github_reconciliation_service` | `pull_state` |
| `app.services.github_status_service` | `parse_github_time` |
| `app.utils.github_links` | `GitHubLinkError`, `full_commit_sha`, `parse_github_url`, `pull_request_key` |
| `app.utils.time` | `as_utc` |
| `json` | `json` |
| `sqlalchemy` | `and_`, `func`, `select` |
| `typing` | `Iterable`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/delivery_evidence.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/services_delivery_evidence.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (4) |
| Outbound | `backend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `has_delivery_state` | `(task: Task) -> bool` | — | Only Implemented and closed leaf work that was not withdrawn has delivery evidence. |
| `annotate` | *(async)* `(db, responses: Iterable) -> None` | — | Fill ``delivery_evidence`` on task responses of submitted work that the caller may read. |
| `delivery_evidence` | *(async)* `(db, tasks: list[Task]) -> dict[int, DeliveryEvidence]` | — | — |
| `_pull_url` | `(url: Optional[str]) -> Optional[str]` | — | — |
| `_submissions` | *(async)* `(db, tasks, ids) -> dict[int, tuple[AgentRun, Optional[str], Optional[str]]]` | — | Each task's submitted run that still delivers its current evidence, with its commit and pull request key. |
| `_actors` | *(async)* `(db, actor_ids) -> dict[int, AgentActor]` | — | — |
| `_eligible_verifier` | `(actor: Optional[AgentActor]) -> bool` | — | — |
| `_review` | `(task, assignment, approval, actors) -> DeliveryReview` | — | — |
| `_observed_links` | *(async)* `(db, links: dict[int, list[ExternalLink]]) -> dict[tuple[int, int], Optional[dict]]` | — | The (task, link) pairs that store what GitHub reported, each with its latest applied refresh. |
| `_pull_facts` | *(async)* `(db, tasks, submissions)` | — | The merge and check facts of each submitted pull request, from the links already stored. |
| `_merge` | `(task_id, key, sha, task_links, rows, targets, *, head, confirmed) -> DeliveryMerge` | — | Read the merge state from the same evaluation that gates acceptance. |
| `_deployments` | *(async)* `(db, tasks, submissions, merges) -> dict[int, DeliveryDeployment]` | — | The newest deployment of the submitted or merged commit, to the release's environment when it names one. |
| `_next_owner` | `(task, review, merge, checks) -> str` | — | — |
