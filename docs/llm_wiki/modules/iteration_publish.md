# iteration_publish Module

**Path:** `backend/app/cli/iteration_publish.py`

## Description

Publish one authorized GitHub candidate and submit it to WorkChord.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli.iteration_ci` | `write_json_atomic`, `Hold`, `aggregate_components`, `collect_qualification`, `digest`, `load_json`, `project_ci_contract`, `project_ci_jobs`, `validate_ci_receipt`, `verify_qualification` |
| `app.cli.iteration_hooks` | `add_hook_arguments`, `run_hooks` |
| `app.cli.iteration_profiles` | `add_doctor_arguments`, `main` |
| `app.schemas.agent` | `AgentWorkSubmit` |
| `argparse` | `argparse` |
| `contextlib` | `ExitStack`, `contextmanager` |
| `datetime` | `datetime`, `timezone` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `sqlite3` | `sqlite3` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `typing` | `Any`, `Protocol` |
| `urllib.parse` | `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_hooks.py"]
    n2["backend/app/cli/iteration_profiles.py"]
    n3["backend/app/cli/iteration_publish.py"]
    n4["backend/app/schemas/agent.py"]
    n5["backend/tests/test_iteration_profiles.py"]
    n6["backend/tests/test_iteration_publish.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n5 --> n2
    n5 --> n3
    n6 --> n0
    n6 --> n3
    n6 --> n4
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_hooks.md"
    click n2 "../modules/iteration_profiles.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/schemas_agent.md"
    click n5 "../modules/test_iteration_profiles.md"
    click n6 "../modules/test_iteration_publish.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_profiles](../modules/test_iteration_profiles.md) |
| Inbound | [test_iteration_publish](../modules/test_iteration_publish.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_hooks](../modules/iteration_hooks.md) |
| Outbound | [iteration_profiles](../modules/iteration_profiles.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Provider](../entities/Provider.md) | 33 | `Protocol` | — |
| [GitHubCli](../entities/GitHubCli.md) | 41 | — | Small GitHub adapter using the host's authenticated gh installation. |
| [WorkChordClient](../entities/WorkChordClient.md) | 119 | — | REST client pinned to the live 1.11-compatible worker contract. |
| [CoordinatorReadbackClient](../entities/CoordinatorReadbackClient.md) | 269 | — | Separate admin-scoped canonical task read; never constructed by worker flow. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `coordinator_readback` | `(journal: Path, *, client: CoordinatorReadbackClient \| None = None) -> int` | — | Verify present canonical task state using a distinct coordinator credential. |
| `_coordinator_readback` | `(journal, client, resources)` | — | — |
| `_matches_submitted_task` | `(record, task)` | — | Compare a canonical task observation with this journal's submission. |
| `_verified_observation` | `(record)` | — | — |
| `validate_provider_candidate` | `(pr: dict[str, Any], record: dict[str, Any]) -> None` | — | — |
| `_git` | `(repo: Path, *args: str) -> str` | — | — |
| `_check_remote` | `(root: Path, remote: str, repository: str) -> None` | — | — |
| `_config_values` | `(root: Path, key: str) -> list[str]` | — | — |
| `_check_upstream` | `(root: Path, remote: str, branch: str, *, required: bool) -> None` | — | — |
| `_endpoint` | `(origin: str, prefix: str \| None = None) -> str` | — | — |
| `_journal_lock` | `(journal: Path)` | `@contextmanager` | Serialize local worker/coordinator writers; a process exit releases the lock. |
| `publish` | `(args: argparse.Namespace, *, provider: Provider \| None = None, workchord: WorkChordClient \| None = None) -> int` | — | — |
| `_publish` | `(args, provider, workchord, resources)` | — | — |
| `build_parser` | `() -> argparse.ArgumentParser` | — | — |
| `main` | `(argv: list[str] \| None = None, *, doctor_http_get = None) -> int` | — | — |
| `coordinator_readback_main` | `(argv: list[str] \| None = None) -> int` | — | — |
