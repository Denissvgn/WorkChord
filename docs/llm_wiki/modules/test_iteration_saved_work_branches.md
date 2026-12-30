# test_iteration_saved_work_branches Module

**Path:** `backend/tests/test_iteration_saved_work_branches.py`

## Description

Whose branch, worktree, commit or pull request it is, when several stand on the saved commit.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `load_json` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `shutil` | `shutil` |
| `tests.support.saved_work` | `SavedWorld`, `said` |
| `tests.test_iteration_delivery` | `fleet` |
| `tests.test_iteration_release` | `REPO`, `commit`, `git` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/tests/support/saved_work.py"]
    n2["backend/tests/test_iteration_delivery.py"]
    n3["backend/tests/test_iteration_release.py"]
    n4["backend/tests/test_iteration_saved_work_branches.py"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n0
    n2 --> n3
    n3 --> n0
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/saved_work.md"
    click n2 "../modules/test_iteration_delivery.md"
    click n3 "../modules/test_iteration_release.md"
    click n4 "../modules/test_iteration_saved_work_branches.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [saved_work](../modules/saved_work.md) |
| Outbound | [test_iteration_delivery](../modules/test_iteration_delivery.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Situation](../entities/Situation.md) | 20 | — | One saved commit on the attempt's branch `work`, one commit after `before`, and what else stands around it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(fleet)` | `@pytest.fixture` | — |
| `at` | `(world)` | `@pytest.fixture` | — |
| `proposed` | `(row)` | — | — |
| `attempts_branch_published` | `(at, number = 7)` | — | The attempt's branch is linked, ends before the commit at the remote, and is not here. |
| `predecessor` | `(at)` | — | — |
| `only_the_other` | `(at)` | — | — |
| `both_published` | `(at)` | — | — |
| `test_which_branch_is_the_attempts` | `(at, case)` | `@pytest.mark.parametrize('case', WHICH)` | — |
| `test_a_task_list_that_cannot_be_read_holds_until_the_branch_is_linked` | `(at)` | — | — |
| `test_a_renamed_branch_is_continued_when_it_is_linked` | `(at)` | — | — |
| `wrong_link` | `(at)` | — | The only branch link names a predecessor's published branch, which does not hold the commit. |
| `test_no_step_names_a_branch_of_somebody_else` | `(at, arrange, line)` | `@pytest.mark.parametrize('arrange,line', [(lambda at: None, UNCLEAR), (lambda at: leave_a_file(at.tree), CHANGES), (lambda at: at.later(), NEWER)], ids=['branch', 'files', 'newer'])` | — |
| `test_two_linked_branches_name_no_branch_for_the_step` | `(at)` | — | — |
| `test_a_branch_link_that_was_asked_about_is_no_way_out` | `(at)` | — | The linked branch ends before the commit, so the other tasks count for it, and their list cannot be read. |
| `test_a_note_without_a_branch_says_what_was_looked_up` | `(at)` | — | — |
| `test_a_note_for_a_linked_branch_that_is_not_published` | `(at)` | — | — |
| `test_an_old_git_names_the_version_that_works` | `(at, refused, status)` | `@pytest.mark.parametrize('refused', ['merge-tree --write-tree', 'worktree list --porcelain -z'])`, `@pytest.mark.parametrize('status', [1, 129])` | The first `git` on the path refuses one command, as a version does that does not know it yet. |
| `leave_a_file` | `(tree)` | — | — |
| `test_changes_on_another_branch_are_left_alone_and_named` | `(at)` | — | — |
| `test_a_worktree_of_another_branch_proves_nothing_for_the_checkout` | `(at)` | — | — |
| `test_a_detached_worktree_can_be_anybodys` | `(at)` | — | — |
| `test_changes_beside_two_unlinked_branches_name_the_link` | `(at)` | — | — |
| `test_a_renamed_branch_still_holds_its_own` | `(at, what)` | `@pytest.mark.parametrize('what', ['files', 'newer'])` | — |
| `test_a_wrong_link_does_not_hide_the_changes` | `(at)` | — | — |
| `test_commits_of_another_branch_are_not_the_attempts` | `(at)` | — | — |
| `test_another_branch_at_the_commit_does_not_hide_the_attempts_newer_commits` | `(at)` | — | — |
| `test_newer_commits_at_the_remote_of_another_branch` | `(at, linked)` | `@pytest.mark.parametrize('linked', [True, False])` | — |
| `test_a_linked_draft_of_a_later_branch_is_unlinked` | `(at)` | — | — |
| `test_a_forks_branch_of_the_same_name_is_not_taken` | `(at)` | — | — |
| `test_a_draft_into_another_branch_than_the_target_is_not_continued` | `(at, linked)` | `@pytest.mark.parametrize('linked', [True, False])` | — |
| `test_a_merged_head_that_contains_the_commit_has_delivered_it` | `(at)` | — | The branch went on elsewhere before the merge, and is deleted at the remote. |
| `test_a_merge_into_another_branch_delivers_nothing` | `(at)` | — | — |
| `test_a_merged_pull_request_of_any_branch_has_delivered_the_commit` | `(at, linked)` | `@pytest.mark.parametrize('linked', [False, True])` | — |
| `test_pull_requests_of_other_branches_do_not_hold` | `(at)` | — | — |
| `branch_at_the_commit` | `(at)` | — | — |
| `changes_of_the_other_one` | `(at)` | — | — |
| `closed_pull_request` | `(at)` | — | — |
| `moved_aside` | `(at)` | — | — |
| `test_the_named_step_leaves_the_line` | `(at, case)` | `@pytest.mark.parametrize('case', OUT)` | — |
| `test_a_link_can_show_newer_commits_first` | `(at)` | — | — |
| `test_an_unlinked_draft_leaves_two_branches_without_a_link` | `(at)` | — | — |
| `test_a_decision_names_the_branch_and_its_draft` | `(at, published, name, value)` | `@pytest.mark.parametrize('published,name,value', [(True, 'branch', 'other-task'), (True, 'branch', None), (True, 'pull_request', 9), (True, 'pull_request', '7'), (False, 'branch', ...), (False, 'pull_request', ...)])` | — |
| `test_a_branch_that_left_the_remote_changes_the_decision` | `(at)` | — | — |
| `test_a_branch_that_only_git_names_is_missing_on_another_host` | `(at)` | — | — |
| `other_task_links_it` | `(at)` | — | — |
| `test_the_second_reading_asks_again_whose_branch_it_is` | `(at, arrange, change, action, words)` | `@pytest.mark.parametrize('arrange,change,action,words', [(only_the_other, other_task_links_it, 'reconcile_pull_request', 'task 77'), (only_the_other, lambda at: at.world.edit(41, external_links=[at.world.linked('branch', branch='work')]), 'refresh_assessment', ''), (lambda at: (at.link('work'), at.publish('work', None)), lambda at: at.world.pull(7, 'work', at.commit), 'authorize_recovery', 'It differs in pull_request'), (lambda at: (at.link('work'), at.publish('work', None, at=at.before)), lambda at: at.world.publish('work', at.commit), 'refresh_selection', '')], ids=['another task', 'a link', 'a draft', 'a push'])` | — |
| `test_only_an_authorized_decision_prepares_the_assignment` | `(at, change)` | `@pytest.mark.parametrize('change', [{'authorized': False}, {'authorized': ...}, {'branch': 'other-task'}], ids=['refused', 'missing', 'branch'])` | — |
| `test_a_decision_for_a_task_that_does_not_exist_is_dropped` | `(at, status, line, words)` | `@pytest.mark.parametrize('status,line,words', [(404, ('drop_decision', 'pm'), 'no task 4100'), (500, ('retry_readback', 'coordinator'), 'cannot be read')])` | — |
| `test_a_refused_preview_is_sent_once_in_each_pass` | `(at)` | — | — |
| `test_links_of_another_repository_name_nothing` | `(at)` | — | — |
