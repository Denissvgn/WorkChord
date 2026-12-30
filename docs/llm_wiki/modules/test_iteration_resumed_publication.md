# test_iteration_resumed_publication Module

**Path:** `backend/tests/test_iteration_resumed_publication.py`

## Description

How `run` continues saved work: which candidate it takes, and how it moves the branch of the ended attempt forward.

## Imports

| Source | Symbols |
|--------|---------|
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `tests.support.live_saved_work` | `URL`, `live_world` |
| `tests.test_iteration_publish` | `qualification_store` |
| `tests.test_iteration_release` | `commit`, `git` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/live_saved_work.py"]
    n1["backend/tests/test_iteration_publish.py"]
    n2["backend/tests/test_iteration_release.py"]
    n3["backend/tests/test_iteration_resumed_publication.py"]
    n4["backend/tests/test_team_pm_dispatch.py"]
    n0 --> n2
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    click n0 "../modules/live_saved_work.md"
    click n1 "../modules/test_iteration_publish.md"
    click n2 "../modules/test_iteration_release.md"
    click n3 "../modules/test_iteration_resumed_publication.md"
    click n4 "../modules/test_team_pm_dispatch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [live_saved_work](../modules/live_saved_work.md) |
| Outbound | [test_iteration_publish](../modules/test_iteration_publish.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Outbound | [test_team_pm_dispatch](../modules/test_team_pm_dispatch.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys)` | `@pytest.fixture` | — |
| `merge_target` | `(world, tree)` | — | The candidate after the target has moved: the saved commit with the new target merged into it. |
| `left` | `(world)` | — | What the provider holds after a run. |
| `test_the_ended_attempts_branch_goes_on` | *(async)* `(world, case, pushes, pulls)` | `@pytest.mark.parametrize('case,pushes,pulls', [('nothing', 1, [70]), ('saved commit', 0, [7]), ('moved target', 1, [7]), ('earlier commit', 1, [7]), ('no pull request', 1, [70])])` | — |
| `test_a_linked_branch_goes_on_beside_another_published_one` | *(async)* `(world)` | — | — |
| `test_a_candidate_without_the_saved_commit_is_not_published` | *(async)* `(world, case)` | `@pytest.mark.parametrize('case', ['new start', 'squash', 'rebase', 'not here'])` | — |
| `test_other_assignments_are_published_as_before` | *(async)* `(world, facts)` | `@pytest.mark.parametrize('facts', [{'queue_class': 'normal', 'event': False}, {'queue_class': 'rework', 'event': False}, {'reason': 'Start again'}, {'reason': 'Start again', 'estimate_state': 'review_required'}, {'reason': 'Start again', 'kind': 'draft'}, {'kind': None}], ids=['ordinary', 'rework', 'by hand', 'by hand, old estimate', 'by hand, draft', 'fixed line without saved work'])` | — |
| `test_any_other_remote_head_holds_before_the_push` | *(async)* `(world, case, text)` | `@pytest.mark.parametrize('case,text', [('ahead', 'Remote branch'), ('other line', 'Remote branch'), ('unknown', 'Remote branch'), ('ready', 'required draft state'), ('not resumed', 'Remote branch'), ('no branch named', 'Remote branch'), ('another branch', 'continues branch work'), ('new branch', 'continues branch work')])` | — |
| `test_an_interrupted_push_is_finished_once` | *(async)* `(world, lost)` | `@pytest.mark.parametrize('lost', ['request', 'answer', 'late'])` | — |
| `test_a_recovery_without_its_history_holds_before_the_push` | *(async)* `(world, facts, text, owner)` | `@pytest.mark.parametrize('facts,text,owner', [({'event': False}, 'names no requeue', 'coordinator'), ({'assignment': 9999}, 'names no requeue', 'coordinator'), ({}, 'read failed', 'worker')])` | — |
| `test_a_lost_answer_repeats_nothing` | *(async)* `(world, name)` | `@pytest.mark.parametrize('name', ['push', 'pull request', 'submit'])` | — |
| `test_a_lost_answer_to_the_begin_is_the_same_run` | *(async)* `(world)` | — | — |
| `test_the_claim_of_the_ended_attempt_opens_nothing` | *(async)* `(world, actor)` | `@pytest.mark.parametrize('actor', ['worker', 'second'])` | — |
