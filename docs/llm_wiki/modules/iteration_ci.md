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
    n0["backend"]
    n1["backend/app/cli/iteration_ci.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/iteration_ci.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (13) |
| Inbound | `scripts` (1) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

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
