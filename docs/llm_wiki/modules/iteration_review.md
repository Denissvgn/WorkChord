# iteration_review Module

**Path:** `backend/app/cli/iteration_review.py`

## Description

Reconcile an independent review of a journaled GitHub submission.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `load_json` |
| `app.cli.iteration_publish` | `GitHubCli`, `VERIFIED`, `_endpoint`, `_journal_lock`, `_matches_submitted_evidence`, `_provider_revision_events`, `_verified_observation`, `_write_atomic`, `validate_provider_candidate` |
| `app.schemas.agent` | `AgentReviewVerdict`, `AgentTaskAssignmentCreate` |
| `app.services.github_status_service` | `GitHubStatusService` |
| `datetime` | `datetime`, `timezone` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `re` | `re` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_review.py"]
    n3["backend/app/cli/iteration_supervisor.py"]
    n4["backend/app/schemas/agent.py"]
    n5["backend/app/services/github_status_service.py"]
    n6["backend/tests/test_iteration_review.py"]
    n7["backend/tests/test_runner_lifecycle.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n2 --> n0
    n2 --> n1
    n2 --> n4
    n2 --> n5
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n5
    n7 --> n1
    n7 --> n2
    n7 --> n4
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_review.md"
    click n3 "../modules/iteration_supervisor.md"
    click n4 "../modules/schemas_agent.md"
    click n5 "../modules/github_status_service.md"
    click n6 "../modules/test_iteration_review.md"
    click n7 "../modules/test_runner_lifecycle.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [iteration_supervisor](../modules/iteration_supervisor.md) |
| Inbound | [test_iteration_review](../modules/test_iteration_review.md) |
| Inbound | [test_runner_lifecycle](../modules/test_runner_lifecycle.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [github_status_service](../modules/github_status_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_candidate` | `(submission)` | — | — |
| `_observation` | `(submission)` | — | — |
| `_response` | `(response)` | — | — |
| `_validate_assessment` | `(packet, candidate, actor, submission)` | — | — |
| `_provider_revisions` | `(submission, context)` | — | — |
| `_check_server_merge` | `(context, submission, observed)` | — | — |
| `_assignment_identity` | `(row)` | — | — |
| `_selection_inputs` | `(selection)` | — | — |
| `_same_review` | `(left, right)` | — | — |
| `_cancelled_assignment` | `(client, submission, actor, assignment_id)` | — | — |
| `_check_assignment` | `(client, submission, actor, body)` | — | — |
| `_attempts` | `(slot)` | — | — |
| `_in_flight` | `(state, slot)` | — | A retained command whose effect is unknown or confirmed; only a 409 refusal permits a new one. |
| `_post_review` | `(client, journal, state, path, payload, slot = 'request')` | — | — |
| `_check_receipt` | `(result, state, body, status)` | — | — |
| `_client` | `(candidate)` | — | — |
| `_capabilities` | `(client)` | — | — |
| `_review_path` | `(caps, *, require_server_approval)` | — | Choose the review path from the live capability advertisement. |
| `pre_merge_review` | `(submission, review_journal, verification_assignments, timeline)` | — | Return the reviewer's retained passing assessment of this exact open PR. |
| `_confirm_server_approval` | `(submission, state, items)` | — | Hold unless the task history holds WorkChord's own record of the journal's approval. |
| `_confirm_assigned_reviewer` | `(submission, state, verdict, rows)` | — | Hold unless WorkChord assigned this verification to the named, independent reviewer. |
| `review` | `(args)` | — | — |
| `_confirmed_delivery` | `(client, candidate, observed, *, accepted)` | — | — |
| `_current_status` | `(client, submission, state)` | — | — |
| `review_status` | `(args)` | — | — |
| `_reconcile` | `(args, client, submission, actor, state, caps)` | — | — |
| `_verdict_body` | `(state)` | — | The verdict command whose assignment and fence a receipt must confirm. |
| `_verdict_payload` | `(body, state, current, observed)` | — | — |
| `_record_server_approval` | `(journal, state, result)` | — | Keep WorkChord's non-closing approval receipt for the exact assessed candidate. |
| `_close_from_approval` | `(args, client, submission, state, caps, observed)` | — | Close the task once from WorkChord's approval after the verified merge of the same candidate. |
| `_pm_command` | `(client, method, path, payload, binding)` | — | — |
| `renew_verification` | `(args)` | — | — |
