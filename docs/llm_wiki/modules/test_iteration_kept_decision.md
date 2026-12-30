# test_iteration_kept_decision Module

**Path:** `backend/tests/test_iteration_kept_decision.py`

## Description

Which journal entry a row of the recovery list or of a used decision speaks for, against a stand-in WorkChord.

## Imports

| Source | Symbols |
|--------|---------|
| `httpx` | `httpx` |
| `itertools` | `count` |
| `json` | `json` |
| `pytest` | `pytest` |
| `tests.support.saved_work` | `RUNTIME`, `SavedWorld`, `WORKER`, `said` |
| `tests.test_iteration_delivery` | `fleet` |
| `tests.test_iteration_release` | `REPO`, `commit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/saved_work.py"]
    n1["backend/tests/test_iteration_delivery.py"]
    n2["backend/tests/test_iteration_kept_decision.py"]
    n3["backend/tests/test_iteration_release.py"]
    n0 --> n1
    n0 --> n3
    n1 --> n3
    n2 --> n0
    n2 --> n1
    n2 --> n3
    click n0 "../modules/saved_work.md"
    click n1 "../modules/test_iteration_delivery.md"
    click n2 "../modules/test_iteration_kept_decision.md"
    click n3 "../modules/test_iteration_release.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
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
| [Attempts](../entities/Attempts.md) | 23 | — | The attempts of one task, one after the other, each with the journal that its `run` left on the host. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `takes` | `(entry, row)` | — | Whether an entry says what the row says. |
| `world` | `(fleet)` | `@pytest.fixture` | — |
| `task` | `(world)` | `@pytest.fixture` | — |
| `entries` | `(world, *decisions)` | — | The entries of one pass by their journal, and the rows by their task. |
| `second_attempt` | `(task)` | — | The first attempt has ended, and its decision was used. The new attempt has begun. |
| `test_a_task_that_was_reopened_keeps_the_steps_of_its_journals` | `(world, task)` | — | — |
| `test_a_postponed_task_waits_for_the_pm` | `(world, task)` | — | — |
| `test_a_submission_whose_answer_was_lost_is_confirmed` | `(world, task)` | — | The journal does not know yet that WorkChord has the work. |
| `test_a_journal_that_cannot_be_judged_stays_with_the_operator` | `(world, task, listed)` | `@pytest.mark.parametrize('listed', [True, False])` | — |
| `test_an_unread_list_speaks_for_no_journal` | `(world, task)` | — | — |
| `test_two_ended_attempts_and_a_third` | `(world, task)` | — | — |
