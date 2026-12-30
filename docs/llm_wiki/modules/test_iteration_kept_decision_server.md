# test_iteration_kept_decision_server Module

**Path:** `backend/tests/test_iteration_kept_decision_server.py`

## Description

What a used decision says beside the journals of a resumed task, on the real application, on SQLite and PostgreSQL.

## Imports

| Source | Symbols |
|--------|---------|
| `pytest` | `pytest` |
| `tests.support.live_saved_work` | `live_world` |
| `tests.support.saved_work` | `said` |
| `tests.test_iteration_publish` | `qualification_store` |
| `tests.test_iteration_release` | `commit`, `git` |
| `tests.test_pm_harnesses_and_ownership` | `DATABASES` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/live_saved_work.py"]
    n1["backend/tests/support/saved_work.py"]
    n2["backend/tests/test_iteration_kept_decision_server.py"]
    n3["backend/tests/test_iteration_publish.py"]
    n4["backend/tests/test_iteration_release.py"]
    n5["backend/tests/test_pm_harnesses_and_ownership.py"]
    n6["backend/tests/test_team_pm_dispatch.py"]
    n0 --> n1
    n0 --> n4
    n0 --> n5
    n1 --> n4
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n5 --> n6
    click n0 "../modules/live_saved_work.md"
    click n1 "../modules/saved_work.md"
    click n2 "../modules/test_iteration_kept_decision_server.md"
    click n3 "../modules/test_iteration_publish.md"
    click n4 "../modules/test_iteration_release.md"
    click n5 "../modules/test_pm_harnesses_and_ownership.md"
    click n6 "../modules/test_team_pm_dispatch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [live_saved_work](../modules/live_saved_work.md) |
| Outbound | [saved_work](../modules/saved_work.md) |
| Outbound | [test_iteration_publish](../modules/test_iteration_publish.md) |
| Outbound | [test_iteration_release](../modules/test_iteration_release.md) |
| Outbound | [test_pm_harnesses_and_ownership](../modules/test_pm_harnesses_and_ownership.md) |
| Outbound | [test_team_pm_dispatch](../modules/test_team_pm_dispatch.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | *(async)* `(db_session, db_session_factory, team_member_factory, task_factory, tmp_path, monkeypatch, capsys)` | `@pytest.fixture` | — |
| `step_of` | `(entry)` | — | — |
| `seen` | *(async)* `(world, *extra)` | — | One pass over the journals as they are: its exit code, the step of each journal, and the row of the task. |
| `compared` | *(async)* `(world, decision)` | — | The same pass without the decision and with it. |
| `takes` | `(entry, row)` | — | Whether an entry says what the row says. |
| `resumed` | *(async)* `(world)` | — | An ended attempt with its journal, the decision, and the pass that used it. |
| `test_a_kept_decision_changes_nothing_that_the_new_journal_says` | *(async)* `(world)` | — | From the requeue to the closure, with the used decision in each pass. |
| `test_a_kept_decision_leaves_the_rework_alone` | *(async)* `(world)` | — | — |
