# ManualReview

**Location:** `backend/tests/test_manual_review_findings.py:30`
**Kind:** Class
**Bases:** —
**Module:** [test_manual_review_findings](../modules/test_manual_review_findings.md)

## Description

One task that a person, a worker, the PM and the assigned verifier act on through public commands.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(call, human, task_id, team, factory)` | — | — |
| `receipt` | `(name)` | — | — |
| `read` | *(async)* `(suffix = '')` | — | — |
| `person` | *(async)* `(path, body, *, method = 'POST')` | — | — |
| `command` | *(async)* `(action)` | — | — |
| `record_evidence` | *(async)* `(*artifacts)` | — | — |
| `finish` | *(async)* `(*artifacts, status_route = False)` | — | A person records the evidence and moves active work to Implemented. |
| `change_brief` | *(async)* `(text)` | — | — |
| `agent_begins` | *(async)* `()` | — | — |
| `agent_submits` | *(async)* `()` | — | — |
| `withdraw` | *(async)* `(assignment, actor)` | — | — |
| `request_review` | *(async)* `()` | — | — |
| `read_review` | *(async)* `()` | — | The verdict body a reviewer builds from its own review queue, with one finding per criterion. |
| `verdict` | *(async)* `(body, verdict, *, error = None)` | — | — |
| `verdict_events` | *(async)* `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ManualReview (backend/tests/test_manual_review_findings.py)"]
    n1["manual_review (backend/tests/test_manual_review_findings.py)"]
    n1 --> n0
    click n0 "../modules/test_manual_review_findings.md"
    click n1 "../modules/test_manual_review_findings.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_manual_review_findings](../modules/test_manual_review_findings.md) | 15 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `manual_review` | call | [test_manual_review_findings](../modules/test_manual_review_findings.md) | 1 |
