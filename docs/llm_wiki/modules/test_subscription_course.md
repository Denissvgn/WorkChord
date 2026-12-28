# test_subscription_course Module

**Path:** `backend/tests/test_subscription_course.py`

## Description

A subscription from a used-up week to a confirmed new one, for each runtime, through the two quota commands.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_limits`, `iteration_publish`, `subscription_sources` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `functools` | `partial` |
| `httpx` | `httpx` |
| `io` | `BytesIO` |
| `json` | `json` |
| `pytest` | `pytest` |
| `subprocess` | `subprocess` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_limits.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/subscription_sources.py"]
    n3["backend/tests/test_subscription_course.py"]
    n0 --> n1
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/iteration_limits.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/subscription_sources.md"
    click n3 "../modules/test_subscription_course.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_limits](../modules/iteration_limits.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [subscription_sources](../modules/subscription_sources.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Codex](../entities/Codex.md) | 49 | — | Stands in for the Codex program: it records how it was started and what it was sent. |
| [Course](../entities/Course.md) | 87 | — | WorkChord with one actor on one account, and a host that runs the commands at a chosen time. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `claude_code` | `(used, resets, at)` | — | — |
| `antigravity` | `(used, resets, at)` | — | — |
| `portable` | `(harness)` | — | — |
| `meter` | `(used, resets, **changes)` | — | What Codex answers. Without a use it names no weekly window. |
| `course` | `(request, tmp_path, monkeypatch, capsys)` | `@pytest.fixture` | — |
| `held` | `(result, reason)` | — | — |
| `test_a_used_up_week_is_free_after_two_agreeing_readings_of_the_new_one` | `(course)` | `@pytest.mark.parametrize('course', CAPTURED, indirect=True)` | — |
| `test_codex_is_only_asked_for_its_limits_and_confirms_a_new_week_in_one_check` | `(course)` | `@pytest.mark.parametrize('course', ['codex'], indirect=True)` | — |
| `test_no_usable_event_permits_and_reports_nothing` | `(course, missing)` | `@pytest.mark.parametrize('missing', ['capture file', 'fresh reading', 'weekly window'])`, `@pytest.mark.parametrize('course', CAPTURED, indirect=True)` | — |
| `test_no_usable_answer_of_codex_permits_and_reports_nothing` | `(course, answer, reason)` | `@pytest.mark.parametrize(('answer', 'reason'), [(None, 'No Codex rate-limit observation'), ({'error': {'message': 'refused'}}, 'Codex refused the rate-limit read'), ({'result': meter(None, RESET)}, 'Incomplete weekly coverage'), ({'result': meter(98, NOW - MINUTE)}, 'Stale or inconsistent reset time')], ids=['ends', 'refuses', 'no weekly window', 'past reset'])`, `@pytest.mark.parametrize('course', ['codex'], indirect=True)` | — |
| `test_a_reading_of_another_profile_is_refused` | `(course, other, tmp_path)` | `@pytest.mark.parametrize('other', ['actor', 'account', 'harness', 'instance'])`, `@pytest.mark.parametrize('course', ['pi'], indirect=True)` | — |
| `test_a_moved_actor_and_a_foreign_journal_are_refused` | `(course)` | `@pytest.mark.parametrize('course', ['pi'], indirect=True)` | — |
| `test_readings_that_disagree_or_are_overtaken_are_refused` | `(course, second)` | `@pytest.mark.parametrize('second', ['another reset', 'lower use', 'overtaken'])`, `@pytest.mark.parametrize('course', ['pi', 'lab-runtime'], indirect=True)` | — |
