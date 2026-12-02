# iteration_supervisor Module

**Path:** `backend/app/cli/iteration_supervisor.py`

## Description

Resume an authorized candidate using host-independent operation receipts.

The supervisor tracks the highest observed version of the journaled task. If the work decision or task brief read reveals a version newer than the worker claim, the supervisor treats the fence as stale and holds before the next publication write.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_publish` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `load_json`, `verify_qualification` |
| `app.cli.iteration_dispatch` | `_merge_decision` |
| `app.cli.iteration_review` | `pre_merge_review` |
| `contextlib` | `ExitStack` |
| `copy` | `deepcopy` |
| `dataclasses` | `dataclass` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `time` | `monotonic` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_dispatch.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_review.py"]
    n4["backend/app/cli/iteration_supervisor.py"]
    n5["backend/tests/support/iteration_cli_child.py"]
    n6["backend/tests/test_iteration_review.py"]
    n7["backend/tests/test_iteration_supervisor.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n2
    n5 --> n4
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n7 --> n2
    n7 --> n4
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_dispatch.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_review.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/iteration_cli_child.md"
    click n6 "../modules/test_iteration_review.md"
    click n7 "../modules/test_iteration_supervisor.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [iteration_cli_child](../modules/iteration_cli_child.md) |
| Inbound | [test_iteration_review](../modules/test_iteration_review.md) |
| Inbound | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_dispatch](../modules/iteration_dispatch.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_review](../modules/iteration_review.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SupervisorNextAction](../entities/SupervisorNextAction.md) | 33 | `Exception` | A read-only inspection reached an action that requires resume. |
| [PublicationConflict](../entities/PublicationConflict.md) | 42 | `Hold` | An observed publication conflict requiring coordinator reconciliation. |
| [PublicationAuthorizationRequired](../entities/PublicationAuthorizationRequired.md) | 46 | `Hold` | The prepared journal has no authority to publish yet. |
| [SubmissionPacketRequired](../entities/SubmissionPacketRequired.md) | 50 | `Hold` | A worker can retry with the original protected packet. |
| [DispatchUnavailable](../entities/DispatchUnavailable.md) | 54 | `Hold` | The operation has no remaining dispatch attempt. |
| [CheckoutAttachmentFailed](../entities/CheckoutAttachmentFailed.md) | 62 | `Hold` | The checkout still needs its authorized upstream attached. |
| [NextStep](../entities/NextStep.md) | 79 | — | — |
| [Intervention](../entities/Intervention.md) | 89 | `Hold` | — |
| [LeaseDeadline](../entities/LeaseDeadline.md) | 119 | — | — |
| [ServerSample](../entities/ServerSample.md) | 131 | — | — |
| [LiveOwnership](../entities/LiveOwnership.md) | 142 | — | — |
| [Journal](../entities/Journal.md) | 150 | — | — |
| [LiveStatus](../entities/LiveStatus.md) | 1280 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_now` | `() -> datetime` | — | — |
| `_date` | `(value: str) -> datetime` | — | — |
| `_owner` | `(role: str, actor_id: int \| None = None) -> dict` | — | — |
| `_retry_read_step` | `(record, blocker)` | — | — |
| `_hold_step` | `(record, exc)` | — | — |
| `_claim` | `(workchord, journal)` | — | — |
| `_worker_rows` | `(workchord, journal)` | — | — |
| `_task_basis` | `(task)` | — | — |
| `_live_fence` | `(workchord, journal, *, pending_renewal = False)` | — | — |
| `_work_decision` | `(workchord, journal)` | — | — |
| `_renew` | `(workchord, journal, ownership)` | — | — |
| `_pending_renewal` | `(state)` | — | — |
| `_known_renewed_lease` | `(state, renewal)` | — | — |
| `_can_renew` | `(state)` | — | — |
| `_require_renewal_authority` | `(state)` | — | — |
| `_renewal_due` | `(record, remaining, renewal_allowed)` | — | — |
| `_require_dispatch_window` | `(state, remaining, renewal_allowed)` | — | — |
| `_live_worker` | `(workchord, journal, *, renewal_allowed = True)` | — | — |
| `_expected_submission` | `(record)` | — | — |
| `_worker_observation` | `(workchord, journal, operation)` | — | — |
| `_submit` | `(workchord, journal)` | — | — |
| `_dispatch_submit` | `(workchord, journal, operation, fence, *, confirming = False, check_fence = None)` | — | — |
| `_confirm_submission` | `(workchord, journal, operation, result)` | — | — |
| `_recover_submission` | `(workchord, journal, operation, observed, packet)` | — | — |
| `_attach_published_branch` | `(provider, journal, root)` | — | — |
| `_publish_candidate` | `(workchord, provider, journal, root, prerequisites = None)` | — | — |
| `_validate_publication_pr` | `(pr, record)` | — | — |
| `_check_pr` | `(provider, record)` | — | — |
| `_merge` | `(provider, journal, coordinator, resources, *, authorization = None, authorize = False)` | — | — |
| `_independent_review` | `(supplied, record, authorization, coordinator)` | — | Bind a merge to an independent review: a reviewer journal or a retained review text. |
| `_review_journal_path` | `(supplied, authorization)` | — | — |
| `_journal_review` | `(record, path, coordinator)` | — | — |
| `_revalidate_review` | `(record, state, approval, coordinator)` | — | Hold a resumed merge whose reviewer journal no longer stands. |
| `_record_merge` | `(provider, journal, pr)` | — | — |
| `_prepare` | `(args)` | — | — |
| `_authorized_prerequisite_merges` | `(merges)` | — | Keep the verified prerequisite merges a dispatched lane started from. |
| `_confirm_prerequisite_merges` | `(read, provider, record)` | — | Hold publication when the server's prerequisite decision no longer matches the dispatched merges. |
| `_prerequisite_reader` | `(record, resources)` | — | Read the server's prerequisite decision with the coordinator's read credential. |
| `_worker` | `(journal, workchord, resources)` | — | — |
| `_require_publication_authority` | `(state)` | — | — |
| `_advance_worker` | `(journal, provider, root, workchord, resources, packet = None)` | — | — |
| `_remember_hold` | `(journal, exc, root)` | — | — |
| `execute` | `(args, *, provider = None, workchord = None, coordinator = None)` | — | — |
| `_attachment_step` | `(journal, root = None)` | — | — |
| `_recorded_step` | `(journal)` | — | — |
| `_recorded_fence_step` | `(journal)` | — | — |
| `_check_known_expiry` | `(deadline)` | — | — |
| `_check_expiry` | `(remaining)` | — | — |
| `_offline_dispatch_step` | `(journal, ready, operation, *, fenced = False, renewal_allowed = True)` | — | — |
| `_offline_fenced_step` | `(journal, ready, *, renewal_allowed = True)` | — | — |
| `_offline_renewal_step` | `(journal, worker, renewal)` | — | — |
| `_offline_publication_step` | `(journal, worker, submit)` | — | — |
| `_offline_step` | `(journal)` | — | — |
| `_fence_status` | `(journal)` | — | — |
| `_live_step` | `(journal, provider, root, resources)` | — | — |
| `_status` | `(journal, *, live = None)` | — | — |
| `status` | `(args)` | — | — |
| `add_arguments` | `(commands)` | — | — |
| `add_resume_arguments` | `(command)` | — | — |
