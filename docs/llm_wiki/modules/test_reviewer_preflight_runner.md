# test_reviewer_preflight_runner Module

**Path:** `backend/tests/test_reviewer_preflight_runner.py`

## Description

The supervisor must stop before issuing work when reviewer facts change.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_watch` |
| `app.cli.reviewer_preflight` | `REVISIONS`, `check_reviewer` |
| `json` | `json` |
| `pytest` | `pytest` |
| `urllib.parse` | `parse_qs`, `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_publish.py"]
    n1["backend/app/cli/iteration_watch.py"]
    n2["backend/app/cli/reviewer_preflight.py"]
    n3["backend/tests/test_reviewer_preflight_runner.py"]
    n0 --> n1
    n1 --> n0
    n1 --> n2
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/iteration_publish.md"
    click n1 "../modules/iteration_watch.md"
    click n2 "../modules/reviewer_preflight.md"
    click n3 "../modules/test_reviewer_preflight_runner.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_watch](../modules/iteration_watch.md) |
| Outbound | [reviewer_preflight](../modules/reviewer_preflight.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_response` | `()` | — | — |
| `_read` | `(reply, **kwargs)` | — | — |
| `test_confirm_exact_candidate_and_repeat_after_a_policy_or_contributor_change` | `()` | — | — |
| `test_changed_or_blocked_proposals_cannot_confirm` | `(change)` | `@pytest.mark.parametrize('change', [{'status': 'blocked', 'blocker_codes': ['required_skill_missing']}, {'status': 'insufficient', 'assessment_id': None}, {'reviewer_binding_id': 123}, {'reviewer_actor_id': 4}, {'revisions': {}}, {'blocker_codes': ['runtime_stale']}, {'observed_skill_levels': {}}, {'observed_skill_levels': {'python': 2}}, {'required_skill_levels': None}, {'task_version': 1}, {'different_publisher_required': True}])` | — |
| `test_pm_command_confirms_two_reads_and_stops_on_a_changed_profile` | `(tmp_path, monkeypatch, capsys)` | — | — |
