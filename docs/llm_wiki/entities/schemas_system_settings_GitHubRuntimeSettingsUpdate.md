# GitHubRuntimeSettingsUpdate

**Location:** `backend/app/schemas/system_settings.py:66`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_system_settings](../modules/schemas_system_settings.md)

## Description

Update request for GitHub runtime settings.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `api_url` | `str \| None` | `api_url` | No | Yes | `None` | — | — | — |
| `token` | `str \| None` | `token` | No | Yes | `None` | — | — | — |
| `clear_token` | `bool` | `clear_token` | No | No | `False` | — | — | — |
| `request_timeout_seconds` | `float \| None` | `request_timeout_seconds` | No | Yes | `None` | gt=0; le=120 | — | — |
| `webhook_secret` | `str \| None` | `webhook_secret` | No | Yes | `None` | — | — | — |
| `clear_webhook_secret` | `bool` | `clear_webhook_secret` | No | No | `False` | — | — | — |
| `webhook_create_triage_for_unmatched` | `bool \| None` | `webhook_create_triage_for_unmatched` | No | Yes | `None` | — | — | — |
| `anonymous_reads` | `bool \| None` | `anonymous_reads` | No | Yes | `None` | — | — | — |
| `reset_fields` | `list[str]` | `reset_fields` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubRuntimeSettingsUpdate (backend/app/schemas/system_settings.py)"]
    n1["BaseModel"]
    n2["update_github_settings (backend/app/routers/system_settings.py)"]
    n3["backend/app/schemas/__init__.py"]
    n4["state (backend/tests/test_github_reads_configuration.py)"]
    n5["test_a_command_that_changes_the_setting_answers_with_the_change (backend/tests/test_github_reads_configuration.py)"]
    n6["test_a_list_of_held_tasks_reads_the_setting_once (backend/tests/test_github_reads_configuration.py)"]
    n7["test_a_new_address_asks_for_a_new_token_only_when_there_is_one (backend/tests/test_github_reads_configuration.py)"]
    n8["test_a_token_that_cannot_be_decrypted_is_never_said_to_be_used (backend/tests/test_github_reads_configuration.py)"]
    n9["test_an_unreadable_token_names_that_cause (backend/tests/test_github_reads_configuration.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/schemas_system_settings.md"
    click n2 "../modules/routers_system_settings.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/test_github_reads_configuration.md"
    click n5 "../modules/test_github_reads_configuration.md"
    click n6 "../modules/test_github_reads_configuration.md"
    click n7 "../modules/test_github_reads_configuration.md"
    click n8 "../modules/test_github_reads_configuration.md"
    click n9 "../modules/test_github_reads_configuration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_system_settings](../modules/schemas_system_settings.md) | 0 | `anonymous_reads`, `api_url`, `clear_token`, `clear_webhook_secret`, `request_timeout_seconds`, `reset_fields`, `token`, `webhook_create_triage_for_unmatched`, `webhook_secret` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `update_github_settings` | type_reference | [routers_system_settings](../modules/routers_system_settings.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `state` | call | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) | 1 |
| `test_a_command_that_changes_the_setting_answers_with_the_change` | call | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) | 1 |
| `test_a_list_of_held_tasks_reads_the_setting_once` | call | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) | 1 |
| `test_a_new_address_asks_for_a_new_token_only_when_there_is_one` | call | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) | 1 |
| `test_a_token_that_cannot_be_decrypted_is_never_said_to_be_used` | call | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) | 1 |
| `test_an_unreadable_token_names_that_cause` | call | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) | 1 |
