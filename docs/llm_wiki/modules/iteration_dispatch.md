# iteration_dispatch Module

**Path:** `backend/app/cli/iteration_dispatch.py`

## Description

Reconcile assigned WorkChord queues into local, fenced host handoffs.

Dispatch normally selects the current tip of the configured base branch. For an approved stack, it selects the reviewed predecessor commit only when the predecessor version, submitted run, independent review and pull request agree, the source branch still points to that commit, and the commit contains the current base tip. A mismatch holds the dependent assignment.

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
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_dispatch.py"]
    n2["backend/app/cli/iteration_profiles.py"]
    n3["backend/app/cli/iteration_publish.py"]
    n4["backend/app/schemas/agent.py"]
    n5["backend/app/services/work_metrics.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_dispatch.md"
    click n2 "../modules/iteration_profiles.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/schemas_agent.md"
    click n5 "../modules/services_work_metrics.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [services_work_metrics](../modules/services_work_metrics.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `add_arguments` | `(commands)` | — | — |
| `_secret` | `(instance, ref)` | — | — |
| `_positive` | `(value)` | — | — |
| `_sha` | `(value)` | — | — |
| `_capacity` | `(read, task, profile, now, project_day)` | — | — |
| `_submitted_review` | `(read, current, approval, instance, review_root, repository_root)` | — | Join the operator-retained assessment to its assigned reviewer and submitted artifact. |
| `_source` | `(read, provider, scope, dependencies, approval, *, review_root, repository_root)` | — | — |
| `_source_checkout` | `(root, remote, state_root, row, provider, repo)` | — | Recover only our deterministic checkout of this exact reservation. |
| `_runtime_slots` | `(host, cwd, secret_names)` | — | — |
| `_slot_hold` | `(row, slots)` | — | — |
| `_check_model` | `(read, row, lane, caps, roster_actor, task, assignment)` | — | — |
| `_dependencies` | `(read, task, context)` | — | — |
| `_candidate` | `(worker, read, source, scope, policy, roster, lane, row, previous)` | — | — |
| `_confirm_stack` | `(worker, source, read, row, approval)` | — | — |
| `_withdraw` | `(row, exc)` | — | — |
| `_read` | `(client, endpoint, path)` | — | — |
| `_consume` | `(handoff_id, old, rows, attempts, workers, policy, source, read, probe_slots, save)` | — | — |
| `_canonical_origin` | `(origin)` | — | — |
| `dispatch` | `(args)` | — | — |
