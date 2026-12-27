# test_iteration_advisory Module

**Path:** `backend/tests/test_iteration_advisory.py`

## Description

An independent reviewer's advisory between a frozen candidate and its expensive qualification.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_advisory`, `iteration_publish` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `digest`, `Hold` |
| `app.cli.iteration_publish` | `main`, `project_ci_contract` |
| `app.cli.iteration_supervisor` | `_independent_review` |
| `datetime` | `datetime`, `timedelta` |
| `json` | `json` |
| `os` | `os` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support.advisory` | `ADMIN`, `CRITERION`, `REVIEWER`, `SECOND`, `WORKER`, `Delivery`, `commit`, `finding`, `git`, `longest_observed`, `model`, `person`, `words`, `CLI` |
| `tests.test_iteration_publish` | `setup` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_advisory.py"]
    n1["backend/app/cli/iteration_ci.py"]
    n2["backend/app/cli/iteration_publish.py"]
    n3["backend/app/cli/iteration_supervisor.py"]
    n4["backend/tests/support/advisory.py"]
    n5["backend/tests/test_iteration_advisory.py"]
    n6["backend/tests/test_iteration_publish.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n2
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n1
    n6 --> n2
    click n0 "../modules/iteration_advisory.md"
    click n1 "../modules/iteration_ci.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_supervisor.md"
    click n4 "../modules/advisory.md"
    click n5 "../modules/test_iteration_advisory.md"
    click n6 "../modules/test_iteration_publish.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_advisory](../modules/iteration_advisory.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_supervisor](../modules/iteration_supervisor.md) |
| Outbound | [advisory](../modules/advisory.md) |
| Outbound | [test_iteration_publish](../modules/test_iteration_publish.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Hooks](../entities/Hooks.md) | 1164 | — | A candidate with a targeted and a full hook, and an advisory journal for it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `delivery` | `(tmp_path, monkeypatch)` | `@pytest.fixture` | — |
| `told` | `(capsys)` | — | — |
| `shown` | `(capsys)` | — | — |
| `view` | `(delivery, capsys)` | — | — |
| `refused` | `(delivery, capsys, owner)` | — | The gate names no job and says who acts next. |
| `answered` | `(delivery, name, key = REVIEWER, **answer)` | — | — |
| `carried` | `(delivery)` | — | — |
| `fixed` | `(*names, state = 'fixed', shown_by = 'The new check passes')` | — | — |
| `test_blocking_findings_are_known_before_the_gate_names_a_job` | `(delivery, capsys)` | — | — |
| `test_a_clock_that_went_back_gives_no_time_to_the_first_finding` | `(delivery, capsys)` | — | — |
| `test_ci_contract_names_jobs_only_after_a_clear_and_noted_advisory` | `(delivery, capsys, state, owner)` | `@pytest.mark.parametrize('state, owner', [('asked', 'reviewer'), ('blocked', 'worker'), ('clear but not noted', 'worker'), ('clear', None)])` | — |
| `test_a_journal_that_proves_nothing_refuses` | `(delivery, capsys, damage)` | `@pytest.mark.parametrize('damage', ['missing', 'unreadable', 'no round', 'another version', 'another candidate', 'another shape', 'another repository', 'another part'])` | — |
| `test_an_unfit_candidate_goes_back_to_the_worker_and_nothing_is_asked` | `(delivery, capsys, fault, reason)` | `@pytest.mark.parametrize('fault, reason', [('failed', 'Targeted checks failed: watch'), ('none', 'Name the targeted checks'), ('path', 'outside the allowed paths: src/watch'), ('sibling', 'outside the allowed paths'), ('contract changed', 'Contract contract was stated as changed'), ('contract unchanged', 'Contract src/watch was stated as unchanged'), ('contract unknown', 'Contract absent'), ('other head', 'again for this head and base: watch'), ('other base', 'again for this head and base: watch')])` | — |
| `test_a_candidate_that_nobody_froze_is_not_asked_about` | `(delivery, capsys, moved, reason)` | `@pytest.mark.parametrize('moved, reason', [('untracked', 'Freeze the clean exact candidate before qualification'), ('uncommitted', 'Freeze the clean exact candidate before qualification'), ('head', 'Freeze the clean exact candidate before qualification'), ('target', 'Authorized target moved; refresh the base before qualification')])` | — |
| `test_a_restarted_request_never_asks_twice` | `(delivery, monkeypatch)` | — | — |
| `test_a_changed_plan_for_an_asked_candidate_is_named_and_not_used` | `(delivery, capsys, changed)` | `@pytest.mark.parametrize('changed', [{'required_tools': ['browser']}, {'required_skills': {}}, {'contracts': {}}, {'allowed_paths': ['src', 'docs']}, {'checks': 'observed'}])` | — |
| `test_a_check_that_fails_after_the_question_is_recorded_and_leaves_the_round` | `(delivery, capsys)` | — | — |
| `test_missing_evidence_has_to_come_from_this_qualification` | `(delivery, capsys)` | — | — |
| `test_a_correction_gets_a_new_round_and_old_findings_keep_their_revision` | `(delivery, capsys)` | — | — |
| `test_a_change_of_only_the_head_or_only_the_base_needs_a_new_answer` | `(delivery, capsys)` | — | — |
| `test_a_changed_brief_makes_the_advisory_outdated` | `(delivery, capsys, moment, change)` | `@pytest.mark.parametrize('moment', ['before accept', 'after accept'])`, `@pytest.mark.parametrize('change', ['text', 'criterion'])` | — |
| `test_another_ci_contract_makes_the_advisory_outdated` | `(delivery, capsys)` | — | — |
| `test_a_schedule_run_leaves_the_advisory_valid` | `(delivery)` | — | — |
| `test_an_earlier_finding_cannot_disappear` | `(delivery, capsys, stated, reason)` | `@pytest.mark.parametrize('stated, reason', [([], '1.8.F1'), (fixed('1.8.F1', shown_by=' '), 'Say what shows that finding 1.8.F1 is fixed'), (fixed('1.8.F1', '1.8.F1'), 'once: 1.8.F1'), (fixed('1.8.F9'), 'once: 1.8.F1')])` | — |
| `test_a_carried_finding_stays_open_until_an_answer_shows_it_fixed` | `(delivery)` | — | — |
| `test_a_late_answer_stays_with_its_revision_and_closes_the_gate` | `(delivery, capsys, moment)` | `@pytest.mark.parametrize('moment', ['asked', 'clear'])` | — |
| `leave_in` | `(delivery, state)` | — | Ask about the present candidate and leave its round never asked, clear, or asked without an answer. |
| `test_a_finding_of_a_later_candidate_is_carried_to_an_earlier_one` | `(delivery, capsys, before, stated)` | `@pytest.mark.parametrize('stated', ['open', 'fixed'])`, `@pytest.mark.parametrize('before', ['never asked', 'clear', 'asked'])` | — |
| `test_a_finding_answered_open_closes_the_gate_after_a_return` | `(delivery, capsys)` | — | — |
| `test_a_finding_shown_fixed_elsewhere_leaves_an_earlier_candidate_as_it_was` | `(delivery, capsys, before)` | `@pytest.mark.parametrize('before', ['never asked', 'clear', 'asked'])` | — |
| `test_a_finding_stays_open_on_the_candidate_where_it_was_made` | `(delivery, capsys)` | — | — |
| `test_a_finding_left_open_on_a_candidate_stays_open_there` | `(delivery, capsys)` | — | — |
| `test_each_question_and_answer_is_noted_once` | `(delivery, capsys)` | — | — |
| `test_a_lost_claim_holds_for_the_pm_and_the_next_worker_notes_the_rest` | `(delivery, capsys)` | — | — |
| `test_a_merge_authorization_refuses_the_text_of_an_advisory` | `(delivery, capsys, part, wrap)` | `@pytest.mark.parametrize('wrap', ['{}', 'The reviewer wrote: {} and I agree'])`, `@pytest.mark.parametrize('part', ['packet', 'answer', 'status'])` | — |
| `qualified` | `(tmp_path, monkeypatch)` | `@pytest.fixture` | A candidate with its real CI receipt, and the ``run`` command for it. |
| `test_an_advisory_is_no_ci_receipt` | `(qualified, tmp_path, capsys)` | — | — |
| `test_a_receipt_of_another_revision_stays_refused` | `(qualified, capsys, moved, reason)` | `@pytest.mark.parametrize('moved, reason', [('head', 'not passed for this exact candidate head'), ('base_head', 'CI receipt must cover every required project CI check')])` | — |
| `test_the_pm_can_go_on_for_one_candidate_and_findings_stay_open` | `(delivery, capsys, monkeypatch)` | — | — |
| `test_the_pm_can_go_on_without_evidence_that_nothing_produces` | `(delivery, capsys)` | — | — |
| `test_a_decision_holds_only_while_it_lists_every_open_finding` | `(delivery, capsys)` | — | — |
| `test_nobody_eligible_is_recorded_and_a_later_reviewer_is_asked_in_the_same_round` | `(delivery, capsys)` | — | — |
| `test_two_reviewers_answer_from_the_packet_alone` | `(delivery, tmp_path, capsys)` | — | — |
| `test_a_finding_stays_open_while_one_counted_answer_leaves_it_open` | `(delivery, capsys)` | — | — |
| `test_an_answer_that_does_not_count_says_nothing_about_a_carried_finding` | `(delivery, capsys, stated)` | `@pytest.mark.parametrize('stated', ['fixed', 'open'])` | — |
| `test_one_counted_answer_leaves_a_later_finding_open_on_an_earlier_candidate` | `(delivery, capsys)` | — | — |
| `test_only_blocking_findings_close_the_gate` | `(delivery, capsys)` | — | — |
| `test_a_second_client_does_not_make_a_contributor_independent` | `(delivery, capsys)` | — | — |
| `test_an_unfit_reviewer_is_named_with_the_reason` | `(delivery, capsys, change, reason, moment)` | `@pytest.mark.parametrize('change, reason', [({'eligible_model_bindings': [model(tools=('browser',))]}, 'tool host-shell is not declared'), ({'eligible_model_bindings': [model(tools=())]}, 'tool host-shell is not declared'), ({'profile': {'skills': [{'skill_key': 'backend-python', 'level': 2}]}}, 'skill backend-python is below level 3'), ({'profile': {'skills': []}}, 'skill backend-python is below level 3'), ({'eligible_model_bindings': []}, 'it has no enabled model'), ({'enabled': False}, 'it is not an active verifier'), ({'lifecycle_state': 'draining'}, 'it is not an active verifier'), ({'project_access': False}, 'it has no access to the project'), ({'profile_id': None}, 'its profile'), ({'role': 'worker'}, 'it is not an active verifier'), ({'role': 'pm'}, 'it is not an active verifier')])`, `@pytest.mark.parametrize('moment', ['asked', 'accepted'])` | — |
| `test_the_reported_model_must_be_one_of_the_reviewer` | `(delivery)` | — | — |
| `test_what_cannot_be_shown_independent_refuses` | `(delivery, capsys, monkeypatch, fact, reason)` | `@pytest.mark.parametrize('fact, reason', [('same publisher', 'its publisher contributed to this task'), ('unknown publisher', 'its publisher is unknown'), ('unknown contributor publisher', 'the publisher of a contributor is unknown'), ('contributor without a profile', 'the profile of contributor 5 is unknown'), ('contributor not in the roster', 'the profile of contributor 7 is unknown'), ('manual provenance', 'contributors that its runs do not name'), ('replacement', 'contributors that its runs do not name'), ('supersession', 'contributors that its runs do not name'), ('too many runs', 'contributors that its runs do not name')])` | — |
| `test_another_publisher_is_eligible_when_the_project_asks_for_one` | `(delivery, capsys)` | — | — |
| `test_the_reviewer_is_judged_when_the_answer_is_accepted` | `(delivery, change)` | `@pytest.mark.parametrize('change', ['disabled', 'began a run', 'lost the tool'])` | — |
| `test_the_same_answer_is_kept_once_and_another_one_holds` | `(delivery, capsys)` | — | — |
| `test_an_answer_that_could_not_count_is_refused_before_it_is_saved` | `(delivery, capsys, fault, reason)` | `@pytest.mark.parametrize('fault, reason', [('other commit', 'Review a clean checkout of exactly'), ('dirty', 'Review a clean checkout of exactly'), ('packet', 'The packet was changed after the question'), ('no criterion', 'findings.0.criterion'), ('other criterion', 'names no criterion of the packet'), ('no reproduction', 'findings.0.reproduction'), ('blank reproduction', 'findings.0.reproduction'), ('same id', 'Give each finding its own id'), ('verdict', 'verdict: Extra inputs'), ('no work', 'checked'), ('credential', 'Credential-shaped value'), ('not a verifier', "active verifier's own credential")])` | — |
| `test_the_longest_answer_can_be_noted_whatever_is_decided_about_the_reviewer` | `(delivery, capsys)` | — | — |
| `test_a_packet_that_was_changed_with_its_digest_belongs_to_no_question` | `(delivery, capsys)` | — | — |
| `test_the_journal_and_the_answers_stay_outside_the_checkout` | `(delivery, capsys)` | — | — |
| `test_a_request_needs_one_running_attempt` | `(delivery, capsys)` | — | — |
| `test_an_advisory_journal_belongs_to_one_task` | `(delivery, capsys)` | — | — |
| `test_a_reason_with_a_credential_is_not_recorded` | `(delivery, capsys)` | — | — |
| `test_a_text_over_the_limit_is_refused_before_it_is_searched` | `(delivery, monkeypatch, capsys)` | — | — |
| `test_two_requests_and_two_answers_at_the_same_moment` | `(delivery, tmp_path)` | `@pytest.mark.allow_network` | — |
| `test_a_lock_that_both_processes_missed_is_tried_again` | `(delivery, monkeypatch, capsys)` | — | — |
| `hooks` | `(request, tmp_path)` | `@pytest.fixture(params=['host', 'repository'])` | — |
| `test_a_listed_hook_starts_only_after_a_clear_advisory` | `(hooks, capsys)` | — | — |
| `test_a_listed_hook_does_not_start_on_a_journal_that_proves_nothing` | `(hooks, capsys, damage)` | `@pytest.mark.parametrize('damage', ['missing', 'unreadable', 'no round', 'another version', 'another candidate'])` | — |
| `test_a_requirement_that_names_no_hook_refuses_every_call` | `(tmp_path, capsys, names)` | `@pytest.mark.parametrize('names', ['["absent"]', '"full"', '[1]'])` | — |
| `test_the_hosts_list_counts_when_the_candidate_drops_its_own` | `(tmp_path)` | — | — |
| `test_an_advisory_without_a_list_guards_the_selected_hooks` | `(tmp_path)` | — | — |
| `test_missing_evidence_of_a_hook_has_to_be_selected` | `(hooks, capsys)` | — | — |
| `test_a_hook_that_does_not_exist_is_listed_after_the_pms_decision` | `(hooks, capsys)` | — | — |
| `test_a_refusal_stands_where_the_journal_cannot_be_written` | `(hooks, monkeypatch, capsys)` | — | — |
| `test_the_command_starts_as_installed` | `(delivery)` | — | — |
