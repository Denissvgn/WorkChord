# agent_readiness Module

**Path:** `backend/app/services/agent_readiness.py`

## Description

Deterministic task readiness evaluation for agent handoff.

Readiness uses the same inherited work flags as human lifecycle policy. Complete ancestry is required; direct or ancestor deferral prevents handoff, and missing ancestry is reported as unavailable rather than a ready leaf.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task` | `Task`, `TaskDependency`, `TaskStatus` |
| `app.schemas.task` | `TaskAgentReadiness`, `TaskAgentReadinessCriterion` |
| `app.services.agent_routing_policy` | `CAPABILITY_LABEL_SKILL_KEYS` |
| `app.services.task_brief_service` | `brief_definition_blockers` |
| `app.services.work_metrics` | `effective_work_flags`, `postponed_work_under` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `datetime` |
| `re` | `re` |
| `sqlalchemy.orm` | `attributes` |
| `typing` | `Any`, `Iterable`, `Optional`, `Sequence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/agent_readiness.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/agent_readiness.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (8) |
| Outbound | `backend` (6) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_dependency_task` | `(dependency: TaskDependency) -> Optional[Task]` | — | Return loaded dependency target without triggering lazy IO. |
| `_description_is_actionable` | `(description: Optional[str]) -> tuple[bool, str]` | — | Return whether task description gives enough execution/verification context. |
| `_add_criterion` | `(criteria: list[TaskAgentReadinessCriterion], blockers: list[str], *, key: str, label: str, passed: bool, reason: str, blocking: bool = True) -> None` | — | Append one criterion and record failed reasons as blockers (unless it only describes the stage). |
| `evaluate_agent_readiness` | `(task: Task, *, tags: Iterable[str], children: Sequence[Task], dependencies: Sequence[TaskDependency], now: Optional[datetime] = None, current_actor_id: Optional[int] = None, capability_slugs: Optional[set[str]] = None, effective_deferred: Optional[bool] = None) -> TaskAgentReadiness` | — | Evaluate whether a task is ready for explicit agent execution. |
