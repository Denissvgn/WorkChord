# iteration_release Module

**Path:** `backend/app/cli/iteration_release.py`

## Description

Close out a release through separately authorized stages.

The coordinator writes a release plan once. Each stage runs only after a
recorded decision authorizes it, and the runner stops at the first stage that
has none. Every external effect is read back before and after it is issued, so
a resumed command reconciles instead of repeating it.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_publish` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `load_json` |
| `app.cli.iteration_publish` | `_check_remote`, `_endpoint`, `_journal_lock`, `_write_atomic` |
| `app.utils.command_reason` | `encode_command_reason` |
| `base64` | `base64` |
| `datetime` | `datetime`, `timezone` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `urllib.parse` | `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_release.py"]
    n3["backend/app/utils/command_reason.py"]
    n4["backend/tests/test_command_reason_header.py"]
    n5["backend/tests/test_iteration_release.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/command_reason.md"
    click n4 "../modules/test_command_reason_header.md"
    click n5 "../modules/test_iteration_release.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_publish](../modules/iteration_publish.md) |
| Inbound | [test_command_reason_header](../modules/test_command_reason_header.md) |
| Inbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [command_reason](../modules/command_reason.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AwaitingDecision](../entities/AwaitingDecision.md) | 49 | `Hold` | The runner reached a stage that no recorded decision authorizes. |
| [ReleaseWorkChord](../entities/ReleaseWorkChord.md) | 92 | — | The coordinator's operator-scoped WorkChord reads and release writes. |
| [ReleaseGitHub](../entities/ReleaseGitHub.md) | 122 | — | Release reads and writes through the host's authenticated gh. |
| [LocalGit](../entities/LocalGit.md) | 202 | — | Recorded local and remote Git resources in the coordinator's repository. |
| [Context](../entities/Context.md) | 405 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_now` | `() -> str` | — | — |
| `_time` | `(value: str \| None) -> datetime \| None` | — | — |
| `_sha` | `(value: object) -> bool` | — | — |
| `notes_sha256` | `(text: str) -> str` | — | Digest release notes as the provider stores them, whatever their line endings. |
| `branch_name` | `(name: object) -> bool` | — | A plain branch name that Git accepts and that names exactly itself. |
| `_strings` | `(value) -> bool` | — | — |
| `_hook_valid` | `(hook) -> bool` | — | — |
| `validate_plan` | `(plan: dict) -> dict` | — | Return the normalized plan, or hold on anything the runner cannot act on exactly. |
| `_stages` | `(plan: dict) -> list[str]` | — | — |
| `_record_decision` | `(journal: dict, packet: dict) -> None` | — | — |
| `_decision` | `(journal: dict, stage: str) -> dict \| None` | — | — |
| `_release_commit` | `(journal: dict) -> str` | — | — |
| `_commit_decision` | `(journal: dict, decision: dict, commit: str) -> None` | — | — |
| `_issue_once` | `(ctx: Context, name: str, intent: dict, read, create, matches)` | — | Create one provider object, reading it back before and after the single permitted retry. |
| `_capabilities` | `(ctx: Context) -> dict` | — | Discover the live server's operator identity and advertised features. |
| `_release` | `(ctx: Context) -> dict` | — | — |
| `_merged_pulls` | `(plan: dict, task: dict) -> list[dict]` | — | — |
| `_task_journal_merge` | `(plan: dict, entry: dict, pulls: list[dict]) -> dict` | — | — |
| `_task_readback` | `(ctx: Context, entry: dict) -> dict` | — | — |
| `_final_ci` | `(ctx: Context, commit: str) -> dict` | — | — |
| `_cut` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_record_resources` | `(ctx: Context, tasks: list[dict]) -> list[dict]` | — | Bind each declared resource to its task's merged heads; anything else stays untouched. |
| `_docs` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_tag` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_provider_release` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_hook_environment` | `(ctx: Context, commit: str, evidence: Path) -> dict` | — | — |
| `_evidence` | `(name: str, path: Path, commit: str, version: str) -> dict` | — | — |
| `_maintenance_window` | `(ctx: Context) -> dict \| None` | — | — |
| `_deployment` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_file_sha256` | `(path: Path) -> str \| None` | — | — |
| `_record_deployment` | `(ctx: Context, receipt: dict) -> dict` | — | Record the accepted deployment on the server when it advertises release deployments. |
| `_ship` | `(ctx: Context) -> dict` | — | Mark the WorkChord release shipped once, at the configured acceptance boundary. |
| `_inventory` | `(ctx: Context, resources: list[dict]) -> list[dict]` | — | — |
| `_key` | `(resource: dict) -> dict` | — | — |
| `_cleanup_one` | `(ctx: Context, resource: dict, task: dict) -> str` | — | — |
| `_cleanup` | `(ctx: Context, decision: dict) -> dict` | — | Remove only recorded, owned resources of merged and closed tasks; safe to repeat. |
| `status_view` | `(journal: dict) -> dict` | — | — |
| `_open` | `(args) -> dict` | — | — |
| `_clients` | `(plan: dict, resources)` | — | — |
| `release` | `(args, *, workchord = None, provider = None, git = None) -> int` | — | — |
| `_advance` | `(ctx: Context) -> None` | — | — |
| `release_status` | `(args) -> int` | — | — |
| `add_arguments` | `(commands) -> None` | — | — |
