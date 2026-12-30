# test_iteration_delivery Module

**Path:** `backend/tests/test_iteration_delivery.py`

## Description

Exercise one coordinator pass from a clean checkout, on two hosts, against a disposable target.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_delivery`, `iteration_publish`, `iteration_release` |
| `app.cli.iteration_ci` | `Hold`, `load_json` |
| `app.cli.iteration_coordinator` | `Connection`, `Pause`, `Scope`, `activate` |
| `app.cli.iteration_delivery` | `deliver` |
| `asyncio` | `asyncio` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `shutil` | `shutil` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support.host_names` | `CHECKOUT`, `HOME`, `HOOKS`, `INPUT`, `PROFILES`, `STATE`, `toml` |
| `tests.support.unusable_input` | `STATES`, `shown`, `unusable` |
| `tests.test_iteration_release` | `ADMIN`, `REPO`, `closed_task`, `digest`, `git`, `deliver` |
| `tests.test_iteration_release_target` | `SECRET`, `Killed`, `Target`, `install_hook`, `now` |
| `threading` | `threading` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_coordinator.py"]
    n2["backend/app/cli/iteration_delivery.py"]
    n3["backend/app/cli/iteration_publish.py"]
    n4["backend/app/cli/iteration_release.py"]
    n5["backend/tests/support/host_names.py"]
    n6["backend/tests/support/unusable_input.py"]
    n7["backend/tests/test_iteration_delivery.py"]
    n8["backend/tests/test_iteration_delivery_argv.py"]
    n9["backend/tests/test_iteration_delivery_releases.py"]
    n10["backend/tests/test_iteration_release.py"]
    n11["backend/tests/test_iteration_release_target.py"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n4 --> n3
    n5 --> n0
    n5 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n10
    n7 --> n11
    n8 --> n0
    n8 --> n4
    n8 --> n7
    n8 --> n10
    n9 --> n0
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n7
    n9 --> n10
    n9 --> n11
    n10 --> n0
    n10 --> n3
    n10 --> n4
    n10 --> n6
    n11 --> n0
    n11 --> n4
    n11 --> n5
    n11 --> n10
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_delivery.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/iteration_release.md"
    click n5 "../modules/host_names.md"
    click n6 "../modules/unusable_input.md"
    click n7 "../modules/test_iteration_delivery.md"
    click n8 "../modules/test_iteration_delivery_argv.md"
    click n9 "../modules/test_iteration_delivery_releases.md"
    click n10 "../modules/test_iteration_release.md"
    click n11 "../modules/test_iteration_release_target.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) |
| Inbound | [test_iteration_delivery_releases](../modules/test_iteration_delivery_releases.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Outbound | [iteration_delivery](../modules/iteration_delivery.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [host_names](../modules/host_names.md) |
| Outbound | [unusable_input](../modules/unusable_input.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Outbound | [test_iteration_release_target](../modules/test_iteration_release_target.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Authority](../entities/test_iteration_delivery_Authority.md) | 29 | — | WorkChord's PM writer session: one generation at a time, taken by compare-and-set. |
| [Machine](../entities/test_iteration_delivery_Machine.md) | 78 | — | One coordinator host: a clean checkout, profiles beside its hooks, and its own state directory. |
| [Fleet](../entities/Fleet.md) | 181 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `fleet` | `(tmp_path, monkeypatch, capsys)` | `@pytest.fixture` | — |
| `test_clean_checkout_delivers_an_accepted_task_and_finds_it_again_after_restart` | `(fleet)` | — | — |
| `answer` | `(fleet, part, response)` | — | Answer one path with something else; no response stands for a server that cannot be reached. |
| `test_missing_prerequisite_stops_before_any_write` | `(fleet, remove, check)` | `@pytest.mark.parametrize('remove,check', [(lambda f, h: h.instance.unlink(), 'profiles'), (lambda f, h: setattr(h, 'instance', h.instance.rename(h.checkout / 'instance.toml')), 'profile location'), (lambda f, h: f.monkeypatch.delenv('OPERATOR_KEY'), 'credential: operator reader'), (lambda f, h: h.instance.write_text(h.instance.read_text().replace('PM_INSTALLATION', 'UNSET_PM')), 'credential: PM installation'), (lambda f, h: f.monkeypatch.delenv('TARGET_PASSWORD'), 'release plan: hook environment'), (lambda f, h: h.hook.unlink(), 'release plan: deploy hook'), (lambda f, h: h.hook.write_text('#!/bin/sh\n'), 'release plan: deploy hook'), (lambda f, h: h.write_profiles(stages='["plan"]'), 'stage: deploy'), (lambda f, h: h.write_profiles(runner='0.0.1'), 'runner'), (lambda f, h: h.write_profiles(installation='3' * 32), 'PM installation'), (lambda f, h: git(h.checkout, 'remote', 'set-url', 'origin', 'https://github.com/other/place.git'), 'checkout'), (lambda f, h: (f.root / 'bin' / 'gh').write_text('#!/bin/sh\nexit 1\n'), 'GitHub access'), (lambda f, h: setattr(f.authority, 'contract', 'workchord-agent/v2'), 'WorkChord contract'), (lambda f, h: f.monkeypatch.setenv('OPERATOR_KEY', 'revoked-operator-key'), 'operator reader'), (lambda f, h: setattr(f.authority, 'generation', 4), 'writer'), (lambda f, h: answer(f, '', None), 'WorkChord contract'), (lambda f, h: answer(f, '/agent/capabilities', httpx.Response(200, text='<html>Sign in</html>')), 'WorkChord contract'), (lambda f, h: answer(f, '/iterations/9', httpx.Response(200, json=[])), 'WorkChord contract'), (lambda f, h: answer(f, '/iterations/9', httpx.Response(200, json={'id': 9, 'project_id': 8, 'closed_on': None})), 'iteration'), (lambda f, h: answer(f, '/agent/me/pm-harnesses', httpx.Response(200, json={**f.authority.status(), 'installations': [{'id': '1' * 32, 'current': False}]})), 'PM installation'), (lambda f, h: answer(f, '/auth/me', None), 'operator reader'), (lambda f, h: answer(f, '/auth/me', httpx.Response(200, text='<html>Sign in</html>')), 'operator reader'), (lambda f, h: answer(f, '/auth/me', httpx.Response(200, json=[])), 'operator reader'), (lambda f, h: answer(f, '/auth/me', httpx.Response(200, json={'principal': None, 'workspace_role': 'operator'})), 'operator reader'), (lambda f, h: answer(f, '/auth/me', httpx.Response(200, json={'principal': {'id': 1}, 'workspace_role': 'member'})), 'operator reader'), (lambda f, h: h.host.write_text(h.host.read_text().replace(toml(h.state), toml(h.checkout / 'state'))), 'state root'), (lambda f, h: h.instance.write_text(h.instance.read_text() + f'''note = "{INSTALLATIONS['1' * 32]}"\n'''), 'profile secrets'), (lambda f, h: f.plan.write_text('{}'), 'release plan'), (lambda f, h: (h.deliveries / 'task-1.json').unlink(), 'release plan: task 1 journal')])` | — |
| `test_deploy_stage_that_one_profile_leaves_out_names_who_can_add_it` | `(fleet, profile, key, owner, value)` | `@pytest.mark.parametrize('profile,key,owner', [('instance', 'authorized_stages', 'instance profile owner'), ('instance', 'requested_stages', 'instance profile owner'), ('host', 'authorized_stages', 'host owner')])`, `@pytest.mark.parametrize('value', ['["plan", "merge"]', '"deploy"', '[]', '["deploy", 5]'])` | — |
| `profile` | `(name, old, new)` | — | Change one line of a profile. |
| `without` | `(tool)` | — | — |
| `missing_package` | `(name)` | — | — |
| `not_started` | `(*args, **kwargs)` | — | — |
| `unavailable` | `(*args, **kwargs)` | — | — |
| `test_profile_that_cannot_be_used_is_a_named_prerequisite` | `(fleet, change, check, owner)` | `@pytest.mark.parametrize('change,check,owner', [(profile('instance', '"http://127.0.0.1:9"', '"http://work.example.org"'), 'instance', 'instance profile owner'), (profile('instance', '"http://127.0.0.1:9"', '5'), 'instance', 'instance profile owner'), (profile('instance', 'project_id = 9', 'project_id = "9"'), 'delivery scope', 'instance profile owner'), (profile('instance', 'project_id = 9\n', ''), 'delivery scope', 'instance profile owner'), (profile('instance', 'actor_id = 15', 'actor_id = 0'), 'delivery scope', 'instance profile owner'), (profile('instance', f'repository = "{REPO}"', 'repository = 5'), 'repository', 'instance profile owner'), (profile('instance', f'repository = "{REPO}"', 'repository = "acme"'), 'repository', 'instance profile owner'), (profile('instance', 'secret_ref = "pm"', 'secret_ref = 5'), 'credential: PM installation', 'operator'), (profile('instance', 'pm = "PM_INSTALLATION"', 'pm = 5'), 'credential: PM installation', 'operator'), (profile('instance', 'secret_ref = "pm"', 'secret_ref = ["pm"]'), 'credential: PM installation', 'operator'), (profile('instance', f'''"{'1' * 32}"''', '5'), 'delivery scope', 'instance profile owner'), (profile('instance', 'operator_secret_ref = "operator"', 'operator_secret_ref = "other"'), 'credential: operator reader', 'operator'), (lambda f, h: h.instance.write_text(h.instance.read_text().replace('runner_version', 'other_version')), 'runner', 'host owner'), (lambda f, h: f.monkeypatch.setattr(iteration_delivery, 'package_version', missing_package), 'runner', 'host owner'), (lambda f, h: (f.monkeypatch.setenv('not a name', 'wcpm-i.' + 'c' * 64), profile('instance', '"PM_INSTALLATION"', '"not a name"')(f, h)), 'credential: PM installation', 'operator'), (profile('host', 'state_root', 'other_root'), 'state root', 'host owner'), (lambda f, h: profile('host', f'"{toml(h.state)}"', '""')(f, h), 'state root', 'host owner'), (lambda f, h: profile('host', f'"{toml(h.state)}"', '5')(f, h), 'state root', 'host owner'), (lambda f, h: profile('host', toml(h.state), toml(h.home))(f, h), 'state root', 'host owner'), (lambda f, h: (h.home.joinpath('locked').mkdir(mode=320), profile('host', toml(h.state), toml(h.home / 'locked' / 'state'))(f, h)), 'state root', 'host owner'), (profile('host', '[delivery.hooks]', '[delivery]\nremote = 5\n[delivery.hooks]'), 'checkout', 'host owner'), (profile('host', '[delivery.hooks]', '[delivery]\nremote = "other"\n[delivery.hooks]'), 'checkout', 'host owner'), (profile('host', f'"{HOOKS}/release-hook"', '5'), 'release plan: deploy hook', 'host owner'), (lambda f, h: h.write_profiles(runtimes='[runtime]\ndesk = 5\n'), 'runtime: desk', 'host owner'), (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "always"\n'), 'runtime: desk', 'host owner'), (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "session"\n'), 'runtime: desk', 'host owner'), (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "session"\nargv = ["not-installed"]\n'), 'runtime: desk', 'host owner'), (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "always"\nargv = ["git"]\n'), 'runtime: desk', 'host owner'), (lambda f, h: h.write_profiles(runtimes='[runtime.desk]\nresume = "queue"\n'), None, None), (without('git'), 'tool: git', 'host owner'), (without('gh'), 'tool: gh', 'host owner'), (lambda f, h: f.monkeypatch.setattr(iteration_delivery.subprocess, 'run', unavailable), 'GitHub access', 'host owner'), (lambda f, h: (h.instance.write_text(h.instance.read_text().replace('runner_version', 'other_version')), f.monkeypatch.setattr(iteration_delivery, 'package_version', missing_package)), 'runner', 'host owner'), (lambda f, h: f.monkeypatch.setattr(iteration_delivery.subprocess, 'run', not_started), 'GitHub access', 'host owner'), (lambda f, h: h.checkout.rename(h.home / 'moved'), 'checkout', 'host owner'), (profile('instance', 'pm = "PM_INSTALLATION"', 'pm = "PM_INSTALLATION", unused = 5'), None, None)])` | — |
| `test_plan_that_does_not_fit_this_host_is_a_named_prerequisite` | `(fleet, change, check, reason)` | `@pytest.mark.parametrize('change,check,reason', [({'project_id': 8}, 'release plan: scope', 'the plan names another project'), ({'repository': 'acme/other'}, 'release plan: scope', 'the plan names another project'), ({'instance': 'https://other.example.test'}, 'release plan: scope', 'the plan names another project'), ({'pass_environment': ['OPERATOR_KEY']}, 'release plan: hook environment', 'WorkChord credentials cannot be passed'), ({'pass_environment': ['TARGET_STATE', 'NOT_SET_HERE']}, 'release plan: hook environment', 'set NOT_SET_HERE')])` | — |
| `test_decision_that_names_no_release_of_this_host_is_a_named_prerequisite` | `(fleet, text)` | `@pytest.mark.parametrize('text', [None, '{', '[]', '{}', '{"release_id": [10]}', '{"release_id": 11}'])` | — |
| `test_unusable_input_is_a_named_prerequisite` | `(fleet, option, state)` | `@pytest.mark.parametrize('option,state', [*((option, state) for option in ('--plan', '--decision') for state in STATES), *(('a journal', state) for state in STATES if state not in {'missing', 'name too long', 'NUL in the path'})])` | — |
| `test_delivery_journal_of_another_format_is_named_and_not_read` | `(fleet, version)` | `@pytest.mark.parametrize('version', [1, 3, None])` | — |
| `test_step_of_a_submitted_delivery_is_not_replaced_by_the_route_of_a_worker` | `(fleet)` | — | — |
| `test_other_files_of_the_deliveries_directory_are_not_taken_for_journals` | `(fleet)` | — | — |
| `test_short_value_of_a_secret_reference_does_not_garble_the_output` | `(fleet)` | — | — |
| `test_unexpected_answer_to_the_activation_is_a_named_hold` | `(fleet)` | — | — |
| `test_command_line_runs_the_pass` | `(fleet)` | — | — |
| `test_contract_that_cannot_be_confirmed_names_who_can_correct_it` | `(fleet, part, response, owner, reason)` | `@pytest.mark.parametrize('part,response,owner,reason', [('/iterations/9', httpx.Response(404, json={}), 'pm', 'reconcile_server_state'), ('/iterations/9', httpx.Response(200, text='<html>'), 'runtime', 'check_server_data'), ('/iterations/9', httpx.Response(200, json=[]), 'operator', 'unknown shape'), ('/agent/capabilities', {'scopes': ['planning:read'], 'actor': {'id': 15, 'role': 'pm', 'enabled': True, 'scopes': ['planning:read']}}, 'operator', 'Have the operator restore')])` | — |
| `test_missing_prerequisites_of_the_host_are_named_together_before_the_server_is_asked` | `(fleet)` | — | — |
| `test_active_writer_is_replaced_only_with_an_explicit_handover` | `(fleet)` | — | — |
| `test_attempt_of_a_dead_coordinator_is_recorded_as_interrupted` | `(fleet)` | — | — |
| `test_only_a_delivery_may_take_the_writer_of_a_closed_iteration` | `(fleet)` | — | — |
| `test_journal_that_another_process_holds_is_left_alone` | `(fleet)` | — | — |
| `test_first_pass_of_a_new_host_creates_its_directory` | `(fleet)` | — | — |
| `test_check_reports_readiness_without_a_write` | `(fleet)` | — | — |
| `test_second_host_with_other_paths_finishes_an_interrupted_deployment` | `(fleet)` | — | — |
| `test_unusable_evidence_is_named_by_its_file_on_both_hosts` | `(fleet, fault, reason)` | `@pytest.mark.parametrize('fault,reason', [('no-evidence', 'Cannot read the maintenance evidence deployment-1-maintenance.json (FileNotFoundError ENOENT)'), ('not-json', 'Cannot read the maintenance evidence deployment-1-maintenance.json (JSONDecodeError)'), ('list', 'Expected a JSON object in the maintenance evidence deployment-1-maintenance.json'), ('unreadable', 'The hook output deployment-1-maintenance.json cannot be checked for credentials (PermissionError EACCES); restore access to it'), ('directory', 'The hook output deployment-1-maintenance.json cannot be checked for credentials (IsADirectoryError EISDIR); restore access to it')])` | — |
| `test_evidence_of_a_release_that_this_pass_started_by_a_plan_is_named_too` | `(fleet)` | — | — |
| `test_operating_system_error_names_only_a_file_that_moves_with_the_journal` | `(fleet)` | — | — |
| `test_replaced_coordinator_stops_at_the_next_side_effect` | `(fleet)` | — | — |
| `test_two_coordinators_race_and_one_owns_the_deployment` | `(fleet)` | — | — |
| `runtimes` | `(fleet, resume)` | — | — |
| `test_unfinished_worker_step_is_routed_by_its_runtime_adapter` | `(fleet, configured, session, run_status, action, owner)` | `@pytest.mark.parametrize('configured,session,run_status,action,owner', [('session', 'live-session', 'running', 'resume_session', 'worker'), ('session', 'gone-session', 'running', 'requeue_for_new_attempt', 'pm'), ('queue', 'live-session', 'running', 'requeue_for_new_attempt', 'pm'), (None, 'live-session', 'running', 'hold', 'operator'), ('session', 'live-session', 'abandoned', 'requeue_for_new_attempt', 'pm'), ('queue', 'gone-session', 'succeeded', 'confirm_submit', 'worker')])` | — |
| `test_publication_without_an_authorization_stays_the_step_of_the_coordinator` | `(fleet)` | — | — |
| `test_run_without_a_recorded_session_is_requeued` | `(fleet)` | — | — |
| `test_adapter_that_fails_leaves_the_claim_and_asks_for_a_new_attempt` | `(fleet, adapter)` | `@pytest.mark.parametrize('adapter', ['import sys; sys.exit(3)', 'print(\'{"resumable": true}\'); raise SystemExit(3)', "print('not json')", "print('[]')", "print('null')", 'import time; time.sleep(60)', None])` | — |
| `test_task_state_decides_before_a_leftover_journal` | `(fleet, journal, run_status, task, newer, action, owner, stage)` | `@pytest.mark.parametrize('journal,run_status,task,newer,action,owner,stage', [('pushing', 'abandoned', ('closed', None, True), [DONE], 'deliver_release', 'coordinator', 'superseded'), ('pushing', 'abandoned', ('closed', None, True), [], 'deliver_release', 'coordinator', 'superseded'), ('submitting', 'succeeded', ('closed', None, True), [], 'confirm_submit', 'worker', 'submitting'), ('submitting', 'succeeded', ('closed', None, True), [DONE], 'deliver_release', 'coordinator', 'superseded'), ('submitted', None, ('closed', None, True), [DONE], 'deliver_release', 'coordinator', 'superseded'), ('pushing', 'abandoned', ('closed', None, False), [], 'reconcile', 'pm', 'pushing'), ('pushing', 'abandoned', ('resolved', None, False), [DONE], 'review', 'reviewer', 'superseded'), ('submitted', None, ('resolved', None, False), [DONE], 'review', 'reviewer', 'superseded'), ('submitting', 'succeeded', ('resolved', None, False), [{**REWORK, 'state': 'cancelled'}], 'confirm_submit', 'worker', 'submitting'), ('pushing', 'abandoned', ('active', None, False), [REWORK], 'continue_newer_attempt', 'worker', 'superseded'), ('submitting', 'succeeded', ('active', None, False), [REWORK], 'continue_newer_attempt', 'worker', 'superseded'), ('submitted', None, ('active', None, False), [REWORK], 'continue_newer_attempt', 'worker', 'superseded'), ('submitted', None, ('active', None, False), [], 'requeue_for_new_attempt', 'pm', 'submitted'), ('submitted', None, ('active', None, False), [{**REWORK, 'state': 'cancelled'}], 'requeue_for_new_attempt', 'pm', 'submitted'), ('submitted', None, ('active', None, False), [DONE], 'requeue_for_new_attempt', 'pm', 'submitted'), ('pushing', 'running', ('active', None, False), [DONE], 'requeue_for_new_attempt', 'pm', 'pushing'), ('pushing', 'abandoned', ('active', 'canceled', False), [], None, None, 'withdrawn'), ('submitted', None, ('resolved', 'superseded', False), [], None, None, 'withdrawn'), ('pushing', 'abandoned', ('postponed', None, False), [], 'hold', 'pm', 'pushing')])` | — |
| `test_implemented_or_accepted_work_is_never_sent_to_a_new_attempt` | `(fleet)` | — | — |
| `test_leftover_journals_of_a_deployed_task_do_not_keep_the_delivery_open` | `(fleet)` | — | — |
| `test_damaged_journal_is_named_and_does_not_hide_the_others` | `(fleet)` | — | — |
| `test_run_of_another_actor_cannot_be_adopted` | `(fleet, other)` | `@pytest.mark.parametrize('other', [{'actor_id': 17}, {'assignment_id': 42}, {'task_id': 2}])` | — |
| `test_each_journal_kind_gets_its_own_provider_adapter` | `(fleet)` | — | — |
| `test_journal_of_another_project_and_unreadable_journal_are_named` | `(fleet)` | — | — |
| `test_release_command_refuses_a_supervised_journal` | `(fleet)` | — | — |
| `test_task_reopened_after_its_acceptance_is_no_longer_reported_as_accepted` | `(fleet, deployed, task, newer, action, owner, stage)` | `@pytest.mark.parametrize('deployed', [False, True])`, `@pytest.mark.parametrize('task,newer,action,owner,stage', [(('active', None), [], 'reconcile', 'pm', 'reopened'), (('active', None), [DONE], 'reconcile', 'pm', 'reopened'), (('active', None), [{**REWORK, 'state': 'cancelled'}], 'reconcile', 'pm', 'reopened'), (('closed', None), [], 'reconcile', 'pm', 'reopened'), (('resolved', None), [], 'reconcile', 'pm', 'reopened'), (('postponed', None), [], 'reconcile', 'pm', 'reopened'), (('active', 'canceled'), [REWORK], 'reconcile', 'pm', 'reopened'), (('active', None), [REWORK], 'continue_newer_attempt', 'worker', 'superseded'), (('resolved', None), [DONE], 'review', 'reviewer', 'superseded')])` | — |
| `test_accepted_task_that_was_canceled_before_its_deployment_goes_to_the_pm` | `(fleet)` | — | — |
| `test_task_reopened_before_its_acceptance_was_recorded_is_not_requeued` | `(fleet, stage, run_status, bare)` | `@pytest.mark.parametrize('bare', [False, True])`, `@pytest.mark.parametrize('stage,run_status', [(iteration_publish.PENDING, None), ('submitting', 'succeeded')])` | — |
| `test_unreadable_task_is_not_reported_as_accepted` | `(fleet, deployed, unreadable, lost)` | `@pytest.mark.parametrize('deployed', [False, True])`, `@pytest.mark.parametrize('lost', [False, True])`, `@pytest.mark.parametrize('unreadable', ['/tasks/1', '/agent/assignments/page'])` | — |
| `test_new_attempt_accepted_before_the_cut_finishes_the_old_journal_with_the_ship` | `(fleet)` | — | — |
| `test_new_attempt_accepted_after_the_cut_needs_a_new_release_journal` | `(fleet)` | — | — |
