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
| `tests.support.unusable_input` | `STATES`, `shown`, `unusable` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_release.py"]
    n3["backend/app/schemas/release.py"]
    n4["backend/tests/support/unusable_input.py"]
    n5["backend/tests/test_iteration_delivery.py"]
    n6["backend/tests/test_iteration_delivery_argv.py"]
    n7["backend/tests/test_iteration_delivery_releases.py"]
    n8["backend/tests/test_iteration_release.py"]
    n9["backend/tests/test_iteration_release_target.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n4
    n5 --> n8
    n5 --> n9
    n6 --> n0
    n6 --> n2
    n6 --> n5
    n6 --> n8
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n5
    n7 --> n8
    n7 --> n9
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n9 --> n0
    n9 --> n2
    n9 --> n8
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/schemas_release.md"
    click n4 "../modules/unusable_input.md"
    click n5 "../modules/test_iteration_delivery.md"
    click n6 "../modules/test_iteration_delivery_argv.md"
    click n7 "../modules/test_iteration_delivery_releases.md"
    click n8 "../modules/test_iteration_release.md"
    click n9 "../modules/test_iteration_release_target.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Inbound | [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) |
| Inbound | [test_iteration_delivery_releases](../modules/test_iteration_delivery_releases.md) |
| Inbound | [test_iteration_release_target](../modules/test_iteration_release_target.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [schemas_release](../modules/schemas_release.md) |
| Outbound | [unusable_input](../modules/unusable_input.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Server](../entities/test_iteration_release_Server.md) | 35 | — | WorkChord's operator reads and release update, with request validation. |
| [Provider](../entities/test_iteration_release_Provider.md) | 90 | — | The provider's view of the bare remote; tags, releases and checks are recorded in memory. |
| [FileGit](../entities/FileGit.md) | 141 | `LocalGit` | The coordinator's Git with a local bare remote standing in for GitHub. |
| [World](../entities/test_iteration_release_World.md) | 182 | — | — |
| [Command](../entities/test_iteration_release_Command.md) | 503 | — | `workchord-iteration release` as an operator runs it, with the fixture server behind its own HTTP client. |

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
| `test_relative_journal_path_deploys_once_and_resumes_after_a_failed_record` | `(world, monkeypatch)` | — | — |
| `test_failed_deployment_is_not_shipped_and_retries_only_after_a_new_decision` | `(world)` | — | — |
| `simple` | `(world, deploy = None)` | — | Cut and tag a release without docs and a provider release. |
| `command` | `(world, monkeypatch, capsys)` | `@pytest.fixture` | — |
| `unfit_decision` | `(**changes)` | — | — |
| `written` | `(name, text)` | — | — |
| `without` | `(name)` | — | — |
| `test_argv_first_call_that_is_refused_before_the_server_is_asked_leaves_nothing` | `(world, command, monkeypatch, arguments, reason)` | `@pytest.mark.parametrize('arguments,reason', [(lambda w, m: (), 'Supply --plan'), (lambda w, m: ('--plan', w.root / 'missing.json'), 'Cannot read JSON input'), (written('plan', '{'), 'Cannot read JSON input'), (written('plan', '[]'), 'Expected a JSON object'), (lambda w, m: ('--plan', w.plan(tag='a b')), 'Release plan is incomplete'), (without('WORKCHORD_BASE_URL'), 'Set WORKCHORD_BASE_URL'), (without('WORKCHORD_ADMIN_API_KEY'), 'Set WORKCHORD_BASE_URL and WORKCHORD_ADMIN_API_KEY'), (lambda w, m: ('--plan', w.plan(instance='http://typo.test')), 'endpoint differs'), (lambda w, m: ('--plan', w.plan(), '--decision', w.root / 'missing.json'), 'Cannot read JSON input'), (written('decision', '{'), 'Cannot read JSON input'), (written('decision', '[]'), 'Expected a JSON object'), (written('decision', '{}'), 'A decision must authorize'), (unfit_decision(plan_sha256='0' * 64), 'A decision must authorize'), (unfit_decision(release_id=11), 'A decision must authorize'), (unfit_decision(stage='cleanup'), 'A decision must authorize'), (unfit_decision(commit='1' * 40), 'others name none')])` | — |
| `test_unusable_input_of_an_argv_release_is_shown_with_its_path` | `(world, command, capsys, state)` | `@pytest.mark.parametrize('state', STATES)` | — |
| `expired` | `(world)` | — | — |
| `test_argv_first_call_binds_its_plan_before_the_server_is_asked` | `(world, command, overrides, change, decided, reason)` | `@pytest.mark.parametrize('overrides,change,decided,reason', [({}, expired, True, 'auth/me refused with HTTP 401'), ({'project_id': 8}, None, True, 'release identity differs'), ({'release_id': 11}, None, True, 'releases/11 refused with HTTP 404'), ({}, lambda world: world.server.releases[10].update(status='canceled'), True, 'release is canceled'), ({'repository': 'acme/other'}, None, True, 'did not observe on the release target'), ({}, None, False, 'Stopped before cut')])` | — |
| `test_argv_release_that_had_an_effect_is_not_started_again` | `(world, command)` | — | — |
| `test_argv_release_reads_its_tasks_and_release_only_at_the_cut_and_the_ship` | `(world)` | — | — |
| `test_argv_release_shipped_at_its_tag_is_shipped_again_after_a_change` | `(world)` | — | — |
| `test_argv_reopened_task_before_the_cut_is_unfinished_work` | `(world)` | — | Only a supervised host looks for an earlier acceptance in the journals beside the release. |
| `test_argv_release_does_not_read_its_journal_back_while_it_runs` | `(world)` | — | — |
| `test_argv_release_names_an_unreadable_task_journal_with_its_path` | `(world)` | — | — |
| `test_argv_hook_that_fails_keeps_its_evidence_as_it_was_written` | `(world)` | — | — |
| `test_argv_release_checks_the_operator_credential_also_when_it_is_finished` | `(world)` | — | — |
| `test_argv_lost_record_and_another_decision_start_another_attempt` | `(world)` | — | — |
| `test_finished_release_is_not_read_or_shipped_again` | `(world, status)` | `@pytest.mark.parametrize('status', ['canceled', 'building'])` | — |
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
