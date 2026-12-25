# refusal_next_steps Module

**Path:** `backend/app/refusal_next_steps.py`

## Description

The legal next step for every verification and review refusal, kept in one place.

A refusal names what went wrong; its ``next_step`` names what a person or agent may do
about it. Every REST envelope, MCP tool error and task action blocker takes its next step
from this catalogue, so the three never drift apart. A code with no entry here gets no
``next_step`` key, and a test fails when a refusal code in the source has no entry.

A code has one default step. A code that is raised for different causes also has named
variants, and the raise site that knows its cause picks the variant, so a step is never
offered where it would be refused. Each ``kind`` names one audience, instruction and set of
actions. The task page translates the instruction by its kind.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `copy` | `deepcopy` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/refusal_next_steps.py"]
    n0 --> n1
    click n1 "../modules/refusal_next_steps.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (23) |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ReviewRefused](../entities/ReviewRefused.md) | 475 | `ValueError` | A review or acceptance refused for one specific cause. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_step` | `(kind: str, authority: str, message: str, commands: dict[str, str] \| None = None, ui_action: str \| None = None)` | — | — |
| `_index_kinds` | `(defaults: dict[str, dict[str, Any]], variants: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]` | — | Index definitions by public kind and report both catalogue locations on a conflict. |
| `_fill` | `(step: dict[str, Any], task_id: int \| None) -> dict[str, Any]` | — | — |
| `next_step_for` | `(code: str \| None, *, task_id: int \| None = None, variant: str \| None = None) -> dict[str, Any] \| None` | — | The machine-readable next step for a refusal code, or None when the code has none. |
| `approval_record_commands` | `(task_id: int) -> dict[str, str]` | — | The route and the tool that record an owner's approval of this task. |
| `with_next_step` | `(detail: dict[str, Any], *, task_id: int \| None = None) -> dict[str, Any]` | — | Add the code's next step to a refusal envelope that does not carry one yet. |
