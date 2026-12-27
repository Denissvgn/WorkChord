# iteration_dispatch Module

**Path:** `backend/app/cli/iteration_dispatch.py`

## Description

Reconcile assigned WorkChord queues into local, fenced host handoffs.

Dispatch uses the current target branch commit by default. For an approved stack, it uses the reviewed predecessor commit only after matching the independent review to the submitted run and verifying the pull request, branch heads and ancestry. A mismatch holds the handoff.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_publish` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `load_json`, `write_json_atomic` |
| `app.cli.iteration_profiles` | `WORKER_ROLE_FEATURES`, `WORKER_ROLE_SCOPES`, `_binding`, `_service_origin`, `load_profiles` |
| `app.schemas.agent` | `AgentWorkBeginResponse` |
| `app.services.work_metrics` | `working_today` |
| `contextlib` | `ExitStack` |
| `datetime` | `date`, `datetime` |
| `functools` | `partial` |
| `hashlib` | `sha256` |
| `httpx` | `httpx` |
| `json` | `json` |
| `math` | `math` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `urllib.parse` | `urlencode` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/cli/iteration_dispatch.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_dispatch.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (8) |
| Outbound | `backend` (5) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `add_arguments` | `(commands)` | — | — |
| `_secret` | `(instance, ref)` | — | — |
| `_positive` | `(value)` | — | — |
| `_sha` | `(value)` | — | — |
| `_capacity` | `(read, task, profile, now, project_day)` | — | — |
| `_supplier_start` | `(read, row)` | — | Hold the lane unless its agent's own supplier evidence, for its model, allows a start now. |
| `_submitted_review` | `(read, current, approval, instance, review_root, repository_root)` | — | Join the operator-retained assessment to its assigned reviewer and submitted artifact. |
| `_source` | `(read, provider, scope, dependencies, approval, *, review_root, repository_root, merges = None)` | — | — |
| `_source_checkout` | `(root, remote, state_root, row, provider, repo)` | — | Recover only our deterministic checkout of this exact reservation. |
| `_runtime_slots` | `(host, cwd, secret_names)` | — | — |
| `_slot_hold` | `(row, slots)` | — | — |
| `_check_model` | `(read, row, lane, caps, roster_actor, task, assignment)` | — | — |
| `_dependencies` | `(read, task, context)` | — | — |
| `_merge_policy` | `(read, policy, scope, provider)` | — | Return the strict prerequisite policy that applies, or None for the ordinary rule. |
| `_merge_decision` | `(edges, merge_policy, row)` | — | Accept the server's prerequisite decision only with verified merges into the selected target. |
| `_strict_dependencies` | `(read, task, context, merge_policy, row)` | — | — |
| `_confirm_prerequisites` | `(read, merge_policy, row)` | — | Recheck the server's prerequisite decision against the evidence this row recorded. |
| `_candidate` | `(worker, read, source, scope, policy, roster, lane, row, previous)` | — | — |
| `_confirm_stack` | `(worker, source, read, row, approval)` | — | — |
| `_prerequisite_hold` | `(row, checked, basis)` | — | Show the prerequisite hold and its owner on the lane that consumption withdrew. |
| `_withdraw` | `(row, exc)` | — | — |
| `_read` | `(client, endpoint, path)` | — | — |
| `_owners` | `(scopes)` | — | Yield the physical owners under the shared lock, including pre-upgrade attempts. |
| `_terminal_evidence` | `(attempt, read)` | — | — |
| `_begin_refused` | `(status, detail)` | — | — |
| `_consume` | `(handoff_id, old, rows, workers, policy, source, read, probe_slots, save, confirm_owner, merge_policy = None)` | — | — |
| `_canonical_origin` | `(origin)` | — | — |
| `dispatch` | `(args)` | — | — |
