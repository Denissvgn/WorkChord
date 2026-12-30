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
| `app.cli.iteration_advisory` | `MARK` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `journal_text`, `load_json`, `naming_files_beside`, `repeated`, `verify_qualification` |
| `app.cli.iteration_dispatch` | `_merge_decision` |
| `app.cli.iteration_recovery` | `resumption` |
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
    n0["backend"]
    n1["backend/app/cli/iteration_supervisor.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_supervisor.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (11) |
| Outbound | `backend` (6) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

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
| [LeaseDeadline](../entities/LeaseDeadline.md) | 124 | — | — |
| [ServerSample](../entities/ServerSample.md) | 136 | — | — |
| [LiveOwnership](../entities/LiveOwnership.md) | 147 | — | — |
| [Journal](../entities/Journal.md) | 155 | — | — |
| [LiveStatus](../entities/LiveStatus.md) | 1430 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_now` | `() -> datetime` | — | — |
| `_date` | `(value: str) -> datetime` | — | — |
| `_owner` | `(role: str, actor_id: int \| None = None) -> dict` | — | — |
| `_retry_read_step` | `(record, blocker)` | — | — |
| `_hold_step` | `(record, exc)` | — | Who acts next, with the reason as the journal keeps it. |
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
| `_note_saved_work` | `(journal, context)` | — | Keep which saved work a recovery assignment continues, when `deliver` requeued it for that work. |
| `_in_history` | `(root, older, newer)` | — | Whether this repository shows one commit in the history of another. |
| `_confirm_saved_work` | `(journal, root)` | — | Hold a candidate that does not continue the saved commit on the branch of the ended attempt. |
| `_earlier_head` | `(workchord, provider, journal, root)` | — | The remote head that a resumed attempt may move forward: the saved commit, or one before it, on its own branch. |
| `_publish_candidate` | `(workchord, provider, journal, root, prerequisites = None)` | — | — |
| `_validate_publication_pr` | `(pr, record)` | — | — |
| `_check_pr` | `(provider, record)` | — | — |
| `acceptance_receipt` | `(state)` | — | — |
| `record_acceptance` | `(record, observation)` | — | Keep the delivery discoverable after its task closed: a coordinator still has to release and deploy it. |
| `_merge` | `(provider, journal, coordinator, resources, *, authorization = None, authorize = False, confirm_owner = None)` | — | — |
| `_independent_review` | `(supplied, record, authorization, coordinator)` | — | Bind a merge to an independent review: a reviewer journal or a retained review text. |
| `_review_journal_path` | `(supplied, authorization)` | — | — |
| `_journal_review` | `(record, path, coordinator)` | — | — |
| `_revalidate_review` | `(record, state, approval, coordinator, directory)` | — | Hold a resumed merge whose reviewer journal no longer stands. |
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
| `coordinate_delivery` | `(path, root, *, provider, coordinator, claim, confirm_merge)` | — | Take the coordinator's recorded step of one delivery and return its status. |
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
