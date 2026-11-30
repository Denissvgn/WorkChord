# iteration_ci Module

**Path:** `backend/app/cli/iteration_ci.py`

## Description

Read the candidate's PR policy and a project-issued CI qualification export. For a partitioned database, both receipts bind their executed cases to the same full collection. Their disjoint union must reproduce that collection before the summary qualifies.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app` | `ci_scope` |
| `app.cli.iteration_ci_jobs` | `Hold`, `WorkflowJob`, `aggregate_components`, `digest`, `execution_plan` |
| `functools` | `cache` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `tempfile` | `tempfile` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/ci_scope.py"]
    n1["backend/app/cli/iteration_ci.py"]
    n2["backend/app/cli/iteration_ci_jobs.py"]
    n3["backend/app/cli/iteration_dispatch.py"]
    n4["backend/app/cli/iteration_hooks.py"]
    n5["backend/app/cli/iteration_publish.py"]
    n6["backend/app/cli/iteration_supervisor.py"]
    n7["backend/tests/support/iteration_cli_child.py"]
    n8["backend/tests/test_iteration_dispatch.py"]
    n9["backend/tests/test_iteration_publish.py"]
    n10["scripts/ci/qualify_iteration_job.py"]
    n1 --> n0
    n1 --> n2
    n3 --> n1
    n3 --> n5
    n4 --> n1
    n5 --> n1
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n1
    n6 --> n5
    n7 --> n1
    n7 --> n5
    n7 --> n6
    n8 --> n1
    n8 --> n3
    n8 --> n5
    n9 --> n1
    n9 --> n2
    n9 --> n5
    n10 --> n1
    n10 --> n2
    click n0 "../modules/ci_scope.md"
    click n1 "../modules/iteration_ci.md"
    click n2 "../modules/iteration_ci_jobs.md"
    click n3 "../modules/iteration_dispatch.md"
    click n4 "../modules/iteration_hooks.md"
    click n5 "../modules/iteration_publish.md"
    click n6 "../modules/iteration_supervisor.md"
    click n7 "../modules/iteration_cli_child.md"
    click n8 "../modules/test_iteration_dispatch.md"
    click n9 "../modules/test_iteration_publish.md"
    click n10 "../modules/qualify_iteration_job.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_dispatch](../modules/iteration_dispatch.md) |
| Inbound | [iteration_hooks](../modules/iteration_hooks.md) |
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [iteration_supervisor](../modules/iteration_supervisor.md) |
| Inbound | [iteration_cli_child](../modules/iteration_cli_child.md) |
| Inbound | [test_iteration_dispatch](../modules/test_iteration_dispatch.md) |
| Inbound | [test_iteration_publish](../modules/test_iteration_publish.md) |
| Inbound | [qualify_iteration_job](../modules/qualify_iteration_job.md) |
| Outbound | [ci_scope](../modules/ci_scope.md) |
| Outbound | [iteration_ci_jobs](../modules/iteration_ci_jobs.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `write_json_atomic` | `(path: Path, value: dict, *, create_only: bool = False) -> None` | — | — |
| `load_json` | `(path: Path) -> dict` | — | — |
| `_git_bytes` | `(root: Path, *args: str) -> bytes` | — | — |
| `_workflow_checks` | `(read_blob, path, classify, parents = (), top_level = None)` | — | — |
| `project_ci_jobs` | `(repository_root: Path, head: str, base: str)` | — | Bind the complete committed policy tree, diff basis and selected PR jobs. |
| `project_ci_contract` | `(repository_root: Path, head: str, base: str) -> tuple[str, list[str]]` | — | — |
| `validate_ci_receipt` | `(receipt, head, project, required_checks, contract_sha256)` | — | — |
| `committed_source_digest` | `(root: Path, head: str) -> str` | — | Match run_disposable_checks.source_digest using immutable Git blobs. |
| `_member` | `(directory: Path, name: str) -> Path` | — | — |
| `_verify_file` | `(directory, name, expected_hash)` | — | — |
| `verify_qualification` | `(receipt: dict, authorization: dict, root: Path \| None, repository_root: Path) -> dict` | — | Verify a portable copy against the coordinator's independent, read-only store. |
| `_completed_run` | `(path, head, source_hash, name)` | — | — |
| `_verify_native_result` | `(path, head, source_hash, name, selection, plan)` | — | — |
| `verify_job_evidence` | `(receipt, bundle, repository_root)` | — | — |
| `collect_qualification` | `(repository_root, bundle, *, instance, repository, project, project_id, branch, base, base_head, head)` | — | Assemble only independently completed job directories, before side-effect authorization. |
