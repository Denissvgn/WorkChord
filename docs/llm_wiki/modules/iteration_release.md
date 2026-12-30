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
| `app.cli.iteration_ci` | `Hold`, `digest`, `failure_kind`, `journal_text`, `load_json`, `reading` |
| `app.cli.iteration_publish` | `_check_remote`, `_endpoint`, `_journal_lock`, `_write_atomic` |
| `app.schemas.release` | `RECOVERY_POINT_REFERENCE_PATTERN`, `RECOVERY_POINT_SECRET_MARKERS` |
| `app.utils.command_reason` | `encode_command_reason` |
| `base64` | `base64` |
| `collections.abc` | `Callable` |
| `contextlib` | `contextmanager` |
| `cryptography.exceptions` | `InvalidSignature` |
| `cryptography.hazmat.primitives.asymmetric.ed25519` | `Ed25519PublicKey` |
| `dataclasses` | `dataclass`, `field` |
| `datetime` | `datetime`, `timezone` |
| `fcntl` | `fcntl` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `re` | `re` |
| `subprocess` | `subprocess` |
| `tempfile` | `tempfile` |
| `urllib.parse` | `quote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/cli/iteration_release.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_release.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (12) |
| Outbound | `backend` (4) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Stop](../entities/iteration_release_Stop.md) | 69 | `Hold` | A hold that names who acts next; any other hold is the coordinator's to reconcile. |
| [StaleOwner](../entities/StaleOwner.md) | 77 | `Hold` | A newer coordinator owns this work; this process must not write anything. |
| [ForeignOwner](../entities/ForeignOwner.md) | 81 | `Stop`, `StaleOwner` | Another PM's coordinator owns this journal. |
| [TaskReopened](../entities/TaskReopened.md) | 85 | `Stop` | A task of this release lost its acceptance; the PM acts before the release continues. |
| [DecisionNeeded](../entities/DecisionNeeded.md) | 92 | `Stop` | Only a decision of the release approver lets this stage continue. |
| [AwaitingDecision](../entities/AwaitingDecision.md) | 100 | `DecisionNeeded` | The runner reached a stage that no recorded decision authorizes. |
| [ReleaseWorkChord](../entities/ReleaseWorkChord.md) | 142 | — | The coordinator's operator-scoped WorkChord reads and release writes. |
| [ReleaseGitHub](../entities/ReleaseGitHub.md) | 177 | — | Release reads and writes through the host's authenticated gh. |
| [LocalGit](../entities/LocalGit.md) | 257 | — | Recorded local and remote Git resources in the coordinator's repository. |
| [Host](../entities/iteration_release_Host.md) | 502 | — | What the coordinator's host adds to a portable plan: its ownership, hook files and credentials. |
| [Context](../entities/Context.md) | 545 | — | — |
| [HookRunning](../entities/HookRunning.md) | 1189 | `Hold` | A deployment hook for the same target has not ended on this host. |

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
| `_reference_valid` | `(hook) -> bool` | — | A hook named by its host-configured name and the digest of its approved file. |
| `_hooks_valid` | `(deployment: dict) -> bool` | — | — |
| `portable` | `(plan: dict) -> bool` | — | Whether the plan names its hooks by reference and so holds no path of one host. |
| `_journal_reference` | `(plan: dict, value: str) -> bool` | — | — |
| `validate_plan` | `(plan: dict) -> dict` | — | Return the normalized plan, or hold on anything the runner cannot act on exactly. |
| `_stages` | `(plan: dict) -> list[str]` | — | — |
| `_record_decision` | `(journal: dict, packet: dict) -> None` | — | — |
| `_decision` | `(journal: dict, stage: str) -> dict \| None` | — | — |
| `_release_commit` | `(journal: dict) -> str` | — | — |
| `completed` | `(journal: dict) -> bool` | — | Whether this release was deployed and shipped. It is history then: only its cleanup can still be due. |
| `_commit_decision` | `(journal: dict, decision: dict, commit: str) -> None` | — | — |
| `check_owner` | `(journal: dict, host: Host \| None) -> None` | — | Refuse a journal that a newer coordinator, or a coordinator of another PM, already continued. |
| `_issue_once` | `(ctx: Context, name: str, intent: dict, read, create, matches)` | — | Create one provider object, reading it back before and after the single permitted retry. |
| `_capabilities` | `(ctx: Context) -> dict` | — | Discover the live server's operator identity and advertised features. |
| `_release` | `(ctx: Context) -> dict` | — | — |
| `_confirm_release` | `(ctx: Context) -> None` | — | Hold a supervised release that somebody canceled, shipped or reopened outside this delivery. |
| `_check_status` | `(ctx: Context, status: str) -> None` | — | — |
| `merged_links` | `(task: dict) -> list[tuple[dict, dict]]` | — | The links of a task to merged pull requests, each with what WorkChord observed of it. |
| `_merged_pulls` | `(plan: dict, task: dict) -> list[dict]` | — | — |
| `_task_journal_merge` | `(plan: dict, entry: dict, pulls: list[dict], directory: Path) -> dict` | — | — |
| `_task` | `(ctx: Context, entry: dict) -> tuple[dict, bool]` | — | Read a task and whether it is accepted; withdrawn work stops the release for the PM. |
| `_task_readback` | `(ctx: Context, entry: dict) -> dict` | — | — |
| `recorded` | `(directory: Path) -> list[dict]` | — | Every readable delivery and release journal of this host, and the files beside them. |
| `scope` | `(journal: dict) -> tuple` | — | The WorkChord instance, project and repository that a delivery or release journal belongs to. |
| `_accepted_before` | `(ctx: Context, task_id: int) -> bool` | — | Whether a journal on this host recorded an acceptance of the task, in its delivery or at a cut. |
| `_confirm_tasks` | `(ctx: Context) -> None` | — | Confirm that every task is still accepted, with the work that the release commit contains. |
| `_final_ci` | `(ctx: Context, commit: str) -> dict` | — | — |
| `_cut` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_record_resources` | `(ctx: Context, tasks: list[dict]) -> list[dict]` | — | Bind each declared resource to its task's merged heads; anything else stays untouched. |
| `_docs` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_tag` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_provider_release` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_hook_environment` | `(ctx: Context, commit: str, evidence: Path) -> dict` | — | — |
| `_evidence` | `(name: str, path: Path, commit: str, version: str) -> dict` | — | — |
| `_maintenance_window` | `(ctx: Context) -> dict \| None` | — | — |
| `_accepted_attempt` | `(ctx: Context) -> dict \| None` | — | A supervised deployment that was accepted, while its record in WorkChord is still outstanding. |
| `_deployment` | `(ctx: Context, decision: dict) -> dict` | — | — |
| `_run_hook` | `(ctx: Context, operation: dict, attempt: int, name: str, commit: str, argv: list[str], *, retry: bool = False, lock: int \| None = None) -> None` | — | Run one deployment hook once, with its intent saved before it starts. |
| `_accepted_deployment` | `(ctx: Context, operation: dict, attempt: int, commit: str) -> dict` | — | — |
| `_target_environment` | `(ctx: Context, operation: dict) -> dict` | — | What lets a target refuse a replaced coordinator or a change it did not expect. |
| `_redact` | `(ctx: Context, data: bytes) -> bytes` | — | — |
| `_scrub` | `(ctx: Context, path: Path) -> bool` | — | Remove credentials and claim tokens from a hook's output; report whether there were any. |
| `_clean_files` | `(ctx: Context) -> None` | — | Clean what a hook wrote while its coordinator died; the caller holds the lock that shows no hook still runs. |
| `_hook_evidence` | `(ctx: Context, operation: dict, name: str, path: Path, commit: str) -> dict` | — | — |
| `_backup` | `(value, deployment_id: str) -> dict` | — | A backup counts only when it was read back whole and belongs to this deployment. |
| `_read_target` | `(ctx: Context, operation: dict, commit: str, step: str) -> dict` | — | Ask the target what it runs. An unreadable target is uncertain, never empty. |
| `_runs` | `(read: dict, state: dict) -> bool` | — | — |
| `_hook_lock` | `(ctx: Context)` | `@contextmanager` | Held by this process and every hook it starts, so a hook that outlives its runner stays visible. |
| `_first_read` | `(ctx: Context, operation: dict, commit: str, read: dict) -> None` | — | Record what the target ran before this attempt, which is also what a rollback restores. |
| `_refuse_older` | `(ctx: Context, commit: str, running: str) -> None` | — | Hold when the target's build already contains this release; deploying it would go back. |
| `_reconcile_hook` | `(ctx: Context, operation: dict, attempt: int, name: str, commit: str, read: dict) -> bool` | — | Adopt an interrupted hook whose effect the target proves; True means it may run once more. |
| `_verified_deployment` | `(ctx: Context, operation: dict, attempt: int, commit: str) -> dict` | — | Deploy with a target readback before and after every hook. |
| `_file_sha256` | `(path: Path) -> str \| None` | — | — |
| `_record_deployment` | `(ctx: Context, receipt: dict) -> dict` | — | Record the accepted deployment on the server when it advertises release deployments. |
| `_ship` | `(ctx: Context) -> dict` | — | Mark the WorkChord release shipped once, at the configured acceptance boundary. |
| `_shipped` | `(plan: dict, release: dict) -> dict` | — | — |
| `_inventory` | `(ctx: Context, resources: list[dict]) -> list[dict]` | — | — |
| `_key` | `(resource: dict) -> dict` | — | — |
| `_cleanup_one` | `(ctx: Context, resource: dict, task: dict) -> str` | — | — |
| `_cleanup` | `(ctx: Context, decision: dict) -> dict` | — | Remove only recorded, owned resources of merged and closed tasks; safe to repeat. |
| `status_view` | `(journal: dict) -> dict` | — | — |
| `_open` | `(args) -> dict` | — | — |
| `interrupted` | `(journal: dict) -> None` | — | — |
| `new_journal` | `(plan: dict) -> dict` | — | — |
| `_clients` | `(plan: dict, resources)` | — | — |
| `release` | `(args, *, workchord = None, provider = None, git = None) -> int` | — | — |
| `continue_release` | `(ctx: Context, decisions: list[Path] \| None = None, plan: dict \| None = None) -> None` | — | Record new decisions, then run every stage they authorize; the caller holds the journal's lock. |
| `_check_call` | `(ctx: Context, decisions: list[Path] \| None, plan: dict \| None) -> None` | — | Refuse a call that does not belong to this release, and record its decisions. |
| `_next_step` | `(ctx: Context)` | `@contextmanager` | Record who acts next for the cause that stopped this pass, never for one that stopped an earlier pass. |
| `next_step` | `(exc: BaseException, text: Callable[[Hold], str] = str) -> dict` | — | Who acts next after a hold or an unanswered read, and what stopped the release. |
| `_advance` | `(ctx: Context) -> None` | — | — |
| `release_status` | `(args) -> int` | — | — |
| `add_arguments` | `(commands) -> None` | — | — |
