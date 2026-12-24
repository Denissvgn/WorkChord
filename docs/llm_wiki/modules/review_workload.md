# review_workload Module

**Path:** `backend/app/services/review_workload.py`

## Description

Project live assignments into actionable work without changing closure ownership.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentActor`, `AgentIdempotencyRecord`, `AgentModelBinding`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.task` | `Task` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.agent` | `MAX_AGENT_JSON_BYTES` |
| `app.services.agent_model_catalog_service` | `assignment_binding_stale_reasons` |
| `app.services.agent_routing_policy` | `canonical_routing_json_bytes` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError` |
| `app.services.agent_service` | `actor_has_scope` |
| `app.services.delivery_merge_gate` | `MERGE_HOLD_CODE`, `merge_hold` |
| `app.services.external_link_service` | `current_link_observation` |
| `app.services.github_reconciliation_service` | `GitHubReconciliationService` |
| `app.services.merge_approval_service` | `approval_assignment_identity`, `approval_authorization_digest`, `latest_for_assignment`, `latest_for_task`, `stale_reasons` |
| `app.services.operating_teams` | `resolve_project_team` |
| `app.services.review_provenance` | `compatibility_submission_candidate`, `latest_submitted_run`, `select_reviewer`, `worker_submission_receipt`, `different_publisher_required`, `require_independent_profile` |
| `app.services.team_eligibility` | `project_actors` |
| `app.utils.github_links` | `parse_github_url`, `pull_request_key` |
| `dataclasses` | `replace` |
| `json` | `json` |
| `sqlalchemy` | `LargeBinary`, `case`, `cast`, `func`, `select` |
| `sqlalchemy.orm` | `selectinload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/review_workload.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/review_workload.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (5) |
| Outbound | `backend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_bounded_payload` | `(db, column, limit)` | — | Apply the byte bound in the database before transferring the proof. |
| `_proof_record` | `(raw, limit)` | — | — |
| `_matches_fields` | `(record, expected)` | — | — |
| `_matches_original_delivery` | `(approval, event_hold, receipt_hold, task_hold)` | — | — |
| `_original_authorization` | *(async)* `(db, assignment, approval)` | — | Match immutable original approval attribution to the exact verdict response. |
| `_releases_capacity` | *(async)* `(db, assignment, approval, task)` | — | — |
| `_closure_candidates` | *(async)* `(db, actor_ids, *, verdict_queue)` | — | — |
| `closure_assignments` | *(async)* `(db, actor_ids, *, verdict_queue = False)` | — | Only unmerged passes release capacity. Ready closures still need their owner, never a new verdict. |
| `workload_counts` | *(async)* `(db, actor_ids, *, reviewer_actor_ids = None)` | — | Keep accepted work and every ordinary queued assignment in roster and routing counts. |
