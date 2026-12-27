# iteration_advisory Module

**Path:** `backend/app/cli/iteration_advisory.py`

## Description

Put an independent reviewer's advisory between a frozen candidate and its expensive qualification.

The coordinator asks, a reviewer answers from the packet alone, the coordinator
checks the reviewer and keeps the answer, and the worker notes both in
WorkChord. The journal's state then opens or refuses one thing: the start of an
expensive qualification. An advisory is never a verdict and carries none, so it
opens no formal review, replaces no qualification, authorizes no merge and
closes no task.

A finding belongs to the round, and so to the head and base, in which it was
made. Rounds are only added; what stands now is worked out from all of them.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.autonomy.canonical` | `ensure_secret_free` |
| `app.ci_scope` | `changed_paths` |
| `app.cli` | `iteration_publish` |
| `app.cli.iteration_ci` | `Hold`, `digest`, `journal_text`, `load_json`, `naming_files_beside`, `project_ci_jobs`, `write_json_atomic` |
| `app.cli.iteration_hooks` | `hook_dependencies` |
| `app.cli.iteration_profiles` | `load_profiles` |
| `app.cli.iteration_supervisor` | `_task_basis` |
| `app.schemas.agent` | `TaskEventCreate` |
| `contextlib` | `ExitStack`, `contextmanager`, `suppress` |
| `datetime` | `datetime`, `timezone` |
| `httpx` | `httpx` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `ValidationError` |
| `random` | `random` |
| `sqlite3` | `sqlite3` |
| `sys` | `sys` |
| `time` | `time` |
| `typing` | `Annotated`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/cli/iteration_advisory.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/iteration_advisory.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (6) |
| Outbound | `backend` (8) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AdvisoryHold](../entities/AdvisoryHold.md) | Class | 50 | `Hold` | The advisory needs someone's step; the message names who. |
| [Text](../entities/iteration_advisory_Text.md) | Type alias | 60 | `Annotated[str, Field(pattern='\\S')]` | — |
| [Revision](../entities/Revision.md) | Type alias | 61 | `Annotated[str, Field(pattern='^[0-9a-f]{40}$')]` | — |
| [_Written](../entities/Written.md) | Pydantic model | 64 | `BaseModel` | — |
| [TargetedCheck](../entities/TargetedCheck.md) | Pydantic model | 68 | `_Written` | — |
| [RequestPlan](../entities/RequestPlan.md) | Pydantic model | 77 | `_Written` | What the PM supplies: where the change may go, which contracts it touches, and what a reviewer needs. |
| [CriterionReference](../entities/CriterionReference.md) | Pydantic model | 87 | `_Written` | — |
| [AdvisoryFinding](../entities/AdvisoryFinding.md) | Pydantic model | 92 | `_Written` | — |
| [EarlierFinding](../entities/EarlierFinding.md) | Pydantic model | 102 | `_Written` | — |
| [MissingEvidence](../entities/MissingEvidence.md) | Pydantic model | 108 | `_Written` | — |
| [AdvisoryAssessment](../entities/AdvisoryAssessment.md) | Pydantic model | 114 | `_Written` | — |
| [AdvisoryReviewer](../entities/AdvisoryReviewer.md) | Pydantic model | 501 | `_Written` | — |
| [AdvisoryAnswer](../entities/AdvisoryAnswer.md) | Pydantic model | 507 | `_Written` | The reviewer's file. It is read again as a whole, because only the reviewer's own process wrote it. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_validated` | `(model, value, what, owner)` | — | — |
| `_clock` | `()` | — | — |
| `_read_part` | `(path, part, purpose)` | — | — |
| `_locked_journal` | `(path)` | `@contextmanager` | Take the journal's lock. Two processes that try at the same instant can both be refused, so try a little longer. |
| `_open_journal` | `(path)` | `@contextmanager` | Hold the journal's lock while it is read, decided on and written. |
| `_counted` | `(entry)` | — | — |
| `_finding_id` | `(entry, answer, finding)` | — | — |
| `_carried` | `(entry)` | — | — |
| `_made` | `(entry)` | — | The blocking findings of the round's counted answers, with the head and base on which they were made. |
| `_open_findings` | `(journal, candidate)` | — | The blocking findings that no round shows fixed, and those made or left open on this very candidate. |
| `_outdated` | `(journal, entry)` | — | Whether the round misses an open finding, or was never asked and is no longer the last one. |
| `_decision` | `(journal, candidate)` | — | The PM's latest record for this candidate that lists every finding open for it now. |
| `_round_state` | `(journal, entry)` | — | The state of one round, who acts next, and why. |
| `_current_round` | `(journal, head, base)` | — | — |
| `_entries` | `(journal)` | — | Every question, answer and decision as the payload of its task event. |
| `_require_event` | `(entry, owner, shorten)` | — | Refuse now what the server would refuse as an event later, or what must not be kept. |
| `_not_noted` | `(journal, timeline)` | — | — |
| `_reviewer_facts` | `(client, task)` | — | Read once what decides about every reviewer; what cannot be resolved refuses all of them. |
| `_binding_problems` | `(binding, facts, tools)` | — | — |
| `_reviewer_problems` | `(facts, actor_id, packet, *, alias = None, session = None)` | — | Why this actor cannot advise on the packet; empty when it can. |
| `_outside` | `(root, *paths)` | — | — |
| `_show` | `(**result)` | — | — |
| `_check_plan` | `(plan, root, head, base)` | — | Hold for the worker unless the frozen change is what the plan says and its targeted checks passed. |
| `_keep_failed_checks` | `(journal, plan)` | — | — |
| `_ask_question` | `(args)` | — | — |
| `_fill_round` | `(client, journal, entry, task, plan, changed)` | — | Ask in this round, or keep in it that nobody could be asked. |
| `_check_assessment` | `(assessment, packet)` | — | — |
| `_require_notable` | `(answer)` | — | The answer's event must fit whatever the coordinator will decide about the reviewer. |
| `_write_answer` | `(args)` | — | — |
| `_accept_answer` | `(args)` | — | — |
| `_proceed_without` | `(args)` | — | Record the PM's word that this one candidate goes on without a clear advisory. |
| `_note_events` | `(args)` | — | — |
| `_coordinator` | `(resources, journal = None)` | — | — |
| `_agent` | `(record, resources)` | — | — |
| `_gate` | `(path, name, head, base)` | `@contextmanager` | Refuse by default, and keep each refusal in a journal that can be read. |
| `_owned` | `(exc)` | — | The same refusal with an owner. Only a hold's own words are repeated. |
| `_open_gate` | `(journal, entry, available, supplier)` | — | Hold unless the round lets the qualification start; then say what it still has to show. |
| `check_contract_gate` | `(args, contract, jobs)` | — | Let ``ci-contract`` name the jobs of a candidate only when its advisory allows the qualification to start. |
| `check_hook_gate` | `(args)` | — | Hold ``run-hooks`` before it starts a hook that a profile lets run only after an advisory. |
| `_seconds_to_first_finding` | `(entry)` | — | From the question to the acceptance of the first blocking finding, both on the coordinator's clock. |
| `_round_view` | `(journal, entry)` | — | — |
| `_print_rounds` | `(args)` | — | — |
| `advisory` | `(args)` | — | — |
| `add_arguments` | `(commands)` | — | — |
