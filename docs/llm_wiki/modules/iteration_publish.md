# iteration_publish Module

**Path:** `backend/app/cli/iteration_publish.py`

## Description

Publish one authorized GitHub candidate and submit it to WorkChord.

For supervised publication, coordinator readback requires the resolved task to match the submission receipt and be at least as recent as the highest observed version of that task. An older response puts publication in the stale state for coordinator reconciliation even if it matches the receipt.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_advisory`, `iteration_delivery`, `iteration_dispatch`, `iteration_limits`, `iteration_release`, `iteration_supervisor`, `iteration_watch`, `subscription_sources`, `iteration_coordinator`, `iteration_supervisor`, `iteration_watch`, `iteration_release` |
| `app.cli.iteration_advisory` | `advisory`, `check_hook_gate`, `check_contract_gate` |
| `app.cli.iteration_ci` | `write_json_atomic`, `Hold`, `aggregate_components`, `collect_qualification`, `digest`, `journal_text`, `load_json`, `project_ci_contract`, `project_ci_jobs`, `repeated`, `validate_ci_receipt`, `verify_qualification` |
| `app.cli.iteration_coordinator` | `coordinate` |
| `app.cli.iteration_delivery` | `deliver` |
| `app.cli.iteration_dispatch` | `dispatch` |
| `app.cli.iteration_hooks` | `add_hook_arguments`, `run_hooks` |
| `app.cli.iteration_limits` | `quota_check` |
| `app.cli.iteration_profiles` | `add_doctor_arguments`, `main` |
| `app.cli.iteration_review` | `renew_verification`, `review_status`, `review` |
| `app.cli.iteration_supervisor` | `record_acceptance` |
| `app.cli.iteration_throttle` | `ReadThrottle` |
| `app.cli.subscription_sources` | `capture` |
| `app.schemas.agent` | `AgentWorkSubmit` |
| `app.services.agent_service` | `validate_idempotency_key` |
| `argparse` | `argparse` |
| `collections.abc` | `Callable` |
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
    n0["backend"]
    n1["backend/app/cli/iteration_publish.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_publish.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (33) |
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 40 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [WorkChordReadUnavailable](../entities/WorkChordReadUnavailable.md) | 36 | `Hold` | A worker read failed without spending an operation attempt. |
| [Provider](../entities/iteration_publish_Provider.md) | 52 | `Protocol` | — |
| [GitHubCli](../entities/GitHubCli.md) | 60 | — | Small GitHub adapter using the host's authenticated gh installation. |
| [WorkChordClient](../entities/WorkChordClient.md) | 197 | — | REST client pinned to the live 1.11-compatible worker contract. |
| [CoordinatorReadbackClient](../entities/CoordinatorReadbackClient.md) | 387 | — | Separate admin-scoped canonical task read; never constructed by worker flow. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_claim_may_cover_generation` | `(claim: dict[str, Any], submitted_generation: int \| None) -> bool` | — | — |
| `_observe_task_version` | `(record, task_id, version)` | — | — |
| `coordinator_readback` | `(journal: Path, *, client: CoordinatorReadbackClient \| None = None) -> int` | — | Verify present canonical task state using a distinct coordinator credential. |
| `coordinator_client` | `(record, client, resources)` | — | The coordinator's separate admin-scoped reader for the journaled instance. |
| `_coordinator_readback` | `(journal, client, resources, *, record = None, read_only = False)` | — | — |
| `_coordinator_revision_events` | `(record, task, read_timeline)` | — | — |
| `_links_by_id` | `(rows)` | — | — |
| `_link_evidence` | `(row, observed_ids)` | — | — |
| `_observed_link_ids` | `(event)` | — | — |
| `_provider_revision_events` | `(record, task, timeline)` | — | Attribute each version to observations of submitted links that include the current PR. |
| `_accepted_observation` | `(record, task)` | — | Confirm that the closed task is the reviewer's acceptance of this exact merged candidate. |
| `_matches_submitted_evidence` | `(record, task, *, status = 'resolved')` | — | Compare a canonical task observation with this journal's submission. |
| `_verified_observation` | `(record)` | — | — |
| `validate_provider_candidate` | `(pr: dict[str, Any], record: dict[str, Any]) -> None` | — | — |
| `_validate_provider_candidate` | `(pr: dict[str, Any], record: dict[str, Any], *, mode: str) -> None` | — | — |
| `_git` | `(repo: Path, *args: str) -> str` | — | — |
| `_check_remote` | `(root: Path, remote: str, repository: str) -> None` | — | — |
| `_config_values` | `(root: Path, key: str) -> list[str]` | — | — |
| `_check_upstream` | `(root: Path, remote: str, branch: str, *, required: bool) -> bool` | — | — |
| `_endpoint` | `(origin: str, prefix: str \| None = None) -> str` | — | — |
| `_journal_lock` | `(journal: Path)` | `@contextmanager` | Serialize local worker/coordinator writers; a process exit releases the lock. |
| `publish` | `(args: argparse.Namespace, *, provider: Provider \| None = None, workchord: WorkChordClient \| None = None) -> int` | — | — |
| `_publish` | `(args, provider, workchord, resources)` | — | — |
| `_worker_client` | `(binding, workchord, resources)` | — | — |
| `_prepare_publication` | `(args)` | — | — |
| `_validated_submission` | `(payload)` | — | — |
| `_submission_payload` | `(record)` | — | — |
| `_publish_candidate` | `(args, provider, workchord, root, binding, fence, payload, check_actor)` | — | — |
| `require_frozen_candidate` | `(args) -> None` | — | Hold unless the checkout is the clean, exact candidate on the current authorized target. |
| `_add_publication_arguments` | `(command, *, required = True)` | — | — |
| `build_parser` | `() -> argparse.ArgumentParser` | — | — |
| `main` | `(argv: list[str] \| None = None, *, doctor_http_get = None) -> int` | — | — |
| `coordinator_readback_main` | `(argv: list[str] \| None = None) -> int` | — | — |
