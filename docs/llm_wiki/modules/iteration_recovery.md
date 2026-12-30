# iteration_recovery Module

**Path:** `backend/app/cli/iteration_recovery.py`

## Description

Resume the saved work of ended attempts, or name its one next step.

WorkChord's recovery list says which tasks lost their attempt. For each of them
one ordered list decides: the first line that fits names the owner, the action
and the earliest retry. Every fact is read again in each pass from WorkChord,
Git and GitHub, so another host reaches the same line. What cannot be read is a
hold for that task alone.

Only a decision that names exactly this attempt lets the pass requeue it. The
pass then carries the named assessment to the new task version and asks for the
execution preview. Each of the three writes is read back from WorkChord, so a
pass that lost an answer does not repeat it.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_coordinator`, `iteration_release` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `journal_text` |
| `app.cli.iteration_coordinator` | `Pause`, `utcnow` |
| `app.cli.iteration_supervisor` | `READBACK_ERRORS` |
| `app.schemas.agent` | `MAX_AGENT_TEXT_LENGTH` |
| `app.schemas.agent_routing` | `TaskRoutingAssessmentCommand` |
| `dataclasses` | `dataclass`, `field`, `replace` |
| `datetime` | `datetime` |
| `json` | `json` |
| `os` | `os` |
| `re` | `re` |
| `subprocess` | `subprocess` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_coordinator.py"]
    n2["backend/app/cli/iteration_delivery.py"]
    n3["backend/app/cli/iteration_recovery.py"]
    n4["backend/app/cli/iteration_release.py"]
    n5["backend/app/cli/iteration_supervisor.py"]
    n6["backend/app/schemas/agent.py"]
    n7["backend/app/schemas/agent_routing.py"]
    n8["backend/tests/support/live_saved_work.py"]
    n9["backend/tests/test_iteration_resume_saved_work.py"]
    n10["backend/tests/test_iteration_saved_work.py"]
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n4 --> n0
    n5 --> n0
    n5 --> n3
    n6 --> n7
    n8 --> n0
    n8 --> n2
    n8 --> n3
    n8 --> n5
    n9 --> n0
    n9 --> n1
    n9 --> n3
    n10 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_delivery.md"
    click n3 "../modules/iteration_recovery.md"
    click n4 "../modules/iteration_release.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/schemas_agent.md"
    click n7 "../modules/agent_routing.md"
    click n8 "../modules/live_saved_work.md"
    click n9 "../modules/test_iteration_resume_saved_work.md"
    click n10 "../modules/test_iteration_saved_work.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_delivery](../modules/iteration_delivery.md) |
| Inbound | [iteration_supervisor](../modules/iteration_supervisor.md) |
| Inbound | [live_saved_work](../modules/live_saved_work.md) |
| Inbound | [test_iteration_resume_saved_work](../modules/test_iteration_resume_saved_work.md) |
| Inbound | [test_iteration_saved_work](../modules/test_iteration_saved_work.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Outbound | [iteration_release](../modules/iteration_release.md) |
| Outbound | [iteration_supervisor](../modules/iteration_supervisor.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [agent_routing](../modules/agent_routing.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Line](../entities/Line.md) | 43 | — | — |
| [Finding](../entities/iteration_recovery_Finding.md) | 111 | — | The value of one fact, with what a person has to know when it is not good. |
| [Checkout](../entities/Checkout.md) | 177 | — | Reads of the host's repository. They move no reference and change no worktree. |
| [Branch](../entities/Branch.md) | 238 | — | One branch, seen from the saved commit. |
| [Branches](../entities/Branches.md) | 261 | — | Tells which branch is the attempt's. What is found at the commit can belong to somebody else. |
| [Resumption](../entities/Resumption.md) | 363 | — | What the first line of a requeue says, when this command wrote it. |
| [SavedWork](../entities/SavedWork.md) | 406 | — | One reading of a task that waits with saved work, fact by fact. |
| [Reader](../entities/Reader.md) | 814 | — | What one pass reads for every task: the PM's session, the operator's reads, Git and GitHub. |
| [NewAttempt](../entities/NewAttempt.md) | 1011 | — | What became of a requeue that a decision asked for, read from the task's history. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `first_line` | *(async)* `(read)` | — | The first line that fits, with its finding; None when every fact is good. |
| `classify` | `(codes, handoff, saved) -> str` | — | What an entry of the recovery list says, in the order in which WorkChord accepts the commands. |
| `_links` | `(task, repository)` | — | The branches and the pull request numbers of this repository that WorkChord links to a task. |
| `_shown` | `(branch, commit)` | — | What is known of a branch, in words. |
| `_state` | `(pull)` | — | — |
| `resumption` | `(reason) -> Resumption \| None` | — | — |
| `_refused` | `(exc, what, refused = None)` | — | The line for a write that WorkChord refused, or whose answer was lost. The write is not repeated in this pass. |
| `session_resumable` | `(setup, adapter, run)` | — | Whether the runtime can continue the session of the run; None when it takes work from its queue only. |
| `_named` | `(pull)` | — | — |
| `_edges` | `(holds)` | — | — |
| `_row` | `(task_id, line, found, shown = None)` | — | — |
| `_entry` | `(item)` | — | The finding for an entry that holds no saved work ready to be resumed. |
| `_judge` | *(async)* `(reader, item)` | — | — |
| `_good_preview` | `(event, actor_id, binding_id)` | — | Whether a recorded preview proves that this worker was eligible with its default model. |
| `_outcome` | *(async)* `(reader, packet)` | — | — |
| `survey` | *(async)* `(setup, writer, clients)` | — | One row for each task of the iteration that waits in the recovery list, and one for each used decision. |
| `_task_id` | `(subject)` | — | The task of an entry or of a decision, however damaged it is. |
