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
offered where it would be refused. Each ``kind`` names exactly one sentence: the task page
translates the sentence by its kind.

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
    n0["backend/app/authority.py"]
    n1["backend/app/commands.py"]
    n2["backend/app/refusal_next_steps.py"]
    n3["backend/app/services/accepted_prerequisites.py"]
    n4["backend/app/services/agent_routing_service.py"]
    n5["backend/app/services/agent_team_setup_service.py"]
    n6["backend/app/services/delivery_dependency_service.py"]
    n7["backend/app/services/delivery_merge_gate.py"]
    n8["backend/app/services/review_provenance.py"]
    n9["backend/app/services/task_domain_service.py"]
    n10["backend/tests/test_refusal_next_steps.py"]
    n11["backend/tests/test_task_replacement.py"]
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n6
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n8
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n8
    n7 --> n1
    n7 --> n2
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n4
    n8 --> n5
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n10 --> n0
    n10 --> n1
    n10 --> n2
    n10 --> n4
    n10 --> n5
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n6
    n11 --> n8
    n11 --> n9
    click n0 "../modules/authority.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/refusal_next_steps.md"
    click n3 "../modules/accepted_prerequisites.md"
    click n4 "../modules/agent_routing_service.md"
    click n5 "../modules/agent_team_setup_service.md"
    click n6 "../modules/delivery_dependency_service.md"
    click n7 "../modules/delivery_merge_gate.md"
    click n8 "../modules/review_provenance.md"
    click n9 "../modules/task_domain_service.md"
    click n10 "../modules/test_refusal_next_steps.md"
    click n11 "../modules/test_task_replacement.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [authority](../modules/authority.md) |
| Inbound | [commands](../modules/commands.md) |
| Inbound | [accepted_prerequisites](../modules/accepted_prerequisites.md) |
| Inbound | [agent_routing_service](../modules/agent_routing_service.md) |
| Inbound | [agent_team_setup_service](../modules/agent_team_setup_service.md) |
| Inbound | [delivery_dependency_service](../modules/delivery_dependency_service.md) |
| Inbound | [delivery_merge_gate](../modules/delivery_merge_gate.md) |
| Inbound | [review_provenance](../modules/review_provenance.md) |
| Inbound | [task_domain_service](../modules/task_domain_service.md) |
| Inbound | [test_refusal_next_steps](../modules/test_refusal_next_steps.md) |
| Inbound | [test_task_replacement](../modules/test_task_replacement.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_step` | `(kind: str, authority: str, message: str, commands: dict[str, str] \| None = None, ui_action: str \| None = None)` | — | — |
| `_fill` | `(step: dict[str, Any], task_id: int \| None) -> dict[str, Any]` | — | — |
| `next_step_for` | `(code: str \| None, *, task_id: int \| None = None, variant: str \| None = None) -> dict[str, Any] \| None` | — | The machine-readable next step for a refusal code, or None when the code has none. |
| `with_next_step` | `(detail: dict[str, Any], *, task_id: int \| None = None) -> dict[str, Any]` | — | Add the code's next step to a refusal envelope that does not carry one yet. |
