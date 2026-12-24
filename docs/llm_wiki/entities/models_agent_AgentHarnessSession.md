# AgentHarnessSession

**Location:** `backend/app/models/agent.py:1082`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_agent](../modules/models_agent.md)

## Description

A runtime session an actor declared for its work, in declaration order.

The actor's own declaration of ``{kind, session_id}``: WorkChord checks the
shape and stores it, and does not verify it. A row names either the
verification assignment or the run it was declared for, never both.

For an assignment, ``position`` counts from 1, so the first row is the
primary session and later rows are resumed sessions. For a run, the first
declared session stays in the run's own ``harness_kind`` and
``harness_session_id`` columns (declared at begin or later), and rows hold
the sessions declared after it, from ``position`` 2. task_id makes reads
follow the task read scope.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `task_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('tasks.id', ondelete='CASCADE'), nullable=True, index=True)` | — |
| `assignment_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('agent_task_assignments.id', ondelete='CASCADE'), nullable=True, index=True)` | — |
| `run_id` | `Mapped[Optional[int]]` | `mapped_column(Integer, ForeignKey('agent_runs.id', ondelete='CASCADE', name='fk_agent_harness_sessions_run_id'), nullable=True, index=True)` | — |
| `actor_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('agent_actors.id', ondelete='CASCADE'), nullable=False)` | — |
| `position` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `harness_kind` | `Mapped[str]` | `mapped_column(String(40), nullable=False)` | — |
| `harness_session_id` | `Mapped[str]` | `mapped_column(String(255), nullable=False, index=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentHarnessSession (backend/app/models/agent.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/agent_run_read_service.py"]
    n4["AgentService.declare_run_harness_session (backend/app/services/agent_service.py)"]
    n5["AgentWorkService.declare_review_harness_session (backend/app/services/agent_work_service.py)"]
    n6["backend/app/services/supplier_run_service.py"]
    n7["backend/tests/migrations/test_run_harness_session_migration.py"]
    n8["backend/tests/test_review_harness_sessions.py"]
    n9["backend/tests/test_run_harness_sessions.py"]
    n10["test_a_review_session_without_a_run_conflicts_with_an_isolated_claim (backend/tests/test_supplier_run_charges.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/models_agent.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/agent_run_read_service.md"
    click n4 "../modules/agent_service.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/supplier_run_service.md"
    click n7 "../modules/test_run_harness_session_migration.md"
    click n8 "../modules/test_review_harness_sessions.md"
    click n9 "../modules/test_run_harness_sessions.md"
    click n10 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_agent](../modules/models_agent.md) | 0 | `actor_id`, `assignment_id`, `created_at`, `harness_kind`, `harness_session_id`, `id`, `position`, `run_id`, `task_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_run_read_service` | import | [agent_run_read_service](../modules/agent_run_read_service.md) | — |
| `AgentService.declare_run_harness_session` | call | [agent_service](../modules/agent_service.md) | 1 |
| `AgentWorkService.declare_review_harness_session` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `supplier_run_service` | import | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `test_run_harness_session_migration` | import | [test_run_harness_session_migration](../modules/test_run_harness_session_migration.md) | — |
| `test_review_harness_sessions` | import | [test_review_harness_sessions](../modules/test_review_harness_sessions.md) | — |
| `test_run_harness_sessions` | import | [test_run_harness_sessions](../modules/test_run_harness_sessions.md) | — |
| `test_a_review_session_without_a_run_conflicts_with_an_isolated_claim` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |
