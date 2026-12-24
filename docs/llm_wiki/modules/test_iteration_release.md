# test_iteration_release Module

**Path:** `backend/tests/test_iteration_release.py`

## Description

Exercise release closeout stages against fixture releases, real Git and a fixture WorkChord.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_release` |
| `app.cli.iteration_ci` | `Hold`, `digest` |
| `app.cli.iteration_release` | `AwaitingDecision`, `LocalGit`, `ReleaseWorkChord`, `notes_sha256`, `release` |
| `app.schemas.release` | `ReleaseUpdateRequest` |
| `argparse` | `Namespace` |
| `collections` | `Counter` |
| `datetime` | `datetime`, `timezone` |
| `hashlib` | `hashlib` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `re` | `re` |
| `stat` | `stat` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_release.py"]
    n3["backend/app/schemas/release.py"]
    n4["backend/tests/test_iteration_release.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/schemas_release.md"
    click n4 "../modules/test_iteration_release.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [schemas_release](../modules/schemas_release.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Server](../entities/test_iteration_release_Server.md) | 34 | — | WorkChord's operator reads and release update, with request validation. |
| [Provider](../entities/test_iteration_release_Provider.md) | 89 | — | The provider's view of the bare remote; tags, releases and checks are recorded in memory. |
| [FileGit](../entities/FileGit.md) | 133 | `LocalGit` | The coordinator's Git with a local bare remote standing in for GitHub. |
| [World](../entities/test_iteration_release_World.md) | 174 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(cwd, *args)` | — | — |
| `commit` | `(repo, name, content = 'x')` | — | — |
| `deliver` | `(repo, branch, *, squash = False)` | — | Publish a task branch and merge it into main as the provider would. |
| `closed_task` | `(task_id, head, merge, branch)` | — | — |
| `world` | `(tmp_path)` | `@pytest.fixture` | — |
| `stages` | `(world)` | — | — |
| `test_cut_only_release_stops_at_the_authorized_boundary` | `(world)` | — | — |
| `test_failed_main_ci_holds_the_cut_until_the_target_is_green` | `(world)` | — | — |
| `test_cut_reads_back_tasks_release_and_merges` | `(world)` | — | — |
| `test_task_journal_must_match_the_workchord_merge` | `(world)` | — | — |
| `test_tag_authorized_release_tags_once_and_stops_before_provider_release` | `(world)` | — | — |
| `test_interrupted_tag_creation_reconciles_without_a_second_tag` | `(world)` | — | — |
| `test_deployment_authorized_release_ships_only_after_acceptance` | `(world)` | — | — |
| `test_failed_deployment_is_not_shipped_and_retries_only_after_a_new_decision` | `(world)` | — | — |
| `test_failed_acceptance_leaves_the_release_unshipped` | `(world)` | — | — |
| `test_decisions_bind_the_exact_plan_and_stage` | `(world)` | — | — |
| `test_plan_validation_rejects_unsupported_shapes` | `(world)` | — | — |
| `inventory` | `(world, worktree_root)` | — | — |
| `test_cleanup_removes_only_recorded_owned_and_merged_resources_on_replay` | `(world, tmp_path)` | — | — |
| `test_cli_entry_point_reports_boundary_and_status` | `(world, monkeypatch, capsys)` | — | — |
| `digest_bytes` | `(data)` | — | — |
| `test_github_adapter_reads_checks_tags_and_releases` | `()` | — | — |
| `published` | `(world, plan)` | — | Cut, land docs, then tag and publish; return the release commit. |
| `test_docs_commit_may_add_only_protected_docs_after_the_cut` | `(world)` | — | — |
| `test_docs_decision_may_name_the_cut_head` | `(world)` | — | — |
| `test_provider_release_and_deployment_decisions_name_the_release_commit` | `(world)` | — | — |
| `test_provider_release_adopts_matching_notes_across_line_endings_and_holds_on_others` | `(world)` | — | — |
| `test_provider_release_refuses_notes_that_differ_from_the_approved_docs` | `(world)` | — | — |
| `test_evidence_for_another_commit_fails_the_attempt` | `(world)` | — | — |
| `test_changed_evidence_holds_before_the_deployment_is_recorded` | `(world)` | — | — |
| `test_accepted_deployment_is_recorded_on_a_server_that_advertises_it` | `(world)` | — | — |
| `test_without_the_feature_the_deployment_stays_journal_only` | `(world)` | — | — |
| `test_hooks_receive_only_allowlisted_environment` | `(world, monkeypatch)` | — | — |
| `test_branch_and_remote_names_follow_git_ref_rules` | `(world)` | — | — |
| `test_git_adapter_matches_refs_exactly` | `(world)` | — | — |
| `test_ignored_files_keep_a_worktree_in_place_unless_allowed` | `(world, tmp_path)` | — | — |
